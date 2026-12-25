"""Reconstrói a memória do canal a partir do próprio YouTube.

Na nuvem cada execução começa numa máquina nova. Sem isto, perder o banco faria o sistema repetir empresas."""
from datetime import datetime
from zoneinfo import ZoneInfo

from . import youtube
from .config import empresas
from .erros import ErroModulo


def _paginas(recurso, **args):
    pedido = recurso.list(**args)
    while pedido:
        r = pedido.execute()
        yield from r.get("items", [])
        pedido = recurso.list_next(pedido, r)


def sincronizar(ctx, pilares, yt=None):
    """Grava no banco os vídeos deste sistema que já estão no canal e ainda não são conhecidos."""
    from googleapiclient.errors import HttpError
    try:
        yt = yt or youtube.canal()
        canais = yt.channels().list(part="contentDetails", mine=True).execute().get("items", [])
        if not canais:
            raise ErroModulo("A conta conectada não tem canal no YouTube")
        envios = canais[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        try:
            ids = [i["contentDetails"]["videoId"] for i in
                   _paginas(yt.playlistItems(), part="contentDetails", playlistId=envios, maxResults=50)]
        except HttpError as e:
            if e.resp.status != 404:  # canal sem nenhum envio ainda não tem a lista
                raise
            ids = []
        conhecidos = {v["youtube_id"] for v in ctx.db.enviados()}
        sumidos = sorted(conhecidos - set(ids))
        for n in range(0, len(sumidos), 50):  # vídeo apagado no canal deixa de contar como publicado
            lote = sumidos[n:n + 50]
            vivos = {v["id"] for v in yt.videos().list(part="id", id=",".join(lote)).execute().get("items", [])}
            for v in ctx.db.enviados():
                if v["youtube_id"] in set(lote) - vivos:
                    ctx.db.salvar_video(v["id"], youtube_id=None, status="excluído do canal")
        novos, faltam = 0, [i for i in ids if i not in conhecidos]
        for n in range(0, len(faltam), 50):
            for v in yt.videos().list(part="snippet,status", id=",".join(faltam[n:n + 50])).execute().get("items", []):
                novos += _guardar(ctx, v, pilares)
        return novos
    except HttpError as e:
        raise ErroModulo(f"Não foi possível ler o canal no YouTube: {e.reason}") from e


def _guardar(ctx, v, pilares):
    s, st = v["snippet"], v["status"]
    if ctx.cfg["canal"]["aviso"] not in s["description"] or "#Shorts" in s["title"]:
        return 0  # não é um vídeo longo feito por este sistema
    tags = s.get("tags", [])
    empresa = next((e["nome"] for e in empresas() if e["nome"] in tags), None)
    pilar = next((k for k, nome in pilares.items() if nome in tags), None)
    quando = datetime.fromisoformat(st.get("publishAt") or s["publishedAt"]).astimezone(ZoneInfo(ctx.cfg["canal"]["fuso"]))
    ctx.db.salvar_video(v["id"], youtube_id=v["id"], titulo=s["title"], empresa=empresa, pilar=pilar,
                        publicado=quando.isoformat(), criado=s["publishedAt"], status=st["privacyStatus"])
    return 1
