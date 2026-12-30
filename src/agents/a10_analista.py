"""Agente 10: mede 24h, 72h e 7 dias e grava aprendizados para o próximo ciclo."""
import csv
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


def desempenho(db, dim):
    """Retenção média por pilar, gancho ou molde. Só compara grupo com dois vídeos ou mais; com um grupo só, não há comparação."""
    grupos = {}
    for l in db.todos(f"""SELECT v.{dim} g, m.retencao r FROM metricas m JOIN videos v ON v.id=m.video_id WHERE v.{dim} IS NOT NULL AND m.retencao IS NOT NULL
                          AND m.coletado=(SELECT MAX(coletado) FROM metricas WHERE video_id=v.id AND retencao IS NOT NULL)"""):
        grupos.setdefault(l["g"], []).append(l["r"])
    medias = {k: mean(v) for k, v in grupos.items() if len(v) >= 2}
    return medias if len(medias) > 1 else {}


def manuais(ctx):
    """Números copiados do YouTube Studio para data/metricas_manuais.csv: completam o que a API não entrega, como o CTR. Campo vazio não apaga nada."""
    arq, n = ctx.raiz / "data" / "metricas_manuais.csv", 0
    if not arq.exists():
        return 0
    ids = {v["youtube_id"]: v["id"] for v in ctx.db.enviados()}
    with open(arq, encoding="utf-8-sig", newline="") as f:
        for i, l in enumerate(csv.DictReader(f, delimiter=";"), 2):
            try:
                vid, janela = ids[(l["youtube_id"] or "").strip()], l["janela"].strip()
                assert janela in JANELAS
                x = [float(l[k].strip().rstrip("%").replace(",", ".")) if (l.get(k) or "").strip() else None for k in ("views", "minutos", "retencao", "ctr")]
                assert all(v is None or v >= 0 for v in x) and all(v is None or v <= 100 for v in x[3:])
            except (KeyError, ValueError, AssertionError, AttributeError):
                ctx.aviso(f"Analista: linha {i} de metricas_manuais.csv ignorada: vídeo desconhecido, janela fora de 24h, 72h e 7d ou número inválido")
                continue
            ctx.db.exe("""INSERT INTO metricas VALUES(?,?,?,?,?,?,?) ON CONFLICT(video_id, janela) DO UPDATE SET views=COALESCE(excluded.views, views),
                          minutos=COALESCE(excluded.minutos, minutos), retencao=COALESCE(excluded.retencao, retencao), ctr=COALESCE(excluded.ctr, ctr)""",
                       (vid, janela, agora(), *x))
            n += 1
    return n


def _origens(ctx, consultar, v, janela):
    """De onde veio o público e, na busca do YouTube, o que as pessoas digitaram."""
    linhas = consultar(v, "views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views")
    for origem, views, minutos in linhas:
        ctx.db.exe("INSERT OR REPLACE INTO origens VALUES(?,?,?,?,?)", (v["id"], janela, origem, views, minutos))
    termos = consultar(v, "views", dimensions="insightTrafficSourceDetail", sort="-views", maxResults=25,
                       filtro=";insightTrafficSourceType==YT_SEARCH") if any(l[0] == "YT_SEARCH" for l in linhas) else []
    for termo, views in termos:
        ctx.db.exe("INSERT OR REPLACE INTO buscas VALUES(?,?,?,?)", (v["id"], janela, termo, views))
    return {l[0]: l[1] for l in linhas}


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
    novos += aprender_combinacoes(db) + destaques(db)
    for t in novos:
        db.exe("INSERT INTO aprendizados VALUES(?,?)", (agora(), t))
    return novos


def destaques(db, vezes=3, minimo=100):
    """Vídeo com 3 vezes a mediana do canal vira molde dos próximos (MILHOES.md). Abaixo de 100 visualizações é acaso, não destaque."""
    ls = db.todos("""SELECT v.id, v.titulo, v.pilar, v.gancho, v.molde, m.views FROM metricas m JOIN videos v ON v.id=m.video_id
                      WHERE m.views IS NOT NULL AND m.coletado=(SELECT MAX(coletado) FROM metricas WHERE video_id=v.id AND views IS NOT NULL)""")
    saida = []
    for l in ls:
        outros = [x["views"] for x in ls if x["id"] != l["id"]]
        if len(outros) >= 3 and l["views"] >= max(minimo, vezes * median(outros)):
            saida.append(f"Destaque: '{l['titulo']}' fez {l['views']} visualizações, {vezes} vezes ou mais a mediana do canal ({median(outros):.0f}). "
                         f"Use de molde: pilar {l['pilar']}, gancho {l['gancho']}, molde {l['molde']}, com outro assunto.")
    return saida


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
    r = _medir(ctx)
    n = manuais(ctx)  # depois da API, para completar sem ser sobrescrito
    return {**r, "manuais": n, "aprendizados": aprender(ctx.db) if r["medidos"] or n else ctx.db.aprendizados()}


def _medir(ctx):
    fila = pendentes(ctx.db)
    if not fila:
        return {"medidos": []}
    try:
        an = youtube.analytics()
    except FaltaCredencial as e:
        ctx.aviso(f"Analista: {e}")
        return {"medidos": [], "falta": str(e)}
    from googleapiclient.errors import HttpError
    medidos = []

    def consultar(v, metricas, filtro="", **mais):
        r = an.reports().query(ids="channel==MINE", startDate=v["publicado"][:10], endDate=agora()[:10],
                               metrics=metricas, filters=f"video=={v['youtube_id']}{filtro}", **mais).execute()
        return r.get("rows") or ([] if mais else [None])

    for v, janela in fila:
        try:
            base = consultar(v, "views,estimatedMinutesWatched,averageViewPercentage")[0]
        except HttpError as e:
            ctx.aviso(f"Analista: métricas de {v['titulo']} indisponíveis ({e.reason})")
            continue
        if not base:
            ctx.aviso(f"Analista: o YouTube ainda não liberou dados de {v['titulo']}")
            continue
        try:
            linha = consultar(v, "videoThumbnailImpressions,videoThumbnailImpressionsClickRate")[0]
            ctr = linha[1] if linha else None
        except HttpError:
            ctr = None
        if ctr is None:
            ctx.aviso("CTR ainda indisponível na API; confira no YouTube Studio")
        ctx.db.exe("INSERT OR REPLACE INTO metricas VALUES(?,?,?,?,?,?,?)", (v["id"], janela, agora(), base[0], base[1], base[2], ctr))
        try:
            origem = _origens(ctx, consultar, v, janela)
        except HttpError as e:
            origem = {}
            ctx.aviso(f"Analista: origem do público de {v['titulo']} indisponível ({e.reason})")
        if janela == "7d":
            try:
                licao = _curva(ctx, an, v)
            except HttpError as e:
                licao = None
                ctx.aviso(f"Analista: curva de retenção de {v['titulo']} indisponível ({e.reason})")
            if licao:
                ctx.db.exe("INSERT INTO aprendizados VALUES(?,?)", (agora(), f"{v['titulo']}: {licao}"))
        medidos.append({"titulo": v["titulo"], "janela": janela, "views": base[0], "minutos": base[1], "retencao": base[2], "ctr": ctr, "origens": origem})
    return {"medidos": medidos}