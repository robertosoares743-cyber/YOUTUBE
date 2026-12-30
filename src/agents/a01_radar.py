"""Agente 1: o que está em alta em IA, jogos, tecnologia e negócios, nas notícias e no YouTube brasileiro."""
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from statistics import median

import feedparser
import requests

from ..core import config, youtube
from ..core.db import agora
from ..core.erros import ErroModulo, FaltaCredencial

UA = {"User-Agent": "Mozilla/5.0 (compatible; RSSReader/1.0)"}


def _feed(tarefa, limite):
    nome, url, paginas = tarefa
    itens = []
    for pagina in range(1, paginas + 1):
        try:
            r = requests.get(url, params={"paged": pagina} if pagina > 1 else None, headers=UA, timeout=20)
            r.raise_for_status()
        except requests.RequestException as e:
            return nome, itens, None if itens else type(e).__name__
        recentes = 0
        for e in feedparser.parse(r.content).entries:
            quando = e.get("published_parsed") or e.get("updated_parsed")
            if not quando:
                continue
            data = datetime(*quando[:6], tzinfo=timezone.utc)
            if data >= limite:
                recentes += 1
                itens.append({"fonte": nome, "titulo": e.get("title", "").strip(),
                              "url": e.get("link", ""), "data": data.isoformat()})
        if not recentes:
            break
    return nome, itens, None


def noticias(ctx):
    """Coleta os feeds e soma ao que já foi guardado nos últimos dias."""
    cfg, falhas = ctx.cfg["radar"], {}
    limite = datetime.now(timezone.utc) - timedelta(days=cfg["janela_dias"])
    tarefas = [(n, u, cfg["paginas"].get(n, 1)) for n, u in cfg["feeds"].items()]
    with ThreadPoolExecutor(8) as ex:
        for nome, lote, erro in ex.map(lambda x: _feed(x, limite), tarefas):
            if erro:
                falhas[nome] = erro
            for i in lote:
                ctx.db.exe("INSERT OR IGNORE INTO noticias VALUES(?,?,?,?)", (i["url"], i["fonte"], i["titulo"], i["data"]))
    itens = ctx.db.todos("SELECT url, fonte, titulo, data FROM noticias WHERE data >= ? ORDER BY data DESC", (limite.isoformat(),))
    contagem = {n: sum(i["fonte"] == n for i in itens) for n in cfg["feeds"]}
    return itens, contagem, falhas


RUIDO = re.compile(r"day trade|ibovespa|ifix|carteira|swing trade|dividendos? d[ea]|Ita[uú] BBA", re.I)


def padrao(termo):
    return re.compile(r"(?<!\w)" + re.escape(termo) + r"(?!\w)")


def cruzar(itens, empresas, agora_=None):
    """Conta menções por empresa; notícia recente e fonte diferente pesam mais."""
    ref = agora_ or datetime.now(timezone.utc)
    saida = []
    for emp in empresas:
        pads = [padrao(t) for t in emp["termos"]]
        achados = [i for i in itens if not RUIDO.search(i["titulo"]) and any(p.search(i["titulo"]) for p in pads)]
        if not achados:
            continue
        peso = sum(0.5 ** ((ref - datetime.fromisoformat(i["data"])).total_seconds() / 86400 / 3)
                   for i in achados)
        fontes = sorted({i["fonte"] for i in achados})
        achados.sort(key=lambda i: i["data"], reverse=True)
        saida.append({"empresa": emp["nome"], "setor": emp["setor"], "cvm": emp.get("cvm"), "termos": emp["termos"], "busca": emp.get("busca"),
                      "mencoes": len(achados), "fontes": fontes,
                      "calor": round(peso * (1 + 0.25 * (len(fontes) - 1)), 2),
                      "manchetes": achados[:12]})
    return sorted(saida, key=lambda x: -x["calor"])


def segundos(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def videos_youtube(ctx):
    yt = youtube.leitura()
    cfg = ctx.cfg["radar"]
    desde = (datetime.now(timezone.utc) - timedelta(days=cfg["janela_dias"])).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids = []
    for q in cfg["buscas_youtube"]:
        youtube.gastar(ctx, "search", youtube.BUSCA)
        r = yt.search().list(part="id", q=q, type="video", order="viewCount", maxResults=50,
                             regionCode=ctx.cfg["canal"]["regiao"], relevanceLanguage="pt",
                             publishedAfter=desde).execute()
        ids += [i["id"]["videoId"] for i in r.get("items", [])]
    ids = list(dict.fromkeys(ids))
    videos = []
    for n in range(0, len(ids), 50):
        youtube.gastar(ctx, "videos")
        videos += yt.videos().list(part="snippet,statistics,contentDetails",
                                   id=",".join(ids[n:n + 50])).execute().get("items", [])
    canais, cids = {}, list({v["snippet"]["channelId"] for v in videos})
    for n in range(0, len(cids), 50):
        youtube.gastar(ctx, "channels")
        for c in yt.channels().list(part="statistics", id=",".join(cids[n:n + 50])).execute().get("items", []):
            canais[c["id"]] = int(c["statistics"].get("subscriberCount", 0))
    saida, ref = [], datetime.now(timezone.utc)
    for v in videos:
        s, st = v["snippet"], v["statistics"]
        views = int(st.get("viewCount", 0))
        pub = datetime.fromisoformat(s["publishedAt"].replace("Z", "+00:00"))
        horas = max((ref - pub).total_seconds() / 3600, 1)
        ant = ctx.db.todos("SELECT views, em FROM radar_videos WHERE youtube_id=? ORDER BY em DESC LIMIT 1", (v["id"],))
        insc = canais.get(s["channelId"], 0)
        saida.append({"id": v["id"], "titulo": s["title"], "canal": s["channelTitle"],
                      "publicado": pub.isoformat(), "duracao_s": segundos(v["contentDetails"].get("duration")),
                      "idioma": s.get("defaultAudioLanguage") or s.get("defaultLanguage"), "views": views, "views_hora": round(views / horas, 1),
                      "janela": "24h" if horas <= 24 else "72h" if horas <= 72 else "7d",
                      "outlier": round(views / insc, 2) if insc else None,
                      "crescimento": views - ant[0]["views"] if ant else None,
                      "engajamento": round((int(st.get("likeCount", 0)) + int(st.get("commentCount", 0))) / views, 4) if views else 0})
        ctx.db.exe("INSERT OR REPLACE INTO radar_videos VALUES(?,?,?,?)", (v["id"], agora(), s["title"], views))
    return sorted(saida, key=lambda x: -x["views_hora"])


def publico(ctx, termos, busca=None, yt=None):
    """Quanta gente assiste a vídeos sobre isso: mediana dos longos mais vistos em 30 dias com o assunto no título."""
    yt = yt or youtube.consulta()
    youtube.gastar(ctx, "search", youtube.BUSCA)
    youtube.gastar(ctx, "videos")
    desde = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids = [i["id"]["videoId"] for i in yt.search().list(
        part="id", q=busca or termos[0], type="video", order="viewCount", maxResults=50, regionCode=ctx.cfg["canal"]["regiao"],
        videoDuration="medium",  # de 4 a 20 minutos, o formato do canal; sem isso, Shorts tomam a lista
        relevanceLanguage="pt", publishedAfter=desde).execute().get("items", [])]
    achados = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids)).execute().get("items", []) if ids else []
    pads, longos = [re.compile(padrao(t).pattern, re.I) for t in termos], []
    for v in achados:
        s = v["snippet"]
        lingua = s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "pt"
        dura = segundos(v["contentDetails"].get("duration"))
        # transmissão de horas é partida ou evento ao vivo, não vídeo sobre o assunto
        if lingua.startswith("pt") and 180 < dura <= 5400 and any(p.search(s["title"]) for p in pads):
            longos.append({"titulo": s["title"], "views": int(v["statistics"].get("viewCount", 0)), "url": f"https://youtu.be/{v['id']}", "canal": s.get("channelId", "")})
    if canais := list({v["canal"] for v in longos if v["canal"]})[:50]:  # a média do canal diz se o vídeo estourou ou se o canal já é grande
        youtube.gastar(ctx, "channels")
        medias = {c["id"]: round(int(c["statistics"].get("viewCount", 0)) / max(int(c["statistics"].get("videoCount", 0)), 1))
                  for c in yt.channels().list(part="statistics", id=",".join(canais)).execute().get("items", [])}
        longos = [{**v, "media_canal": medias.get(v["canal"], 0)} for v in longos]
    return {**resumo_publico(longos), "achados": longos}


def resumo_publico(videos):
    videos = sorted(videos, key=lambda v: -v["views"])
    return {"videos": len(videos), "mediana": round(median(v["views"] for v in videos)) if videos else 0, "exemplos": videos[:3]}


def executar(ctx, _=None):
    log = ctx.log("a01_radar")
    itens, contagem, falhas = noticias(ctx)
    for nome, erro in falhas.items():
        ctx.aviso(f"Radar: feed {nome} não respondeu ({erro})")
    try:
        videos, falta = videos_youtube(ctx), None
    except (FaltaCredencial, ErroModulo) as e:
        videos, falta = None, str(e)
        ctx.aviso(f"Radar sem YouTube: {e}")
    log.info("noticias=%s videos=%s falhas=%s", len(itens), len(videos or []), falhas)
    return {"em": agora(), "total_noticias": len(itens), "por_fonte": contagem, "falhas": falhas,
            "empresas": cruzar(itens, config.empresas()), "youtube": videos, "youtube_falta": falta}