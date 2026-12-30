"""Agente 11: Shorts verticais e texto de carrossel."""
from .. import animacao, anuncio
from . import a08_editor


def executar(ctx, entrada):
    r, saida = entrada["roteiro"], []
    for n, (s, voz) in enumerate(zip(r["shorts"], entrada["voz"]["shorts"]), 1):
        com_produto = anuncio.cabe(ctx, s)
        video = a08_editor.montar(ctx, f"short{n}", [{"visuais": s["visuais"]}], voz, entrada["combo"], entrada["dossie"], (1080, 1920), produto=com_produto)
        capa = f"short{n}_capa.jpg"
        animacao.capa_vertical(ctx.pasta / capa, entrada["combo"]["paleta"], s.get("texto_capa", ""), s.get("destaque_capa", ""), str(ctx.pasta / video["fundo_capa"]))
        saida.append({**video, "capa": capa, "titulo": s["titulo"], "gancho": s["gancho"], "duracao": voz["duracao"],
                      **({"divisao": "metade"} if com_produto else {})})
    linhas = [f"# {entrada['titulo']['escolhido']}", "", f"**{r['tese']}**", ""]
    linhas += [f"{n}. **{b['titulo']}**: {b['mini_gancho']}" for n, b in enumerate(r["blocos"], 1)]
    linhas += ["", ctx.cfg["canal"]["aviso"]]
    (ctx.pasta / "carrossel.md").write_text("\n".join(linhas), encoding="utf-8")
    return {"shorts": saida, "carrossel": "carrossel.md"}