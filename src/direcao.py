"""Direção de cena: as técnicas de docs/tecnicas-de-video.md viram regra e são conferidas aqui."""
import re
import unicodedata

from . import cena3d
from .animacao import ACOES, BRASIL, CATALOGO, TRACOS

TIPOS = ["foto", "tela", "documento", "cena", "numero", "barras", "barras_h", "linha", "linha_tempo", "grade", "mapa", "logo", "3d"]
GRAFICOS = ("barras", "barras_h", "linha", "linha_tempo", "grade")
ACOES_LOGO = ("une", "troca", "cai", "")
MINIMO_ICONES = {"desenha": 2, "fluxo": 2, "ciclo": 3, "comparacao": 2, "balanca": 2, "aperta": 3}
MAX_PALAVRAS = 26   # cerca de 10 s de fala na mesma cena
MAX_GRAFICO = 30    # gráfico pode ficar mais: ele continua se mexendo enquanto é explicado
MAX_TELA = 22       # página gravada: a rolagem e o grifo acabam em 2,5 s; depois só a câmera anda (ESTUDO_MELHORIAS, 16: algo muda a cada 2 a 4 s)
MAX_CURTO = 18      # no Short nenhuma cena passa de 7 s
MAX_REPETE = 2      # a mesma página ou o mesmo vídeo volta uma vez no longo; no Short, nenhuma
MAX_FONTE = .25     # parte da fala do longo sobre páginas do mesmo site: acima disso o vídeo é a matéria dos outros lida em voz alta
MAX_SEGUIDAS = 5    # páginas gravadas em sequência: depois disso o vídeo vira leitura de site
MIN_PALAVRAS = 4
MAX_FOTO = 16       # foto parada cansa depressa: troca a cada 6 s, no máximo
REAL_COM_3D = .2    # peça em 3D ainda mostra a coisa de verdade ou a página que prova em um quinto da fala
MAX_ICONES = .15    # parte do vídeo que pode ser só ícone
GENTE = re.compile(r"\b(man|men|woman|women|people|person|businessm[ae]n|workers?|executives?|crowd|team|staff|portrait|customers?)\b", re.I)
ACUSACAO = re.compile(r"\b(culpad|condenad|investigad|denunciad|fraud|crim|pres[oa]\b|corrup|desvi)")  # a fala chega sem acento
VAZIO = {"tipo": "cena", "acao": "", "titulo": "", "texto": "", "unidade": "", "icones": [], "rotulos": [], "series": [],
         "eventos": [], "fatos": [], "broll": "", "trecho": "", "foco": []}


def completar(v):
    """Aceita visuais antigos ou incompletos."""
    v = {**VAZIO, **v}
    if v["tipo"] == "cartao":
        v["tipo"] = "cena"
    nomes = TRACOS if v["acao"] == "desenha" else CATALOGO
    return {**v, "icones": [i for i in v["icones"] if i in nomes]}


def palavras(t):
    return re.findall(r"\w+", unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode())


def localizar(fala, trechos):
    """Posição (em palavras) de cada trecho na fala, sempre andando para a frente; None se não achar."""
    achados, daqui = [], 0
    for t in trechos:
        alvo = palavras(t)
        pos = next((i for i in range(daqui, len(fala) - len(alvo) + 1) if fala[i:i + len(alvo)] == alvo), None) if alvo else None
        achados.append(pos)
        if pos is not None:
            daqui = pos + 1
    return achados


def falas(r):
    """O texto que a voz lê em cada bloco: gancho abre o primeiro, CTA fecha o último."""
    t = [b["narracao"] for b in r["blocos"]]
    if not t:  # peça só de Short
        return t
    t[0] = f"{r['gancho']} {t[0]}"
    t[-1] += f" {r['cta']}"
    return t


def _uma(v, onde):
    e, t, a, ic, rot = [], v["tipo"], v["acao"], v["icones"], v["rotulos"]
    nome = f"{onde}, cena '{v['trecho'][:30]}'"
    if t not in TIPOS:
        return [f"{nome}: tipo desconhecido {t}"]
    ruins = [i for i in ic if i not in (TRACOS if a == "desenha" else CATALOGO)]
    if ruins:
        e.append(f"{nome}: ícones fora do catálogo: {', '.join(ruins)}")
    if len(v["titulo"].split()) > 7:
        e.append(f"{nome}: título com mais de 7 palavras; quem explica é a voz")
    if t != "linha_tempo" and any(len(x.split()) > 5 for x in rot):
        e.append(f"{nome}: rótulo com mais de 5 palavras")
    if any(len(x.split()) > 7 for x in v["eventos"]):
        e.append(f"{nome}: evento com mais de 7 palavras")
    if t == "foto" and not v["broll"]:
        e.append(f"{nome}: foto pede em 'broll' o que mostrar")
    elif t == "3d":
        planos = cena3d.objetos().get(v["broll"].partition(":")[2])
        if not v["broll"].startswith("3d:") or planos is None:
            e.append(f"{nome}: o 3D '{v['broll']}' não existe na biblioteca: use {', '.join('3d:' + o for o in cena3d.objetos())}")
        elif a not in planos:
            e.append(f"{nome}: {v['broll']} não tem o plano '{a}': use {', '.join(planos)}")
    elif t == "tela" and not v["texto"]:
        e.append(f"{nome}: tela pede em 'texto' o nome da gravação")
    elif t == "documento" and not (v["texto"] and v["titulo"]):
        e.append(f"{nome}: documento pede origem em 'titulo' e conteúdo em 'texto'")
    elif t == "cena":
        if a not in ACOES or a in ("une", "troca"):
            e.append(f"{nome}: ação '{a}' não existe para cena")
        if len(ic) < MINIMO_ICONES.get(a, 1):
            e.append(f"{nome}: a ação '{a}' pede ao menos {MINIMO_ICONES.get(a, 1)} ícones")
        if a in ("desenha", "fluxo", "ciclo", "comparacao", "balanca") and rot and len(rot) != len(ic):
            e.append(f"{nome}: precisa de um rótulo por ícone")
        if a == "lista" and not 2 <= len(rot) <= 5:
            e.append(f"{nome}: lista precisa de 2 a 5 rótulos")
    elif t == "numero" and not re.search(r"\d", v["texto"]):
        e.append(f"{nome}: falta o número em 'texto'")
    elif t == "mapa" and (not rot or any(x not in BRASIL for x in rot)):
        e.append(f"{nome}: mapa usa siglas de estados em 'rotulos'")
    elif t == "logo" and (not 1 <= len(rot) <= 2 or a not in ACOES_LOGO or (a in ("une", "troca") and len(rot) != 2)):
        e.append(f"{nome}: logo pede 1 ou 2 marcas e ação une, troca, cai ou vazia")
    elif t == "grade" and (len(v["series"]) != 1 or len(rot) != 2 or v["series"][0]["valores"][0] > v["series"][0]["valores"][-1]):
        e.append(f"{nome}: grade usa uma série com [parte, total] e dois rótulos")
    return e


def _sequencia(visuais, fala, onde, primeira=True):
    e, fala = [], palavras(fala)
    pos = localizar(fala, [v["trecho"] for v in visuais])
    if not visuais:
        return [f"{onde}: sem cenas"]
    for v, p in zip(visuais, pos):
        e += _uma(v, onde)
        if p is None:
            e.append(f"{onde}: trecho não encontrado na narração, ou fora de ordem: '{v['trecho']}'")
    if None in pos:
        return e
    if primeira and pos[0] > 3:
        e.append(f"{onde}: a primeira cena precisa entrar junto com a primeira frase")
    for v, a, b in zip(visuais, pos, pos[1:] + [len(fala)]):
        teto = MAX_TELA if v["tipo"] == "tela" else MAX_GRAFICO if v["tipo"] in (*GRAFICOS, "documento") else MAX_FOTO if v["tipo"] in ("foto", "3d") else MAX_PALAVRAS
        if onde.startswith("short"):
            teto = min(teto, MAX_CURTO)
        if b - a > teto:
            e.append(f"{onde}: cena '{v['trecho'][:30]}' fica {b - a} palavras no ar; o limite é {teto}")
        elif b - a < MIN_PALAVRAS:
            e.append(f"{onde}: cena '{v['trecho'][:30]}' dura só {b - a} palavras; o mínimo é {MIN_PALAVRAS}")
    for a, b in zip(visuais, visuais[1:]):
        if (a["tipo"], a["acao"]) == (b["tipo"], b["acao"]) and a["tipo"] not in ("foto", "tela"):
            e.append(f"{onde}: duas cenas iguais em seguida ({a['tipo']} {a['acao']}) em '{b['trecho'][:30]}'")
    return e


def imagem_real(v):
    """O assunto de verdade ocupando a tela: foto, vídeo, tela gravada ou mapa. Animação e gráfico nossos explicam, mas não contam."""
    return v["tipo"] == "tela" or v["tipo"] == "foto" and not v["broll"].startswith("animação:")


def tres(v):
    """Objeto em 3D desenhado pelo canal. Não é prova, mas mostra o que câmera nenhuma mostra, sempre em movimento (INTRO_3D.md)."""
    return v["tipo"] == "3d"


def partes(r):
    """Quanto da narração corre sobre imagem real (foto, vídeo, tela) e quanto só sobre ícones."""
    real = icone = total = 0
    for b, fala in zip(r["blocos"], falas(r)):
        vis, fala = [completar(v) for v in b["visuais"]], palavras(fala)
        pos = [p or 0 for p in localizar(fala, [v["trecho"] for v in vis])]
        for v, a, z in zip(vis, pos, pos[1:] + [len(fala)]):
            n = max(0, z - a)
            total += n
            real += n * imagem_real(v)
            icone += n * (v["tipo"] == "cena" and v["acao"] != "desenha" and not v["broll"])  # o esquema a traço explica: não é ícone solto
    return real / max(total, 1), icone / max(total, 1)


def propria(v):
    """Cena desenhada pelo canal: gráfico, mapa, tela, documento ou animação. Foto de banco e tela do site de outra empresa não contam."""
    if v["tipo"] == "tela" and v["unidade"].startswith("Tela do site"):
        return False
    return v["tipo"] != "foto" or v["broll"].startswith("animação:")


def _parte(blocos_e_falas, conta):
    nossa = total = 0
    for visuais, fala in blocos_e_falas:
        vis, fala = [completar(v) for v in visuais], palavras(fala)
        pos = [p or 0 for p in localizar(fala, [v["trecho"] for v in vis])]
        for v, a, z in zip(vis, pos, pos[1:] + [len(fala)]):
            total += max(0, z - a)
            nossa += max(0, z - a) * conta(v)
    return nossa / max(total, 1)


def _parte_nossa(blocos_e_falas):
    return _parte(blocos_e_falas, propria)


def _pecas(r):
    """O longo e cada Short, com as cenas e a fala."""
    return ([("o vídeo", list(zip([b["visuais"] for b in r["blocos"]], falas(r))))] if r["blocos"] else []) + [
        (f"o Short {n}", [(s["visuais"], f"{s['gancho']} {s['narracao']}")]) for n, s in enumerate(r.get("shorts", []), 1)]


def autoria(r, minimo):
    """Além da narração, uma parte da imagem é análise nossa (gráfico, mapa marcado, número): o YouTube não monetiza só material dos outros."""
    return [f"só {p:.0%} da imagem d{onde} é nossa; precisa de {minimo:.0%}: explique com gráfico, número ou mapa marcado"
            for onde, x in _pecas(r) if (p := _parte(x, propria)) < minimo]


def realidade(r, minimo, oficial_max=.6):
    """Pedido do dono em 26/12/2026: todo vídeo e todo Short mostra o assunto de verdade, desde a primeira cena (REALIDADE_VISUAL.md)."""
    e, oficial = [], lambda v: v["broll"].startswith("oficial:")
    for onde, x in _pecas(r):
        com3d = _parte(x, tres)  # peça em 3D: o objeto conta como imagem do assunto, desde que ao menos um quinto da fala mostre a coisa ou a fonte de verdade
        if com3d and (p := _parte(x, imagem_real)) < REAL_COM_3D:
            e.append(f"{onde[2:]} usa 3D e só {p:.0%} mostra o real; precisa de {REAL_COM_3D:.0%}: ponha o vídeo da coisa de verdade ou a página que prova")
        if (p := _parte(x, imagem_real) + com3d) < minimo:
            e.append(f"só {p:.0%} de {onde[2:]} mostra imagem real; precisa de {minimo:.0%}: troque animação por foto, vídeo ou tela do assunto")
        if x[0][0] and not (imagem_real(completar(x[0][0][0])) or tres(x[0][0][0])):
            e.append(f"{onde[2:]}: a primeira cena precisa ser imagem real do assunto ou o objeto dele em 3D")
        if (p := _parte(x, oficial)) > oficial_max:
            e.append(f"{p:.0%} de {onde[2:]} é material oficial da empresa; o limite é {oficial_max:.0%}: comente com mapa, número ou foto")
        usados = [v["broll"].split("|")[0] for vis, _ in x for v in vis if v.get("broll", "").startswith("oficial:")]
        e += [f"{onde[2:]}: o trecho {u} aparece mais de uma vez" for u in sorted({u for u in usados if usados.count(u) > 1})]
    return e


COMUNS = {"sobre", "entre", "quando", "porque", "depois", "antes", "ainda", "todos", "cerca", "partir", "pelos", "pelas", "neste", "nesta", "desse", "dessa", "esses",
          "essas", "outro", "outra", "maior", "menos", "chega", "tambem", "empresa", "bilhoes", "milhoes", "bilhao", "milhao", "dolares", "reais"}


def termos_de_foto(v):
    """Tudo o que será procurado em acervo de fotos, em qualquer tipo de cena: tela cheia, reserva da animação e fundo de número ou gráfico."""
    return [t.strip() for t in v["broll"].split("|") if t.strip() and not t.strip().startswith(("animação:", "oficial:", "livre:", "3d:"))]


def nomeada(termo, dito, original, nomes):
    """A foto mostra uma coisa com nome próprio e a voz diz esse nome naquele instante. Foto de coisa parecida não vale."""
    if rx := nomes.get(termo.lower()):
        return bool(re.search(rx, dito))
    proprios = {x for p in re.findall(r"\b[A-ZÀ-Ý0-9][\w-]*", original) for x in palavras(p)}
    return termo[:1].isupper() and all(p in proprios for p in palavras(termo))


MESMO = [("prejuizo", "perde", "perdeu", "perder", "perda", "faltaram", "negativa"), ("anuncio", "anuncios", "anunciante", "publicidade", "propaganda", "patrocinados"),
         ("pagam", "pagavam", "pagantes", "pagando", "pago", "pagos", "paga", "assina", "assinar", "assinatura", "assinantes", "cliente", "clientes"), ("receita", "fatura", "faturou", "faturar", "faturamento", "recebeu", "entraram"),
         ("graca", "gratis", "gratuito", "gratuitos", "gratuita"), ("despesa", "gasta", "gastar", "gasto", "gastou", "custo", "custos", "custa", "custar", "consumir"),
         ("dinheiro", "recursos", "captar", "caixa", "investidor", "investidores", "investe", "investiu"), ("computacao", "computador", "maquina", "maquinas", "servidores"), ("caro", "barato", "baixou", "reduziu", "precos", "preco"), ("bolsa", "ipo", "abertura", "acoes")]
MESMO = {p: g[0][:5] for g in MESMO for p in g}  # palavras diferentes para a mesma coisa


def assuntos(texto, fora=()):
    """Números e raízes das palavras fortes, para saber se dois textos falam da mesma coisa."""
    tira = {p[:5] for t in fora for p in palavras(t)}
    return {MESMO.get(p) or (p if p.isdigit() else p[:5]) for p in palavras(texto) if p in MESMO or p.isdigit() or len(p) >= 5 and p not in COMUNS} - tira


def relevancia(r, nomes, fichas=None, telas=None):
    """Regra do dono em 29/12/2026, depois da foto de um PS4 num vídeo sobre um jogo: imagem de enchimento não entra.

    - foto de acervo, em tela cheia, reserva ou fundo, só do próprio assunto: a coisa tem nome e a voz diz o nome (nomes: {termo: regex da fala});
    - vídeo livre só quando a fala trata do que ele mostra (fichas: {nome: {"fala": regex}});
    - página gravada só quando a frase grifada nela e a fala tratam da mesma coisa (telas: {nome: 'descrição: "frase"'})."""
    e, fora = [], (r.get("historia") or {}).get("termos", [])
    for onde, x in _pecas(r):
        vistos = set()
        for visuais, fala in x:
            vis, cru, fala = [completar(v) for v in visuais], re.findall(r"\w+", fala), palavras(fala)
            pos = [p or 0 for p in localizar(fala, [v["trecho"] for v in vis])]
            for v, a, z in zip(vis, pos, pos[1:] + [len(fala)]):
                dito, original = " ".join(fala[a:z]), " ".join(cru[max(0, a - 1):z + 1])
                for t in termos_de_foto(v):
                    if not nomeada(t, dito, original, nomes):
                        e.append(f"{onde[2:]}: a foto '{t}' não é do assunto de '{dito[:60]}': mostre a página, o vídeo ou o desenho do que a voz diz; foto parecida não entra")
                    if t in vistos:
                        e.append(f"{onde[2:]}: a foto '{t}' aparece mais de uma vez")
                    vistos.add(t)
                b = v["broll"].split("|")[0].split("@")[0]
                if fichas is not None and b.startswith("livre:"):
                    rx = (fichas.get(b[6:]) or {}).get("fala")
                    if not rx or not re.search(rx, dito):
                        e.append(f"{onde[2:]}: o vídeo '{b}' não mostra o que a voz diz em '{dito[:60]}'")
                if telas is not None and v["tipo"] == "tela":
                    ficha = telas.get(v["texto"], "")
                    prova = m[1] if (m := re.search(r'"(.+)"', ficha)) else ficha  # sem frase grifada, vale o que a ficha diz que a página é
                    if not assuntos(prova, fora) & assuntos(dito, fora):
                        e.append(f"{onde[2:]}: a página '{v['texto']}' prova \"{prova[:50] or 'nada: falta a ficha em telas.json'}\", e a voz diz '{dito[:60]}'")
    return e


DINHEIRO = re.compile(r"r\$|us\$|dinheiro|reais|real\b|d[óo]lar|receit|lucr|preju|pag[aou]|custo|custa|cobra|vend|compr|gast|pre[çc]o|taxa|caixa|d[íi]vid|juros|fatur|empr[ée]st|cr[ée]dito|dep[óo]sito|pix|tarifa|valor|invest", re.I)


AVISO = re.compile(r"\b(?:tradu[cç][aã]o|destaque|grifo|resumo|montagem|arte|ilustra[cç][aã]o|simula[cç][aã]o) (?:noss[ao]|d[eo] canal|pr[oó]pri[ao])\b|\btraduzid[ao] por n[oó]s\b|"
                   r"\bimage(?:m|ns) (?:meramente |apenas |s[oó] )?(?:ilustrativas?|de apoio|de arquivo|gen[eé]ricas?)\b|\bcompara[cç][aã]o ilustrativa\b|\bmeramente ilustrativ|"
                   r"\b(?:cena|trecho|imagem|imagens|tela|v[ií]deo|[aá]udio|legenda|p[aá]gina|site)\b[^.!?]{0,25}\b(?:em|para o|no) ingl[eê]s\b|"
                   r"\b(?:cena|imagem|tela|v[ií]deo|legenda|foto)\b[^.!?]{0,20}\bn[aã]o (?:tem (?:rela[cç][aã]o|a ver)|[eé] (?:d[ao]|real)|mostra|corresponde)|\b(?:dados?|n[uú]meros?|valor(?:es)?) (?:fict[ií]cios?|de exemplo)\b|"
                   r"\b(?:foto|cena|imagem|imagens|v[ií]deo|trecho|tela|[aá]udio)\b[^.!?]{0,20}\b(?:ilustrativ[ao]s?|representativ[ao]s?|para fins did[aá]ticos|de outro lugar)\b|"
                   r"\b(?:est[ae]s?|ess[ae]s?|as?|os?) (?:cenas?|imagens?|imagem|telas?|v[ií]deos?|fotos?|trechos?)\b[^.!?]{0,20}\b(?:n[aã]o representam?|(?:s[aã]o|foi|foram|[eé]) (?:gerad|simulad|traduzid|de outr))|"
                   r"\bsem rela[cç][aã]o com o (?:v[ií]deo|texto|assunto|tema)\b|\btradu[cç][aã]o livre\b|\b(?:legenda|texto|tela|p[aá]gina) traduzid[ao]\b", re.I)
# Escrito na imagem, a conversa é mais curta: qualquer rótulo desses é bastidor. Na fala, "tradução" ou "gerado por IA" pode ser o próprio assunto.
AVISO_ESCRITO = re.compile(r"\btradu(?:[cç][aã]o|zid[ao])\b|\bem ingl[eê]s\b|\bilustrativ|\breprodu[cç][aã]o\b|\bsimulad[ao]\b|\bsimula[cç][aã]o\b|\bgerad[ao]s? (?:por|com|em) (?:ia|intelig)|\bimage(?:m|ns):", re.I)
FONTE = re.compile(r"^[^,]{2,40}(?:, \d{2}/\d{2}/\d{4})?$")  # o que a barra da página pode dizer: de que site é e de quando


def avisos(r):
    """Regra do dono em 29/12/2026: aviso de bastidor não acompanha o vídeo, nem escrito nem falado. Idioma, tradução, grifo e crédito vão na descrição."""
    e = []
    for x in (*r["blocos"], *r["shorts"]):
        ditos, escritos = [x.get("gancho", ""), x["narracao"]], [x.get("texto_capa", ""), x.get("destaque_capa", "")]
        for v in x["visuais"]:
            v = completar(v)
            escritos += [v["titulo"], v["unidade"], *v["rotulos"], *v["eventos"], *([v["texto"]] if v["tipo"] != "tela" else [])]
            if v["tipo"] == "tela" and v["unidade"] and not FONTE.match(v["unidade"]):
                e.append(f"a barra da página diz '{v['unidade'][:50]}': ali só entram o site e a data; o resto vai na descrição")
        e += [f"aviso de bastidor no vídeo ('{m[0]}'): tire da peça e deixe na descrição" for t in ditos + escritos if (m := AVISO.search(t))]
        e += [f"aviso de bastidor escrito na imagem ('{m[0]}'): tire da peça e deixe na descrição" for t in escritos if (m := AVISO_ESCRITO.search(t))]
    return list(dict.fromkeys(e))


def repeticao(r):
    """A mesma página não volta a toda hora, e o vídeo não vira uma fila de sites (ESTUDO_MELHORIAS.md e VISUAL.md, 29/12/2026)."""
    e = []
    for onde, x in _pecas(r):
        vis, teto = [completar(v) for b, _ in x for v in b], MAX_REPETE if onde == "o vídeo" else 1
        chaves = [v["texto"] if v["tipo"] == "tela" else b if (b := v["broll"].split("|")[0].split("@")[0]).startswith("livre:") else f"{b} {v['acao']}" if v["tipo"] == "3d" else None for v in vis]
        e += [f"{onde[2:]}: '{k}' aparece {chaves.count(k)} vezes; o limite é {teto}: mostre outra prova" for k in dict.fromkeys(filter(None, chaves)) if chaves.count(k) > teto]
        e += [f"{onde[2:]}: '{a}' aparece duas vezes seguidas" for a, b in zip(chaves, chaves[1:]) if a and a == b]
        fila = 0
        for v in vis:
            fila = fila + 1 if v["tipo"] == "tela" else 0
            if fila == MAX_SEGUIDAS + 1:
                e.append(f"{onde[2:]}: mais de {MAX_SEGUIDAS} páginas seguidas em '{v['trecho'][:30]}': quebre com vídeo real, foto do assunto, número ou desenho")
        if onde == "o vídeo":  # recortes diferentes da mesma matéria têm nomes diferentes: aqui se conta o site
            for site in dict.fromkeys(v["unidade"].split(",")[0] for v in vis if v["tipo"] == "tela" and v["unidade"]):
                if (p := _parte(x, lambda v: v["tipo"] == "tela" and v["unidade"].split(",")[0] == site)) > MAX_FONTE:
                    e.append(f"{onde[2:]}: {p:.0%} da fala corre sobre páginas de {site}; o limite é {MAX_FONTE:.0%}: use outras fontes, vídeo real e imagem nossa")
    return e


def conferir(r, real_min=.6, telas=None):
    """Ritmo, variedade e legibilidade do que aparece na tela."""
    e, blocos = avisos(r) + repeticao(r), r["blocos"]
    for n, (b, fala) in enumerate(zip(blocos, falas(r)), 1):
        e += _sequencia([completar(v) | {"icones": v.get("icones", [])} for v in b["visuais"]], fala, f"bloco {n}")
    for n, s in enumerate(r["shorts"], 1):
        e += _sequencia([completar(v) | {"icones": v.get("icones", [])} for v in s["visuais"]], f"{s['gancho']} {s['narracao']}", f"short {n}")
    todas = [v for b in blocos for v in b["visuais"]]
    if sum(v["tipo"] in GRAFICOS for v in todas) < min(4, len(blocos)):
        e.append("poucos gráficos: use ao menos 4 no vídeo")
    if len({(v["tipo"], v.get("acao", "")) for v in todas}) < min(6, len(todas)):
        e.append("pouca variedade: use ao menos 6 combinações de tipo e ação")
    for v in todas + [v for s in r["shorts"] for v in s["visuais"]]:
        if v["tipo"] == "tela" and v["texto"] not in (telas or {}):
            e.append(f"gravação de tela inexistente: {v['texto']}")
        elif v["tipo"] == "tela" and "em inglês" in telas[v["texto"]]:
            e.append(f"a tela {v['texto']} está em inglês: grave a versão traduzida ou use 'documento' com a tradução")
    for onde, fala, vis in [(f"bloco {n}", f, b["visuais"]) for n, (b, f) in enumerate(zip(blocos, falas(r)), 1)] + [
            (f"short {n}", f"{s['gancho']} {s['narracao']}", s["visuais"]) for n, s in enumerate(r["shorts"], 1)]:
        fala = palavras(fala)
        pos = [p or 0 for p in localizar(fala, [v["trecho"] for v in vis])]
        for v, a, z in zip(vis, pos, pos[1:] + [len(fala)]):
            if GENTE.search(v.get("broll", "")) and ACUSACAO.search(" ".join(fala[a:z])):
                e.append(f"{onde}: a fala acusa alguém e a cena '{v['trecho'][:30]}' mostra gente ({v['broll']}): use prédio, objeto ou tela")
        for v, i, z in zip(vis, pos, pos[1:] + [len(fala)]):
            so_moeda = v.get("acao") == "fluxo" or v.get("acao") in ("entra", "sai") and len(v.get("icones", [])) < 2
            if v["tipo"] == "cena" and so_moeda and not DINHEIRO.search(" ".join([v["titulo"], *v["rotulos"], *fala[i:z]])):
                e.append(f"{onde}: a cena '{v['trecho'][:30]}' faz correr moedas e a fala não trata de dinheiro: use destaque, lista ou comparacao")
    if not blocos:  # sem longo, quem cobra a imagem real de cada Short é realidade()
        return e
    real, icone = partes(r)
    if real < real_min:
        e.append(f"só {real:.0%} do vídeo tem imagem real; precisa de {real_min:.0%}: grave a página citada ou use vídeo real do assunto; foto parecida não entra")
    if icone > MAX_ICONES:
        e.append(f"{icone:.0%} do vídeo é só ícone; o limite é {MAX_ICONES:.0%}")
    return e


def foto_e_video(r, eh_video):
    """Por peça: parte da fala sobre foto real e sobre vídeo real, contadas em separado (AUDITORIA_CORRECOES.md, item 9)."""
    video = lambda v: (imagem_real(v) or tres(v)) and eh_video(v)
    foto = lambda v: imagem_real(v) and not eh_video(v)
    return [(onde[2:], _parte(x, foto), _parte(x, video)) for onde, x in _pecas(r)]
