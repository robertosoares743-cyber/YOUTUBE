"""Agente 9: metadados e envio pela API oficial. Só declara publicado o que a API confirmar."""
import re
from datetime import datetime, timedelta, timezone

from ..core import youtube
from ..core.db import agora
from ..core.erros import ErroModulo
from .a03_estrategista import PILARES, calendario


def _marca(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def metadados(ctx, entrada):
    r, p, canal = entrada["roteiro"], entrada["pauta"], ctx.cfg["canal"]
    usados = {i for b in r["blocos"] for i in b["fatos"]} | {i for b in r["blocos"] for v in b["visuais"] for i in v["fatos"]}
    fontes = list(dict.fromkeys(f"{f['fonte']}: {f['url']}" for f in entrada["dossie"]["fatos"] if f["id"] in usados))
    caps = [f"{_marca(c['t'])} {c['titulo']}" for c in entrada["edicao"]["capitulos"]]
    cred = [f"{c['autor']} (Pexels): {c['url']}" for c in entrada["edicao"]["creditos"]]
    tag = lambda t: "#" + re.sub(r"\W", "", t.title())
    fim = ["", canal["aviso"], "Narração e imagens produzidas com auxílio de inteligência artificial.",
           "", f"{tag(p['empresa'])} {tag(p['setor'])} #negocios"]
    corpo = [r["tese"], "", "Capítulos", *caps, "", "Fontes"]
    texto = lambda n: "\n".join(corpo + fontes[:n] + (["", "Créditos", *cred] if cred else []) + fim)
    n = len(fontes)
    while len(texto(n).encode("utf-8")) > 4900 and n:
        n -= 1
    falado = " ".join(b["narracao"] for b in r["blocos"]).lower()
    citados = [x for x in p["rivais"] if x.lower() in falado]  # tag só do que o vídeo trata
    tags = [p["empresa"], p["setor"], PILARES[p["pilar"]], *citados, "negócios", "empresas brasileiras",
            "documentário de negócios", canal["nome"]]
    return {"titulo": entrada["titulo"]["escolhido"][:100], "descricao": re.sub(r"[<>]", "", texto(n)),
            "tags": list(dict.fromkeys(tags)), "fontes_omitidas": len(fontes) - n}


def privacidade(ctx, enviados):
    pub = ctx.cfg["publicacao"]
    if not pub["auto_publish"]:
        return {"privacyStatus": "private"}, None
    if enviados < pub["nao_listados_iniciais"]:
        return {"privacyStatus": "unlisted"}, None
    ocupadas = {v["publicado"] for v in ctx.db.enviados()}
    vaga = next(v for v in calendario(ctx.cfg, 20) if v not in ocupadas)
    return {"privacyStatus": "private", "publishAt": vaga}, vaga


def _enviar(yt, arquivo, titulo, descricao, tags, status):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    pedido = yt.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": titulo, "description": descricao, "tags": tags, "categoryId": "27",
                          "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"}, "status": status},
        media_body=MediaFileUpload(str(arquivo), chunksize=16 * 1024 * 1024, resumable=True))
    try:
        r = None
        while r is None:
            _, r = pedido.next_chunk(num_retries=4)
    except HttpError as e:
        raise ErroModulo(f"YouTube recusou o envio de {arquivo.name}: {e.reason}") from e
    return r["id"]


def _playlist(yt, nome):
    req = yt.playlists().list(part="snippet", mine=True, maxResults=50)
    while req:
        r = req.execute()
        for i in r.get("items", []):
            if i["snippet"]["title"] == nome:
                return i["id"]
        req = yt.playlists().list_next(req, r)
    return yt.playlists().insert(part="snippet,status", body={
        "snippet": {"title": nome}, "status": {"privacyStatus": "public"}}).execute()["id"]


def executar(ctx, entrada):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    meta = entrada["metadados"]
    linha = ctx.db.todos("SELECT youtube_id FROM videos WHERE id=?", (ctx.video_id,))
    vid = linha[0]["youtube_id"] if linha else None
    anteriores = len([v for v in ctx.db.enviados() if v["id"] != ctx.video_id])
    status, vaga = privacidade(ctx, anteriores)
    fixo = {"selfDeclaredMadeForKids": False, "containsSyntheticMedia": ctx.cfg["publicacao"]["marcar_sintetico"]}
    yt = youtube.canal()
    if not vid:
        vid = _enviar(yt, ctx.pasta / "longo.mp4", meta["titulo"], meta["descricao"], meta["tags"], {**status, **fixo})
        ctx.db.salvar_video(ctx.video_id, youtube_id=vid, publicado=vaga or agora(), status="enviado")
    pendente = []
    passos = {
        "thumbnail": lambda: yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(ctx.pasta / "thumbnail.png"))).execute(),
        "legendas": lambda: yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "pt-BR", "name": "Português"}},
                                                 media_body=MediaFileUpload(str(ctx.pasta / "longo.srt"), mimetype="application/octet-stream")).execute(),
        "playlist": lambda: yt.playlistItems().insert(part="snippet", body={"snippet": {
            "playlistId": _playlist(yt, PILARES[entrada["pauta"]["pilar"]]),
            "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute(),
    }
    for nome, passo in passos.items():
        try:
            passo()
        except HttpError as e:
            pendente.append(f"{nome}: {e.reason}")
            ctx.aviso(f"Publicador: {nome} não foi aplicado ({e.reason})")
    shorts = ctx.ler("09_shorts") or []
    for n, s in enumerate(entrada["shorts"], 1):
        if any(x["n"] == n for x in shorts):
            continue
        st = dict(status)
        if vaga:
            st["publishAt"] = (datetime.fromisoformat(vaga) + timedelta(days=n)).astimezone(timezone.utc).isoformat()
        sid = _enviar(yt, ctx.pasta / s["arquivo"], f"{s['titulo'][:90]} #Shorts",
                      f"Vídeo completo: https://youtu.be/{vid}\n\n{ctx.cfg['canal']['aviso']}", meta["tags"], {**st, **fixo})
        shorts.append({"n": n, "id": sid, "link": f"https://youtu.be/{sid}"})
        ctx.salvar("09_shorts", shorts)
    itens = yt.videos().list(part="status", id=vid).execute().get("items", [])
    if not itens:
        raise ErroModulo(f"Envio não confirmado: o YouTube não encontrou o vídeo {vid}")
    st = itens[0]["status"]
    return {"simulado": False, "youtube_id": vid, "link": f"https://youtu.be/{vid}", "privacidade": st["privacyStatus"],
            "processamento": st["uploadStatus"], "agendado_para": vaga, "shorts": shorts, "pendente": pendente}