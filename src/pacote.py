"""Guarda no repositório o texto de cada vídeo aprovado: roteiro, fatos, travas e uma versão para ler. Nunca vídeo, áudio, banco ou log."""
import json
import shutil

FATO = ("id", "texto", "trecho", "fonte", "url", "tipo", "quando", "acusacao", "verificado", "metodo")


def _md(video_id, titulo, r, dossie):
    h, por_id = r["historia"], {f["id"]: f for f in dossie["fatos"]}
    l = [f"# {titulo}", "", f"- **Vídeo:** {video_id}", f"- **Assunto:** {h['assunto']}", f"- **Pergunta:** {h['pergunta']}",
         f"- **Resposta:** {h['resposta']}", f"- **Tese:** {r['tese']}", "", "## Vídeo longo", "", f"**Gancho:** {r['gancho']}"]
    fontes = lambda ids: "Fatos: " + ", ".join(f"[{i}]({por_id[i]['url']})" if por_id[i].get("url") else i for i in ids if i in por_id)
    for n, b in enumerate(r["blocos"], 1):
        l += ["", f"### {n}. {b['titulo']} ({b['parte']})", "", b["narracao"], "", fontes(b["fatos"])]
    l += ["", f"**Chamada final:** {r['cta']}", "", "## Shorts"]
    for n, s in enumerate(r["shorts"], 1):
        l += ["", f"### {n}. {s['titulo']}", "", f"**{s['gancho']}** {s['narracao']}", "", fontes(s["fatos"])]
    rev = r.get("revisao") or {}
    l += ["", "## Revisão de contexto", "", f"Feita por: {rev.get('por', 'não registrada')}"]
    for c in rev.get("correcoes", []):
        l += ["", f"- **{c['onde']}:** {'; '.join(c['motivos'])}"]
        l += [f"  - Antes: {c['antes']}"] * bool(c.get("antes")) + [f"  - Depois: {c['depois']}"] * bool(c.get("depois"))
    l += ["", "## Fatos", ""] + [f"- **{f['id']}** {f['texto']} Fonte: {f['fonte']}. {f.get('url', '')}".rstrip() for f in dossie["fatos"]]
    return "\n".join(l) + "\n"


def guardados(raiz, fora=None):
    """Cada roteiro guardado: (conta ou None, título, tudo o que a voz diz, textos de capa). Serve à conferência entre contas.
    Versão refeita antes de ir ao ar (tem substituido_por.txt) não conta: ela nunca mais sai (`a09_publicador.publicar_pendente` recusa)."""
    saida = []
    for arq in sorted((raiz / "roteiros").glob("*/05_roteiro.json")):
        if arq.parent.name == fora or (arq.parent / "substituido_por.txt").exists():
            continue
        r = json.loads(arq.read_text(encoding="utf-8"))
        ficha = json.loads(f.read_text(encoding="utf-8")) if (f := arq.parent / "peca.json").exists() else {}
        md = (arq.parent / "roteiro.md").read_text(encoding="utf-8").splitlines()[:1] if (arq.parent / "roteiro.md").exists() else []
        texto = " ".join([*(b["narracao"] for b in r.get("blocos", [])), *(f"{s['gancho']} {s['narracao']}" for s in r.get("shorts", []))])
        capas = [(ficha.get("capa") or {}).get("longo", ""), *(f"{s.get('texto_capa', '')} {s.get('destaque_capa', '')}".strip() for s in r.get("shorts", []))]
        saida.append((ficha.get("conta"), md[0].lstrip("# ") if md else arq.parent.name, texto, [c for c in capas if c]))
    return saida


def gravar(raiz, video_id, titulo, roteiro, dossie, gates, ficha=None):
    pasta, tmp = raiz / "roteiros" / video_id, raiz / "roteiros" / f".{video_id}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    limpo = {**{k: v for k, v in dossie.items() if k in ("empresa", "resumo", "aconteceu")},
             "fatos": [{k: f[k] for k in FATO if k in f} for f in dossie["fatos"]]}
    for nome, dados in (("04_dossie", limpo), ("05_roteiro", roteiro), ("10_gates", gates), *([("peca", ficha)] if ficha else [])):
        (tmp / f"{nome}.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = _md(video_id, titulo, roteiro, dossie)
    if ficha:  # conta, voz com licença e onde entra o pedido de inscrição (VOZES_IA.md, CTA_INSCRICAO.md, AUDITORIA_CORRECOES.md)
        v, c = ficha["voz"], ficha["cta"]
        linhas = [f"- **Conta:** {ficha['conta']}", f"- **Voz:** {v['motor']}, {v['voz']}. Licença: {v['licenca']}",
                  f"- **Pedido de inscrição:** no meio, bloco(s) {', '.join(map(str, c['meio'])) or 'nenhum'}; na chamada final: {'sim' if c['final'] else 'não'}"]
        md = md.replace("\n\n## Vídeo longo", "\n" + "\n".join(linhas) + "\n\n## Vídeo longo", 1)
    (tmp / "roteiro.md").write_text(md, encoding="utf-8")
    shutil.rmtree(pasta, ignore_errors=True)
    tmp.rename(pasta)
    return pasta
