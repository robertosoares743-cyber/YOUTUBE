"""Conferidor de notas. Uso: python conferidor.py <pasta com os 3 csv> <saida.json>

As mesmas regras estão em conferidor.html. Mudou aqui, mude lá.
Todo o cálculo é feito com números inteiros (décimos de milésimo e centavos),
para que as duas versões cheguem ao mesmo centavo.

Cada achado tem "certeza": "erro" (cobrança errada com prova) ou "olhar" (uma pessoa precisa decidir;
nesse caso "valor" é o que estaria em jogo se a dúvida se confirmar, e não entra no total).
"""
import csv
import datetime
import io
import json
import os
import re
import sys
import unicodedata
from itertools import product

ESCALA = 10000  # quantidades e preços: 4 casas decimais
COLUNAS = {
    "notas": ["lancamento", "numero_nota", "fornecedor", "pedido", "item", "emissao",
              "quantidade", "preco_unitario", "frete", "valor_total"],
    "pedidos": ["pedido", "fornecedor", "item", "quantidade"],
    "contratos": ["fornecedor", "item", "vale_desde", "preco_unitario"],
}
ORDEM_TIPOS = ["nota_duplicada", "sem_pedido", "preco_acima", "quantidade_acima", "soma_errada", "nome_diferente", "ilegivel"]


# ---------- leitura ----------
def ler_csv(caminho, colunas):
    with open(caminho, "rb") as f:
        bruto = f.read()
    try:
        texto = bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = bruto.decode("cp1252", "replace")
    linhas = [l for l in csv.reader(io.StringIO(texto, newline=""), delimiter=";") if any(c.strip() for c in l)]
    cab = [c.strip().lower() for c in linhas[0]] if linhas else []
    falta = [c for c in colunas if c not in cab]
    if falta:
        raise SystemExit(f"{os.path.basename(caminho)}: faltam as colunas {', '.join(falta)}")
    return [{c: (l[i].strip() if i < len(l) else "") for i, c in enumerate(cab)} for l in linhas[1:]]


def leituras(texto, dinheiro=False):
    """Todas as leituras possíveis de um número, a mais provável primeiro, em décimos de milésimo.
    '1234.5', '1.234,50', '1,234.50', 'R$ 10' e '12 cx' têm uma só; '1.234' pode ser mil e tanto ou 1 e pouco."""
    m = re.fullmatch(r"[^0-9,.\-]*(-?)[^0-9,.\-]*([0-9][0-9.,]*)[^0-9]*", texto)
    if not m:
        return []
    c = re.sub(r"[.,]+$", "", m[2])
    ultimo = max(c.rfind(","), c.rfind("."))
    seps = re.findall(r"[.,]", c)
    milhares, decimal = re.sub(r"[.,]", "", c), None
    if ultimo >= 0:
        decimal = re.sub(r"[.,]", "", c[:ultimo]) + "." + c[ultimo + 1:]
    if not seps:
        opcoes = [milhares]
    elif len(seps) > 1:
        opcoes = [milhares] if len(set(seps)) == 1 else [decimal]
    elif len(c) - ultimo == 4 and re.match(r"[1-9][0-9]{0,2}[.,]", c):
        opcoes = [milhares, decimal] if dinheiro or c.endswith("000") else [decimal, milhares]
    else:
        opcoes = [decimal]
    res = []
    for o in opcoes:
        inteiro, _, fracao = o.partition(".")
        v = int(inteiro or "0") * ESCALA + int((fracao + "0000")[:4])
        res.append(-v if m[1] else v)
    return res


def numero(texto):
    l = leituras(texto)
    return l[0] if l else None


MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()


def data(texto):
    """Qualquer data usual vira AAAA-MM-DD. Texto vazio se não der para entender."""
    t = texto.strip().lower()
    a = m = d = 0
    if x := re.match(r"([0-9]{4})[-/.]([0-9]{1,2})[-/.]([0-9]{1,2})(?![0-9])", t):
        a, m, d = int(x[1]), int(x[2]), int(x[3])
    elif x := re.match(r"([0-9]{1,2})[-/. ]([0-9]{1,2})[-/. ]([0-9]{4}|[0-9]{2})(?![0-9])", t):
        d, m, a = int(x[1]), int(x[2]), int(x[3])
        if m > 12 and d <= 12:
            d, m = m, d
    elif x := re.match(r"([0-9]{1,2})(?:[-/. ]|de)+([a-zç]{3})[a-zç]*(?:[-/. ]|de)+([0-9]{4}|[0-9]{2})(?![0-9])", t):
        d, m, a = int(x[1]), MESES.index(x[2]) + 1 if x[2] in MESES else 0, int(x[3])
    elif x := re.fullmatch(r"(20[0-9]{2})([0-9]{2})([0-9]{2})", t):
        a, m, d = int(x[1]), int(x[2]), int(x[3])
    elif re.fullmatch(r"[34][0-9]{4}(\.0+)?", t):  # número de série do Excel
        return (datetime.date(1899, 12, 30) + datetime.timedelta(int(t[:5]))).isoformat()
    if a < 100:
        a += 2000
    return f"{a}-{m:02d}-{d:02d}" if 1 <= m <= 12 and 1 <= d <= 31 else ""


def chave(texto):
    return re.sub(r"\s+", " ", texto.strip()).lower()


def numero_base(texto):
    """NF-3651, 000003651, 3651-1 e 3651/2026 são a mesma nota 3651."""
    m = re.search(r"[0-9]+", re.sub(r"(?<=[0-9])\.(?=[0-9])", "", texto))
    return (m[0].lstrip("0") or "0") if m else chave(texto)


# ---------- texto ----------
def centavos(v, casas):
    """Arredonda para centavos (meio para cima). casas = casas decimais de v."""
    d = 10 ** (casas - 2)
    return (v + d // 2) // d if v >= 0 else -((-v + d // 2) // d)


def milhar(n):
    return re.sub(r"(?<=[0-9])(?=(?:[0-9]{3})+$)", ".", str(n))


def reais(c):
    return f"{'-' if c < 0 else ''}R$ {milhar(abs(c) // 100)},{abs(c) % 100:02d}"


def preco(v):
    if v % 100 == 0:
        return reais(v // 100)
    return f"{'-' if v < 0 else ''}R$ {milhar(abs(v) // ESCALA)},{abs(v) % ESCALA:04d}"


def qtd(v):
    resto = f"{abs(v) % ESCALA:04d}".rstrip("0")
    return ("-" if v < 0 else "") + milhar(abs(v) // ESCALA) + ("," + resto if resto else "")


def dia(iso):
    return f"{iso[8:10]}/{iso[5:7]}/{iso[0:4]}" if iso else "data ilegível"


def lista(nomes):
    return nomes[0] if len(nomes) == 1 else ", ".join(nomes[:-1]) + " e " + nomes[-1]


# ---------- nomes: a mesma empresa ou item escritos de outro jeito ----------
# Só conhecimento geral de português e de comércio; nenhum nome ou item de uma planilha específica.
LIGACAO = set("de da do das dos e em a o para com no na tam tamanho".split())
SOCIEDADE = set("ltda limitada me mei epp eireli sa cia companhia".split())
MESMA_PALAVRA = {v: k for k, l in {
    "kg": "quilo kilo quilograma kgs", "cx": "caixa", "un": "und unid unidade", "hora": "h hr hrs",
    "pct": "pacote", "peca": "pc pcs", "par": "pr prs", "duzia": "dz", "litro": "lt lts", "metro": "mt mts",
    "rolo": "rl", "p": "pequeno pequena peq", "m": "medio media med", "g": "grande gde"}.items() for v in l.split()}


def singular(p):
    if len(p) <= 3:
        return p
    for fim, troca in (("oes", "ao"), ("aes", "ao"), ("ais", "al"), ("eis", "el"), ("ois", "ol"), ("ns", "m"),
                       ("res", "r"), ("zes", "z"), ("s", "")):
        if p.endswith(fim) and (fim != "ns" or len(p) > 4):
            return p[:-len(fim)] + troca
    return p


def palavras(texto, empresa):
    t = re.sub("[\u00c2\u00c3][\u0080-\u00bf]",  # acento estragado: 'ServiÃ§os'
               lambda m: chr(ord(m[0][1]) + (64 if m[0][0] == "\u00c3" else 0)), texto)
    t = re.sub("[\u0300-\u036f]", "", unicodedata.normalize("NFD", t)).lower().replace("\ufffd", "?")
    if empresa:
        t = re.sub(r"(^|[^a-z0-9])s\s?[/.]\s?a(?![a-z0-9])", r"\1 sa ", t)
    t = re.sub(r"(^|[^a-z0-9])p/", r"\1 para ", t)
    t = re.sub(r"(^|[^a-z0-9])c/", r"\1 com ", t)
    t = re.sub(r"(^|[^a-z0-9])([a-z])-(?=[0-9])", r"\1\2", t)  # A-4 = A4
    res = []
    for p in re.findall(r"[a-z0-9?]+", t):
        if p in LIGACAO or (empresa and p in SOCIEDADE) or not re.search("[a-z0-9]", p):
            continue
        p = singular(p)
        res.append(re.sub(r"([a-z])\1", r"\1", MESMA_PALAVRA.get(p, p)))
    return res


def eh_codigo(p):
    """Tamanho, modelo ou medida (P, G, A4, 500, kg): não tem abreviação nem erro de digitação aceitável."""
    return len(p) == 1 or p in ("kg", "cx", "un") or bool(re.search("[0-9]", p))


def distancia(a, b):
    """Letras trocadas, faltando, sobrando ou invertidas."""
    antes, atual = [], list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        velha, antes, atual = antes, atual, [i]
        for j in range(1, len(b) + 1):
            v = min(antes[j] + 1, atual[j - 1] + 1, antes[j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                v = min(v, velha[j - 2] + 1)
            atual.append(v)
    return atual[-1]


def semelhanca(a, b):
    """4 igual, 3 abreviação clara, 2 parecida (abreviação curta demais ou erro de digitação),
    1 parecida, mas pode ser outra palavra (Norte e Forte, Umbu e Umbo), 0 nada a ver."""
    if a == b:
        return 4
    if eh_codigo(a) or eh_codigo(b):
        return 0
    curta, longa = (a, b) if len(a) < len(b) else (b, a)
    if curta[0] == longa[0] and len(longa) - len(curta) >= 2:
        resto = iter(longa)
        if longa.startswith(curta) or all(c in resto for c in curta):
            if len(curta) >= 3 and len(longa) - len(curta) >= 3:
                return 3
            return 2
    d = distancia(a, b)
    if (len(longa) >= 5 and d <= 1) or (len(longa) >= 8 and d <= 2):
        return 2 if a[0] == b[0] else 1
    return 1 if len(longa) >= 3 and d <= 1 else 0


class Nomes:
    """Compara um nome escrito na nota com os nomes oficiais (os dos pedidos e contratos)."""

    def __init__(self, oficiais, empresa):
        self.empresa = empresa
        self.nomes = {}
        for o in oficiais:
            self.nomes.setdefault(chave(o), palavras(o, empresa))
        vezes = {}
        for ps in self.nomes.values():
            for p in set(ps):
                vezes[p] = vezes.get(p, 0) + 1
        n = len(self.nomes)
        self.ruido = {p for p, v in vezes.items() if n >= 5 and v * 10 > n * 6}  # palavra que está em quase todos
        for k, ps in self.nomes.items():
            self.nomes[k] = [p for p in ps if p not in self.ruido] or ps
        self.vezes, self.memo = vezes, {}

    def comparar(self, a, b):
        """3 mesmo nome; 2 compatível (mais curto, mais longo ou com erro de digitação);
        1 parecido, mas pode ser outro; 0 nada que identifique em comum; -1 tamanho ou modelo diferente."""
        if a and "".join(a) == "".join(b):
            return 3
        pares = sorted((-semelhanca(x, y), i, j) for i, x in enumerate(a) for j, y in enumerate(b))
        ua, ub, forcas = set(), set(), []
        for s, i, j in pares:
            if s and i not in ua and j not in ub:
                ua.add(i)
                ub.add(j)
                forcas.append(-s)
        if not ua:
            return 0
        sobra = [x for i, x in enumerate(a) if i not in ua]
        falta = [y for j, y in enumerate(b) if j not in ub]
        if sobra and falta:
            if any(map(eh_codigo, sobra)) and any(map(eh_codigo, falta)):
                return -1
            raro = min(self.vezes.get(y, 1) for y in b)
            return 1 if any(self.vezes.get(b[j], 1) == raro for j in ub) else 0
        if min(forcas) == 1 or ((sobra or falta) and max(forcas) < 3):
            return 1
        return 2 if sobra or falta or min(forcas) == 2 else 3

    def niveis(self, texto):
        k = chave(texto)
        if k not in self.memo:
            a = palavras(texto, self.empresa)
            a = [p for p in a if p not in self.ruido] or a
            self.memo[k] = {o: (3 if o == k else self.comparar(a, b)) for o, b in self.nomes.items()}
        return self.memo[k]

    def situacao(self, texto, oficial):
        """igual, talvez (o preço do contrato pode tirar a dúvida), duvida ou outro."""
        niveis = self.niveis(texto)
        meu = niveis[oficial]
        if meu == 3:
            return "igual"
        demais = [v for o, v in niveis.items() if o != oficial]
        if meu == 2:
            return "talvez" if any(v >= 2 for v in demais) else "igual"
        if 3 in demais or demais.count(2) == 1:
            return "outro"
        return "talvez" if meu == 1 else "duvida"

    def achar(self, texto):
        """O nome oficial de um texto solto, ou o próprio texto se não houver um só candidato."""
        niveis = self.niveis(texto)
        for alvo in (3, 2):
            c = [o for o, v in niveis.items() if v == alvo]
            if c:
                return c[0] if len(c) == 1 or chave(texto) not in c else chave(texto)
        return chave(texto)


def chave_pedido(texto):
    """PC-00123, pc 123 e 123 são o mesmo pedido."""
    n = [x.lstrip("0") or "0" for x in re.findall("[0-9]+", texto)]
    return "-".join(n) if n else chave(texto)


# ---------- regras ----------
class Motor:
    def __init__(self, notas, pedidos, contratos):
        self.notas, self.ilegiveis, self.sem_preco, self.achados = [], [], [], []
        self.empresas = Nomes([p["fornecedor"] for p in pedidos] or [c["fornecedor"] for c in contratos], True)
        self.itens = Nomes([p["item"] for p in pedidos] or [c["item"] for c in contratos], False)

        self.pedidos, brutos = {}, {}
        for p in pedidos:
            brutos.setdefault(chave_pedido(p["pedido"]), set()).add(chave(p["pedido"]))
        self.kp = chave_pedido if all(len(b) == 1 for b in brutos.values()) else chave
        for p in pedidos:
            q = numero(p["quantidade"])
            if q is None:
                continue
            f, it = chave(p["fornecedor"]), chave(p["item"])
            linhas = self.pedidos.setdefault(self.kp(p["pedido"]), [])
            igual = next((l for l in linhas if l["f"] == f and l["it"] == it), None)
            if igual:
                igual["q"] += q  # mesmo item em mais de uma linha: soma
            else:
                linhas.append({**p, "q": q, "f": f, "it": it, "cobradas": [], "citado": False})

        self.contratos = {}
        for c in contratos:
            pu = numero(c["preco_unitario"])
            if pu is not None and pu > 0:
                k = (self.empresas.achar(c["fornecedor"]), self.itens.achar(c["item"]))
                self.contratos.setdefault(k, []).append((data(c["vale_desde"]), pu))
        for l in self.contratos.values():
            l.sort()

        self.confirmados = set()
        for i, r in enumerate(notas):
            n = {**r, "i": i, "dt": data(r["emissao"])}
            lq, lp = leituras(r["quantidade"]), leituras(r["preco_unitario"])
            lf, lt = leituras(r["frete"] or "0", True), leituras(r["valor_total"], True)
            opcoes = list(product(lq, lp, lf, lt))
            # número ambíguo ('1.234'): fica a leitura em que a conta da nota fecha
            certa = next((o for o in opcoes if abs(centavos(o[3], 4) - self.soma(*o[:3])) <= 1), opcoes[0] if opcoes else None)
            n["linha"] = self.linha(n)
            if n["linha"]:
                n["linha"]["citado"] = True
            if certa is None:
                n["q"] = n["pu"] = n["fr"] = n["tot"] = None
                self.ilegiveis.append(n)
            else:
                n["q"], n["pu"], n["fr"], n["tot"] = certa
                if n["linha"] and self.preco_bate(n):
                    self.confirmados.add((chave(n["fornecedor"]), n["linha"]["f"]))
                    self.confirmados.add((chave(n["item"]), n["linha"]["it"]))
            self.notas.append(n)
        self.notas.sort(key=lambda n: (n["dt"] or "9999", n["i"]))  # a primeira emitida é a original
        self.por_numero = {}

    @staticmethod
    def soma(q, pu, fr):
        return centavos(q * pu, 8) + centavos(fr, 4)

    def linha(self, n):
        """A linha do pedido que mais parece com o item da nota."""
        linhas = self.pedidos.get(self.kp(n["pedido"]), []) if n["pedido"] else []
        niveis = self.itens.niveis(n["item"])
        return max(linhas, key=lambda l: niveis[l["it"]], default=None)

    def vigente(self, n, tabela):
        v = [c for c in tabela if c[0] <= n["dt"]] if n["dt"] else []
        return v[-1][1] if v else None

    def preco_bate(self, n):
        l = n["linha"]
        return self.vigente(n, self.contratos.get((l["f"], l["it"]), [])) == n["pu"]

    def mesmo(self, nomes, texto, oficial):
        """igual, duvida ou outro. O preço exato do contrato, nesta ou em outra nota com a mesma escrita, desfaz um talvez."""
        s = nomes.situacao(texto, oficial)
        if s == "talvez":
            return "igual" if (chave(texto), oficial) in self.confirmados else "duvida"
        return s

    def aberto(self, n, f, it):
        """Um pedido desse fornecedor e item, com a mesma quantidade, que nenhuma nota citou."""
        return next((l for ls in self.pedidos.values() for l in ls
                     if not l["citado"] and l["f"] == f and l["it"] == it and l["q"] == n["q"]), None)

    def achado(self, n, tipo, motivo, cent, certeza="erro"):
        self.achados.append({"i": n["i"], "lancamento": n["lancamento"], "tipo": tipo, "motivo": motivo,
                             "cent": cent, "certeza": certeza})

    def conferir(self, n):
        if n["q"] is None:
            self.achado(n, "ilegivel", "Não consegui ler a quantidade, o preço ou o total desta nota.", 0, "olhar")
            return
        total = centavos(n["tot"], 4)
        p = n["linha"]
        sf = self.mesmo(self.empresas, n["fornecedor"], p["f"]) if p else "outro"
        si = self.mesmo(self.itens, n["item"], p["it"]) if p else "outro"
        f = p["f"] if sf == "igual" else self.empresas.achar(n["fornecedor"])
        it = p["it"] if si == "igual" else self.itens.achar(n["item"])
        vale = p is not None and "outro" not in (sf, si)  # o pedido citado é mesmo desta nota
        saldo = max(0, p["q"] - sum(o["q"] for o in p["cobradas"])) if vale else 0
        n["f"], n["it"] = f, it

        # 1. A mesma nota lançada de novo, mesmo com o número escrito de outro jeito
        k = (f, numero_base(n["numero_nota"]))
        for o in self.por_numero.get(k, []) if re.search("[0-9]", n["numero_nota"]) else []:
            mesma_linha = o["linha"] is p and p is not None
            if o["it"] == it and o["q"] == n["q"] and (mesma_linha or o["pu"] == n["pu"]):
                como = ("com o mesmo número" if o["numero_nota"] == n["numero_nota"]
                        else f"com o número escrito como {n['numero_nota']}")
                cabe = vale and n["q"] <= saldo
                if cabe and not mesma_linha:
                    self.achado(n, "nota_duplicada",
                                f"Tem o mesmo número, item e quantidade da nota {o['numero_nota']} do lançamento {o['lancamento']}, "
                                f"mas cita outro pedido, que ainda não tinha sido cobrado.", total, "olhar")
                    break
                if cabe and re.search(r"[0-9]\s*-\s*[0-9]{1,2}$", o["numero_nota"] + "\n" + n["numero_nota"], re.M):
                    self.achado(n, "nota_duplicada",
                                f"Pode ser a nota {o['numero_nota']} do lançamento {o['lancamento']} lançada de novo {como}, "
                                f"ou a segunda parte da entrega.", total, "olhar")
                    return
                self.achado(n, "nota_duplicada",
                            f"É a mesma nota {o['numero_nota']} do lançamento {o['lancamento']}, de {dia(o['dt'])}, "
                            f"lançada de novo {como}.", total)
                return
        self.por_numero.setdefault(k, []).append(n)

        # 2. Precisa existir um pedido deste fornecedor para este item
        if not vale:
            aberto = self.aberto(n, f, it)
            if p is None:
                motivo = (f"O pedido {n['pedido']} não existe na planilha de pedidos." if n["pedido"]
                          else "A nota não diz qual é o pedido.")
            elif sf == "outro":
                motivo = f"O pedido {n['pedido']} foi feito para outro fornecedor: {p['fornecedor']}."
            else:
                motivo = f"O pedido {n['pedido']} é de {p['item']}, mas a nota cobra {n['item']}."
            certeza = "erro"
            if aberto:
                certeza = "olhar"
                motivo += f" O número pode ter sido digitado errado: o pedido {aberto['pedido']} combina e ninguém cobrou."
            elif p is not None and self.preco_bate(n):
                certeza = "olhar"
                motivo += " Só que o preço é exatamente o do contrato desse pedido."
            elif not n["pedido"]:
                certeza = "olhar"
            self.achado(n, "sem_pedido", motivo, total, certeza)
            return

        # 3. O nome pode ser outro jeito de escrever, mas não deu para ter certeza
        certeza = "erro"
        if "duvida" in (sf, si):
            certeza = "olhar"
            partes = []
            if sf == "duvida":
                partes.append(f"a empresa aparece como \"{n['fornecedor']}\" e o pedido é de \"{p['fornecedor']}\"")
            if si == "duvida":
                partes.append(f"o item aparece como \"{n['item']}\" e o pedido é de \"{p['item']}\"")
            self.achado(n, "nome_diferente", f"Na nota, {' e '.join(partes)}. Não tenho certeza de que é o mesmo.", total, "olhar")

        # 4. Quantidade: soma tudo que já foi cobrado do pedido (entrega em partes é normal)
        antes = list(p["cobradas"])
        p["cobradas"].append(n)
        excesso = max(0, n["q"] - saldo) if n["q"] > 0 else 0
        gemea = next((o for o in antes if o["q"] == n["q"] and o["fr"] == n["fr"] and n["fr"] > 0), None)
        if gemea and not excesso:
            self.achado(n, "nota_duplicada",
                        f"Mesma quantidade e mesmo frete da nota {gemea['numero_nota']} do lançamento {gemea['lancamento']}. "
                        f"Cabe no pedido, então pode ser a segunda parte da entrega ou a mesma cobrança repetida.", total, "olhar")
        if excesso and saldo == 0 and antes:
            onde = ("no lançamento " if len(antes) == 1 else "nos lançamentos ") + lista([o["lancamento"] for o in antes])
            if any(o["q"] == n["q"] for o in antes):
                self.achado(n, "nota_duplicada",
                            f"O pedido {n['pedido']} já tinha sido cobrado por inteiro {onde}. "
                            f"Esta nota cobra a mesma quantidade outra vez, com outro número.", total, certeza)
            else:
                self.achado(n, "quantidade_acima",
                            f"O pedido {n['pedido']} já tinha sido cobrado por inteiro {onde}. "
                            f"Esta nota cobra mais {qtd(n['q'])} que ninguém pediu.", total, certeza)
            return
        if excesso:
            cobrado = p["q"] - saldo + n["q"]
            quem = "as notas somam" if antes else "a nota cobra"
            self.achado(n, "quantidade_acima",
                        f"O pedido é de {qtd(p['q'])}, mas {quem} {qtd(cobrado)}. "
                        f"Cobrança a mais: {qtd(excesso)} x {preco(n['pu'])}.", centavos(excesso * n["pu"], 8), certeza)

        # 5. Preço: vale o do contrato na data da nota
        tabela = self.contratos.get((p["f"], p["it"]), [])
        certo = self.vigente(n, tabela)
        sem_data = not n["dt"] and bool(tabela)
        if sem_data:  # sem data legível, só acusa se passar do maior preço já combinado
            certo = min(c[1] for c in tabela)
        if certo is None:
            self.sem_preco.append(n)
        elif n["pu"] > certo and n["q"] > 0:
            base = n["q"] - excesso
            vezes = "" if base == ESCALA else f" x {qtd(base)}"
            if sem_data and n["pu"] <= max(c[1] for c in tabela):
                motivo = f"Não consegui ler a data da nota ({n['emissao'] or 'vazia'}), e o preço de {preco(n['pu'])} só vale em parte do contrato."
                certeza = "olhar"
            else:
                if sem_data:
                    certo = max(c[1] for c in tabela)
                quando = "no máximo" if sem_data else "nesta data"
                motivo = (f"O contrato diz {preco(certo)} {quando}, mas a nota cobrou {preco(n['pu'])}. "
                          f"Diferença de {preco(n['pu'] - certo)}{vezes}.")
                futuro = [c for c in tabela if n["dt"] and c[0] > n["dt"] and c[1] == n["pu"]]
                if futuro:
                    motivo += f" Esse preço só vale a partir de {dia(futuro[0][0])}."
            v = centavos((n["pu"] - certo) * base, 8)
            if v > 0:
                self.achado(n, "preco_acima", motivo, v, certeza)

        # 6. A conta da própria nota (1 centavo de arredondamento é aceito)
        conta = self.soma(n["q"], n["pu"], n["fr"])
        if total - conta > 1:
            self.achado(n, "soma_errada",
                        f"Quantidade x preço + frete dá {reais(conta)}, mas a nota cobra {reais(total)}.", total - conta)

    def resultado(self):
        self.achados.sort(key=lambda a: (a["i"], ORDEM_TIPOS.index(a["tipo"])))
        return [{"lancamento": a["lancamento"], "tipo": a["tipo"], "motivo": a["motivo"], "valor": a["cent"] / 100,
                 "certeza": a["certeza"]} for a in self.achados]


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    pasta, saida = sys.argv[1:]
    motor = Motor(*(ler_csv(os.path.join(pasta, n + ".csv"), COLUNAS[n]) for n in ("notas", "pedidos", "contratos")))
    for n in motor.notas:
        motor.conferir(n)
    res = motor.resultado()
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    erros = [a for a in motor.achados if a["certeza"] == "erro"]
    print(f"{len(motor.notas)} notas conferidas, {len(erros)} erros, {reais(sum(a['cent'] for a in erros))} em jogo, "
          f"{len(res) - len(erros)} para olhar")
    if motor.sem_preco:
        print(f"Atenção: {len(motor.sem_preco)} notas sem preço de contrato; o preço delas não foi conferido.")


if __name__ == "__main__":
    main()
