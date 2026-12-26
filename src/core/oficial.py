"""Imagem oficial que a própria empresa oferece para baixar (página de imprensa ou de mídia), guardada em data/oficial/<pacote>/.

No roteiro: "broll": "oficial:gta6/jogo/ol0520" ou "oficial:gta6/jogo/ol0520@3.5" (começa no segundo 3,5 do trecho).
Cada pacote tem origem.json com obra, autor, editora (nome em mostrar.jogos) e url. O som nunca é usado.
"""
import json

from .erros import ErroModulo

LICENCA = "material oficial, trecho comentado"


def buscar(ctx, nome):
    caminho, _, desde = nome.partition("@")
    pacote = caminho.split("/")[0]
    raiz = ctx.raiz / "data" / "oficial"
    origem = raiz / pacote / "origem.json"
    arq = next((p for ext in (".mp4", ".jpg", ".png") if (p := raiz / f"{caminho}{ext}").exists()), None)
    if not arq or not origem.exists():
        raise ErroModulo(f"falta a imagem oficial {caminho} em data/oficial")
    o = json.loads(origem.read_text(encoding="utf-8"))
    return {"arquivo": str(arq), "obra": o["obra"], "autor": o["autor"], "editora": o["editora"], "licenca": LICENCA, "url": o["url"],
            "desde": float(desde or 0), "imagem": nome}
