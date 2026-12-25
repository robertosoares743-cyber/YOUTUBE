"""Agente 6: títulos e thumbnail própria, sem logos nem imagens de terceiros."""
from .. import visual
from ..core import llm

ESQUEMA = llm.obj(titulos=llm.lista(llm.TXT), escolhido=llm.TXT, motivo=llm.TXT, texto_thumbnail=llm.TXT,
                  destaque_thumbnail=llm.TXT)
SISTEMA = """Crie títulos de YouTube em português brasileiro para documentários de negócios.
Curiosidade honesta: o vídeo precisa entregar o que o título promete. Até 70 caracteres.
"texto_thumbnail" tem no máximo 4 palavras e não repete o título. "destaque_thumbnail" é um número
curto que aparece no roteiro (ex.: "R$ 20 bi"), ou vazio."""


def executar(ctx, entrada):
    r = entrada["roteiro"]
    pronto = ctx.ler("06_titulo")
    if not pronto:
        eng = entrada["engenharia"]
        pronto = llm.gerar_json(
            ctx, SISTEMA,
            f"Empresa: {entrada['pauta']['empresa']}\nTese: {r['tese']}\nGancho: {r['gancho']}\n"
            f"Padrões estatísticos do nicho: {eng}\nEscreva 10 títulos e escolha 1.",
            ESQUEMA, rotulo="a06_titulo")
        if pronto["escolhido"] not in pronto["titulos"]:
            pronto["titulos"].append(pronto["escolhido"])
    series = [v["series"][0]["valores"] for b in r["blocos"] for v in b["visuais"] if v["series"]]
    longa = max(map(len, series), default=0)
    serie = next((x for x in reversed(series) if len(x) == longa), [])
    visual.thumbnail(ctx.pasta / "thumbnail.png", entrada["combo"]["paleta"],
                     pronto["texto_thumbnail"], pronto["destaque_thumbnail"], serie,
                     layout=len(ctx.db.enviados()) % 2)
    return pronto