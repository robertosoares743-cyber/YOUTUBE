"""Agente 15: calendário de pautas prontas. Fica no banco, e os outros agentes leem dele o que fazer e quando."""
import json
from datetime import datetime

from .. import gates, variacao
from ..core.db import agora
from . import a03_estrategista as estrategista
from . import a10_analista
from .a14_anatomia import moldes

STATUS = ("ideia", "em produção", "publicado")


def ler(db):
    """Itens em ordem de data, com a pauta e a combinação prontas para uso."""
    linhas = db.todos("SELECT * FROM calendario ORDER BY data='', data, id")
    for l in linhas:
        dados = json.loads(l.pop("dados"))
        l.update(ideia=dados["pauta"], combo=dados["combo"], combinacao=json.loads(l["combinacao"] or "null"))
    return linhas


def _moldes_do_tema(db, tema):
    todos = moldes(db, tema)
    do_tema = [m["id"] for m in todos if ("tecnologia" if m["tema"] == "ia" else m["tema"]) == tema]  # aqui IA e tecnologia andam juntas
    return do_tema if len(do_tema) > 1 else [m["id"] for m in todos]


def melhor_molde(db):
    """O molde com maior retenção medida, quando já há comparação."""
    r = a10_analista.desempenho(db, "molde")
    return max(r, key=r.get) if r else None


def _feito(i):
    """O item como se já fosse um vídeo do canal, para a rotação e o gate contarem com ele."""
    return {**i["combo"], "pilar": i["ideia"]["pilar"], "empresa": i["ideia"]["empresa"], "criado": i["data"], "titulo": i["ideia"]["noticia"]["titulo"]}


def planejar(cfg, ranking, historico, datas, moldes_de, melhor=None):
    """Preenche as datas uma a uma, como se cada vídeo já tivesse saído: a rotação e o gate valem para a sequência inteira.
    Pauta com "dia" foi aprovada pelo dono: ocupa a primeira data livre a partir dele, sem esperar a vez do tema."""
    marcadas = sorted((i for i in ranking if i.get("dia")), key=lambda i: i["dia"])
    donos = {i["empresa"] for i in marcadas}
    hist, livres, itens = list(historico), [i for i in ranking if i["empresa"] not in donos], []
    for data in datas:
        quando = datetime.fromisoformat(data)
        ultimo = hist[0].get("pilar") if hist else None
        serve = lambda i: not (i["pilar"] == ultimo and i["tema"] == "negocios") and not estrategista.repetida(cfg, i, hist, quando)
        escolha = next((i for i in marcadas if i["dia"] <= data[:10]), None) or next((i for tema in estrategista.vez(cfg, hist) for i in livres if i["tema"] == tema and serve(i)), None)
        if not escolha:
            continue
        combo = variacao.sortear(escolha["pilar"], hist, moldes_de(escolha["tema"]), melhor)
        if gates.variacao(cfg, {**combo, "pilar": escolha["pilar"]}, hist):
            continue
        livres, marcadas = ([i for i in l if i["noticia"]["url"] != escolha["noticia"]["url"]] for l in (livres, marcadas))
        itens.append({"data": data, "ideia": escolha, "combo": combo})
        hist.insert(0, _feito(itens[-1]))
    return itens


def executar(ctx, ideias):
    """Refaz só o que ainda é ideia. Produção e publicado ficam como estão; pauta que falhou ganha data nova, depois das outras."""
    db, cfg = ctx.db, ctx.cfg
    atualizar(ctx)
    db.exe("DELETE FROM calendario WHERE status='ideia' AND motivo IS NULL")
    ficam = ler(db)
    com_dono = {l["ideia"]["noticia"]["url"] for l in ficam}
    producao = [l for l in ficam if l["status"] == "em produção"]
    ocupadas = {v["publicado"] for v in db.enviados()} | {l["data"] for l in producao}
    n = cfg["calendario"]["dias"]
    feitos = {v["id"] for v in db.enviados()}
    historico = [_feito(l) for l in reversed(producao) if l["video_id"] not in feitos] + db.enviados()
    ranking = [i for i in ideias["ranking"] if i["noticia"]["url"] not in com_dono]
    livres = [d for d in estrategista.calendario(cfg, n + len(ocupadas) + 40) if d not in ocupadas]
    datas = livres[:n]
    for i in sorted((i for i in ranking if i.get("dia")), key=lambda i: i["dia"]):  # dia marcado além da janela também ganha vaga
        datas += [d for d in livres if d not in datas and d[:10] >= i["dia"] > datas[-1][:10]][:1]
    moldes_de = lambda tema: _moldes_do_tema(db, tema)
    itens = planejar(cfg, ranking, historico, datas, moldes_de, melhor_molde(db))
    voltaram = {l["ideia"]["noticia"]["url"]: l["id"] for l in ficam if l["status"] == "ideia"}
    sobra = [d for d in datas if not itens or d > itens[-1]["data"]]
    de_novo = planejar(cfg, [l["ideia"] for l in ficam if l["status"] == "ideia" and estrategista.atual(l["ideia"]["noticia"])],
                       [_feito(i) for i in reversed(itens)] + historico, sobra, moldes_de)
    db.exe("UPDATE calendario SET data='' WHERE status='ideia'")
    for i in de_novo:
        db.exe("UPDATE calendario SET data=?, gancho=?, molde=?, dados=? WHERE id=?", (i["data"], i["combo"]["gancho"], i["combo"].get("molde"),
               json.dumps({"pauta": i["ideia"], "combo": i["combo"]}, ensure_ascii=False), voltaram[i["ideia"]["noticia"]["url"]]))
    for i in itens:
        p, f = i["ideia"], i["ideia"].get("formulacao")
        db.exe("INSERT INTO calendario(data,tema,pilar,pauta,gancho,molde,combinacao,nota,status,atualizado,dados) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
               (i["data"], p["tema"], p["pilar"], (f or {}).get("pergunta") or p["noticia"]["titulo"], i["combo"]["gancho"], i["combo"].get("molde"),
                json.dumps(f and {k: f[k] for k in ("titulo", "texto_thumbnail", "gatilho", "hipotese")}, ensure_ascii=False), p["nota"], "ideia", agora(),
                json.dumps({"pauta": p, "combo": i["combo"]}, ensure_ascii=False)))
    if faltou := [i["empresa"] for i in ranking if i.get("dia") and i["noticia"]["url"] not in {x["ideia"]["noticia"]["url"] for x in itens}]:
        ctx.aviso(f"Calendário: pauta aprovada sem data: {', '.join(faltou)}")
    if (cheios := sum(i["data"] in datas[:n] for i in [*itens, *de_novo])) < n:
        ctx.aviso(f"Calendário: {cheios} de {n} dias preenchidos; faltam ideias que respeitem a rotação e o prazo de repetição")
    if itens and not itens[0]["combo"].get("molde"):
        ctx.aviso("Calendário sem molde de retenção: rode `python main.py anatomia`")
    return {"em": agora(), "itens": [{k: l[k] for k in ("id", "data", "tema", "pilar", "pauta", "gancho", "molde", "combinacao", "nota", "status", "video_id", "motivo")}
                                     | {"assunto": l["ideia"]["empresa"], "noticia": l["ideia"]["noticia"]["url"]} for l in ler(db)]}


def proximo(ctx):
    """O primeiro item que ainda serve: notícia de até 30 dias e assunto que não saiu há pouco. Item que falhou fica para o fim."""
    enviados = [v for v in ctx.db.enviados() if v["id"] != ctx.video_id]
    for l in sorted((l for l in ler(ctx.db) if l["status"] == "ideia"), key=lambda l: l["motivo"] is not None):
        if estrategista.atual(l["ideia"]["noticia"]) and not estrategista.repetida(ctx.cfg, l["ideia"], enviados):
            return {"id": l["id"], "pilar": l["pilar"], "pauta": l["ideia"], "combo": l["combo"]}
    return None


def combo(ctx, pauta, item):
    """O molde previsto no calendário, se ele ainda for diferente do último vídeo; senão, sorteia outro."""
    enviados = [v for v in ctx.db.enviados() if v["id"] != ctx.video_id]
    if item and not gates.variacao(ctx.cfg, {**item["combo"], "pilar": pauta["pilar"]}, enviados):
        return item["combo"]
    return variacao.sortear(pauta["pilar"], enviados, _moldes_do_tema(ctx.db, estrategista.GRUPOS[pauta["pilar"]]), melhor_molde(ctx.db))


def marcar(ctx, status, item=None, motivo=None):
    """Muda o status do item deste vídeo. Na primeira vez, item diz qual é."""
    if status not in STATUS:
        raise ValueError(status)
    if item:
        ctx.db.exe("UPDATE calendario SET video_id=? WHERE id=?", (ctx.video_id, item))
    ctx.db.exe("UPDATE calendario SET status=?, motivo=?, atualizado=? WHERE video_id=?", (status, motivo, agora(), ctx.video_id))


def atualizar(ctx):
    """Vídeo que chegou ao YouTube por qualquer caminho passa a publicado."""
    for v in ctx.db.enviados():
        ctx.db.exe("UPDATE calendario SET status='publicado', motivo=NULL, atualizado=? WHERE video_id=? AND status<>'publicado'", (agora(), v["id"]))
