"""Agente 16: busca. Escolhe o termo que o público procura e confere se título, descrição, capítulos e tags respondem a ele.

Mede com o que o Radar e o espião já leram do YouTube, sem gastar cota. Termo sem vídeo medido sai marcado, nunca com número suposto."""
import re
import unicodedata
from statistics import median

VAZIAS = set("a o as os um uma de da do das dos em no na nos nas e ou para por com que como qual quais seu sua ao mais menos the of in to vs x versus".split())


def palavras(texto):
    """Palavras que contam na busca, sem acento; GTA VI e GTA 6 são a mesma procura, assim como easter egg e segredo."""
    limpo = "".join(c for c in unicodedata.normalize("NFKD", texto.lower()) if not unicodedata.combining(c))
    t = re.sub(r"\beaster eggs?\b", "segredos", re.sub(r"\bgta vi\b", "gta 6", re.sub(r"[^\w ]", " ", limpo)))
    return [w for w in t.split() if w not in VAZIAS]


def cobre(termo, texto, faltar=0):
    """O texto traz as palavras do termo? Aceita plural e variação de fim de palavra."""
    alvo, tem = palavras(termo), set(palavras(texto))
    falta = [w for w in alvo if not any(w == x or len(w) > 4 and x.startswith(w[:-1]) for x in tem)]
    return bool(alvo) and len(falta) <= faltar


def procurados(db, n=20):
    """Termos que já trouxeram público ao canal pela busca do YouTube, segundo o YouTube Analytics."""
    return db.todos("""SELECT termo, SUM(v) views FROM (SELECT termo, video_id, MAX(views) v FROM buscas GROUP BY termo, video_id)
                       GROUP BY termo ORDER BY views DESC, termo LIMIT ?""", (n,))


def historico(db):
    ls = procurados(db, 10)
    return "; ".join(f"{l['termo']} ({l['views']} visualizações)" for l in ls) or "ainda nada"


def medir(db, termos):
    """Para cada termo: quantos vídeos já lidos tratam dele, a mediana de visualizações e o que ele já trouxe ao canal."""
    titulos = db.todos("""SELECT titulo, MAX(views) views FROM (SELECT youtube_id, titulo, views FROM radar_videos UNION ALL
                          SELECT youtube_id, titulo, views FROM espiao_videos) GROUP BY youtube_id""")
    proprios, saida = procurados(db, 500), []
    for t in termos:
        vs = [v["views"] for v in titulos if cobre(t, v["titulo"])]
        meu = sum(p["views"] for p in proprios if cobre(t, p["termo"]))
        porque = ([f"trouxe {meu} visualizações ao canal pela busca"] if meu else []) + ([f"{len(vs)} vídeo(s) medidos com o termo no título, mediana de {round(median(vs))} visualizações"] if vs else [])
        saida.append({"termo": t, "videos": len(vs), "mediana": round(median(vs)) if vs else None, "no_canal": meu, "medido": bool(vs or meu),
                      "justificativa": "; ".join(porque) or "não verificado: nenhum vídeo medido com este termo"})
    return saida


def analisar(db, titulo, roteiro, capitulos=()):
    """Busca principal e secundárias do vídeo, as que ele não responde e o que falta alinhar."""
    fala = " ".join([roteiro["gancho"], *(f"{b['titulo']} {b['narracao']}" for b in roteiro["blocos"])])
    termos = list({" ".join(palavras(t)): t for t in reversed([*titulo.get("tags", []), *roteiro["historia"]["termos"]]) if palavras(t)}.values())[::-1]
    dentro = [t for t in termos if cobre(t, fala + " " + titulo["escolhido"])]
    medidos = medir(db, dentro)
    # vale mais o termo que já trouxe gente; depois, o que diz mais do que o nome do assunto, está no título e tem vídeo medido
    nome = {w for a in roteiro["historia"]["termos"] for w in palavras(a)}
    generico = lambda t: len([w for w in palavras(t) if not w.isdigit() or len(w) == 4]) < 2 or set(palavras(t)) <= nome
    ordem = sorted(medidos, key=lambda m: (-m["no_canal"], generico(m["termo"]), not cobre(m["termo"], titulo["escolhido"]), m["videos"] < 2, -(m["mediana"] or 0)))
    principal, ajustes = ordem[0] if ordem else None, []
    if principal:
        t = principal["termo"]
        if not cobre(t, titulo["escolhido"]):
            ajustes.append(f"o título não traz a busca principal: {t}")
        if not cobre(t, (titulo.get("abertura_descricao") or roteiro["tese"])[:120]):
            ajustes.append(f"o começo da descrição não traz a busca principal: {t}")
        if capitulos and not any(cobre(t, c, max(len(palavras(t)) - 1, 0)) for c in capitulos):
            ajustes.append(f"nenhum capítulo cita a busca principal: {t}")
    else:
        ajustes.append("nenhuma tag é respondida pelo vídeo")
    return {"principal": principal, "secundarios": ordem[1:], "nao_respondidos": [t for t in termos if t not in dentro],
            "tags": [m["termo"] for m in ordem], "ajustes": ajustes}


def executar(ctx, titulo, roteiro):
    r = analisar(ctx.db, titulo, roteiro, [b["titulo"] for b in roteiro["blocos"]])
    for a in r["ajustes"]:
        ctx.aviso(f"Busca: {a}")
    if r["principal"]:
        ctx.log("a16_busca").info("principal=%s (%s)", r["principal"]["termo"], r["principal"]["justificativa"])
    ctx.salvar("06_busca", r)
    return r
