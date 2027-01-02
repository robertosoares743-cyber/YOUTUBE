"""Filtro de tema: só vira peça o que dá vontade de ver (PAUTA_DESEJO.md e ESTUDO_TOP50.md, aprovado pelo Matheus em 30/12/2026).

Dos 50 vídeos mais vistos que o Muse estudou, nenhum era utilidade pública. No nosso canal, "o que muda no Pix" fez 227 visualizações e "o dinheiro de GTA", 1.200.
"""
import re

from .intro import numero_absurdo

MOTIVOS = {"misterio": "algo que ninguém explicou, com documento na tela", "segredo": "o que está escondido numa coisa que todo mundo usa ou vê",
           "historia": "aconteceu de verdade e parece mentira", "numero": "um número que não cabe na cabeça", "perigo": "o que acontece se der errado",
           "dilema": "duas saídas, e a pessoa escolhe", "e_se": "uma suposição levada até o fim, com conta"}
UTILIDADE = re.compile(r"sal[áa]rio m[íi]nimo|\bferiad|\bimposto|\bIR\b|\bINSS\b|\bFGTS\b|\bIPVA\b|\bIPTU\b|calend[áa]rio d|\bprazo\b|\blei\b|\bdecreto|\bregra nova|\bnovas regras|o que muda|\btaxa d|\breajuste|\bcomo (?:pedir|sacar|declarar|consultar|solicitar)|"
                       r"\bbenef[íi]cio|\bconcurso|\bprevis[ãa]o do tempo|\bhor[áa]rio d", re.I)
PERGUNTA_BOBA = re.compile(r"\bqual (?:[ée] )?(?:a )?sua? (?:cor|comida|time|preferid)|\bvoc[êe] (?:prefere|gosta)\b", re.I)


def conferir(titulo, gancho, desejo):
    """Uma peça: o motivo declarado aparece mesmo no título ou no gancho."""
    d, dito, e = desejo or {}, f"{titulo} {gancho}", []
    if d.get("motivo") not in MOTIVOS or len(str(d.get("para", "")).split()) < 5:
        return [f"'{titulo[:50]}': diga em 'desejo' o motivo ({', '.join(MOTIVOS)}) e, em 'para', por que alguém pararia o dedo"]
    if PERGUNTA_BOBA.search(dito):
        e.append(f"'{titulo[:50]}': pergunta boba não é pauta")
    if d["motivo"] == "numero" and not numero_absurdo(dito):
        e.append(f"'{titulo[:50]}': o motivo é número e não há número grande no título nem no gancho")
    if d["motivo"] in ("dilema", "e_se") and "?" not in dito:
        e.append(f"'{titulo[:50]}': dilema e 'e se' são perguntas: falta a interrogação")
    if UTILIDADE.search(titulo) and not (d["motivo"] in ("numero", "misterio", "historia", "e_se") and numero_absurdo(dito)):
        e.append(f"'{titulo[:50]}': isto é utilidade pública; vire um número absurdo ou troque de tema")
    return e


def pecas(r):
    """Todos os Shorts e, quando houver, a embalagem do vídeo longo."""
    e = [x for s in r["shorts"] for x in conferir(s["titulo"], s["gancho"], s.get("desejo"))]
    if r["blocos"]:
        em = r.get("embalagem") or {}
        e += conferir(em.get("titulo", ""), r["gancho"], em.get("desejo"))
    return e


VIRADAS = (("nega", re.compile(r"^n[ãa]o\b", re.I)), ("mas", re.compile(r"^mas\b", re.I)))


def viradas_iguais(itens, seguidos=4):
    """O quarto Short seguido que vira do mesmo jeito ("Não é...", "Mas..."): cada um é bom sozinho, em série vira fórmula.
    itens: na ordem da fila. Só cobra de quem ainda é proposta: peça produzida ou no ar não volta atrás."""
    e, antes, n = [], None, 0
    for i in itens:
        f = next((nome for nome, rx in VIRADAS if rx.search((i.get("virada") or "").strip())), None)
        n = n + 1 if f and f == antes else 1
        antes = f
        if f and n >= seguidos and i.get("situacao", "proposta") == "proposta":
            e.append(f"'{i['titulo'][:50]}': {n}º Short seguido que vira com '{i['virada'].split()[0]}': mude a virada")
    return e


def fila(itens, dinheiro_max=1, por_dia=3):
    """A fila de Shorts antes de produzir. itens: [{dia, titulo, gancho, desejo, dinheiro, fontes, publico}]."""
    e, dias = [], {}
    for i in itens:
        e += conferir(i["titulo"], i["gancho"], i.get("desejo"))
        dias.setdefault(str(i["dia"]), []).append(i)
        if len({f.split("/")[2] for f in i.get("fontes", [])}) < 2:
            e.append(f"'{i['titulo'][:50]}': precisa de duas fontes de sites diferentes")
        if not i.get("publico"):
            e.append(f"'{i['titulo'][:50]}': falta o público medido do tema")
        if i.get("dinheiro") and not numero_absurdo(f"{i['titulo']} {i['gancho']}"):
            e.append(f"'{i['titulo'][:50]}': Short de dinheiro só entra com número absurdo")
    for dia, x in dias.items():
        if len(x) > por_dia:
            e.append(f"dia {dia}: {len(x)} Shorts; o ritmo é {por_dia}")
        if (n := sum(bool(i.get("dinheiro")) for i in x)) > dinheiro_max:
            e.append(f"dia {dia}: {n} Shorts de dinheiro; o limite é {dinheiro_max}")
        ms = [i["desejo"]["motivo"] for i in x if i.get("desejo")]
        if len(ms) == por_dia and len(set(ms)) == 1:
            e.append(f"dia {dia}: os {por_dia} Shorts têm o mesmo motivo; varie")
    tits = [i["titulo"].lower() for i in itens]
    return e + viradas_iguais(itens) + [f"'{t}' está duas vezes na fila" for t in dict.fromkeys(tits) if tits.count(t) > 1]
