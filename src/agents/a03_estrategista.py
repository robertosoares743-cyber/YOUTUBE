"""Agente 3: escolhe UM assunto por vídeo: uma notícia real, com link, que o público já mostrou querer ver."""
import math
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from ..core import cvm, demos, llm
from ..core.config import env
from ..core.erros import ErroModulo, FaltaCredencial
from .a01_radar import padrao, publico

PILARES = {"A": "Ascensão e queda", "B": "Como ganha dinheiro", "C": "A decisão", "D": "Guerra de empresas",
           "E": "IA na prática", "F": "Por dentro do sistema"}
TECNOLOGIA = ("E", "F")  # dois de cada três vídeos
SINAIS = {
    "A": r"preju[ií]zo|crise|recupera[çc][ãa]o judicial|d[ií]vida|queda|recorde|dispara|reestrutura|fecha|demiss|cai\b|sobe\b",
    "B": r"receita|lucro|fatura|margem|resultado|balan[çc]o|cresce|vendas|tarifa|pre[çc]o",
    "C": r"compra|aquisi|vende|venda d|fus[ãa]o|acordo|anuncia|lan[çc]a|investe|investimento|aposta|troca|novo CEO|oferta|leil[ãa]o",
    "F": r"\bIA\b|intelig[êe]ncia artificial|tecnologia|aplicativo|\bapp\b|sistema|agente|automa[çc]|rob[ôo]|algoritmo|nuvem|digital|\bPix\b|ChatGPT|Claude|Gemini|chip",
    "D": r"concorr|rival|disputa|contra|guerra|lideran|market share|participa[çc][ãa]o de mercado",
}
# aviso de serviço, promoção e cotação não têm história para contar
SERVICO = (r"veja (como|quais|o que|quem)|confira|saiba|hor[áa]rio|feriado|abre[m]?\b|funciona(m)? n|calend[áa]rio|sorteio|melhor pre[çc]o|\bOFF\b"
           r"|cupom|desconto|oferta d|ao vivo|cota[çc][ãa]o|custo-benef|\bA[çc][õo]es\b|Wall Street|fecha(m)? em")
PROPAGANDA = r"branded|patrocinad|publieditorial|publi-|conteudo-de-marca|/achados/"
EDITOR = """Você é o editor-chefe de um canal brasileiro sobre empresas e tecnologia. Escolha a manchete que dá um vídeo de 10 minutos
que uma pessoa comum abriria hoje. Precisa ter um conflito ou uma mudança real, afetar a vida ou despertar a curiosidade de quem não é da
área, e caber em uma pergunta só. Aviso de serviço, promoção, cotação, opinião e tema interno de empresa não servem.
Se nenhuma servir, responda 0. Não escolha por obrigação."""
ESCOLHA = llm.obj(numero={"type": "integer"}, pergunta=llm.TXT)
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
        ordem = sorted(SINAIS, key=lambda p: (-sinais[p], p))
        porque = (f"{e['mencoes']} notícias em {len(e['fontes'])} fontes ({', '.join(e['fontes'])}); "
                  + (f"balanços na CVM ({listada['nome']})" if listada else "sem balanço na CVM, exige outras fontes")
                  + (f"; {risco} manchete(s) com tema policial ou judicial" if risco else ""))
        if base is not None:
            porque += f"; {len(base)} vídeos do nicho sobre ela na semana"
        pautas.append({"empresa": e["empresa"], "setor": e["setor"], "nota": nota,
                       "parcelas": {k: round(v * pesos[k], 1) for k, v in notas.items()},
                       "peso_avaliado": usado, "pilares": ordem, "pilar": ordem[0], "sinais_tecnologia": sinais["F"], "rivais": rivais,
                       "termos": e.get("termos", [e["empresa"]]), "busca": e.get("busca"), "noticias": man, "cvm": listada, "justificativa": porque,
                       "links": [m["url"] for m in man[:3]],
                       "manchetes": [m["titulo"] for m in man[:3]]})
    return sorted(pautas, key=lambda p: -p["nota"])


def medir_publico(ctx, pautas, medir=publico):
    """Metade da nota passa a ser quanta gente assiste ao assunto; o que quase ninguém vê sai da lista."""
    cfg, saida = ctx.cfg["estrategia"], []
    for p in pautas[:cfg["assuntos_medidos"]]:
        m = medir(ctx, p["termos"], p.get("busca"))
        if m["videos"] < cfg["publico_videos_min"] or m["mediana"] < cfg["publico_min"]:
            continue
        forca = min(math.log10(m["mediana"] + 1) / 6, 1)
        saida.append({**p, "publico": m, "nota": round(p["nota"] / 2 + 50 * forca),
                      "justificativa": p["justificativa"] + f"; vídeos sobre isso têm mediana de {m['mediana'] // 1000} mil visualizações em 30 dias"})
    return sorted(saida, key=lambda p: -p["nota"])


def noticia(ctx, pauta, pilar):
    """A manchete única que vira o vídeo. Com a chave da Claude, um editor escolhe ou recusa todas; sem ela, vale a mais recente que serve."""
    boas = [m for m in pauta["noticias"] if re.search(SINAIS[pilar], m["titulo"], re.I) and not re.search(SERVICO, m["titulo"], re.I)
            and not re.search(PROPAGANDA, m["url"], re.I)]
    if not boas or not env("ANTHROPIC_API_KEY"):
        return boas[0] if boas else None
    vistos = "\n".join(f"- {x['titulo']} ({x['views']} visualizações)" for x in pauta.get("publico", {}).get("exemplos", []))
    r = llm.gerar_json(ctx, EDITOR, f"Assunto: {pauta['empresa']}\nManchetes:\n" + "\n".join(f"{n}. {m['titulo']} ({m['data'][:10]})" for n, m in enumerate(boas, 1)) +
                       f"\nO que o público viu sobre isso no mês:\n{vistos or '- não medido'}", ESCOLHA, rotulo="a03_editor")
    return {**boas[r["numero"] - 1], "pergunta": r["pergunta"]} if 0 < r["numero"] <= len(boas) else None


def _fechar(p, pilar, n):
    return {**p, "pilar": pilar, "pilar_nome": PILARES[pilar], "noticia": n}


def vez_da_tecnologia(enviados):
    """De cada três vídeos, dois são de tecnologia: negócio só entra depois de dois seguidos dela."""
    return any(v["pilar"] not in TECNOLOGIA for v in enviados[:2]) or len(enviados) < 2


def escolher(ctx, pautas):
    enviados = ctx.db.enviados()
    ultimo = enviados[0]["pilar"] if enviados else None
    tec = vez_da_tecnologia(enviados)
    prontas = demos.livres(ctx.db)
    # demonstração só vira vídeo quando mostra algo que está nas notícias: estar pronta não é motivo
    prontas = [d for d in prontas if atual(d.get("noticia"))]
    if tec and ultimo != "E" and prontas:
        d = prontas[0]
        n = d["noticia"]
        return _fechar({"empresa": d["titulo"], "setor": d["setor"], "nota": None, "demo": d["nome"], "rivais": [], "cvm": None,
                        "justificativa": f"demonstração ligada à notícia: {n['titulo']}", "links": [n["url"]], "manchetes": [n["titulo"]]}, "E", n)
    limite = (datetime.now().astimezone() - timedelta(days=ctx.cfg["estrategia"]["dias_sem_repetir_empresa"])).isoformat()
    recentes = {v["empresa"] for v in enviados if v["criado"] >= limite}
    for p in pautas:
        if p["empresa"] in recentes:
            continue
        if tec:  # exige notícia de tecnologia sobre a empresa
            if p["sinais_tecnologia"] and (n := noticia(ctx, p, "F")):
                return _fechar(p, "F", n)
            continue
        for pilar in p["pilares"]:
            if pilar not in (ultimo, *TECNOLOGIA) and (pilar != "D" or p["rivais"]) and (n := noticia(ctx, p, pilar)):
                return _fechar(p, pilar, n)
    raise ErroModulo("Nenhum assunto serve hoje: falta notícia recente com público, ou o tema já virou vídeo")


def atual(n, dias=30):
    """Notícia com título, link e data de até 30 dias."""
    if not (n and n.get("titulo") and str(n.get("url", "")).startswith("http") and n.get("data")):
        return False
    return 0 <= (datetime.now().date() - datetime.fromisoformat(str(n["data"])[:10]).date()).days <= dias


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
    try:
        pautas = medir_publico(ctx, pautas)
    except FaltaCredencial as e:
        if not ctx.dry_run:
            raise
        ctx.aviso(f"Público dos assuntos não medido: {e}")
    return {"top10": pautas[:10], "escolhida": escolher(ctx, pautas), "calendario": calendario(ctx.cfg)}