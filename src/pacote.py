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


def gravar(raiz, video_id, titulo, roteiro, dossie, gates):
    pasta, tmp = raiz / "roteiros" / video_id, raiz / "roteiros" / f".{video_id}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    limpo = {**{k: v for k, v in dossie.items() if k in ("empresa", "resumo", "aconteceu")},
             "fatos": [{k: f[k] for k in FATO if k in f} for f in dossie["fatos"]]}
    for nome, dados in (("04_dossie", limpo), ("05_roteiro", roteiro), ("10_gates", gates)):
        (tmp / f"{nome}.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (tmp / "roteiro.md").write_text(_md(video_id, titulo, roteiro, dossie), encoding="utf-8")
    shutil.rmtree(pasta, ignore_errors=True)
    tmp.rename(pasta)
    return pasta
