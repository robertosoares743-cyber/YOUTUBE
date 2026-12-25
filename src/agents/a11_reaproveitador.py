"""Agente 11: Shorts verticais e texto de carrossel."""
from . import a08_editor


def executar(ctx, entrada):
    r, saida = entrada["roteiro"], []
    for n, (s, voz) in enumerate(zip(r["shorts"], entrada["voz"]["shorts"]), 1):
        video = a08_editor.montar(ctx, f"short{n}", [{"visuais": s["visuais"]}], voz, entrada["combo"], entrada["dossie"], (1080, 1920))
        saida.append({**video, "titulo": s["titulo"], "gancho": s["gancho"], "duracao": voz["duracao"]})
    linhas = [f"# {entrada['titulo']['escolhido']}", "", f"**{r['tese']}**", ""]
    linhas += [f"{n}. **{b['titulo']}**: {b['mini_gancho']}" for n, b in enumerate(r["blocos"], 1)]
    linhas += ["", ctx.cfg["canal"]["aviso"]]
    (ctx.pasta / "carrossel.md").write_text("\n".join(linhas), encoding="utf-8")
    return {"shorts": saida, "carrossel": "carrossel.md"}