"""Agente 11: Shorts verticais e texto de carrossel."""
from . import a08_editor


def telas(s, voz):
    """Três telas: o gancho só enquanto é falado, depois o título e o dado."""
    cartao = lambda texto: {**s["visual"], "tipo": "cartao", "titulo": texto, "texto": "", "unidade": "", "rotulos": [],
                            "series": [], "eventos": [], "fatos": [], "broll": ""}
    frases, lido = [], 0
    for f in voz["frases"]:
        frases.append({**f, "bloco": 0 if lido < len(s["gancho"]) - 1 else 1})
        lido += len(f["texto"]) + 1
    return [{"visuais": [cartao(s["gancho"])]}, {"visuais": [cartao(s["titulo"]), s["visual"]]}], {**voz, "frases": frases}


def executar(ctx, entrada):
    r, saida = entrada["roteiro"], []
    for n, (s, voz) in enumerate(zip(r["shorts"], entrada["voz"]["shorts"]), 1):
        blocos, voz = telas(s, voz)
        video = a08_editor.montar(ctx, f"short{n}", blocos, voz, entrada["combo"], entrada["dossie"], (1080, 1920))
        saida.append({**video, "titulo": s["titulo"], "duracao": voz["duracao"]})
    linhas = [f"# {entrada['titulo']['escolhido']}", "", f"**{r['tese']}**", ""]
    linhas += [f"{n}. **{b['titulo']}**: {b['mini_gancho']}" for n, b in enumerate(r["blocos"], 1)]
    linhas += ["", ctx.cfg["canal"]["aviso"]]
    (ctx.pasta / "carrossel.md").write_text("\n".join(linhas), encoding="utf-8")
    return {"shorts": saida, "carrossel": "carrossel.md"}