import json
from datetime import datetime

from .core import custos, youtube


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
        l += ["", "### Pautas", "", "| Nota | Assunto | Pilar | Por quê |", "|---|---|---|---|"]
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
        for c in t.get("combinacoes", []):
            marca = " (escolhida)" if c["letra"] == t["escolhida"] else ""
            l.append(f"- {c['letra']}{marca}: {c['titulo']} | {c['texto_thumbnail']} {c['destaque_thumbnail']} | {c['gatilho']}: {c['hipotese']}")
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


def _n(x, casas=0):
    """Número no jeito brasileiro."""
    return "-" if x is None else f"{x:,.{casas}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def _vezes(x):
    return f"{_n(x, 1)}x"


NOMES = {"ia": "Inteligência artificial", "jogos": "Jogos", "tecnologia": "Tecnologia", "negocios": "Negócios"}


def _espionagem(e, resumo=False):
    """resumo: sem as estatísticas brutas dos canais, que a API manda apagar em 30 dias e por isso não vão para o Git."""
    l = ["## 1. Canais concorrentes", "", f"Coleta de {e['em'][:10]}, com os envios mais recentes de {len(e['canais'])} canais. "
         "\"Rende\" compara cada vídeo com a mediana do próprio canal no mesmo formato."]
    if resumo:
        l += ["", "Canais: " + ", ".join(c["nome"] for c in e["canais"]) + "."]
    else:
        l += ["", "| Tema | Canal | Inscritos | Longos por semana | Shorts por semana | Duração mediana | Mediana de visualizações | Mudou desde a última |", "|---|---|---|---|---|---|---|---|"]
    for c in e["canais"] if not resumo else []:
        ev = c["evolucao"]
        mudou = "primeira coleta" if not ev else f"{ev.get('inscritos', 0):+,} inscritos".replace(",", ".")
        l.append(f"| {NOMES.get(c['tema'], c['tema'])} | {c['nome'].replace('|', '/')} | {_n(c['inscritos'])} | {_n(c['longos_por_semana'], 1)} | {_n(c['curtos_por_semana'], 1)} | "
                 f"{_n(c['duracao_mediana_min'], 1)} min | {_n(c['views_mediana_longo'])} | {mudou} |")
    for t, a in e["temas"].items():
        l += ["", f"### {NOMES.get(t, t)} ({a['videos']} vídeos longos)", ""]
        if a.get("motivo"):
            l.append(a["motivo"])
            continue
        fortes = sorted(a["formatos"].items(), key=lambda x: -x[1]["rende"])[:3]
        l.append("- **Formatos que mais rendem:** " + "; ".join(f"{k} ({_vezes(v['rende'])}, {v['videos']} vídeos)" for k, v in fortes))
        l.append("- **Duração:** " + "; ".join(f"{k} ({_vezes(v['rende'])}, {v['uso']:.0%} dos vídeos)" for k, v in a["duracoes"].items()))
        l.append("- **Assuntos vivos:** " + ("; ".join(f"{x['assunto']} ({_vezes(x['relativo'])}, {x['videos']} vídeos)" for x in a["vivos"][:5]) or "nenhum se destacou"))
        l.append("- **Assuntos que caíram:** " + ("; ".join(f"{x['assunto']} (de {_vezes(x['antes'])} para {_vezes(x['recente'])})" for x in a["mortos"][:5]) or "nenhum caiu à metade"))
        l.append("- **Lacunas:** " + ("; ".join(a["lacunas"]) or "nenhuma clara nesta amostra"))
    if e["sem_cobertura"]:
        l += ["", "**Muita notícia e nenhum vídeo dos concorrentes em 14 dias:** " + ", ".join(f"{x['assunto']} ({x['noticias']} notícias)" for x in e["sem_cobertura"])]
    if resumo:
        return l + ["", "### Vídeos que mais passaram da mediana do próprio canal", ""] + [
            f"- {_vezes(v['relativo'])}: [{v['titulo'].replace('|', '/')}]({v['url']}), {v['canal']}" for v in sorted(e["virais"], key=lambda v: -v["relativo"])[:15]]
    l += ["", "### Vídeos que mais passaram da mediana do próprio canal", "", "| Tema | Canal | Vídeo | Rende | Visualizações | Por hora | Por inscrito |", "|---|---|---|---|---|---|---|"]
    return l + [f"| {NOMES.get(v['tema'], v['tema'])} | {v['canal'].replace('|', '/')} | [{v['titulo'].replace('|', '/')}]({v['url']}) | {_vezes(v['relativo'])} | {_n(v['views'])} | {_n(v['views_hora'])} | {_n(v['views_por_inscrito'], 2)} |"
                for v in sorted(e["virais"], key=lambda v: -v["relativo"])[:15]]


def _ideias(x, resumo=False):
    l = ["", "## 2. Ideias ranqueadas", ""]
    if x["vencedora"]:
        v = x["vencedora"]
        l += [f"**Vencedora: {v['assunto']}, nota {v['nota']}.** [{v['noticia']}]({v['url']}). {v['porque']}.", ""]
    l += ["| # | Nota | Clique | História | Concorrência | Fontes | Risco | Ideia | Evidência |", "|---|---|---|---|---|---|---|---|---|"]
    for n, i in enumerate(x["ranking"], 1):
        p, f = i["parcelas"], i.get("formulacao")
        nome = (f["titulo"] + "<br>" + f["pergunta"]) if f else i["noticia"]["titulo"]
        provas = ", ".join(f"[{e['tipo']} {k}]({e['url']})" for k, e in enumerate(i["evidencias"], 1))
        l.append(f"| {n} | **{i['nota']}** | {_n(p['clique'], 1)} | {_n(p['historia'], 1)} | {_n(p['concorrencia'], 1)} | {_n(p['fontes'], 1)} | {_n(p['risco'], 1)} | {i['empresa']}: {nome.replace('|', '/')} | {i['justificativa']}. {provas} |")
    if x["recusadas"]:
        l += ["", f"**Recusadas ({len(x['recusadas'])}):**", ""] + [f"- {r['pauta']}: {r['motivo']}" for r in x["recusadas"][:None if resumo else 12]]
    return l


def _anatomia(a):
    l = ["", "## 3. Moldes de retenção", "", "Só estrutura: tempos, contagens e funções. Nenhum texto dos vídeos foi guardado.", ""]
    l += [f"- {r['canal']}, {r['url']}: {r['situacao']}" + (f" ({r['motivo']})" if r.get("motivo") else "") for r in a["referencias"]]
    for m in a["moldes"]:
        ref = m["referencia"]
        l += ["", f"### `{m['id']}`", "", f"Referência: [{ref['canal']}]({ref['url']})", "",
              f"- **Gancho:** {m['gancho']['formula']}, até {m['gancho']['ate_s']} s. Promessa feita em {m['promessa']['abre_s']} s, lembrada {len(m['promessa']['lembretes'])} vez(es) e entregue em {m['promessa']['entrega']:.0%} do vídeo.",
              f"- **Loops:** {len(m['loops'])}; há curiosidade aberta em {m['tempo_com_loop_aberto']:.0%} do tempo. " + "; ".join(f"{x['tipo']} de {x['abre']:.0%} a {x['fecha']:.0%}" for x in m["loops"]),
              f"- **Passo:** um mini-gancho a cada {m['mini_gancho_cada_s']} s; {_n(m['numeros_por_minuto'], 1)} número(s) e {m['palavras_por_minuto']} palavras por minuto.",
              "- **Viradas:** " + (", ".join(f"{v:.0%}" for v in m["viradas"]) or "nenhuma") + ". **CTA:** " + (", ".join(f"{c['tipo']} em {c['em']:.0%}" for c in m["cta"]) or "nenhum") + ".",
              "- **Blocos:** " + " > ".join(f"{b['funcao']} {b['parte']:.0%}" for b in m["blocos"])]
    return l + ([""] + [f"- Falta: {f}" for f in a["faltam"]] if a["faltam"] else [])


def _calendario(c, ranking):
    l = ["", "## 4. Título e capa previstos", ""]
    com = [i for i in ranking if i.get("formulacao")]
    l += [f"- **{i['formulacao']['titulo']}** | capa: {i['formulacao']['texto_thumbnail']} | {i['formulacao']['gatilho']}: {i['formulacao']['hipotese']}" for i in com] or ["Ainda sem previsão: depende da chave da Claude ou de uma sessão."]
    l += ["", "## 5. Calendário", "", "| Data | Tema | Pauta | Gancho | Molde | Título previsto | Nota | Status |", "|---|---|---|---|---|---|---|---|"]
    for i in c["itens"]:
        t = i["combinacao"]
        quando = f"{datetime.fromisoformat(i['data']):%d/%m %H:%M}" if i["data"] else "sem data"
        l.append(f"| {quando} | {NOMES.get(i['tema'], i['tema'])} | {i['assunto']}: {i['pauta'].replace('|', '/')} | {i['gancho']} | {i['molde'] or 'sem molde'} | {t['titulo'] if t else 'a definir'} | {i['nota']} | {i['status']}{' (parou: ' + i['motivo'].replace('|', '/')[:80] + ')' if i['motivo'] else ''} |")
    return l


def metodo(ctx, d):
    """Relatório legível dos passos de planejamento."""
    pasta = ctx.raiz / "reports"
    pasta.mkdir(exist_ok=True)
    arq = pasta / f"metodo-{ctx.video_id}.md"
    arq.write_text(_planejamento(ctx, d), encoding="utf-8")
    if "15_calendario" in d:  # a parte que vai para o GitHub: só a ideia do que fazer
        publica = ctx.raiz / "planejamento"
        publica.mkdir(exist_ok=True)
        (publica / f"{datetime.now():%Y-%m-%d}.md").write_text(_planejamento(ctx, d, resumo=True), encoding="utf-8", newline="\n")
        (publica / "calendario.json").write_text(json.dumps(d["15_calendario"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return arq


def _planejamento(ctx, d, resumo=False):
    l = [f"# Planejamento do canal em {datetime.now():%d/%m/%Y}", ""]
    if "12_espionagem" in d:
        l += _espionagem(d["12_espionagem"], resumo)
    if "13_ideias" in d:
        l += _ideias(d["13_ideias"], resumo)
    if "14_anatomia" in d:
        l += _anatomia(d["14_anatomia"])
    if "15_calendario" in d:
        l += _calendario(d["15_calendario"], d["13_ideias"]["ranking"])
    l += ["", f"**Cota do YouTube usada hoje:** {youtube.cota_hoje(ctx.db)} unidades (teto {ctx.cfg['cota']['teto_diario']}). **Custo no mês:** US$ {custos.total_mes(ctx.db):.2f}."]
    if ctx.avisos:
        l += ["", "## Avisos", ""] + [f"- {a}" for a in ctx.avisos]
    return "\n".join(l) + "\n"
