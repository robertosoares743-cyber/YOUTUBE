"""Agente 12: o que funciona, o que morreu e o que falta nos canais concorrentes. Só números e títulos públicos, pela API oficial."""
import json
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from statistics import mean, median

from ..core import config, youtube
from ..core.db import agora
from ..core.erros import ErroModulo, FaltaCredencial
from .a01_radar import padrao, segundos
from .a02_engenharia import MARCAS

CURTO = 180  # até 3 minutos conta como Short
FAIXAS = [("3 a 8 min", 180, 480), ("8 a 15 min", 480, 900), ("15 a 25 min", 900, 1500), ("mais de 25 min", 1500, 10 ** 9)]
VAZIAS = set("""a o e é as os um uma de do da dos das em no na nos nas que com por para pra se seu sua mais mas como ao foi ser tem são isso este esta esse essa
você vocês meu minha não sim já vai ter muito quem qual quando onde sobre até sem the and of to in is it for on with your you this that how why what are was from be an at my we i
its has have will just not all new now can but they get out his her their our who one about into than been more most every happens happened completely actually biggest awesome insane everything something really real know changed changes just tudo está mundo nada agora ainda
tested testei full game games jogo jogos video vídeo ultimate best melhor maior first look find found make makes made need want using after before again""".split())
POR_CANAL = 3  # unidades de cota


def _n(x):
    return str(x).replace(".", ",")


def coletar_canal(ctx, endereco, contar=True):
    """Os envios mais recentes de um canal. Custa 3 unidades de cota. Devolve None se o canal não existe."""
    c = youtube.ler(ctx, "channels", contar, part="contentDetails,snippet,statistics", forHandle="@" + endereco)
    if not c:
        return None
    itens = youtube.ler(ctx, "playlistItems", contar, part="contentDetails", maxResults=min(ctx.cfg["espionagem"]["videos_por_canal"], 50),
                        playlistId=c[0]["contentDetails"]["relatedPlaylists"]["uploads"])
    ids = ",".join(i["contentDetails"]["videoId"] for i in itens)
    vs = youtube.ler(ctx, "videos", contar, part="snippet,contentDetails,statistics", id=ids) if ids else []
    return {"id": c[0]["id"], "nome": c[0]["snippet"]["title"], "endereco": endereco, "pais": c[0]["snippet"].get("country"),
            "inscritos": int(c[0]["statistics"].get("subscriberCount", 0)),
            "videos": [{"id": v["id"], "titulo": v["snippet"]["title"], "publicado": v["snippet"]["publishedAt"].replace("Z", "+00:00"),
                        "duracao_s": segundos(v["contentDetails"].get("duration")), "views": int(v["statistics"].get("viewCount", 0))}
                       for v in vs if v["snippet"].get("liveBroadcastContent", "none") == "none"]}


def enriquecer(canal, ref):
    """Desempenho relativo: visualizações de cada vídeo contra a mediana do próprio canal no mesmo formato."""
    ref = datetime.fromisoformat(ref) if isinstance(ref, str) else ref
    vs = canal["videos"]
    for v in vs:
        v["idade_h"] = max(round((ref - datetime.fromisoformat(v["publicado"])).total_seconds() / 3600, 1), 1)
        v["curto"] = v["duracao_s"] <= CURTO
    for curto in (True, False):
        grupo = [v for v in vs if v["curto"] == curto]
        base = median([v["views"] for v in grupo if v["idade_h"] >= 48] or [v["views"] for v in grupo] or [0])
        for v in grupo:
            v["relativo"] = round(v["views"] / base, 2) if base else None
    for v in vs:
        v["views_hora"] = round(v["views"] / v["idade_h"], 1)
        v["views_por_inscrito"] = round(v["views"] / canal["inscritos"], 3) if canal["inscritos"] else None
    return canal


def resumir(canal):
    """Retrato do canal em números. É o que fica guardado para comparar a evolução."""
    vs = canal["videos"]
    longos, curtos = [v for v in vs if not v["curto"]], [v for v in vs if v["curto"]]
    med = lambda xs: round(median(xs), 2) if xs else None
    dias = max((max(v["idade_h"] for v in vs) - min(v["idade_h"] for v in vs)) / 24, 1) if vs else 1
    return {"inscritos": canal["inscritos"], "videos_lidos": len(vs), "dias_cobertos": round(dias),
            "longos_por_semana": round(len(longos) / dias * 7, 1), "curtos_por_semana": round(len(curtos) / dias * 7, 1),
            "duracao_mediana_min": round(median(v["duracao_s"] for v in longos) / 60, 1) if longos else None,
            "views_mediana_longo": med([v["views"] for v in longos]), "views_mediana_curto": med([v["views"] for v in curtos]),
            "views_por_inscrito_longo": med([v["views_por_inscrito"] for v in longos if v["views_por_inscrito"] is not None])}


def evoluir(db, canal_id, atual, em):
    """Diferença para a coleta anterior do mesmo canal."""
    antes = db.todos("SELECT em, resumo FROM espiao_canais WHERE canal_id=? AND em<? ORDER BY em DESC LIMIT 1", (canal_id, em))
    if not antes:
        return None
    velho = json.loads(antes[0]["resumo"])
    return {"desde": antes[0]["em"], **{k: round(atual[k] - velho[k], 2) for k in
            ("inscritos", "longos_por_semana", "curtos_por_semana", "duracao_mediana_min", "views_mediana_longo")
            if atual.get(k) is not None and velho.get(k) is not None}}


def _termos(titulo, nomes):
    """Assuntos de um título: nomes conhecidos do canal, palavras e pares de palavras que não sejam vazias."""
    achados = {n for n, pads in nomes if any(p.search(titulo) for p in pads)}
    ps = re.findall(r"[^\W_]+", titulo.lower())
    uteis = [p for p in ps if len(p) > 3 and p not in VAZIAS and not p.isdigit()]
    pares = {f"{a} {b}" for a, b in zip(ps, ps[1:]) if a not in VAZIAS and b not in VAZIAS and len(a + b) > 4 and not (a + b).isdigit()}
    return achados | set(uteis) | pares


def _efeito(vs, com):
    """Quanto rendem os vídeos com uma característica, contra os demais."""
    a, b = [v["relativo"] for v in vs if com(v)], [v["relativo"] for v in vs if not com(v)]
    if len(a) < 4 or len(b) < 4 or not median(b):
        return None
    return {"videos": len(a), "uso": round(len(a) / len(vs), 2), "rende": round(median(a) / median(b), 2)}


def analisar_tema(canais, nomes):
    """Padrões de um grupo de canais: formatos, durações, assuntos vivos, assuntos que morreram e lacunas."""
    vs = [{**v, "canal": c["nome"]} for c in canais for v in c["videos"] if not v["curto"] and v["relativo"] is not None]
    if len(vs) < 12:
        return {"videos": len(vs), "motivo": "poucos vídeos longos para tirar padrão"}
    formatos = {k: e for k, rx in MARCAS.items() if (e := _efeito(vs, lambda v: bool(re.search(rx, v["titulo"], re.I))))}
    duracoes = {n: e for n, a, b in FAIXAS if (e := _efeito(vs, lambda v: a < v["duracao_s"] <= b))}
    por_termo = {}
    for v in vs:
        for t in _termos(v["titulo"], nomes):
            por_termo.setdefault(t, []).append(v)
    proprios = {c["nome"].lower() for c in canais}
    vivos, mortos = [], []
    for t, g in por_termo.items():
        solta = t.islower() and " " not in t  # palavra comum só vale como assunto quando mais de um canal a usa
        if len(g) < 4 or len(g) > len(vs) * .5 or t.lower() in proprios or (solta and len({v["canal"] for v in g}) < 2):
            continue
        g = sorted(g, key=lambda v: v["idade_h"])
        meio = len(g) // 2
        novo, velho = median(v["relativo"] for v in g[:meio]), median(v["relativo"] for v in g[meio:])
        linha = {"assunto": t, "videos": len(g), "canais": len({v["canal"] for v in g}), "relativo": round(median(v["relativo"] for v in g), 2),
                 "recente": round(novo, 2), "antes": round(velho, 2), "ultimo_dias": round(g[0]["idade_h"] / 24),
                 "exemplo": {k: max(g, key=lambda v: v["relativo"])[k] for k in ("id", "titulo", "canal", "relativo", "views")}}
        if linha["relativo"] >= 1.3 and linha["ultimo_dias"] <= 45:
            vivos.append(linha)
        elif velho >= 1 and novo <= velho * .5:
            mortos.append(linha)
    empate = lambda x: (-x["videos"], -len(x["assunto"]), x["assunto"])  # a mesma coleta dá sempre a mesma lista
    limpo = lambda ls, chave: _sem_eco(sorted(ls, key=chave))[:8]
    vivos, mortos = limpo(vivos, lambda x: (-x["relativo"], *empate(x))), limpo(mortos, lambda x: (x["recente"] / x["antes"], *empate(x)))
    lacunas = [f"título com marca de '{k}' rende {_n(e['rende'])}x os demais e aparece em só {e['uso']:.0%} dos vídeos ({e['videos']})"
               for k, e in formatos.items() if e["rende"] >= 1.3 and e["uso"] <= .15]
    lacunas += [f"vídeo de {k} rende {_n(e['rende'])}x os demais e é só {e['uso']:.0%} do que se publica ({e['videos']})"
                for k, e in duracoes.items() if e["rende"] >= 1.2 and e["uso"] <= .2]
    lacunas += [f"'{x['assunto']}' rende {_n(x['relativo'])}x a mediana do canal e só {x['exemplo']['canal']} faz ({x['videos']} vídeos)"
                for x in vivos if x["canais"] == 1 and x["relativo"] >= 1.5 and len(canais) > 2]
    return {"videos": len(vs), "formatos": formatos, "duracoes": duracoes, "vivos": vivos, "mortos": mortos, "lacunas": lacunas[:8]}


def _sem_eco(linhas):
    """Tira a palavra solta que só repete um par já listado com o mesmo exemplo."""
    saida = []
    for x in linhas:
        if not any(x["exemplo"]["id"] == y["exemplo"]["id"] and (x["assunto"].lower() in y["assunto"].lower() or y["assunto"].lower() in x["assunto"].lower() or x["videos"] == y["videos"]) for y in saida):
            saida.append(x)
    return saida


def sem_cobertura(db, canais, empresas):
    """Assuntos com muita notícia na semana e nenhum vídeo dos concorrentes em 14 dias."""
    desde = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    noticias = [n["titulo"] for n in db.todos("SELECT titulo FROM noticias WHERE data >= ?", (desde,))]
    titulos = [v["titulo"] for c in canais for v in c["videos"] if v["idade_h"] <= 14 * 24]
    saida = []
    for e in empresas:
        pads = [padrao(t) for t in e["termos"]]
        n = sum(any(p.search(t) for p in pads) for t in noticias)
        if n >= 5 and not any(p.search(t) for p in pads for t in titulos):
            saida.append({"assunto": e["nome"], "setor": e["setor"], "noticias": n})
    return sorted(saida, key=lambda x: -x["noticias"])[:10]


def _guardar(ctx, canal, tema, em):
    r = resumir(canal)
    ctx.db.exe("INSERT OR REPLACE INTO espiao_canais VALUES(?,?,?,?,?,?)",
               (canal["id"], em, canal["nome"], tema, canal["inscritos"], json.dumps({**r, "endereco": canal["endereco"], "pais": canal.get("pais")}, ensure_ascii=False)))
    with ctx.db.con:
        ctx.db.con.executemany("INSERT OR REPLACE INTO espiao_videos VALUES(?,?,?,?,?,?,?)", [
            (v["id"], em, canal["id"], v["titulo"], v["publicado"], v["duracao_s"], v["views"]) for v in canal["videos"]])
    return r


def guardado(ctx, endereco):
    """A última coleta deste canal, se ainda for recente."""
    limite = (datetime.now(timezone.utc) - timedelta(days=ctx.cfg["espionagem"]["intervalo_dias"])).isoformat()
    for l in ctx.db.todos("SELECT * FROM espiao_canais WHERE em >= ? ORDER BY em DESC", (limite,)):
        r = json.loads(l["resumo"])
        if r.get("endereco") == endereco:
            vs = ctx.db.todos("SELECT youtube_id id, titulo, publicado, duracao_s, views FROM espiao_videos WHERE canal_id=? AND em=?", (l["canal_id"], l["em"]))
            return {"id": l["canal_id"], "nome": l["nome"], "endereco": endereco, "pais": r.get("pais"), "inscritos": l["inscritos"], "videos": vs, "em": l["em"]} if vs else None
    return None


def limpar(ctx):
    """Os termos da API pedem para não guardar dados de vídeos alheios além de 30 dias. O retrato em números do canal fica."""
    limite = (datetime.now(timezone.utc) - timedelta(days=min(ctx.cfg["espionagem"]["guardar_dias"], 30))).isoformat()
    for t in ("espiao_videos", "radar_videos"):
        ctx.db.exe(f"DELETE FROM {t} WHERE em < ?", (limite,))


def virais(canais, tema, n=8):
    """Vídeos longos dos últimos 6 meses que mais passaram da mediana do próprio canal, no máximo dois de cada canal."""
    vs = sorted(({**v, "canal": c["nome"], "tema": tema, "url": f"https://youtu.be/{v['id']}"} for c in canais for v in c["videos"]
                 if not v["curto"] and (v["relativo"] or 0) >= 2 and v["idade_h"] <= 180 * 24 and v["duracao_s"] <= 3600), key=lambda v: -v["relativo"])
    conta, saida = Counter(), []
    for v in vs:
        conta[v["canal"]] += 1
        if conta[v["canal"]] <= 2:
            saida.append(v)
    return saida[:n]


def _baixar(ctx, enderecos):
    """Lê os canais em paralelo. A cota é reservada antes, na ordem, porque o banco só aceita uma linha de execução."""
    if not config.env("YOUTUBE_API_KEY"):
        raise FaltaCredencial("YOUTUBE_API_KEY ausente: crie no Google Cloud e cole no arquivo .env")
    for h in enderecos:
        youtube.gastar(ctx, f"espião {h}", POR_CANAL)

    def um(h):
        try:
            c = coletar_canal(ctx, h, contar=False)
            return h, c, None if c and c["videos"] else "canal não encontrado ou sem vídeos"
        except ErroModulo as e:
            return h, None, str(e)
    with ThreadPoolExecutor(6) as ex:
        return list(ex.map(um, enderecos))


def executar(ctx, _=None):
    em, por_tema, falhas = agora(), {}, []
    empresas = config.empresas()
    nomes = [(e["nome"], [padrao(t) for t in e["termos"]]) for e in empresas]
    temas = {h: tema for tema, hs in ctx.cfg["espionagem"]["canais"].items() for h in hs}
    prontos = {h: c for h in temas if (c := guardado(ctx, h))}
    faltam = [h for h in temas if h not in prontos]
    for h, c, erro in _baixar(ctx, faltam) if faltam else ():
        if erro:
            falhas.append(f"{h}: {erro}")
            continue
        enriquecer(c, em)
        _guardar(ctx, c, temas[h], em)
        prontos[h] = {**c, "em": em}
    for h, tema in temas.items():
        if h in prontos:
            por_tema.setdefault(tema, []).append(enriquecer(prontos[h], prontos[h]["em"]))
    if not por_tema:
        raise ErroModulo("nenhum canal concorrente pôde ser lido: " + "; ".join(falhas[:3]))
    limpar(ctx)
    for f in falhas:
        ctx.aviso(f"Espião: {f}")
    todos = [c for cs in por_tema.values() for c in cs]
    canais = []
    for tema, cs in por_tema.items():
        for c in cs:
            r = resumir(c)
            topo = sorted((v for v in c["videos"] if not v["curto"] and v["relativo"]), key=lambda v: -v["relativo"])[:3]
            canais.append({"tema": tema, "nome": c["nome"], "endereco": c["endereco"], "coletado": c["em"], **r, "evolucao": evoluir(ctx.db, c["id"], r, c["em"]),
                           "melhores": [{k: v[k] for k in ("id", "titulo", "views", "relativo", "views_hora", "views_por_inscrito", "idade_h", "duracao_s")} for v in topo]})
    ctx.log("a12_espiao").info("canais=%s videos=%s falhas=%s", len(todos), sum(len(c["videos"]) for c in todos), falhas)
    return {"em": em, "canais": canais, "temas": {t: analisar_tema(cs, nomes) for t, cs in por_tema.items()},
            "sem_cobertura": sem_cobertura(ctx.db, todos, empresas), "virais": [v for t, cs in por_tema.items() for v in virais(cs, t)],
            "duracao_media_longos_min": round(mean(v["duracao_s"] for c in todos for v in c["videos"] if not v["curto"]) / 60, 1), "falhas": falhas}
