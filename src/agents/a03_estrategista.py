"""Agente 3: nota 0-100 por pauta, com cada parcela calculada a partir de dados do Radar."""
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from ..core import cvm
from ..core.erros import ErroModulo
from .a01_radar import padrao

PILARES = {"A": "Ascensão e queda", "B": "Como ganha dinheiro", "C": "A decisão", "D": "Guerra de empresas"}
SINAIS = {
    "A": r"preju[ií]zo|crise|recupera[çc][ãa]o judicial|d[ií]vida|queda|recorde|dispara|reestrutura|fecha|demiss|cai\b|sobe\b",
    "B": r"receita|lucro|fatura|margem|resultado|balan[çc]o|cresce|vendas|tarifa|pre[çc]o",
    "C": r"compra|aquisi|vende|venda d|fus[ãa]o|acordo|anuncia|lan[çc]a|investe|investimento|aposta|troca|novo CEO|oferta|leil[ãa]o",
    "D": r"concorr|rival|disputa|contra|guerra|lideran|market share|participa[çc][ãa]o de mercado",
}
RISCO = r"fraude|investiga|pol[ií]cia|PF\b|pris[ãa]o|preso|den[úu]ncia|r[ée]u|lavagem|corrup|esc[âa]ndalo|CPI|liquida[çc]"


def _conta(padrao_, manchetes):
    return sum(bool(re.search(padrao_, m["titulo"], re.I)) for m in manchetes)


def avaliar(cfg, radar, registro_cvm):
    empresas = radar["empresas"]
    if not empresas:
        return []
    pesos, topo = cfg["estrategia"]["pesos"], max(e["calor"] for e in empresas)
    videos = radar.get("youtube")
    setores = {}
    for e in empresas:
        setores.setdefault(e["setor"], []).append(e)
    pautas = []
    for e in empresas:
        man = e["manchetes"]
        sinais = {p: _conta(rx, man) for p, rx in SINAIS.items()}
        forca = min(sum(sinais.values()) / 5, 1)
        if len(setores[e["setor"]]) > 1:
            sinais["D"] += .5
        listada = cvm.localizar(registro_cvm, e["cvm"]) if e["cvm"] else None
        risco = _conta(RISCO, man)
        notas = {"tendencia": e["calor"] / topo,
                 "historia": forca,
                 "dados": 1.0 if listada else 0.4,
                 "risco": 1 - min(risco / max(len(man), 1) * 1.5, 1)}
        base = None
        if videos is not None:
            termos = [padrao(t) for t in e.get("termos", [e["empresa"]])]
            base = [v for v in videos if any(t.search(v["titulo"]) for t in termos)]
            notas["busca"] = min(sum(v["views_hora"] for v in base) / 2000, 1)
            notas["concorrencia"] = 1 - min(len(base) / 10, 1)
        usado = sum(pesos[k] for k in notas)
        nota = round(100 * sum(pesos[k] * v for k, v in notas.items()) / usado)
        rivais = [r["empresa"] for r in setores[e["setor"]] if r["empresa"] != e["empresa"]][:2]
        ordem = sorted(PILARES, key=lambda p: (-sinais[p], p))
        porque = (f"{e['mencoes']} notícias em {len(e['fontes'])} fontes ({', '.join(e['fontes'])}); "
                  + (f"balanços na CVM ({listada['nome']})" if listada else "sem balanço na CVM, exige outras fontes")
                  + (f"; {risco} manchete(s) com tema policial ou judicial" if risco else ""))
        if base is not None:
            porque += f"; {len(base)} vídeos do nicho sobre ela na semana"
        pautas.append({"empresa": e["empresa"], "setor": e["setor"], "nota": nota,
                       "parcelas": {k: round(v * pesos[k], 1) for k, v in notas.items()},
                       "peso_avaliado": usado, "pilares": ordem, "pilar": ordem[0], "rivais": rivais,
                       "cvm": listada, "justificativa": porque,
                       "links": [m["url"] for m in man[:3]],
                       "manchetes": [m["titulo"] for m in man[:3]]})
    return sorted(pautas, key=lambda p: -p["nota"])


def escolher(ctx, pautas):
    enviados = ctx.db.enviados()
    ultimo = enviados[0]["pilar"] if enviados else None
    limite = (datetime.now().astimezone() - timedelta(days=ctx.cfg["estrategia"]["dias_sem_repetir_empresa"])).isoformat()
    recentes = {v["empresa"] for v in enviados if v["criado"] >= limite}
    for p in pautas:
        if p["empresa"] in recentes:
            continue
        pilar = next(x for x in p["pilares"] if x != ultimo and (x != "D" or p["rivais"]))
        return {**p, "pilar": pilar, "pilar_nome": PILARES[pilar]}
    raise ErroModulo("Nenhuma pauta disponível: todas as empresas em alta já viraram vídeo recentemente")


def calendario(cfg, n=4, ref=None):
    pub, fuso = cfg["publicacao"], ZoneInfo(cfg["canal"]["fuso"])
    h, m = map(int, pub["hora"].split(":"))
    dia, saida = ref or datetime.now(fuso), []
    while len(saida) < n:
        vaga = dia.replace(hour=h, minute=m, second=0, microsecond=0)
        if dia.weekday() in pub["dias_semana"] and vaga > (ref or datetime.now(fuso)) + timedelta(hours=1):
            saida.append(vaga.isoformat())
        dia += timedelta(days=1)
    return saida


def executar(ctx, radar):
    pautas = avaliar(ctx.cfg, radar, cvm.cadastro(ctx.raiz))
    if not pautas:
        raise ErroModulo("O Radar não encontrou empresas do nicho nas notícias")
    if radar.get("youtube") is None:
        ctx.aviso("Notas sem as parcelas de busca e concorrência (30 pontos), que dependem do YouTube")
    return {"top10": pautas[:10], "escolhida": escolher(ctx, pautas), "calendario": calendario(ctx.cfg)}