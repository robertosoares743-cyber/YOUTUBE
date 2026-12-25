from datetime import datetime

from .core import custos


def escrever(ctx, d, fim):
    pasta = ctx.raiz / "reports"
    pasta.mkdir(exist_ok=True)
    arq = pasta / f"{datetime.now():%Y-%m-%d}.md"
    modo = "simulação, sem publicar" if ctx.dry_run else "publicação automática"
    l = [f"## Execução {ctx.video_id} ({modo})", "", f"**Resultado:** {fim['status']}"]
    if fim["motivo"]:
        l.append(f"**Motivo:** {fim['motivo']}")
    if "01_radar" in d:
        r = d["01_radar"]
        yt = "não consultado" if r["youtube"] is None else f"{len(r['youtube'])} vídeos"
        l += ["", f"**Radar:** {r['total_noticias']} notícias, {len(r['empresas'])} empresas citadas, YouTube {yt}."]
    if "03_estrategia" in d:
        e = d["03_estrategia"]
        p = e["escolhida"]
        l += ["", "### Pautas", "", "| Nota | Empresa | Pilar | Por quê |", "|---|---|---|---|"]
        l += [f"| {x['nota']} | {x['empresa']} | {x['pilar']} | {x['justificativa']} |" for x in e["top10"]]
        l += ["", f"**Escolhida:** {p['empresa']}, pilar {p['pilar']} ({p['pilar_nome']})", ""]
        l += [f"- [{t}]({u})" for t, u in zip(p["manchetes"], p["links"])]
    if "05_roteiro" in d:
        l += ["", f"**Tese:** {d['05_roteiro']['tese']}"]
    if "04_dossie" in d:
        dos = d["04_dossie"]
        l += ["", f"### Fontes ({len(dos['fatos'])} fatos confirmados, {len(dos['descartados'])} descartados)", ""]
        l += [f"- {u}" for u in dict.fromkeys(f["url"] for f in dos["fatos"])]
    if "06_titulo" in d:
        t = d["06_titulo"]
        l += ["", f"**Título:** {t['escolhido']}", f"**Thumbnail:** {t['texto_thumbnail']} ({t['destaque_thumbnail'] or 'sem número'})"]
    if "03_combo" in d:
        l += ["", "**Molde:** " + ", ".join(f"{k}: {v}" for k, v in d["03_combo"].items())]
    if "10_gates" in d:
        l += ["", "### Checagens", ""]
        l += [f"- {k}: {'aprovado' if not v else 'REPROVADO: ' + '; '.join(v)}" for k, v in d["10_gates"].items()]
    pub = d.get("11_publicacao")
    if pub and not pub["simulado"]:
        l += ["", f"**Vídeo:** {pub['link']} ({pub['privacidade']}, processamento: {pub['processamento']})"]
        if pub["agendado_para"]:
            l.append(f"**Agendado para:** {pub['agendado_para']}")
        l += [f"- Short: {s['link']}" for s in pub["shorts"]]
    else:
        l += ["", "**Vídeo:** não foi publicado nesta execução."]
    l += ["", f"**Custo:** US$ {custos.total_video(ctx.db, ctx.video_id):.2f} neste vídeo, "
          f"US$ {custos.total_mes(ctx.db):.2f} no mês (teto US$ {ctx.cfg['custos']['teto_mensal_usd']})"]
    if ctx.avisos:
        l += ["", "### Avisos", ""] + [f"- {a}" for a in ctx.avisos]
    apr = ctx.db.aprendizados(5)
    l += ["", "### Aprendizados", ""] + ([f"- {a}" for a in apr] or ["- Ainda não há métricas."]) + ["", ""]
    novo = not arq.exists()
    with open(arq, "a", encoding="utf-8") as f:
        f.write((f"# Relatório de {datetime.now():%d/%m/%Y}\n\n" if novo else "") + "\n".join(l))
    return arq