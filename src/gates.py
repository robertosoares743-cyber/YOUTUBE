"""Checagens obrigatórias. Cada função devolve a lista de motivos de reprovação."""
import hashlib
import json
import re
import unicodedata

from PIL import Image

from . import cena3d, direcao
from .core.fala import simbolos, suspeitas
from .core.gravador import ingles
from .core.numeros import casa, dispensado, escritos, extrair, por_palavra
from .variacao import DIMENSOES, diferencas, trio

PROIBIDO = [
    (r"(\bcompre\b|\binvista em\b|(?:^|[.!?:;]\s*|\bou\s+)venda\b)[^.]{0,40}\ba[çc](?:[õo]es|[ãa]o)\b", "recomendação de investimento"),
    (r"vale a pena investir|eu recomendo|lucro garantido|renda garantida|dinheiro f[áa]cil|fique rico", "promessa ou recomendação"),
    (r"\b(como|sou) (seu |um )?(especialista|analista|consultor) (financeiro|de investimentos)", "falso especialista"),
    # regras de monetização do YouTube, lidas em 26/12/2026: support.google.com/youtube/answer/6162278, 1311392 e 2801973
    (r"\b(?:porra|caralho|merda|foda(?:-se)?|fod(?:eu|ido|ida)|puta|puto|cacete|buceta|cuz[ãa]o|arrombad[oa]|desgra[çc]ad[oa])\b", "palavrão tira anúncio"),
    (r"decapit\w+|esquartej\w+|mutilad\w+|ensanguentad\w+|v[íi]sceras|(?:banho|po[çc]a) de sangue|\bcad[áa]ver(?:es)?\b", "violência explícita tira anúncio"),
    (r"\bcomo (?:invadir|hackear|clonar|roubar|piratear|crackear|burlar)\b", "ensina acesso não autorizado"),
    (r"\b(?:ative|use|usar|baixe|baixar|instale|instalar) (?:o |um |esse |este )?(?:cheat|hack|aimbot|mod menu|trapa[çc]a)|dinheiro infinito", "ensina trapaça"),
    (r"\b(?:como|sou) (?:seu |um |uma )?(?:m[ée]dic[oa]|advogad[oa]|psic[óo]log[oa])\b|pare de tomar|cura garantida|(?:n[ãa]o precisa|em vez) (?:de|do) m[ée]dico", "conselho de saúde ou falso especialista"),
    (r"\b(?:comente|comenta|digite)\b[^.!?]{0,40}\b(?:mando|envio|te mandar|no direct)\b|\bsub por sub\b|troca de inscri", "engajamento artificial"),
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
        yield f"bloco {n}", f"{b['narracao']} {b['mini_gancho']}", b["fatos"], b.get("visuais", [])
    yield "CTA", r["cta"], None, []
    for n, s in enumerate(r["shorts"], 1):
        yield f"short {n}", f"{s['titulo']} {s.get('texto_capa', '')} {s.get('destaque_capa', '')} {s['gancho']} {s['narracao']} {s.get('resumo') or ''}".strip(), s["fatos"], s.get("visuais", [])


def _refs(citados):
    return [{"valor": x["valor"] if isinstance(x, dict) else x} for f in citados for x in f["valores"]]


def _sem_fonte(texto, base, citados):
    """Os números do texto que nenhum fato citado sustenta: em algarismo, por extenso e em proporção (metade, 1/3, 3x)."""
    e = [n["texto"] for n in extrair(texto) if not dispensado(n) and not casa(n, base)]
    ditos = [_sem_acento(" ".join([f["texto"], f.get("trecho") or "", *f.get("expressoes", [])])) for f in citados]
    for n in por_palavra(texto):
        tem = n["valor"] is not None and casa(n, base) or n["faixa"] and any(n["faixa"][0] <= b["valor"] <= n["faixa"][1] for b in base)
        if not tem and not any(re.search(rf"(?<!\w){re.escape(_sem_acento(n['texto']))}(?!\w)", d) for d in ditos):
            e.append(f"{n['texto']} (escreva em algarismo ou declare em 'expressoes' do fato)")
    return e


def fatos(r, dossie):
    por_id, erros = {f["id"]: f for f in dossie["fatos"]}, []
    todos = list(por_id)
    dos = lambda ids: [por_id[i] for i in ids if i in por_id]
    refs = lambda ids: _refs(dos(ids))
    lidos = set().union(*(_janelas(f.get("trecho") or "", 15) for f in dossie["fatos"]))
    for onde, texto, ids, visuais in _trechos(r):
        citados = todos if ids is None else ids
        for i in citados:
            if i not in por_id:
                erros.append(f"{onde}: cita o fato inexistente {i}")
        erros += [f"{onde}: número sem fonte: {n}" for n in _sem_fonte(texto, refs(citados), dos(citados))]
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
            escrito = " ".join([v["titulo"], v["texto"], *v["eventos"], *(v["rotulos"] if v["tipo"] == "cena" else [])])
            erros += [f"{onde}: número sem fonte no visual: {n}" for n in _sem_fonte(escrito, bv, dos(v["fatos"]))]
        if re.search(CRIME, texto, re.I) and not any(por_id[i]["acusacao"] for i in citados if i in por_id):
            erros.append(f"{onde}: termo criminal sem fato que documente a situação processual")
        if _janelas(texto, 15) & lidos:
            erros.append(f"{onde}: repete um trecho da notícia; o YouTube não monetiza leitura de texto alheio")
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


def molde(r, plano):
    """O roteiro segue o plano de retenção: número e tamanho dos blocos e loops que atravessam o vídeo."""
    if not plano:
        return []
    n, alvo, erros = len(r["blocos"]), plano["blocos"], []
    if abs(n - len(alvo)) > 1:
        erros.append(f"molde: o roteiro tem {n} blocos e o plano pede {len(alvo)}")
    elif n == len(alvo):
        for b, p in zip(r["blocos"], alvo):
            ps = len(b["narracao"].split())
            if ps > p["palavras"] * 1.6 + 30:
                erros.append(f"molde: bloco {p['n']} com {ps} palavras; o plano pede cerca de {p['palavras']}")
    loops = r.get("loops") or []
    if not loops:
        return erros + ["molde: nenhum loop registrado em \"loops\""]
    if any(not 1 <= l["abre_bloco"] <= l["fecha_bloco"] <= n for l in loops):
        erros.append("molde: loop que não fecha ou aponta para bloco inexistente")
    if any(l["abre_bloco"] < l["fecha_bloco"] for l in plano["loops"]) and not any(l["abre_bloco"] < l["fecha_bloco"] for l in loops):
        erros.append("molde: nenhuma curiosidade atravessa de um bloco para outro")
    return erros


ISCA = r"n[ãa]o vai acreditar|\bchocante\b|\burgente\b|vai mudar tudo|ningu[ée]m (?:te )?conta|\bbomba\b|assista antes"


def combinacoes(p, r, dossie):
    """Título e capa: várias apostas de verdade, honestas, curtas e com número do dossiê."""
    cs, erros = p["combinacoes"], []
    if len(cs) < 3 or len({c["letra"] for c in cs}) != len(cs):
        erros.append("precisa de ao menos 3 combinações de título e capa, cada uma com a sua letra")
    if p.get("escolhida") not in {c["letra"] for c in cs}:
        erros.append("a combinação escolhida não existe")
    if len({c["gatilho"] for c in cs}) < 2:
        erros.append("todas as combinações apostam no mesmo gatilho")
    if any(parecidos(a["titulo"], b["titulo"]) > .8 for n, a in enumerate(cs) for b in cs[n + 1:]):
        erros.append("há títulos quase iguais entre as combinações")
    base = [{"valor": x} for f in dossie["fatos"] for x in f["valores"]]
    for c in cs:
        onde, tudo = f"combinação {c['letra']}", f"{c['titulo']} | {c['texto_thumbnail']} | {c['destaque_thumbnail']}"
        if not 20 <= len(c["titulo"]) <= 70 or c["titulo"].isupper():
            erros.append(f"{onde}: título precisa ter de 20 a 70 letras, sem caixa alta inteira")
        if not 0 < len(c["texto_thumbnail"].split()) <= 4 or len(f"{c['texto_thumbnail']} {c['destaque_thumbnail']}".split()) > 5:
            erros.append(f"{onde}: capa com palavras demais para o celular")
        if len(c["hipotese"]) < 20:
            erros.append(f"{onde}: falta a hipótese do clique")
        if not _tem(r["historia"]["termos"], c["titulo"]):
            erros.append(f"{onde}: o título não cita o assunto ({', '.join(r['historia']['termos'])})")
        erros += [f"{onde}: {nome}" for rx, nome in [*PROIBIDO, (ISCA, "isca enganosa")] if re.search(rx, tudo, re.I)]
        erros += [f"{onde}: número sem fonte: {n['texto']}" for n in extrair(tudo) if not dispensado(n) and not casa(n, base)]
    return erros


def copia(r, falas):
    """Oito palavras seguidas iguais às de um vídeo de referência reprovam o roteiro."""
    fontes = _janelas(" ".join(f["texto"] for f in falas), 8)
    return [f"{onde}: repete um trecho de vídeo de referência" for onde, t, _, _ in _trechos(r) if _janelas(t, 8) & fontes]


COMERCIAL = re.compile(r"^(cc0|public domain|pd\b|cc[ -]by[ -]\d|pexels|própria|uso livre)", re.I)
DE_JOGO = re.compile(r"gameplay|trailer|cutscene|screenshot|screen shot|captura (?:de tela )?do jogo|cena do jogo|rockstar", re.I)


INGLES = frozenset("the and with from this that your what how why when which are was were will have has can does not for you they their into about of in is by years old after found reported known".split())


def portugues(textos):
    """O público é brasileiro: frase em inglês não vai para a tela, a voz nem a descrição. Nome de jogo e de produto passa."""
    return [f"texto em inglês, traduza: {t[:60]}" for t in textos if len(INGLES & set(re.findall(r"[a-z]+", t.lower()))) >= 3]


PRODUTO_IA = re.compile(r"\b(claude|chatgpt|gpt-?\d|gemini|copilot|deepseek|grok|perplexity|midjourney|sora)\b", re.I)


def interface(cfg, titulo, roteiro):
    """Vídeo sobre uma IA mostra a IA em uso: quem clicou quer ver a tela dela, não só gente digitando."""
    minimo = cfg["mostrar"]["telas_ia_min"]
    telas = [v for b in roteiro["blocos"] for v in b["visuais"] if v["tipo"] == "tela"]
    if not PRODUTO_IA.search(titulo) or len({v["texto"] for v in telas}) >= minimo:
        return []
    return [f"o título fala de uma IA e o vídeo tem {len({v['texto'] for v in telas})} telas diferentes dela; precisa de {minimo}"]


def jogabilidade(cfg, visuais):
    """Imagem de jogo só entra gravada por nós e de editora que aceita anúncio em vídeo de fã, com o nome dela na tela."""
    e = []
    for v in visuais:
        if v["tipo"] == "tela" and re.search("jogabilidade", v.get("unidade", ""), re.I):
            regra = next((r for n, r in cfg["mostrar"]["jogos"].items() if n.lower() in v["unidade"].lower()), None)
            if not regra or not regra["anuncio"]:
                e.append(f"a cena '{v['trecho'][:30]}' mostra jogo sem licença para anúncio ({v['unidade']}): " + (regra["regra"] if regra else "a editora não está em mostrar.jogos"))
    return e


def direitos(roteiro, creditos, jogos=None):
    """Entra imagem nossa, de licença que permita uso comercial, ou a que a própria editora oferece para baixar, em trecho curto e comentado."""
    visuais = [v for b in [*roteiro["blocos"], *roteiro.get("shorts", [])] for v in b.get("visuais", [])]
    erros = [f"a cena '{v['trecho'][:30]}' pede imagem de jogo ({achado[0]})" for v in visuais
             if not v.get("broll", "").startswith("oficial:") and (achado := DE_JOGO.search(v.get("broll", "")))]
    for c in {c["url"]: c for c in creditos}.values():
        if c.get("editora"):
            if c["editora"] not in (jogos or {}):
                erros.append(f"{c['obra']}: leia a regra de {c['editora']} e registre em mostrar.jogos antes de usar")
        elif not COMERCIAL.match(c["licenca"]):
            erros.append(f"{c['obra']}: a licença '{c['licenca']}' não serve para vídeo monetizado")
        elif DE_JOGO.search(c["obra"]):
            erros.append(f"{c['obra']}: parece imagem de jogo")
    return erros


def sem_anuncio(cfg, creditos):
    """Editoras com imagem no vídeo que só aceitam uso sem ganho: esse vídeo fica com os anúncios desligados."""
    jogos = cfg.get("mostrar", {}).get("jogos", {})
    return sorted({c["editora"] for c in creditos if c.get("editora") and not jogos.get(c["editora"], {}).get("anuncio")})


def linguagem(r, demonstracao=False):
    regras = PROIBIDO + [(rx, "conta o bastidor em vez do assunto") for rx in (() if demonstracao else BASTIDOR)]
    return [f"{onde}: {nome}: {achado[0].strip()}" for onde, t, _, _ in _trechos(r) for rx, nome in regras if (achado := re.search(rx, t, re.I))]


def tamanho(cfg, r, com_tela=True):
    v, erros = cfg["video"], []
    n = sum(len(b["narracao"].split()) for b in r["blocos"])
    mn, mx = (round(v[k] / 60 * v["palavras_por_minuto"]) for k in ("duracao_min_s", "duracao_max_s"))
    if not mn <= n <= mx:
        erros.append(f"narração com {n} palavras; precisa ficar entre {mn} e {mx}")
    if len(r["shorts"]) != cfg["shorts"]["por_video"]:
        erros.append(f"precisa de {cfg['shorts']['por_video']} shorts")
    if len(r["blocos"]) < 3 or com_tela and any(not b["visuais"] for b in r["blocos"]):
        erros.append("precisa de ao menos 3 blocos, todos com visuais")
    return erros


def capa_do_assunto(titulo, r, nomes):
    """A capa e o título que vão ao ar são os prometidos antes do roteiro, e a foto da capa é do próprio assunto (THUMBNAIL.md, MILHOES.md)."""
    e, em = [], r.get("embalagem") or {}
    capa = f"{titulo.get('texto_thumbnail', '')} {titulo.get('destaque_thumbnail', '')}"
    if em and direcao.palavras(em.get("titulo", "")) != direcao.palavras(titulo["escolhido"]):
        e.append(f"capa: o título publicado ('{titulo['escolhido'][:50]}') não é o decidido na embalagem ('{em.get('titulo', '')[:50]}')")
    if em and sorted(direcao.palavras(em.get("capa", ""))) != sorted(direcao.palavras(capa)):
        e.append(f"capa: o texto publicado ('{capa.strip()}') não é o decidido na embalagem ('{em.get('capa', '')}')")
    cru = " ".join([titulo["escolhido"], r["historia"]["assunto"], *r["historia"]["termos"], r["gancho"], *(b["narracao"] for b in r["blocos"][:1])])
    for t in filter(None, (t.strip() for t in titulo.get("foto_thumbnail", "").split("|"))):
        if not direcao.nomeada(t, " ".join(direcao.palavras(cru)), cru, nomes):
            e.append(f"capa: a foto '{t}' não é do assunto do vídeo; foto parecida não entra")
    escritos = [titulo["escolhido"], capa, *(f"{s['titulo']} {s.get('texto_capa', '')} {s.get('destaque_capa', '')}" for s in r["shorts"])]
    return e + [f"capa: aviso de bastidor em '{t[:50]}'" for t in escritos if direcao.AVISO.search(t) or direcao.AVISO_ESCRITO.search(t)]


def capas_dos_shorts(pasta, shorts, roteiro):
    """Todo Short sai com capa própria: sem ela, o YouTube alterna entre quadros do meio do vídeo (THUMBNAIL.md)."""
    erros = []
    for n, (s, r) in enumerate(zip(shorts, roteiro["shorts"]), 1):
        capa = direcao.palavras(f"{r.get('texto_capa', '')} {r.get('destaque_capa', '')}")
        if len(f"{r.get('texto_capa', '')} {r.get('destaque_capa', '')}".split()) > 4:
            erros.append(f"short {n}: capa com mais de 4 palavras")
        if not s.get("capa") or not (pasta / s["capa"]).exists():
            erros.append(f"short {n} sem capa própria")
            continue
        with Image.open(pasta / s["capa"]) as im:
            if im.size != (1080, 1920):
                erros.append(f"short {n}: capa fora de 1080x1920")
        if capa and r.get("visuais") and capa == direcao.palavras(" ".join(str(r["visuais"][0].get(k) or "") for k in ("titulo", "texto"))):
            erros.append(f"short {n}: a capa repete as palavras da primeira cena ('{' '.join(capa)}'): cada uma dá um motivo diferente para parar")
    return erros


def assinatura(r):
    """Marca o texto falado: qualquer palavra trocada depois da revisão muda a assinatura."""
    falas = [r["gancho"], *(b["narracao"] for b in r["blocos"]), r["cta"], *(x for s in r["shorts"] for x in (s["gancho"], s["narracao"]))]
    return hashlib.sha1("\n".join(falas).encode()).hexdigest()[:16]


def revisado(r):
    """Nenhum roteiro vira vídeo sem a leitura de contexto, e a leitura vale só para o texto que foi lido."""
    lida = (r.get("revisao") or {}).get("assinatura")
    if not lida:
        return ["roteiro sem revisão de contexto registrada"]
    return [] if lida == assinatura(r) else ["a narração mudou depois da revisão de contexto: revise de novo"]


def variacao(cfg, combo, historico):
    if not historico:
        return []
    d, minimo = diferencas(combo, historico[0]), cfg["gates"]["dimensoes_diferentes_min"]
    erros = [] if d >= minimo else [f"molde repetido: só {d} de {len(DIMENSOES)} dimensões mudaram desde o último vídeo"]
    if combo.get("pilar") and trio(combo) == trio(historico[0]):
        erros.append("pilar, gancho e molde iguais aos do último vídeo")
    return erros


def _palavras(t):
    return {p for p in re.findall(r"\w+", t.lower()) if len(p) > 2}


def _janelas(t, n=6):
    p = re.findall(r"\w+", t.lower())
    return {tuple(p[i:i + n]) for i in range(len(p) - n + 1)}


def parecidos(a, b):
    """De 0 a 1: parte das palavras que dois títulos têm em comum."""
    a, b = _palavras(a), _palavras(b)
    return len(a & b) / len(a | b) if a and b else 0


def similaridade(cfg, titulo, texto, titulos, textos):
    erros = []
    for t in titulos:
        if parecidos(titulo, t) > cfg["gates"]["similaridade_max"]:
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

# ---- Correções da auditoria de 28/12/2026 (AUDITORIA_CORRECOES.md) ----

def pronuncia(r, dic=None):
    """E13: palavra estrangeira ou de marca só vai para a voz depois de conferida em pronuncia.yaml."""
    erros, falas = [], {f"short {n}": f"{s['gancho']} {s['narracao']}" for n, s in enumerate(r["shorts"], 1)}  # título, capa e resumo a voz não lê
    for onde, texto, _, _ in _trechos(r):
        texto = falas.get(onde, texto)
        if novas := suspeitas(texto, dic):
            erros.append(f"{onde}: pronúncia não conferida de {', '.join(novas)}: confira a fonética e inclua em pronuncia.yaml")
        erros += [f"{onde}: a voz lê errado {x}" for x in simbolos(texto)]
    return erros


def tela(r):
    """E21: frase afirmada na tela precisa de fato, como a fala. Rótulo curto não é afirmação."""
    erros = []
    for onde, _, _, visuais in _trechos(r):
        for v in visuais:
            if v["tipo"] in ("documento", "numero") and len(v["texto"].split()) >= 4 and not v["fatos"]:
                erros.append(f"{onde}: a tela afirma '{v['texto'][:50]}' sem fato que a sustente")
    return erros


PEDIDOS = {"inscrição": r"\binscrev\w+|\bse inscreve\b|\bsiga o canal\b|\bsegue o canal\b",
           "comentário": r"\bcoment\w+|\bconte (?:aqui |pra gente |para a gente )?n[oa]s?\b|\bescrev[ae] (?:aqui|n[oa]s)\b",
           "curtida": r"\bcurt[ae]\b|\blike\b|\bjoinha\b", "compartilhamento": r"\bcompartilh\w+|\bmande para\b|\benvie para\b",
           "aviso": r"sininho|ative as notifica"}
GENERICO = r"para mais (?:conte[úu]dos?|v[íi]deos)|mais v[íi]deos (?:como|assim)|n[ãa]o (?:se )?esque[çc]a de"
MOTIVO = r"pr[óo]xim[oa]|amanh[ãa]|parte (?:dois|2|tr[êe]s|3)|semana que vem|continua[çc][ãa]o|vem a[íi]|vai sair|\bsai\b|em breve|toda semana|todo dia"


def _pedidos(texto):
    return {nome for nome, rx in PEDIDOS.items() if re.search(rx, texto, re.I)}


def _frases(texto):
    return [f for f in re.split(r"(?<=[.!?…])\s+", texto.strip()) if f]


def cta(r):
    """CTA_INSCRICAO.md: um pedido só, com motivo, depois de entregar valor, falado e na tela. Nunca no começo, nunca genérico."""
    erros, blocos = [], r["blocos"]
    na_tela = lambda b: any(re.search(PEDIDOS["inscrição"], " ".join([v["titulo"], v["texto"], *v["rotulos"]]), re.I) for v in b["visuais"])
    if blocos:
        if _pedidos(r["gancho"] + " " + " ".join(blocos[0]["narracao"].split()[:75])):
            erros.append("pedido ao público nos primeiros 30 segundos: ele só entra depois de entregar valor")
        tudo = " ".join([*(b["narracao"] for b in blocos), r["cta"]])
        tipos = _pedidos(tudo)
        if tipos - {"inscrição"}:
            erros.append(f"o vídeo longo faz mais de um pedido ({', '.join(sorted(tipos))}): fique só com a inscrição")
        meio = [b for b in blocos[1:-1] if _pedidos(b["narracao"]) & {"inscrição"}]
        if len(blocos) >= 3 and not meio:
            erros.append("falta o pedido de inscrição no meio, logo depois da primeira grande entrega")
        for b in meio:
            if sum(len(f.split()) for f in _frases(b["narracao"]) if _pedidos(f)) > 40:
                erros.append(f"pedido de inscrição do bloco '{b['titulo']}' passa de 15 segundos")
            if not na_tela(b):
                erros.append(f"o pedido de inscrição do bloco '{b['titulo']}' é falado e não aparece na tela")
        if "inscrição" not in _pedidos(r["cta"]) or not re.search(MOTIVO, r["cta"], re.I):
            erros.append("a chamada final precisa pedir a inscrição com motivo concreto, ligado ao próximo vídeo")
        if len(r["cta"].split()) > 35:
            erros.append("chamada final longa demais: até 35 palavras")
        if not na_tela(blocos[-1]):
            erros.append("a chamada final é falada e não aparece na tela do último bloco")
        if re.search(GENERICO, tudo, re.I):
            erros.append("pedido genérico: diga o que a pessoa ganha, nunca 'para mais conteúdo'")
    for n, s in enumerate(r["shorts"], 1):
        frases = _frases(s["narracao"])
        tipos = _pedidos(s["narracao"])
        if len(tipos) > 1:
            erros.append(f"short {n}: mais de um pedido ({', '.join(sorted(tipos))})")
        if _pedidos(s["gancho"]) or any(_pedidos(f) for f in frases[:-1]):
            erros.append(f"short {n}: o pedido só pode ser a última frase")
        if "inscrição" in tipos and not re.search(MOTIVO, frases[-1], re.I):
            erros.append(f"short {n}: pedido de inscrição sem motivo concreto")
        if re.search(GENERICO, s["narracao"], re.I):
            erros.append(f"short {n}: pedido genérico")
    return erros


def tem_produto(cfg, s):
    """O Short mostra ou cita o produto do dono do canal?"""
    p = cfg.get("produto") or {}
    texto = " ".join(str(x) for x in [s.get("gancho"), s.get("narracao"), *(v.get(k) for v in s.get("visuais") or [] for k in ("titulo", "texto"))] if x)
    return bool(p) and bool(s.get("produto") or s.get("divisao") or re.search(p["sinal"], _sem_acento(texto)))


def tema_financeiro(cfg, texto):
    """O texto fala de finanças? Dinheiro, banco, gasto e conta aparecem em qualquer assunto ("achou dinheiro na areia", "o pneu gasta"):
    destes, só dois diferentes juntos contam, ou um com quantia ou resultado de empresa ("o dinheiro não cobre: o prejuízo foi de 10,9 bilhões")."""
    limpo = _sem_acento(texto)
    ditos = set(re.findall((cfg.get("produto") or {}).get("financeiro", "$^"), limpo))
    vagos = {m[:4] for m in ditos if re.match("dinheiro|banco|gast|conta", m)}
    empresa = re.search(r"\b[mb]ilh(?:ao|oes)\b|\blucr\w+|\bprejuizo|\bfatur(?:a|ou|amento)\b|\bacoes d[ao]\b", limpo)
    return len(vagos) > 1 or bool(vagos and empresa) or any(m[:4] not in vagos for m in ditos)


def comentario(cfg, r):
    """Todo Short postado ganha comentário do canal (Matheus, 30/12/2026). O do produto é o de config.yaml; os outros trazem o próprio: uma pergunta sobre o
    assunto, curta, sem link, sem pedido e sem número que o vídeo não disse."""
    erros = []
    for n, s in enumerate(r["shorts"], 1):
        if tem_produto(cfg, s):
            continue
        t = (s.get("comentario") or "").strip()
        if not t:
            erros.append(f"short {n}: falta o comentário que o canal escreve quando ele entra no ar (campo comentario)")
            continue
        if "?" not in t or len(t) > 200:
            erros.append(f"short {n}: o comentário precisa ser uma pergunta sobre o assunto, em até 200 letras")
        if re.search(r"https?:|www\.|\.com\b", t, re.I) or _pedidos(t) or re.search(GENERICO, t, re.I) or direcao.AVISO.search(t):
            erros.append(f"short {n}: o comentário traz link, pedido ou aviso; fique só com a pergunta")
        if fora := set(re.findall(r"\d+", t)) - set(re.findall(r"\d+", f"{s['titulo']} {s['gancho']} {s['narracao']}")):
            erros.append(f"short {n}: o comentário cita um número que o vídeo não diz ({', '.join(sorted(fora))})")
    return erros


def produto(cfg, r):
    """Produto do dono do canal: só em Short de tema financeiro e só na imagem, sem fala; nunca em vídeo longo nem em tema que não rende anúncio (Matheus, 30/12/2026)."""
    p = cfg.get("produto") or {}
    if not p:
        return []
    tela = lambda vs: " ".join(str(x) for v in vs for x in (v.get("titulo"), v.get("texto"), *(v.get("rotulos") or [])) if x)
    erros = []
    longo = " ".join([r["gancho"], r["cta"], *(b["narracao"] + " " + tela(b["visuais"]) for b in r["blocos"])])
    if r["blocos"] and (r.get("produto") or r.get("divisao") or re.search(p["sinal"], _sem_acento(longo)) or any(b.get("produto") or b.get("divisao") for b in r["blocos"])):
        erros.append("vídeo longo com o produto ou com a tela dividida: isso é só para Short")
    for n, s in enumerate(r["shorts"], 1):
        if not tem_produto(cfg, s):
            continue
        fala = _sem_acento(f"{s['gancho']} {s['narracao']}")
        if re.search(p["sinal"], fala):
            erros.append(f"short {n}: a fala cita o produto; ele é só visual, e a voz fala apenas do assunto do canal")
        escrito = _sem_acento(" ".join(p["telas"].values()) if s.get("divisao") else str(s.get("produto") or ""))
        if "perfil" not in escrito or "comentario" not in escrito:
            erros.append(f"short {n}: o anúncio na tela precisa mostrar que o link está no perfil e no comentário fixado (produto.telas)")
        if p["nome"] not in p.get("descricao", "") or "perfil" not in p["descricao"] or not p.get("comentario"):
            erros.append(f"short {n}: faltam em config.yaml a descrição com o nome do produto e o link no perfil, ou o comentário automático (produto)")
        linha = " ".join([p["nome"], p["preco"], *p["telas"].values(), str(s.get("produto") or "")])
        if m := re.search(r"\bpublicidade\b|\ban[uú]ncio\b", linha, re.I) or direcao.AVISO.search(linha):
            erros.append(f"short {n}: o anúncio traz a linha de aviso '{m[0]}'; o Matheus pediu para tirar")
        if not re.search(f'{p["financeiro"]}|{p["no_titulo"]}', _sem_acento(s["titulo"])) or len(set(re.findall(p["financeiro"], fala))) < p["termos_min"]:
            erros.append(f"short {n}: tem o produto e o conteúdo não é financeiro")
        elif re.search(cfg["estrategia"]["sem_receita"]["quem"], f"{s['titulo']} {fala}", re.I):
            erros.append(f"short {n}: produto em tema que sai sem anúncio")
    return erros


def posicao_cta(r):
    """Onde o pedido de inscrição entra, para o registro da peça."""
    meio = [n for n, b in enumerate(r["blocos"], 1) if 1 < n < len(r["blocos"]) and "inscrição" in _pedidos(b["narracao"])]
    return {"meio": meio, "final": "inscrição" in _pedidos(r["cta"]), "shorts": [n for n, s in enumerate(r["shorts"], 1) if _pedidos(s["narracao"])]}


def _forma(titulo):
    """A fórmula de um título: o que vem antes dos dois-pontos, quando tem cara de etiqueta fixa."""
    antes, sep, _ = titulo.partition(":")
    return _sem_acento(antes) if sep and 2 <= len(antes.split()) <= 5 else None


def _sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t.lower().strip()) if not unicodedata.combining(c))


def formula(titulos, anteriores):
    """Anti-molde: nenhum título repete a etiqueta de outro (ex.: 'O número que resume: ...'), nem dois Shorts da mesma peça abrem iguais."""
    erros, vistas = [], {_forma(t): t for t in anteriores if _forma(t)}
    for t in titulos:
        f = _forma(t)
        if f and f in vistas:
            erros.append(f"título em molde repetido ('{t.partition(':')[0]}:'), já usado em: {vistas[f]}")
        if f:
            vistas[f] = t
    abre = [" ".join(_sem_acento(t).split()[:3]) for t in titulos]
    erros += [f"dois títulos da mesma peça começam iguais: '{a}'" for a in sorted({a for a in abre if abre.count(a) > 1 and len(a.split()) == 3})]
    return erros


def entre_contas(cfg, conta, titulos, textos, capas, pecas, roteiros):
    """A mesma peça nunca sai em duas contas: confere título, capa e roteiro contra o que as outras contas já publicaram.

    pecas: registro das peças no ar (REGISTRO_PECAS.json). roteiros: [(conta ou None, título, texto, textos de capa)] guardados em roteiros/."""
    erros, limite = [], cfg["gates"]["similaridade_max"]
    alheios = [p["titulo"] for p in pecas if p["conta"] != conta] + [t for c, t, _, _ in roteiros if c and c != conta]
    for meu in titulos:
        erros += [f"título de '{meu}' parecido demais com peça de outra conta: {t}" for t in alheios if parecidos(meu, t) > limite]
    for c, t, texto, capas_dele in roteiros:
        if c == conta:
            continue
        for meu in textos:
            j = _janelas(meu)
            if j and len(j & _janelas(texto)) / len(j) > .1:
                erros.append(f"roteiro repete trechos da peça '{t}'" + (f", da conta {c}" if c else ""))
        if c:
            erros += [f"capa '{x}' igual à da peça '{t}', da conta {c}" for x in capas if x and _sem_acento(x) in map(_sem_acento, capas_dele)]
    return list(dict.fromkeys(erros))


def movimento(partes, minimo):
    """REALIDADE_VISUAL.md: vídeo real em toda peça, com ou sem material oficial. partes: [(onde, parte em foto, parte em vídeo)].
    Vale vídeo oficial, vídeo de licença livre e página ou sistema real gravado em movimento."""
    return [f"só {video:.0%} de {onde} é imagem real em movimento (foto parada: {foto:.0%}); o mínimo é {minimo:.0%}: grave a página citada ou use vídeo livre"
            for onde, foto, video in partes if video < minimo]


def estatico(partes):
    """NUNCA_ESTATICO.md: nenhuma cena congelada. partes: [(arquivo, [(início, duração)])]."""
    return [f"{arq}: imagem parada por {dur:.1f} s a partir de {int(ini) // 60}:{int(ini) % 60:02d}" for arq, trechos in partes for ini, dur in trechos]

# ---- Travas de 01/01/2027: o que passava sem ninguém conferir. Cada uma nasceu de um caso achado na auditoria dos seis Shorts ----

def paginas(pasta, r, telas):
    """O público é brasileiro: página em inglês só entra traduzida. Quem diz é a ficha.json que o gravador deixa; sem ela (gravação antiga), vale a frase de telas.json."""
    erros = []
    for n, s in enumerate(r["shorts"], 1):
        for v in s["visuais"]:
            if v["tipo"] != "tela":
                continue
            ficha = pasta / "telas" / v["texto"] / "ficha.json"
            if ficha.exists():
                if json.loads(ficha.read_text(encoding="utf-8")).get("em_ingles_visivel"):
                    erros.append(f"short {n}: a página '{v['texto']}' deixa inglês à vista: grave de novo com a tradução")
            elif ingles(" ".join(re.findall(r'"([^"]+)"', telas.get(v["texto"], "")))):
                erros.append(f"short {n}: a página '{v['texto']}' está em inglês: grave de novo com a tradução (traducoes)")
    return erros


def _cenas(s):
    """(fala, fatos_em): a fala do Short e a função que diz quais fatos a cena daquela letra cita."""
    fala = f"{s['gancho']} {s['narracao']}"
    pos = [p or 0 for p in direcao.localizar(direcao.palavras(fala), [v.get("trecho") or "" for v in s["visuais"]])]
    def fatos_em(letra):
        ate = len(direcao.palavras(fala[:letra]))
        k = max((k for k, p in enumerate(pos) if p <= ate), default=None)
        return s["fatos"] if k is None else s["visuais"][k]["fatos"] or s["fatos"]
    return fala, fatos_em


# a palavra absoluta e o que, no fato, a sustenta. "nunca", "ninguém" e "não é" ficam de fora: são o gancho e a virada do padrão aprovado
ABSOLUTO = [(r"(?<!nem )\btod[oa]s?\b", r"\btod[oa]s?\b|\btudo\b|\bcada\b|\bso\b|somente|apenas|inteir|complet|\b(?:all|every|each|whole|entire|only)\b"),
            (r"\bsempre\b", r"\bsempre\b|\btod[oa]s?\b|constante|permanente|\b(?:always|every|constant|permanent)"),
            (r"\bnenhuma?\b", r"\bnenhuma?\b|ninguem|\bnao\b|\bsem\b|nunca|\b(?:no|none|never|not|without)\b"),
            (r"\b[úu]nic[oa]\b", r"\bunic[oa]\b|\bso\b|somente|apenas|\b(?:only|single|sole|one)\b"),
            (r"\bsozinh\w+", r"sozinh|automat|involunt|\b(?:alone|itself|themselves)\b")]


def absolutos(r, dossie):
    """"Todos", "sempre", "único" e parentes são afirmação de fato: ou a fonte diz, ou o fato traz em `absoluto_ok` o trecho literal que sustenta."""
    por_id, erros = {f["id"]: f for f in dossie["fatos"]}, []
    for n, s in enumerate(r["shorts"], 1):
        fala, fatos_em = _cenas(s)
        textos = [(fala, fatos_em), (f"{s['titulo']} {s.get('texto_capa', '')} {s.get('destaque_capa', '')} {s.get('resumo') or ''}", lambda _: s["fatos"])]
        textos += [(t, lambda _, v=v: v["fatos"]) for v in s["visuais"] for t in (*_placas(v), f"{v.get('titulo', '')} {v.get('texto', '') if v['tipo'] != 'tela' else ''}")]
        for texto, quais in textos:
            for rx, prova in ABSOLUTO:
                for m in re.finditer(rx, texto, re.I):
                    citados = [por_id[i] for i in quais(m.start()) if i in por_id]
                    if not any(f.get("absoluto_ok") or re.search(prova, _sem_acento(f"{f['texto']} {f.get('trecho') or ''}")) for f in citados):
                        erros.append(f"short {n}: '{m[0]}' em '{texto[max(0, m.start() - 25):m.end() + 25].strip()}' é absoluto e o fato da cena não sustenta: troque a palavra ou ponha absoluto_ok no fato")
    return list(dict.fromkeys(erros))


def _placas(v):
    return cena3d.placas(v["broll"].removeprefix("3d:"), v.get("acao", "")) if v["tipo"] == "3d" else []


def textos_3d(r):
    """Todas as placas que os Shorts mostram, para a trava de português."""
    return [t for s in r["shorts"] for v in s["visuais"] for t in _placas(v)]


LIGACAO = {"menos", "mais", "este", "esta", "esse", "essa", "aqui", "para", "nada", "como", "pelo", "pela", "outro", "outra", "voce", "muito", "isso", "fica", "ficam"}


def placas(r, dossie, avisar=lambda t: None):
    """A placa do 3D afirma como a fala: número e substantivo precisam estar na fala ou nos fatos do Short, ou a placa inteira em `rotulos_ok` de um fato."""
    por_id, erros = {f["id"]: f for f in dossie["fatos"]}, []
    for n, s in enumerate(r["shorts"], 1):
        citados = [por_id[i] for i in dict.fromkeys([*s["fatos"], *(i for v in s["visuais"] for i in v["fatos"])]) if i in por_id]
        fala = f"{s['titulo']} {s['gancho']} {s['narracao']}"
        tudo = " ".join([fala, *(f["texto"] for f in citados)])
        base = _refs(citados) + [{"valor": x} for x in escritos(tudo)]
        montadas = []
        livres = {_sem_acento(x) for f in citados for x in f.get("rotulos_ok", [])}
        for v in s["visuais"]:
            if v["tipo"] != "3d":
                continue
            onde = f"short {n}, {v['broll']}/{v.get('acao', '')}"
            if cena3d.placas_montadas(v["broll"].removeprefix("3d:"), v.get("acao", "")):
                montadas.append(v.get("acao", ""))
            for t in _placas(v):
                if _sem_acento(t) in livres:
                    continue
                erros += [f"{onde}: a placa '{t}' traz número que não está na fala nem nos fatos: {x['texto']}"
                          for x in [*extrair(re.sub(r"\d+[ºª]", "", t)), *(p for p in por_palavra(t) if p["valor"] is not None)] if not casa(x, base)]
                ps = [p for p in direcao.palavras(t) if p.isalpha() and len(p) > 3 and p not in LIGACAO]
                fora = [p for p in ps if (p[:5] if len(p) > 5 else p[:4]) not in _sem_acento(tudo)]
                if ps and len(fora) == len(ps) and not t.rstrip().endswith("?"):  # pergunta não afirma
                    erros.append(f"{onde}: a placa '{t}' diz o que não está na fala nem nos fatos: troque o texto, ou registre o fato ou o rótulo (rotulos_ok)")
                elif fora:
                    avisar(f"{onde}: a placa '{t}' traz '{', '.join(fora)}', que a fala e os fatos não dizem: confira na fonte")
        if montadas:
            avisar(f"short {n}: o texto das placas de {', '.join(montadas)} é montado no código e não dá para ler aqui: confira no quadro")
    return erros


def grifo(pasta, r, dossie, telas):
    """A página na tela prova a frase que a voz diz: o que está grifado nela é o trecho de um dos fatos daquela cena."""
    por_id, erros = {f["id"]: f for f in dossie["fatos"]}, []
    for n, s in enumerate(r["shorts"], 1):
        for v in s["visuais"]:
            if v["tipo"] != "tela" or not v["fatos"]:
                continue
            arq = pasta / "telas" / v["texto"] / "ficha.json"
            ficha = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}  # com tradução na tela, o trecho original está na ficha
            vistos = [set(direcao.palavras(t)) for t in (*re.findall(r'"([^"]+)"', telas.get(v["texto"], "")), ficha.get("trecho") or "") if t]
            provas = [set(direcao.palavras(por_id[i].get("trecho") or "")) for i in v["fatos"] if i in por_id]
            if vistos and not any(a and b and len(a & b) >= .5 * min(len(a), len(b)) for a in vistos for b in provas):
                erros.append(f"short {n}: a página '{v['texto']}' grifa outra coisa: o grifo precisa ser o trecho de um fato da cena '{v['trecho'][:30]}'")
    return erros


MORTE = re.compile(r"\bmorr(?:eu|eram|ia|iam)\b|\bmortes?\b|restos mortais|acidente fatal|assassin|homic[íi]d|sequestr|legista|v[íi]timas? fata"
                   r"|\bfalece(?:u|ram)\b|(?<!\bquase )\bperde(?:u|ram) (?:a|sua|a pr[óo]pria) vida\b(?! [úu]til)", re.I)
_JOVEM = r"(?:menin[oa]s?|crian[çc]as?|beb[êe]s?|garot[oa]s?|adolescentes?|jovem|jovens)"
_ACHADO = r"(?:apareceu|apareceram|ach(?:ou|aram|ad)|encontr(?:ou|aram|ad)|localiz|enterr|sepult|resgat|identificad|boiava|boiando|sem vida)"
_OSSOS = r"\b(?:esqueletos?|ossadas?|ossos)\b(?! (?:gigantes? )?d[eoa]s? (?:uma? )?(?:dinossauro|mamute|baleia|anima(?:l|is)|bicho|peixe|aves?\b|pregui[çc]a|tubar))"  # osso achado de bicho é curiosidade
MORTO = re.compile(MORTE.pattern + r"|(?<!\bmar )(?<!\bponto )\bmort[oa]s?\b|\bmat(?:ou|aram)\b(?! (?:(?:a|sua|minha|nossa|essa) )?(?:curiosidade|fome|sede|charada)\b)"  # mais larga: só vale junto de MENOR
                   # corpo de criança, de alguém com nome ou achado; "o corpo do avião" e "o corpo do bebê tem 300 ossos" não são morte
                   + rf"|\bcorpos? d(?:[oa]s?|e)(?: (?:uma?|dois|duas|tr[êe]s|\d+|outr[oa]s?|pequen[oa]s?))? {_JOVEM}\b(?! tem (?:[\w%]+ ){{0,3}}(?:ossos|m[úu]sculos|[óo]rg[ãa]os|c[ée]lulas)\b(?! (?:quebrad|fraturad|expost)))"
                   + rf"|\bcorpos? d[oae] (?-i:[A-ZÀ-Ú])|\bcorpos?\b[^.!?]*\b{_ACHADO}|\b{_ACHADO}[^.!?]*\bcorpos?\b"
                   # palavras comuns para morte; "não resistiu ao doce" e "os ossos da criança crescem" não são
                   + r"|\bsem vida\b|(?<!\bquase )\bse afog(?:ou|aram)\b|\bafogad[oa]s?\b|\bn[ãa]o resisti(?:u|ram)\b(?! (?:e|a|à|às|aos?)\b(?! (?:\w+ )?(?:ferimento|les(?:ão|ões)|cirurgia|queda|queimadura|parada|infec)))"
                   + rf"|{_OSSOS}[^.!?]*\b(?:{_ACHADO}(?! que\b)|estavam? (?:l[áa]|ali|dentro|debaixo|perto|junto|enterrad|em|n[oa]s?|h[áa])\b)|\b(?:{_ACHADO}(?! que\b)|estavam? [oa]s?\b)[^.!?]*{_OSSOS}", re.I)
_IDADE = r"(?:\d|1[0-7]|um|dois|tr[êe]s|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|treze|quatorze|catorze|quinze|dezesseis|dezessete)"
_SO = r"(?:(?:s[óo]|apenas|somente) )?"
# "de 12 anos" é idade; "depois de 5 anos", "mais de 10 anos" e "com 5 anos de prisão" são tempo
MENOR = re.compile(r"\bmenin[oa]s?\b|\bcrian[çc]as?\b|\bbeb[êe]s?\b|\bgarot[oa]s?\b|\badolescentes?\b|\b(?:aos|tinham?|com) " + _SO + _IDADE + r" anos?\b(?! de (?!idade|vida))|"
                   + "".join(f"(?<!{p} )" for p in ("mais", "menos", "cerca", "perto", "depois", "antes", "partir")) + r"\bde " + _SO + _IDADE + r" anos\b", re.I)


def sensivel(r, dossie, avisar=lambda t: None):
    """Morte e crime de gente real: nunca menor de idade morto; o bloco `sensivel` do Short diz o que foi conferido. Sem o bloco, avisa quem vai aprovar.
    Com `menor: false` escrito no bloco, alguém conferiu: a suspeita pelas palavras vira aviso. Sozinho, ele basta quando a fala não trata de morte."""
    por_id, erros = {f["id"]: f for f in dossie["fatos"]}, []
    for n, s in enumerate(r["shorts"], 1):
        fs, fatos_ = [s["titulo"], *_frases(f"{s['gancho']} {s['narracao']}")], [por_id[i]["texto"] for i in s["fatos"] if i in por_id]
        textos, b = [*fs, *fatos_], s.get("sensivel") or r.get("sensivel")
        menor = (b or {}).get("menor")
        suspeita = next((t for t in [*textos, *map(" ".join, zip(fs, fs[1:]))] if MORTO.search(t) and MENOR.search(t)), None)  # "O corpo do garoto apareceu. Ele morreu de frio."
        if menor or suspeita and menor is not False:
            erros.append(f"short {n}: morte de menor de idade não vira vídeo" + (f" ('{suspeita}'); se não é isso, confira e escreva sensivel.menor: false" if suspeita and not menor else ""))
        elif suspeita:
            avisar(f"short {n}: '{suspeita}' parece morte de menor de idade e o bloco diz que não é: confira antes de mandar postar")
        grave = any(MORTE.search(t) for t in textos)
        if not b or not grave and b == {"menor": False}:
            if grave:
                avisar(f"short {n}: tema de morte ou crime sem o bloco 'sensivel' (pessoa_real, menor, duas_versoes, nome_na_tela, comentario_neutro): confira antes de mandar postar")
            continue
        duas = b.get("duas_versoes")
        if not (isinstance(duas, str) and "contesta" in duas or isinstance(duas, list) and len(set(duas)) > 1):
            erros.append(f"short {n}: sensivel.duas_versoes pede o endereço da versão oficial e o da contestação, ou 'não há contestação'")
        if b.get("nome_na_tela"):
            erros.append(f"short {n}: tema de morte ou crime sem o nome da pessoa na tela")
        if not b.get("comentario_neutro"):
            erros.append(f"short {n}: tema de morte ou crime pede comentário neutro, conferido em sensivel.comentario_neutro")
    return erros


SAUDE = re.compile(r"\bnervos?\b|\bsangue\b|\bveneno|\bdoen[çc]a|\brem[ée]dio|\bcora[çc][ãa]o\b|\bc[ée]rebro\b|\bm[úu]sculo|\bpulm[ãõo]|\binfec[çc]|\bv[íi]rus\b|\bbact[ée]ria", re.I)
PRIMARIA = re.compile(r"universi|scientific american|\bnature\b|\bscience\b|lancet|pubmed|fiocruz|butantan|minist[ée]rio|secretaria|bombeiros|\b(?:noaa|nih|oms|who|cdc|nhs|usp|unicamp|ufrj|anvisa)\b|//[^/]*\.(?:gov|edu|mil)\b|//[^/]*\.ac\.", re.I)


def fonte_primaria(r, dossie):
    """Fato de corpo e saúde não fica só em portal que repassa: a peça cita ao menos uma universidade, órgão oficial ou revista científica."""
    por_id = {f["id"]: f for f in dossie["fatos"]}
    tem = lambda s: any(PRIMARIA.search(f"{por_id[i].get('fonte')} {por_id[i].get('url')}") for i in s["fatos"] if i in por_id)
    return [f"short {n}: fala de corpo ou saúde só com portal de notícia: cite também quem estudou (universidade, órgão oficial ou revista científica)"
            for n, s in enumerate(r["shorts"], 1) if SAUDE.search(f"{s['gancho']} {s['narracao']}") and not tem(s)]


def repetido(r, pecas, conta, meus=(), outros=()):
    """Tema que o próprio canal já contou não é novidade. meus: ids desta peça no YouTube; outros: [(id da peça, objeto 3D que abre)] guardados em roteiros/."""
    erros = []
    for n, s in enumerate(r["shorts"], 1):
        erros += [f"short {n}: título parecido com peça do canal: {p['titulo']}" for p in pecas if p["conta"] == conta and p["id"] not in meus and parecidos(s["titulo"], p["titulo"]) > .5]
        abre = s["visuais"][0].get("broll", "") if s["visuais"] and s["visuais"][0]["tipo"] == "3d" else None
        if abre and not (s.get("continua_de") or r.get("continua_de")):
            erros += [f"short {n}: abre com o mesmo objeto da peça {i} ({abre}): mude a abertura, ou diga em 'continua_de' de qual ela é continuação" for i, o in outros if o == abre]
    return erros
