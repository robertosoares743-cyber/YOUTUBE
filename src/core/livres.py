"""Vídeo real de licença livre (Wikimedia Commons), guardado em data/livres/ (fora do Git) com a ficha de cada um.

No roteiro: "broll": "livre:servidores@12" começa no segundo 12 do arquivo data/livres/servidores.mp4.
data/livres/fichas.json: {nome: {obra, autor, licenca, url}}. Sem ficha completa e licença comercial, não entra. O som nunca é usado.
"""
import json

from .erros import ErroModulo

ACEITAS = ("CC0", "CC BY", "Public domain", "Domínio público")


def fichas(raiz):
    arq = raiz / "data" / "livres" / "fichas.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}


def buscar(ctx, nome):
    base, _, desde = nome.partition("@")
    arq, f = ctx.raiz / "data" / "livres" / f"{base}.mp4", fichas(ctx.raiz).get(base) or {}
    if not arq.exists() or not all(f.get(k) for k in ("obra", "autor", "licenca", "url")):
        raise ErroModulo(f"falta o vídeo livre {base} ou a ficha dele em data/livres")
    if not f["licenca"].startswith(ACEITAS) or any(x in f["licenca"].upper() for x in ("-NC", "-ND")):
        raise ErroModulo(f"a licença de {base} ({f['licenca']}) não permite vídeo com anúncio")
    return {"arquivo": str(arq), **{k: f[k] for k in ("autor", "licenca", "url")}, "obra": f"Imagem de apoio, {f['legenda']}" if f.get("legenda") else f["obra"],
            "desde": float(desde or 0), "imagem": f"livre:{nome}"}
