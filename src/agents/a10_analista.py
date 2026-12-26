"""Agente 10: mede 24h, 72h e 7 dias e grava aprendizados para o próximo ciclo."""
import json
from datetime import datetime, timezone
from statistics import mean, median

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
    linhas = db.todos("""SELECT v.pilar, v.gancho, v.molde, m.views, m.retencao, m.ctr FROM metricas m JOIN videos v ON v.id=m.video_id
                         WHERE m.coletado=(SELECT MAX(coletado) FROM metricas WHERE video_id=v.id)""")
    novos = []
    for dim in ("pilar", "gancho", "molde"):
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
    novos += aprender_combinacoes(db)
    for t in novos:
        db.exe("INSERT INTO aprendizados VALUES(?,?)", (agora(), t))
    return novos


def hipoteses(db):
    """Cada combinação publicada, a aposta que ela fez e o CTR que veio, contra a mediana do canal."""
    ls = db.todos("""SELECT c.video_id, c.letra, c.titulo, c.texto, c.gatilho, c.hipotese, m.ctr, m.janela FROM combinacoes c
                     LEFT JOIN metricas m ON m.video_id=c.video_id AND m.ctr IS NOT NULL
                       AND m.coletado=(SELECT MAX(coletado) FROM metricas WHERE video_id=c.video_id AND ctr IS NOT NULL)
                     WHERE c.publicada=1 ORDER BY c.video_id""")
    ctrs = [l["ctr"] for l in ls if l["ctr"] is not None]
    meio = median(ctrs) if len(ctrs) >= 3 else None
    for l in ls:
        l["veredito"] = ("sem CTR ainda" if l["ctr"] is None else "faltam vídeos para comparar" if not meio else
                         "confirmada" if l["ctr"] >= meio * 1.15 else "não confirmada" if l["ctr"] <= meio * .85 else "dentro da média")
    return ls


def aprender_combinacoes(db):
    """Que tipo de aposta de título e capa rende mais clique. Só fala com dois vídeos ou mais de cada tipo."""
    grupos = {}
    for l in hipoteses(db):
        if l["ctr"] is not None:
            grupos.setdefault(l["gatilho"], []).append(l["ctr"])
    medias = {k: mean(v) for k, v in grupos.items() if len(v) >= 2}
    if len(medias) < 2:
        return []
    melhor, pior = max(medias, key=medias.get), min(medias, key=medias.get)
    if medias[melhor] == medias[pior]:
        return []
    vezes = f"{medias[melhor] / medias[pior]:.1f} vezes".replace(".", ",") if medias[pior] else "acima"
    return [f"CTR por gatilho de título e capa: {melhor} foi melhor ({len(grupos[melhor])} vídeos), {vezes} o de {pior} ({len(grupos[pior])} vídeos)."]


def cenas_que_seguram(curva, plano, minimo=3):
    """Cruza a curva de retenção [(fração do vídeo, parcela assistindo)] com as cenas: quem perde menos público por segundo."""
    dur, cenas = plano["duracao"], plano["cenas"]
    pontos = sorted((f * dur, r) for f, r in curva)
    def em(t):
        antes = [p for p in pontos if p[0] <= t] or pontos[:1]
        depois = [p for p in pontos if p[0] > t] or pontos[-1:]
        (t0, r0), (t1, r1) = antes[-1], depois[0]
        return r0 if t1 <= t0 else r0 + (r1 - r0) * (t - t0) / (t1 - t0)
    grupos = {}
    for (ini, tipo, acao), fim in zip(cenas, [c[0] for c in cenas[1:]] + [dur]):
        if ini < 30 or fim <= ini:  # no começo todo vídeo perde gente, seja qual for a cena
            continue
        grupos.setdefault(f"{tipo} {acao}".strip(), []).append((em(fim) - em(ini)) / (fim - ini) * 6000)
    medias = {k: mean(v) for k, v in grupos.items() if len(v) >= minimo}
    if len(medias) < 3:
        return None
    ordem = sorted(medias, key=medias.get, reverse=True)
    n = min(3, len(ordem) // 2) or 1
    texto = lambda ks: ", ".join(f"{k} ({medias[k]:+.1f} ponto por minuto)" for k in ks)
    return f"Cenas que mais seguraram o público: {texto(ordem[:n])}. As que mais perderam: {texto(ordem[:-n - 1:-1])}."


def _curva(ctx, an, v):
    arq = ctx.pasta.parent / v["id"] / "05_cenas.json"
    if not arq.exists():
        return None
    r = an.reports().query(ids="channel==MINE", startDate=v["publicado"][:10], endDate=agora()[:10], metrics="audienceWatchRatio",
                           dimensions="elapsedVideoTimeRatio", filters=f"video=={v['youtube_id']}").execute()
    linhas = r.get("rows") or []
    return cenas_que_seguram(linhas, json.loads(arq.read_text(encoding="utf-8"))) if len(linhas) > 20 else None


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
        if janela == "7d":
            try:
                licao = _curva(ctx, an, v)
            except HttpError as e:
                licao = None
                ctx.aviso(f"Analista: curva de retenção de {v['titulo']} indisponível ({e.reason})")
            if licao:
                ctx.db.exe("INSERT INTO aprendizados VALUES(?,?)", (agora(), f"{v['titulo']}: {licao}"))
        medidos.append({"titulo": v["titulo"], "janela": janela, "views": base[0], "minutos": base[1], "retencao": base[2], "ctr": ctr})
    return {"medidos": medidos, "aprendizados": aprender(ctx.db) if medidos else ctx.db.aprendizados()}