"""Fotos reais de licença livre no Wikimedia Commons, com autor, licença e link registrados.

A maior parte vem da coleção do Unsplash guardada lá (CC0). O índice de títulos fica em src/fotos_indice.txt.gz,
porque o buscador do Commons falha em horário cheio; categorias e nomes de arquivo completam o que o índice não tem.
"""
import base64
import gzip
import hashlib
import io
import json
import re
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw

from . import llm
from .config import RAIZ
from .erros import ErroModulo
from .logos import CABECA, LIVRES, _normal, _pedir

PASTA = RAIZ / "data" / "fotos"
INDICE = Path(__file__).resolve().parents[1] / "fotos_indice.txt.gz"
API = "https://commons.wikimedia.org/w/api.php"
INFO = {"prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1920, "iiextmetadatafilter": "LicenseShortName|Artist|DateTimeOriginal"}
VAZIAS = {"de", "da", "do", "the", "of", "in", "a", "e", "and", "com", "with", "em", "on", "at"}
VETO = re.compile(r"\b(protest|trump|election|president|minister|senator|army|navy|soldier|military|war|nude|naked|bikini|child|children|kids?|baby|girl|boy|"
                  r"funeral|police|weapon|gun|drawing|painting|engraving|map|logo|diagram|screenshot|poster|stamp|18\d\d|19\d\d)\b", re.I)
OPCOES = 4  # candidatas por assunto na prancha


def curto(t, n):
    """Encurta sem partir palavra nem terminar em preposição: o texto vai para o crédito na descrição."""
    if len(t) <= n:
        return t
    return re.sub(r"(\s+(d[aeo]s?|em|n[ao]s?|e|a|o|of|in|the|and))+$", "", t[:n + 1].rsplit(" ", 1)[0], flags=re.I)


def _limpo(t):
    return curto(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t or "")).strip(), 60)


def _raiz(p):
    return re.sub(r"(ies|es|s)$", "", _normal(p))


def _bate(termo, titulo):
    """Parte das palavras do pedido que aparece no título, no singular ou no plural."""
    alvo = [_raiz(p) for p in termo.split() if p.lower() not in VAZIAS]
    tem = {_raiz(p) for p in re.findall(r"\w+", titulo)}
    return sum(p in tem for p in alvo) / max(len(alvo), 1)


@lru_cache(1)
def _titulos():
    return gzip.decompress(INDICE.read_bytes()).decode("utf-8").splitlines() if INDICE.exists() else []


def _ficha(p, extra=""):
    i = (p.get("imageinfo") or [{}])[0]
    m = i.get("extmetadata", {})
    ano = re.search(r"\b(1[89]\d\d|20\d\d)\b", _limpo(m.get("DateTimeOriginal", {}).get("value")))
    return {"titulo": p["title"][5:], "extra": extra, "licenca": m.get("LicenseShortName", {}).get("value", ""), "autor": _limpo(m.get("Artist", {}).get("value")),
            "url": f"https://commons.wikimedia.org/?curid={p.get('pageid')}", "baixar": i.get("thumburl") or i.get("url"), "w": i.get("width", 0), "h": i.get("height", 0),
            "mime": i.get("mime"), "ano": int(ano[1]) if ano else 0}


def _do_indice(termo):
    achados = [t for t in _titulos() if _bate(termo, t) == 1 and not VETO.search(t)]
    achados.sort(key=lambda t: (len(t), t))  # título curto costuma ter um assunto só
    for k in range(0, min(len(achados), 24), 12):
        d = _pedir(API, action="query", titles="|".join("File:" + t for t in achados[k:k + 12]), **INFO)
        for p in d.get("query", {}).get("pages", []):
            yield _ficha(p)


def _categoria(termo):
    """Categoria com esse nome: a relação com o assunto já foi conferida por gente."""
    for cat in [c for c in _pedir(API, action="opensearch", search=termo, namespace=14, limit=4)[1] if _bate(termo, c) >= .6][:2]:
        d = _pedir(API, action="query", generator="categorymembers", gcmtitle=cat, gcmtype="file", gcmlimit=50, **INFO)
        for p in d.get("query", {}).get("pages", []):
            yield _ficha(p, cat)


def _por_nome(termo):
    """Arquivos cujo nome começa pelo assunto: bom para prédio, órgão e lugar, e funciona com o buscador fora do ar."""
    d = _pedir(API, action="query", generator="allimages", gaiprefix=termo[:1].upper() + termo[1:], gailimit=30, **INFO)
    for p in d.get("query", {}).get("pages", []):
        yield _ficha(p)


def _serve(f):
    return (LIVRES.match(f["licenca"]) and f["mime"] in ("image/jpeg", "image/png") and f["w"] >= 1600 and f["h"] >= 900 and f["w"] / f["h"] < 2.6
            and not 0 < f["ano"] < 2005 and not VETO.search(f["titulo"]))


def _caminho(termo):
    return PASTA / f"{hashlib.sha1(termo.lower().strip().encode()).hexdigest()[:16]}.json"


def candidatas(ctx, termo):
    ficha = _caminho(termo)
    if ficha.exists():
        return json.loads(ficha.read_text(encoding="utf-8"))
    lista = []
    for fonte in (_do_indice, _categoria, _por_nome):
        if len(lista) >= OPCOES:
            break
        try:
            lista += [f for f in fonte(termo) if _serve(f)]
        except (requests.RequestException, ValueError, KeyError) as e:
            ctx.log("fotos").warning("%s %s: %s", fonte.__name__, termo, type(e).__name__)
    if lista:
        PASTA.mkdir(parents=True, exist_ok=True)
        ficha.write_text(json.dumps(lista[:12], ensure_ascii=False), encoding="utf-8")
    return lista[:12]


def _baixar(url):
    for _ in range(4):
        time.sleep(1)  # sem cadastro, o acervo aceita poucas chamadas seguidas
        r = requests.get(url, headers=CABECA, timeout=40)
        espera = int(r.headers.get("Retry-After") or 10)
        if r.status_code != 429 or espera > 30:  # pediu pausa longa: não insiste, o vídeo usa a próxima foto
            break
        time.sleep(espera)
    r.raise_for_status()
    return r.content


def _arquivo(ctx, f):
    """Baixa e guarda a foto; devolve None se for preto e branco ou se o acervo recusar."""
    jpg = PASTA / f"{hashlib.sha1(f['url'].encode()).hexdigest()[:16]}.jpg"
    if not jpg.exists():
        try:
            im = Image.open(io.BytesIO(_baixar(f["baixar"]))).convert("RGB")
        except (requests.RequestException, OSError) as e:
            ctx.log("fotos").warning("baixar %s: %s", f["titulo"], type(e).__name__)
            return None
        im.save(jpg, quality=90)
    with Image.open(jpg) as im:
        cor = np.asarray(im.convert("HSV").resize((64, 64)))[..., 1].mean()
    return str(jpg) if cor > 14 else None


def prancha(ctx, termos, destino=None):
    """Folha com as candidatas de cada termo, numeradas, para escolher de uma vez."""
    f = Image.new("RGB", (240 + OPCOES * 324, len(termos) * 186), "#101418")
    d = ImageDraw.Draw(f)
    for n, t in enumerate(termos):
        d.text((8, n * 186 + 80), t[:38], fill="white")
        for k, c in enumerate(candidatas(ctx, t)[:OPCOES]):
            arq = _arquivo(ctx, c)
            if arq:
                with Image.open(arq) as im:
                    im.thumbnail((318, 180))
                    f.paste(im, (240 + k * 324, n * 186 + 3))
            d.text((246 + k * 324, n * 186 + 8), str(k + 1), fill="yellow", stroke_width=2, stroke_fill="black")
    if destino:
        f.save(destino)
    return f


def ordenar(termo, ordem):
    """Guarda a escolha: números da prancha, do melhor ao pior; o que ficou de fora não é usado."""
    ficha = _caminho(termo)
    lista = json.loads(ficha.read_text(encoding="utf-8"))
    if not lista or lista[0].get("escolhida"):
        return  # a numeração da prancha só vale uma vez
    ficha.write_text(json.dumps([{**lista[i - 1], "escolhida": True} for i in ordem if 0 < i <= len(lista)], ensure_ascii=False), encoding="utf-8")


ESCOLHA = llm.obj(escolhas=llm.lista(llm.obj(termo=llm.TXT, ordem=llm.lista({"type": "integer"}))))
CURADOR = """Você escolhe fotos para um canal sério sobre empresas e tecnologia. Cada linha da prancha traz um assunto e até 4 fotos numeradas.
Para cada assunto, devolva os números das que servem, da melhor para a pior. Serve a foto atual, nítida, colorida, que mostra o assunto sem precisar
de explicação. Deixe de fora: antiga, política, religiosa, criança, pessoa em destaque olhando para a câmera, marca de outra empresa em evidência,
texto grande em outra língua, assunto errado. Se nenhuma servir, devolva a lista vazia."""


def curar(ctx, termos):
    """O Claude olha as candidatas antes de qualquer foto entrar no vídeo."""
    novos = [t for t in dict.fromkeys(termos) if (c := candidatas(ctx, t)) and not c[0].get("escolhida")]
    for k in range(0, len(novos), 8):
        grupo, buf = novos[k:k + 8], io.BytesIO()
        prancha(ctx, grupo).save(buf, "JPEG", quality=85)
        r = llm.gerar_json(ctx, CURADOR, [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}},
                                          {"type": "text", "text": "Assuntos, de cima para baixo:\n" + "\n".join(grupo)}], ESCOLHA, rotulo="fotos")
        for e in r["escolhas"]:
            if e["termo"] in grupo:
                ordenar(e["termo"], e["ordem"])


def deitada(arq):
    with Image.open(arq) as im:
        return im.width >= im.height


def buscar(ctx, termo, usadas=(), so_deitada=False):
    """Devolve {"arquivo", crédito...} da melhor foto ainda não usada no vídeo, ou None."""
    lista = candidatas(ctx, termo) if termo else []
    if lista and not lista[0].get("escolhida"):  # o nome do arquivo engana: "Nvidia" já trouxe um carro
        raise ErroModulo(f"ninguém olhou ainda as fotos de '{termo}': rode python main.py fotos --termos \"{termo}\", veja a prancha e escolha")
    for f in lista:
        if f["url"] in usadas:
            continue
        arq = _arquivo(ctx, f)
        if arq and (not so_deitada or deitada(arq)):
            nome = curto(re.sub(r"\s*\(.*?\)|\.\w+$", "", f["titulo"]).replace('"', "'"), 60)
            return {"arquivo": arq, "obra": f"Foto \"{nome}\"", "autor": f["autor"] or "autor não informado", "licenca": f["licenca"], "url": f["url"]}
    return None
