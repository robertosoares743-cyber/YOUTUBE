"""Agente 10: mede 24h, 72h e 7 dias e grava aprendizados para o próximo ciclo."""
from datetime import datetime, timezone
from statistics import mean

from ..core import youtube
from ..core.db import agora
from ..core.erros import FaltaCredencial

JANELAS = {"24h": 24, "72h": 72, "7d": 168}


def pendentes(db, ref=None):
    ref, saida = ref or datetime.now(timezone.utc), []
    for v in db.enviados():
        horas = (ref - datetime.fromisoformat(v["publicado"])).total_seconds() / 3600
        feitas = {m["janela"] for m in db.todos("SELECT janela FROM metricas WHERE video_id=?", (v["id"],))}
        vencidas = [j for j, h in JANELAS.items() if horas >= h and j not in feitas]
        if vencidas:
            saida.append((v, vencidas[-1]))
    return saida


def aprender(db):
    linhas = db.todos("""SELECT v.pilar, v.gancho, m.views, m.retencao, m.ctr FROM metricas m JOIN videos v ON v.id=m.video_id
                         WHERE m.coletado=(SELECT MAX(coletado) FROM metricas WHERE video_id=v.id)""")
    novos = []
    for dim in ("pilar", "gancho"):
        grupos = {}
        for l in linhas:
            if l[dim]:
                grupos.setdefault(l[dim], []).append(l)
        if len(grupos) < 2:
            continue
        medias = {k: mean(x["retencao"] or 0 for x in g) for k, g in grupos.items()}
        melhor, pior = max(medias, key=medias.get), min(medias, key=medias.get)
        novos.append(f"Retenção média por {dim}: {melhor} foi melhor ({medias[melhor]:.0f}%, {len(grupos[melhor])} vídeo(s)) "
                     f"e {pior} foi pior ({medias[pior]:.0f}%, {len(grupos[pior])} vídeo(s)).")
    for t in novos:
        db.exe("INSERT INTO aprendizados VALUES(?,?)", (agora(), t))
    return novos


def executar(ctx, _=None):
    fila = pendentes(ctx.db)
    if not fila:
        return {"medidos": [], "aprendizados": ctx.db.aprendizados()}
    try:
        an = youtube.analytics()
    except FaltaCredencial as e:
        ctx.aviso(f"Analista: {e}")
        return {"medidos": [], "aprendizados": ctx.db.aprendizados(), "falta": str(e)}
    from googleapiclient.errors import HttpError
    medidos = []

    def consultar(v, metricas):
        r = an.reports().query(ids="channel==MINE", startDate=v["publicado"][:10], endDate=agora()[:10],
                               metrics=metricas, filters=f"video=={v['youtube_id']}").execute()
        return (r.get("rows") or [None])[0]

    for v, janela in fila:
        try:
            base = consultar(v, "views,estimatedMinutesWatched,averageViewPercentage")
        except HttpError as e:
            ctx.aviso(f"Analista: métricas de {v['titulo']} indisponíveis ({e.reason})")
            continue
        if not base:
            ctx.aviso(f"Analista: o YouTube ainda não liberou dados de {v['titulo']}")
            continue
        try:
            linha = consultar(v, "videoThumbnailImpressions,videoThumbnailImpressionsClickRate")
            ctr = linha[1] if linha else None
        except HttpError:
            ctr = None
        if ctr is None:
            ctx.aviso("CTR ainda indisponível na API; confira no YouTube Studio")
        ctx.db.exe("INSERT OR REPLACE INTO metricas VALUES(?,?,?,?,?,?,?)", (v["id"], janela, agora(), base[0], base[1], base[2], ctr))
        medidos.append({"titulo": v["titulo"], "janela": janela, "views": base[0], "minutos": base[1], "retencao": base[2], "ctr": ctr})
    return {"medidos": medidos, "aprendizados": aprender(ctx.db) if medidos else ctx.db.aprendizados()}