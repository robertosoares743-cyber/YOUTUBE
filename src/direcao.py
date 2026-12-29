"""Direção de cena: as técnicas de docs/tecnicas-de-video.md viram regra e são conferidas aqui."""
import re
import unicodedata

from .animacao import ACOES, BRASIL, CATALOGO

TIPOS = ["foto", "tela", "documento", "cena", "numero", "barras", "barras_h", "linha", "linha_tempo", "grade", "mapa", "logo"]
GRAFICOS = ("barras", "barras_h", "linha", "linha_tempo", "grade")
ACOES_LOGO = ("une", "troca", "cai", "")
MINIMO_ICONES = {"fluxo": 2, "ciclo": 3, "comparacao": 2, "balanca": 2, "aperta": 3}
MAX_PALAVRAS = 26   # cerca de 10 s de fala na mesma cena
MAX_GRAFICO = 40    # gráfico pode ficar mais: ele continua se mexendo enquanto é explicado
MIN_PALAVRAS = 4
MAX_FOTO = 16       # foto parada cansa depressa: troca a cada 6 s, no máximo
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
    return {**v, "icones": [i for i in v["icones"] if i in CATALOGO]}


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
    t[0] = f"{r['gancho']} {t[0]}"
    t[-1] += f" {r['cta']}"
    return t


def _uma(v, onde):
    e, t, a, ic, rot = [], v["tipo"], v["acao"], v["icones"], v["rotulos"]
    nome = f"{onde}, cena '{v['trecho'][:30]}'"
    if t not in TIPOS:
        return [f"{nome}: tipo desconhecido {t}"]
    ruins = [i for i in ic if i not in CATALOGO]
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
    elif t == "tela" and not v["texto"]:
        e.append(f"{nome}: tela pede em 'texto' o nome da gravação")
    elif t == "documento" and not (v["texto"] and v["titulo"]):
        e.append(f"{nome}: documento pede origem em 'titulo' e conteúdo em 'texto'")
    elif t == "cena":
        if a not in ACOES or a in ("une", "troca"):
            e.append(f"{nome}: ação '{a}' não existe para cena")
        if len(ic) < MINIMO_ICONES.get(a, 1):
            e.append(f"{nome}: a ação '{a}' pede ao menos {MINIMO_ICONES.get(a, 1)} ícones")
        if a in ("fluxo", "ciclo", "comparacao", "balanca") and rot and len(rot) != len(ic):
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
        teto = MAX_GRAFICO if v["tipo"] in (*GRAFICOS, "tela", "documento") else MAX_FOTO if v["tipo"] == "foto" else MAX_PALAVRAS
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
            icone += n * (v["tipo"] == "cena" and not v["broll"])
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
    return [("o vídeo", list(zip([b["visuais"] for b in r["blocos"]], falas(r))))] + [
        (f"o Short {n}", [(s["visuais"], f"{s['gancho']} {s['narracao']}")]) for n, s in enumerate(r.get("shorts", []), 1)]


def autoria(r, minimo):
    """Além da narração, uma parte da imagem é análise nossa (gráfico, mapa marcado, número): o YouTube não monetiza só material dos outros."""
    return [f"só {p:.0%} da imagem d{onde} é nossa; precisa de {minimo:.0%}: explique com gráfico, número ou mapa marcado"
            for onde, x in _pecas(r) if (p := _parte(x, propria)) < minimo]


def realidade(r, minimo, oficial_max=.6):
    """Pedido do dono em 26/12/2026: todo vídeo e todo Short mostra o assunto de verdade, desde a primeira cena (REALIDADE_VISUAL.md)."""
    e, oficial = [], lambda v: v["broll"].startswith("oficial:")
    for onde, x in _pecas(r):
        if (p := _parte(x, imagem_real)) < minimo:
            e.append(f"só {p:.0%} de {onde[2:]} mostra imagem real; precisa de {minimo:.0%}: troque animação por foto, vídeo ou tela do assunto")
        if x[0][0] and not imagem_real(completar(x[0][0][0])):
            e.append(f"{onde[2:]}: a primeira cena precisa ser imagem real do assunto")
        if (p := _parte(x, oficial)) > oficial_max:
            e.append(f"{p:.0%} de {onde[2:]} é material oficial da empresa; o limite é {oficial_max:.0%}: comente com mapa, número ou foto")
        usados = [v["broll"].split("|")[0] for vis, _ in x for v in vis if v.get("broll", "").startswith("oficial:")]
        e += [f"{onde[2:]}: o trecho {u} aparece mais de uma vez" for u in sorted({u for u in usados if usados.count(u) > 1})]
    return e


DINHEIRO = re.compile(r"r\$|us\$|dinheiro|reais|real\b|d[óo]lar|receit|lucr|preju|pag[aou]|custo|custa|cobra|vend|compr|gast|pre[çc]o|taxa|caixa|d[íi]vid|juros|fatur|empr[ée]st|cr[ée]dito|dep[óo]sito|pix|tarifa|valor|invest", re.I)


def conferir(r, real_min=.6, telas=None):
    """Ritmo, variedade e legibilidade do que aparece na tela."""
    e, blocos = [], r["blocos"]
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
    real, icone = partes(r)
    if real < real_min:
        e.append(f"só {real:.0%} do vídeo tem imagem real; precisa de {real_min:.0%}: use foto, tela ou 'broll' atrás dos números e gráficos")
    if icone > MAX_ICONES:
        e.append(f"{icone:.0%} do vídeo é só ícone; o limite é {MAX_ICONES:.0%}")
    return e


def foto_e_video(r, eh_video):
    """Por peça: parte da fala sobre foto real e sobre vídeo real, contadas em separado (AUDITORIA_CORRECOES.md, item 9)."""
    video = lambda v: imagem_real(v) and eh_video(v)
    foto = lambda v: imagem_real(v) and not eh_video(v)
    return [(onde[2:], _parte(x, foto), _parte(x, video)) for onde, x in _pecas(r)]
