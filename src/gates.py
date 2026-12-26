"""Checagens obrigatórias. Cada função devolve a lista de motivos de reprovação."""
import re
import unicodedata

from PIL import Image

from .core.numeros import casa, dispensado, extrair
from .variacao import DIMENSOES, diferencas

PROIBIDO = [
    (r"(\bcompre\b|\binvista em\b|(?:^|[.!?:;]\s*|\bou\s+)venda\b)[^.]{0,40}\ba[çc](?:[õo]es|[ãa]o)\b", "recomendação de investimento"),
    (r"vale a pena investir|eu recomendo|lucro garantido|renda garantida|dinheiro f[áa]cil|fique rico", "promessa ou recomendação"),
    (r"\b(como|sou) (seu |um )?(especialista|analista|consultor) (financeiro|de investimentos)", "falso especialista"),
]
BASTIDOR = [  # quem assiste quer o assunto, não o caminho até ele
    r"\b(?:a gente|n[óo]s)?\s*(?:testou|testamos|pesquisou|pesquisamos|apuramos|investigamos|fomos al[ée]m da not[íi]cia)\b",
    r"\b(?:nosso|neste|no nosso) (?:teste|v[íi]deo foi|levantamento)\b|\bteste nosso\b|\bguardamos? (?:um |o )?gabarito\b",
    r"\b(?:um|dos|os|só um|v[áa]rios) guias?\b|\bsegundo (?:o|um) (?:site|guia|blog|youtuber)\b|\bquem (?:achou|descobriu) primeiro\b",
    r"\b(?:este|o) canal (?:usa|produz|faz)\b|\bn[ãa]o usamos cenas\b|\bcomo (?:este|o) v[íi]deo foi feito\b|\bas fotos s[ãa]o\b",
]
CRIME = r"\b(fraud\w+|corrup\w+|crimin\w+|golp(?:e|ista)s?|roub\w+|lavagem de dinheiro|estelionat\w+)\b"


def _fator(unidade):
    u = unidade.lower()
    return next((f for k, f in (("trilh", 1e12), ("bilh", 1e9), ("milh", 1e6)) if k in u),
                1e3 if re.search(r"\bmil\b", u) else 1)


def _trechos(r):
    yield "gancho", r["gancho"], None, []
    for n, b in enumerate(r["blocos"], 1):
        yield f"bloco {n}", f"{b['narracao']} {b['mini_gancho']}", b["fatos"], b["visuais"]
    yield "CTA", r["cta"], None, []
    for n, s in enumerate(r["shorts"], 1):
        yield f"short {n}", f"{s['titulo']} {s['gancho']} {s['narracao']}", s["fatos"], s["visuais"]


def fatos(r, dossie):
    por_id, erros = {f["id"]: f for f in dossie["fatos"]}, []
    todos = list(por_id)
    refs = lambda ids: [{"valor": x} for i in ids if i in por_id for x in por_id[i]["valores"]]
    for onde, texto, ids, visuais in _trechos(r):
        citados = todos if ids is None else ids
        for i in citados:
            if i not in por_id:
                erros.append(f"{onde}: cita o fato inexistente {i}")
        base = refs(citados)
        for n in extrair(texto):
            if not dispensado(n) and not casa(n, base):
                erros.append(f"{onde}: número sem fonte: {n['texto']}")
        for v in visuais:
            for i in v["fatos"]:
                if i not in por_id:
                    erros.append(f"{onde}: visual cita o fato inexistente {i}")
            bv, fator = refs(v["fatos"]), _fator(v["unidade"])
            for s in v["series"]:
                if len(s["valores"]) != len(v["rotulos"]):
                    erros.append(f"{onde}: gráfico '{v['titulo']}' tem rótulos e valores em quantidades diferentes")
                for x in s["valores"]:
                    if not any(abs(x * fator - b["valor"]) <= max(abs(b["valor"]) * .01, .051 * fator) for b in bv):
                        erros.append(f"{onde}: valor de gráfico sem fonte: {x} {v['unidade']}")
            if v["tipo"] in ("barras", "barras_h", "linha", "grade") and not v["series"]:
                erros.append(f"{onde}: gráfico '{v['titulo']}' sem dados")
            if v["tipo"] == "linha_tempo" and (len(v["eventos"]) != len(v["rotulos"]) or not v["rotulos"]):
                erros.append(f"{onde}: linha do tempo '{v['titulo']}' incompleta")
            if len(v["series"]) > 3:
                erros.append(f"{onde}: gráfico '{v['titulo']}' com mais de 3 séries")
            for n in extrair(" ".join([v["titulo"], v["texto"], *v["eventos"], *(v["rotulos"] if v["tipo"] == "cena" else [])])):
                if not dispensado(n) and not casa(n, bv):
                    erros.append(f"{onde}: número sem fonte no visual: {n['texto']}")
        if re.search(CRIME, texto, re.I) and not any(por_id[i]["acusacao"] for i in citados if i in por_id):
            erros.append(f"{onde}: termo criminal sem fato que documente a situação processual")
    return list(dict.fromkeys(erros))


def _tem(termos, texto):
    limpo = lambda t: "".join(c for c in unicodedata.normalize("NFKD", t.lower()) if not unicodedata.combining(c))
    return any(re.search(r"(?<!\w)" + re.escape(limpo(t)) + r"(?!\w)", limpo(texto)) for t in termos)


def historia(r, titulo=None):
    """Um vídeo, um assunto: título, começo, meio, fim e Shorts falam da mesma coisa e respondem à mesma pergunta."""
    h, blocos = r.get("historia"), r["blocos"]
    if not h or not all(h.get(k) for k in ("assunto", "termos", "pergunta", "resposta")):
        return ["roteiro sem história definida: assunto, termos, pergunta e resposta"]
    termos, erros = h["termos"], []
    if len(termos) > 4 or any(len(t.strip()) < 3 for t in termos) or not _tem(termos, h["assunto"]):
        erros.append("os termos do assunto precisam ser de 1 a 4 nomes que aparecem no próprio assunto")
    if not h["pergunta"].strip().endswith("?"):
        erros.append("a pergunta central do vídeo precisa ser uma pergunta")
    partes = [b.get("parte") for b in blocos]
    if partes[0] != "comeco" or partes[-1] != "fim" or set(partes[1:-1]) != {"meio"}:
        erros.append("os blocos precisam seguir começo, meio e fim, nesta ordem")
    onde = [("gancho e primeiro bloco", r["gancho"] + " " + blocos[0]["narracao"])]
    onde += [(f"bloco {n} ({b['titulo']})", b["narracao"]) for n, b in enumerate(blocos[1:], 2)]
    onde += [(f"short {n}", f"{s['titulo']} {s['gancho']} {s['narracao']}") for n, s in enumerate(r["shorts"], 1)]
    if titulo is not None:
        onde.append(("título", titulo))
    return erros + [f"{o}: não fala do assunto do vídeo ({h['assunto']})" for o, t in onde if not _tem(termos, t)]


def linguagem(r, demonstracao=False):
    regras = PROIBIDO + [(rx, "conta o bastidor em vez do assunto") for rx in (() if demonstracao else BASTIDOR)]
    return [f"{onde}: {nome}: {achado[0].strip()}" for onde, t, _, _ in _trechos(r) for rx, nome in regras if (achado := re.search(rx, t, re.I))]


def tamanho(cfg, r):
    v, erros = cfg["video"], []
    n = sum(len(b["narracao"].split()) for b in r["blocos"])
    mn, mx = (round(v[k] / 60 * v["palavras_por_minuto"]) for k in ("duracao_min_s", "duracao_max_s"))
    if not mn <= n <= mx:
        erros.append(f"narração com {n} palavras; precisa ficar entre {mn} e {mx}")
    if len(r["shorts"]) != cfg["shorts"]["por_video"]:
        erros.append(f"precisa de {cfg['shorts']['por_video']} shorts")
    if len(r["blocos"]) < 3 or any(not b["visuais"] for b in r["blocos"]):
        erros.append("precisa de ao menos 3 blocos, todos com visuais")
    return erros


def variacao(cfg, combo, historico):
    if not historico:
        return []
    d, minimo = diferencas(combo, historico[0]), cfg["gates"]["dimensoes_diferentes_min"]
    return [] if d >= minimo else [f"molde repetido: só {d} de {len(DIMENSOES)} dimensões mudaram desde o último vídeo"]


def _palavras(t):
    return {p for p in re.findall(r"\w+", t.lower()) if len(p) > 2}


def _janelas(t, n=6):
    p = re.findall(r"\w+", t.lower())
    return {tuple(p[i:i + n]) for i in range(len(p) - n + 1)}


def similaridade(cfg, titulo, texto, titulos, textos):
    erros, a = [], _palavras(titulo)
    for t in titulos:
        b = _palavras(t)
        if a and b and len(a & b) / len(a | b) > cfg["gates"]["similaridade_max"]:
            erros.append(f"título parecido demais com: {t}")
    meu = _janelas(texto)
    for t in textos:
        if meu and len(meu & _janelas(t)) / len(meu) > .1:
            erros.append("roteiro repete trechos de um vídeo anterior do canal")
    return erros


def tecnico(cfg, longo, volume, shorts, thumb, texto_thumb, meta):
    v, erros = cfg["video"], []
    if (longo["largura"], longo["altura"]) != (v["largura"], v["altura"]):
        erros.append(f"resolução {longo['largura']}x{longo['altura']}")
    if not longo["audio"] or volume < -30:
        erros.append("áudio ausente ou baixo demais")
    if not v["duracao_min_s"] <= longo["duracao"] <= v["duracao_max_s"]:
        erros.append(f"duração de {longo['duracao'] / 60:.1f} min fora da faixa")
    for n, s in enumerate(shorts, 1):
        if s["duracao"] > cfg["shorts"]["duracao_max_s"] or (s["largura"], s["altura"]) != (1080, 1920) or not s["audio"]:
            erros.append(f"short {n} fora do padrão")
    with Image.open(thumb) as im:
        if im.size != (1280, 720):
            erros.append("thumbnail fora de 1280x720")
    if not 0 < len(texto_thumb.split()) <= 4:
        erros.append("thumbnail precisa ter de 1 a 4 palavras")
    if not 0 < len(meta["titulo"]) <= 100 or len(meta["descricao"].encode("utf-8")) > 5000 or sum(len(t) + 2 for t in meta["tags"]) > 480:
        erros.append("metadados fora dos limites do YouTube")
    d = meta["descricao"]
    caps = re.findall(r"^(\d+):(\d\d) \S", d, re.M)
    seg = [int(m) * 60 + int(x) for m, x in caps]
    if len(seg) < 3 or seg[0] or any(b - a < 10 for a, b in zip(seg, seg[1:])):
        erros.append("capítulos fora da regra do YouTube: três ou mais, o primeiro em 0:00 e 10 segundos cada")
    for parte in ("Fontes", "Créditos"):
        if f"\n{parte}\n" not in d:
            erros.append(f"descrição sem a parte {parte}")
    if len(d.split("\n")[0]) < 40:
        erros.append("a primeira linha da descrição precisa contar a história")
    if len(re.findall(r"(?<!\S)#\w+", d)) > 5:
        erros.append("hashtags demais na descrição")
    if cfg["canal"]["aviso"] not in meta["descricao"]:
        erros.append("falta o aviso educativo na descrição")
    return erros