"""Escreve números por extenso: vozes que rodam na própria máquina tropeçam em '17,3' e 'R$'."""
import re
from functools import lru_cache
from pathlib import Path

import yaml

_ATE19 = ("zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze "
          "dezesseis dezessete dezoito dezenove").split()
_DEZENAS = "vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
_CENTENAS = "cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()
_ESCALAS = [(10**12, "trilhão", "trilhões"), (10**9, "bilhão", "bilhões"), (10**6, "milhão", "milhões"), (1000, "mil", "mil")]
_MASCULINAS = {"dias", "problemas", "programas", "sistemas", "planetas", "mapas", "temas", "esquemas", "dia", "programa", "sistema"}
_FEM = set("hora pessoa vez vezes noite noites mão mãos tonelada semana conta empresa loja cópia página milha volta parte partes morte mortes árvore árvores mulher mulheres "
           "voz vozes torre torres nave naves vítima viagem viagens gota peça moeda nota cidade".split())  # singular só por lista: "reator 2 da usina" não é feminino
_NAO = _MASCULINAS | set("gramas quilogramas cometas atletas protagonistas fantasmas pijamas mas apenas nas das às elas essas estas todas delas as umas aquelas pelas duas suas minhas nossas ambas quantas".split())
_APOS_ANO = {"outras", "mesmas", "muitas", "algumas", "várias", "novas"}  # "em 2002 outras lojas" é ano; "2 outras vítimas" é contagem
_NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"


def _ate999(n, fem):
    if n == 100:
        return "cem"
    partes = []
    if n >= 100:
        c = _CENTENAS[n // 100 - 1]
        partes.append(c[:-2] + "as" if fem and n >= 200 else c)
        n %= 100
    if n >= 20:
        partes.append(_DEZENAS[n // 10 - 2])
        n %= 10
    if n:
        partes.append({1: "uma", 2: "duas"}.get(n, _ATE19[n]) if fem else _ATE19[n])
    return " e ".join(partes)


def extenso(n, fem=False):
    if n == 0:
        return "zero"
    partes = []
    for valor, um, varios in _ESCALAS:
        q, n = divmod(n, valor)
        if q:
            partes.append("mil" if valor == 1000 and q == 1 else f"{_ate999(q, fem and valor == 1000)} {um if q == 1 else varios}")
    if n:
        partes.append(("e " if partes and (n <= 100 or n % 100 == 0) else "") + _ate999(n, fem))
    return " ".join(partes)


def _numero(t, fem=False):
    inteiro, _, dec = t.replace(".", "").partition(",")
    fala = extenso(int(inteiro), fem and not dec)
    if dec:
        zeros = len(dec) - len(dec.lstrip("0"))
        resto = dec.lstrip("0")
        fala += " vírgula " + " ".join(["zero"] * zeros + ([extenso(int(resto))] if resto else []))
    return fala


def _reais(m):
    num, escala = m[1], m[2]
    if escala:
        return f"{_numero(num)} {escala}" + (" reais" if escala == "mil" else " de reais")
    inteiro, _, cent = num.replace(".", "").partition(",")
    n = int(inteiro)
    fala = f"{extenso(n)} " + ("real" if n == 1 else "de reais" if n and n % 10**6 == 0 else "reais")
    if cent and int(cent):
        c = int(cent.ljust(2, "0")[:2])
        centavos = f"{extenso(c)} " + ("centavo" if c == 1 else "centavos")
        fala = f"{fala} e {centavos}" if n else centavos
    return fala


def _solto(m):
    prox = (m[3] or "").strip().lower()
    ano = prox in _APOS_ANO and not m[2] and re.fullmatch(r"1[5-9]\d\d|20\d\d", m[1])
    fem = prox in _FEM or prox.endswith(("as", "ções", "sões", "dades")) and prox not in _NAO and not ano
    if m[2] and "," not in m[1]:  # "200 mil toneladas": o "mil" não esconde a palavra que manda na concordância
        return extenso(int(m[1].replace(".", "")) * 1000, fem) + (m[3] or "")
    return _numero(m[1], fem) + (m[2] or "") + (m[3] or "")


_LETRAS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "á bê cê dê é éfe gê agá i jota cá éle ême êne ó pê quê érre ésse tê u vê dáblio xis ípsilon zê".split()))
_ABREVIADAS = {"ltda": "limitada", "cia": "companhia", "s.a": "ésse á", "s/a": "ésse á"}


def _sigla(m):
    """Soletra só o que não dá para ler como palavra: APQC, NF e CNPJ sim; IBGE e SAP também; SELIC e PIX não."""
    s = m[0]
    if s == "TOTVS":
        return "Tótus"
    soletra = not re.search("[AEIOU]", s) or re.search("[^AEIOU]{3}|^[^AEIOU]{2}[AEIOU]$|Q(?!U)|^(IBGE|SAP|AWS|CEO|UPI)$", s)
    return " ".join(_LETRAS[x] for x in s) if soletra else s


_ROMANOS = {"III": "três", "IV": "quatro", "V": "cinco", "VI": "seis"}


def por_extenso(t):
    t = re.sub(r"\b(ltda|cia|s\.a|s/a)\b(\.(?=\s+[a-zà-ú]))?", lambda m: _ABREVIADAS[m[1].lower()], t, flags=re.I)
    t = re.sub(r"\b(GTA|Capítulo|Século) (III|IV|VI|V)\b", lambda m: f"{m[1]} {_ROMANOS[m[2]]}", t)
    t = re.sub(r"\b[A-Z]{2,5}\b", _sigla, t)
    t = re.sub(rf"R\$\s*({_NUM})(?:\s+(mil|milhão|milhões|bilhão|bilhões|trilhão|trilhões)\b(?:\s+de\s+reais)?)?", _reais, t)
    t = re.sub(rf"({_NUM})\s*%", lambda m: _numero(m[1]) + " por cento", t)
    t = re.sub(r"\b1º(?=\s+de\b)", "primeiro", t)
    return re.sub(rf"(?<![\w,.])({_NUM})(?!\w)(\s+mil\b)?(\s+[a-zà-ú]+)?", _solto, t)


# o que a voz lê errado quando vem em símbolo: a trava de pronúncia pede a forma falada
SIMBOLO = ((re.compile(r"US\$"), "'US$': escreva '200 mil dólares'"), (re.compile(r"\bkm/h\b", re.I), "'km/h': escreva 'quilômetros por hora'"),
           (re.compile(r"(?<![\w-])[-−–]\d"), "número negativo: escreva 'menos 50 graus'"))
ESTRANHA = re.compile(r"[kwy]|th|sh|ck|oo|ee|ph|ll|tt|[bcdfgjkpqtvx]$", re.I)  # letras e finais que o português não tem
PALAVRA = re.compile(r"[A-Za-zÀ-ú][A-Za-zÀ-ú0-9'’-]*")


@lru_cache
def conferidas(arq=None):
    """Dicionário de pronúncia: palavra em minúsculas -> grafia que a voz lê certo ('' quando ela já lê bem)."""
    arq = Path(arq) if arq else Path(__file__).resolve().parents[2] / "pronuncia.yaml"
    return {str(k).lower(): v or "" for k, v in (yaml.safe_load(arq.read_text(encoding="utf-8")) or {}).items()} if arq.exists() else {}


def suspeitas(texto, dic=None):
    """Palavras que a voz em português pode ler errado e ainda não foram conferidas. Sigla curta em maiúsculas é soletrada, não entra."""
    dic = conferidas() if dic is None else dic
    return sorted({w for w in PALAVRA.findall(texto) if ESTRANHA.search(w) and not (w.isupper() and len(w) <= 5) and w.lower() not in dic})


def simbolos(texto):
    return [aviso for rx, aviso in SIMBOLO if rx.search(texto)]


def falavel(texto, dic=None):
    """Troca cada palavra conferida pela grafia que a voz lê certo. Vale só para a voz, nunca para a legenda."""
    dic = conferidas() if dic is None else dic
    return PALAVRA.sub(lambda m: dic.get(m[0].lower()) or m[0], texto)
