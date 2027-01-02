"""Agente 11: Shorts verticais e texto de carrossel."""
from .. import animacao, anuncio, gates, som
from . import a08_editor


def executar(ctx, entrada):
    r, saida, ouvidas = entrada["roteiro"], [], som.anteriores(ctx.pasta)  # a trilha não repete a dos últimos 3 Shorts
    for n, (s, voz) in enumerate(zip(r["shorts"], entrada["voz"]["shorts"]), 1):
        com_produto = anuncio.cabe(ctx, s)
        video = a08_editor.montar(ctx, f"short{n}", [{"visuais": s["visuais"]}], voz, entrada["combo"], entrada["dossie"], (1080, 1920), produto=com_produto,
                                  formato=r.get("formato") or "prova", evitar=ouvidas[-3:])
        ouvidas.append(video["trilha"])
        capa = f"short{n}_capa.jpg"
        animacao.capa_vertical(ctx.pasta / capa, entrada["combo"]["paleta"], s.get("texto_capa", ""), s.get("destaque_capa", ""), str(ctx.pasta / video["fundo_capa"]))
        saida.append({**video, "capa": capa, "titulo": s["titulo"], "gancho": s["gancho"], "duracao": voz["duracao"],
                      **({"divisao": "metade"} if com_produto else {})})
    linhas = [f"# {entrada['titulo']['escolhido']}", "", f"**{r['tese']}**", ""]
    linhas += [f"{n}. **{b['titulo']}**: {b['mini_gancho']}" for n, b in enumerate(r["blocos"], 1)]
    if r["blocos"] or any(x.get("divisao") for x in saida) or any(gates.tema_financeiro(ctx.cfg, f"{s['titulo']} {s['gancho']} {s['narracao']}") for s in r["shorts"]):
        linhas += ["", ctx.cfg["canal"]["aviso"]]  # o do vídeo longo acompanha a descrição dele; nos Shorts, areia e dedo não são investimento
    (ctx.pasta / "carrossel.md").write_text("\n".join(linhas), encoding="utf-8")
    return {"shorts": saida, "carrossel": "carrossel.md"}