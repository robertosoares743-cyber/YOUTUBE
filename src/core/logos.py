"""Logos do Wikimedia Commons: só entram os de licença livre, com crédito registrado."""
import json
import re
import time
import unicodedata

import requests

from .config import RAIZ

PASTA = RAIZ / "data" / "logos"
EMPRESA = re.compile(r"empresa|companhia|rede d|banco|marca|varej|loja|grupo|fabricante|aplicativo|company|brand|bank|retail|airline|chain|corpora[çt]|app\b|rede social|social network|plataforma|platform|serviço|service|chatbot|software|intelig.ncia artificial|modelo de linguagem|language model", re.I)
LIVRES = re.compile(r"^(public domain|pd\b|cc0|cc[ -]by[ -]\d)", re.I)  # CC BY-SA fica fora: obrigaria a mesma licença no vídeo
CABECA = {"User-Agent": "video-asset-fetcher/1.0 (python-requests)"}


def _pedir(url, **p):
    for n in range(5):
        time.sleep(1)  # o Wikimedia pede poucas consultas por vez
        r = requests.get(url, params={**p, "format": "json", "formatversion": 2}, headers=CABECA, timeout=20)
        if r.status_code == 429:
            time.sleep(min(20, int(r.headers.get("Retry-After") or 5)))
            continue
        r.raise_for_status()
        d = r.json()
        erro = d["error"].get("code", "") if isinstance(d, dict) and "error" in d else ""
        if not erro:
            return d
        if not re.search("busy|maxlag|ratelimit|timeout", erro):
            break
        time.sleep(3 * (n + 1))  # servidor cheio: espera um pouco mais a cada vez
    r.raise_for_status()
    raise ValueError(erro)


def _normal(t):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode())


def _candidatos(nome):
    """Primeiro a logo oficial no Wikidata; depois, arquivos do Commons com o nome da marca."""
    commons = "https://commons.wikimedia.org/w/api.php"
    info = {"prop": "imageinfo", "iiprop": "url|extmetadata|mime", "iiurlwidth": 1200}
    achados = _pedir("https://www.wikidata.org/w/api.php", action="wbsearchentities", search=nome, language="pt", uselang="pt", limit=7)["search"]
    curto = len(_normal(nome)) < 6  # "Oi", "Vale", "Via": só vale o nome exato de empresa brasileira ou multinacional
    def serve(a):
        rotulo, desc = _normal(a.get("label", "")), a.get("description", "")
        if curto:
            return rotulo == _normal(nome) and EMPRESA.search(desc) and re.search("bra[sz]il|multina[ct]ional", desc, re.I)
        return _normal(nome) in rotulo and EMPRESA.search(desc)
    ids = [a["id"] for a in achados if serve(a)][:3]
    arquivos = []
    if ids:
        ents = _pedir("https://www.wikidata.org/w/api.php", action="wbgetentities", ids="|".join(ids), props="claims")["entities"]
        for i in ids:
            usos = sorted(ents[i].get("claims", {}).get("P154", []), key=lambda c: c["rank"] != "preferred")
            nomes = ["File:" + c["mainsnak"]["datavalue"]["value"] for c in usos if "datavalue" in c["mainsnak"]]
            arquivos += sorted(nomes, key=lambda x: not re.search("logo|wordmark", x, re.I))  # nome escrito antes do símbolo sozinho
    if arquivos:
        pags = {p["title"].replace("_", " "): p for p in _pedir(commons, action="query", titles="|".join(arquivos[:5]), **info).get("query", {}).get("pages", [])}
        yield from (pags[a] for a in arquivos[:5] if a in pags)
    if curto:
        return
    r = _pedir(commons, action="query", generator="search", gsrsearch=f'{nome} logo', gsrnamespace=6, gsrlimit=15, **info)
    for p in sorted(r.get("query", {}).get("pages", []), key=lambda p: p["index"]):
        if _normal(nome) in _normal(p["title"]) and "logo" in p["title"].lower():
            yield p


def buscar(ctx, nome):
    """Devolve {"arquivo", crédito...} ou None; o vídeo então escreve o nome da marca."""
    chave = _normal(nome)
    ficha, png = PASTA / f"{chave}.json", PASTA / f"{chave}.png"
    if ficha.exists() and (dados := json.loads(ficha.read_text(encoding="utf-8"))) is not None:
        return {**dados, "arquivo": str(png)}
    try:
        for p in _candidatos(nome):
            i = (p.get("imageinfo") or [{}])[0]
            meta = i.get("extmetadata", {})
            licenca = meta.get("LicenseShortName", {}).get("value", "")
            if not LIVRES.match(licenca) or i.get("mime") not in ("image/svg+xml", "image/png"):
                continue
            r = requests.get(i.get("thumburl") or i["url"], headers=CABECA, timeout=30)
            r.raise_for_status()
            PASTA.mkdir(parents=True, exist_ok=True)
            png.write_bytes(r.content)
            autor = re.sub(r"<[^>]+>|\s+", " ", meta.get("Artist", {}).get("value", "")).strip()[:80]
            dados = {"obra": f"Logo {nome}", "autor": autor or "Wikimedia Commons", "url": i["descriptionurl"], "licenca": licenca}
            ficha.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
            return {**dados, "arquivo": str(png)}
        ctx.log("logos").info("sem logo de licença livre: %s", nome)
    except (requests.RequestException, KeyError, ValueError) as e:
        ctx.log("logos").warning("logo de %s não obtida: %s", nome, f"{type(e).__name__} {e}"[:120])
    return None
