"""Registro por peça: conta, formato, duração, verificação do YouTube e métricas de tudo o que foi ao ar (AUDITORIA_CORRECOES.md, itens 1 e 12)."""
import json
import re
import statistics
from datetime import datetime, timedelta, timezone

import yaml

ETAPAS = (("apoio dos fãs (compras e clubes)", 500), ("anúncios", 1000))  # inscritos pedidos em cada etapa do Programa de Parcerias
ABERTURA_S = {"Short": 3, "longo": 30}   # segundos em que a abertura é medida
VIRADA_S = 6   # no Short, aos 3 s quase todo mundo ainda está (92% a 99% nas dez curvas lidas); é aos 6 s que a virada segura ou perde
META_VIRADA = (65, 75)   # abaixo da primeira a virada falhou; da segunda em diante é bom. Provisório, de 10 peças
META_ABERTURA = {"longo": 65}  # % que ainda assiste nesse ponto (meta do INTRO_3D.md)
FICOU_BOM = 41   # % de quem viu a peça aparecer e não passou reto
MEDIR_DESDE = 50   # visualizações: com menos que isso a curva do YouTube não diz nada
SP = timezone(timedelta(hours=-3))


def tema(titulo):
    """Tema da peça pelo título. GTA usa imagem oficial da Rockstar e sai sem anúncio: é o tema sem receita."""
    t = titulo.lower()
    if re.search(r"\bgta\b|rockstar|vice city", t):
        return "GTA VI"
    if re.search(r"claude|chatgpt|gemini|\bia\b|intelig[êe]ncia artificial", t):
        return "IA"
    return "negócios e tecnologia"


def duracao_s(iso):
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def _envios(yt, lista):
    ids, pagina = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=lista, maxResults=50, pageToken=pagina).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        pagina = r.get("nextPageToken")
        if not pagina:
            return list(dict.fromkeys(ids))


def _videos(yt, ids):
    for k in range(0, len(ids), 50):
        yield from yt.videos().list(part="snippet,status,contentDetails,statistics", id=",".join(ids[k:k + 50])).execute()["items"]


def peca(v, conta, medido=None):
    s, st, n = v["snippet"], v["status"], v.get("statistics", {})
    dur = duracao_s(v["contentDetails"]["duration"])
    views, m = int(n.get("viewCount", 0)), medido or {}
    return {"id": v["id"], "conta": conta, "titulo": re.sub(r" #Shorts$", "", s["title"]), "publicado": s["publishedAt"],
            "formato": "Short" if dur <= 180 and "#Shorts" in s["title"] else "longo", "duracao_s": dur, "tema": tema(s["title"]),
            "verificacao": "ok" if st["uploadStatus"] == "processed" and st["privacyStatus"] == "public" and not st.get("rejectionReason")
            else f"{st['uploadStatus']}/{st['privacyStatus']}/{st.get('rejectionReason', '')}".rstrip("/"),
            "capa_propria": "maxres" in s["thumbnails"], "views": views, "curtidas": int(n.get("likeCount", 0)), "comentarios": int(n.get("commentCount", 0)),
            "retencao": m.get("retencao"), "inscritos": m.get("inscritos"), "views_medidas": m.get("views")}


def abertura(an, p, fim):
    """O que a abertura segurou (INTRO_3D.md): "ficou" é quanto de quem viu o vídeo aparecer não passou reto; "na_abertura", quanto ainda assistia aos 3 s do Short ou aos 30 s do longo;
    "na_virada", aos 6 s do Short. A curva do YouTube passa de 100% no começo (quem volta conta de novo): por isso tudo é medido contra o primeiro ponto dela."""
    ler = lambda **k: an.reports().query(ids="channel==MINE", startDate="2026-01-01", endDate=fim, filters=f"video=={p['id']}", **k).execute().get("rows") or []
    geral, marco = ler(metrics="views,engagedViews"), ABERTURA_S[p["formato"]]
    curva = sorted(ler(metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio"))
    base = curva[0][1] if curva else 0
    no = lambda s: next((round(100 * v / base, 1) for t, v in curva if t * p["duracao_s"] >= s), None) if base else None
    return {"ficou": round(100 * geral[0][1] / geral[0][0], 1) if geral and geral[0][0] else None, "na_abertura": no(marco), "na_virada": no(VIRADA_S) if p["formato"] == "Short" else None}


def coletar(yt, an, conta, outras=None, hoje=None):
    """Lê o canal do login e, das outras contas, só os dados públicos dos vídeos registrados no repositório."""
    c = yt.channels().list(part="snippet,statistics,status,contentDetails", mine=True).execute()["items"][0]
    ids = _envios(yt, c["contentDetails"]["relatedPlaylists"]["uploads"])
    medido, ate = {}, None
    if an and ids:
        fim = (hoje or datetime.now(SP)).date().isoformat()
        r = an.reports().query(ids="channel==MINE", startDate="2026-01-01", endDate=fim, dimensions="video", maxResults=200, sort="-views",
                               metrics="views,averageViewPercentage,subscribersGained", filters="video==" + ",".join(ids[:200])).execute()
        medido = {l[0]: {"views": l[1], "retencao": round(l[2], 1), "inscritos": l[3]} for l in r.get("rows") or []}
        d = an.reports().query(ids="channel==MINE", startDate="2026-01-01", endDate=fim, dimensions="day", metrics="views").execute().get("rows") or []
        ate = d[-1][0] if d else None
    pecas = [peca(v, conta, medido.get(v["id"])) for v in _videos(yt, ids)]
    for p in pecas:
        if an and (p["views_medidas"] or 0) >= MEDIR_DESDE:
            p.update(abertura(an, p, fim))
    for nome, vids in (outras or {}).items():
        pecas += [peca(v, nome) for v in _videos(yt, vids)]
    return {"canal": {"conta": conta, "inscritos": int(c["statistics"]["subscriberCount"]), "views": int(c["statistics"]["viewCount"]),
                      "monetizado": bool(c["status"].get("isChannelMonetizationEnabled"))},
            "medido_ate": ate, "pecas": sorted(pecas, key=lambda p: p["publicado"], reverse=True)}


def resumo(pecas):
    """Por conta e formato, e a proporção do tema sem receita. A retenção é a média das peças já medidas pelo YouTube."""
    linhas = []
    for conta in dict.fromkeys(p["conta"] for p in pecas):
        for chave, rotulo in (("formato", None), ("tema", None)):
            for g in dict.fromkeys(p[chave] for p in pecas if p["conta"] == conta):
                x = [p for p in pecas if p["conta"] == conta and p[chave] == g]
                med = [p for p in x if p["retencao"] is not None]
                vm, ins = sum(p["views_medidas"] for p in med), sum(p["inscritos"] for p in med)
                linhas.append({"conta": conta, "grupo": g, "pecas": len(x), "views": sum(p["views"] for p in x),
                               "retencao": round(sum(p["retencao"] for p in med) / len(med), 1) if med else None,
                               "inscritos_100": round(ins / vm * 100, 2) if vm else None, "medidas": len(med)})
    return linhas


def da_fila(raiz, lista):
    """Põe em cada Short a família e o motivo que a fila deu a ele: `tema` chama toda curiosidade de "negócios e tecnologia" e não ensina o que funciona."""
    arq = raiz / "fila_shorts.yaml"
    itens = (yaml.safe_load(arq.read_text(encoding="utf-8")) or {}).get("itens") or [] if arq.exists() else []
    fila = {i["video"]: i for i in itens if i.get("video")}
    for p in lista:
        if i := fila.get(p["id"]):
            p.update(familia=i.get("familia"), motivo=(i.get("desejo") or {}).get("motivo"))
    return lista


def por_familia(lista, agora=None):
    """Shorts da fila por família e por motivo: quantos, mediana de visualizações e média dos 6 s. Só com mais de 48 horas no ar: vídeo de ontem não se compara com o de hoje."""
    limite, linhas = (agora or datetime.now(SP)) - timedelta(hours=48), []
    x = [p for p in lista if p["formato"] == "Short" and p.get("familia") and datetime.fromisoformat(p["publicado"].replace("Z", "+00:00")) <= limite]
    for chave in ("familia", "motivo"):
        for g in dict.fromkeys(p[chave] for p in x if p.get(chave)):
            y = [p for p in x if p.get(chave) == g]
            ab = [p["na_virada"] for p in y if p.get("na_virada") is not None]
            linhas.append({"grupo": f"{chave.replace('familia', 'família')}: {g}", "pecas": len(y), "mediana": int(statistics.median(p["views"] for p in y)),
                           "na_virada": round(sum(ab) / len(ab), 1) if ab else None})
    return linhas


def _n(x, sufixo=""):
    return "sem dado" if x is None else f"{x:,}".replace(",", ".") + sufixo if isinstance(x, int) else f"{x}".replace(".", ",") + sufixo


def texto(d, quando):
    c, pecas = d["canal"], d["pecas"]
    minhas = [p for p in pecas if p["conta"] == c["conta"]]
    gta = sum(p["tema"] == "GTA VI" for p in minhas)
    l = ["# Registro por peça e métricas", "",
         f"Gerado por `python main.py registro` em {quando}. Contagem de visualizações, curtidas e comentários: ao vivo, pela API do YouTube.",
         f"Retenção e inscritos por peça: relatório do YouTube, que chega com dois a três dias de atraso (dados até {d['medido_ate'] or 'nenhum dia'}).",
         "CTR da capa: a API não entrega; copie do YouTube Studio para `data/metricas_manuais.csv`.", "",
         "## Canal", "", f"- **{c['conta']}:** {_n(c['inscritos'])} inscritos, {_n(c['views'])} visualizações, {len(minhas)} peças no ar. "
         f"Programa de Parcerias: {'dentro' if c['monetizado'] else 'fora'}."]
    l += [f"- Faltam {_n(max(0, n - c['inscritos']))} inscritos para a etapa de {nome} ({n})." for nome, n in ETAPAS]
    l += [f"- Tema sem receita (GTA VI, sem anúncio por usar imagem oficial da Rockstar): {gta} de {len(minhas)} peças "
          f"({gta / len(minhas):.0%}). Tema que pode ter anúncio: {len(minhas) - gta}." if minhas else "- Nenhuma peça no ar.", "",
          "## Por conta, formato e tema", "", "| Conta | Grupo | Peças | Visualizações | Retenção média | Inscritos por 100 views | Peças medidas |", "|---|---|---|---|---|---|---|"]
    l += [f"| {r['conta']} | {r['grupo']} | {r['pecas']} | {_n(r['views'])} | {_n(r['retencao'], '%')} | {_n(r['inscritos_100'])} | {r['medidas']} |" for r in resumo(pecas)]
    if grupos := por_familia(minhas):
        l += ["", "## Shorts por família e motivo", "", "Só peças da fila com mais de 48 horas no ar.", "", "| Grupo | Peças | Mediana de visualizações | Aos 6 s |", "|---|---|---|---|"]
        l += [f"| {g['grupo']} | {g['pecas']} | {_n(g['mediana'])} | {_n(g['na_virada'], '%')} |" for g in grupos]
    for f, campo, s, meta in (("Short", "na_virada", VIRADA_S, f"abaixo de {META_VIRADA[0]}% a virada falhou, {META_VIRADA[1]}% ou mais é bom (faixas provisórias, de 10 peças)"),
                              ("longo", "na_abertura", ABERTURA_S["longo"], f"a meta é {META_ABERTURA['longo']}%")):
        x = [p[campo] for p in minhas if p["formato"] == f and p.get(campo) is not None]
        if x:
            l.append(f"\nAbertura ({f}): em média {_n(round(sum(x) / len(x), 1), '%')} ainda assistem aos {s} s, em {len(x)} peças medidas; {meta}.")
    l += ["", "## Peças", "", f"'Ficou': de quem viu a peça aparecer, quantos não passaram reto; {FICOU_BOM}% é bom. 'Na abertura': quantos ainda assistem aos 3 s (Short) ou 30 s (longo). 'Aos 6 s': quantos passaram da virada do Short. Só com {MEDIR_DESDE} visualizações ou mais.", "", "| Publicado | Conta | Formato | Duração | Tema | Verificação do YouTube | Capa própria | Visualizações | Curtidas | Comentários | Retenção | Ficou | Na abertura | Aos 6 s | Inscritos | Título | Link |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for p in pecas:
        dia = datetime.fromisoformat(p["publicado"].replace("Z", "+00:00")).astimezone(SP).strftime("%d/%m/%Y %Hh%M")
        dur = f"{p['duracao_s'] // 60}min{p['duracao_s'] % 60:02d}" if p["duracao_s"] >= 60 else f"{p['duracao_s']}s"
        l.append(f"| {dia} | {p['conta']} | {p['formato']} | {dur} | {p['tema']} | {p['verificacao']} | {'sim' if p['capa_propria'] else 'não'} | {_n(p['views'])} | "
                 f"{p['curtidas']} | {p['comentarios']} | {_n(p['retencao'], '%')} | {_n(p.get('ficou'), '%')} | {_n(p.get('na_abertura'), '%')} | {_n(p.get('na_virada'), '%')} | {_n(p['inscritos'])} | {p['titulo'].replace('|', '/')} | https://youtu.be/{p['id']} |")
    return "\n".join(l) + "\n"


def de_outras_contas(raiz, nomes):
    """Vídeos das outras contas citados no repositório, pela marca 'no <nome da conta>' na linha do registro."""
    achados = {}
    for arq in ("GTA_VI_10_CONTEUDOS.md", "BANCO_30_DIAS.md"):
        for linha in (raiz / arq).read_text(encoding="utf-8").splitlines():
            for nome in nomes:
                if f"no {nome}" in linha:
                    achados.setdefault(nome, []).extend(re.findall(r"youtu\.be/([\w-]{11})", linha))
    return {k: list(dict.fromkeys(v)) for k, v in achados.items()}


def pecas(raiz):
    """As peças no ar de todas as contas, como o último registro gravou. Sem registro, lista vazia."""
    arq = raiz / "REGISTRO_PECAS.json"
    return json.loads(arq.read_text(encoding="utf-8"))["pecas"] if arq.exists() else []


def hoje(lista, conta, formato, dia):
    """Quantas peças desse formato a conta já publicou no dia (data de Brasília, AAAA-MM-DD)."""
    return sum(p["conta"] == conta and p["formato"] == formato and
               datetime.fromisoformat(p["publicado"].replace("Z", "+00:00")).astimezone(SP).date().isoformat() == dia for p in lista)


def gravar(raiz, d, quando=None):
    quando = quando or datetime.now(SP).strftime("%d/%m/%Y, %Hh%M")
    da_fila(raiz, d["pecas"])
    (raiz / "REGISTRO_PECAS.md").write_text(texto(d, quando), encoding="utf-8", newline="\n")
    (raiz / "REGISTRO_PECAS.json").write_text(json.dumps({"gerado": quando, **d}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return raiz / "REGISTRO_PECAS.md"
