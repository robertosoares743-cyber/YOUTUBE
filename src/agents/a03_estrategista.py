"""Agente 3: escolhe UM assunto por vídeo: uma notícia real, com link, que o público já mostrou querer ver.

Lê o calendário e o ranking de ideias quando existem."""
import math
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from ..core import cvm, demos, llm
from ..core.config import empresas, env
from ..core.erros import ErroModulo, FaltaCredencial
from .a01_radar import padrao, publico, resumo_publico

PILARES = {"A": "Ascensão e queda", "B": "Como ganha dinheiro", "C": "A decisão", "D": "Guerra de empresas",
           "E": "IA na prática", "F": "Por dentro do sistema", "G": "Jogos em alta", "H": "Assunto do momento"}
GRUPOS = {"A": "negocios", "B": "negocios", "C": "negocios", "D": "negocios", "E": "tecnologia", "F": "tecnologia", "G": "jogos", "H": "geral"}
# TEMAS_AMPLOS.md (29/12/2026): o canal não tem mais nicho. Estes setores do empresas.yaml entram pelo pilar H, com as mesmas travas de fato e fonte
GERAL = ("pessoas", "futebol", "esporte", "entretenimento", "brasil", "ciência")
TECNOLOGIA = ("E", "F")
CATEGORIAS = {"G": "20", "H": "24"}  # Jogos e Entretenimento, no YouTube; os demais saem como Educação
SINAIS = {
    "A": r"preju[ií]zo|crise|recupera[çc][ãa]o judicial|d[ií]vida|queda|recorde|dispara|reestrutura|fecha|demiss|cai\b|sobe\b",
    "B": r"receita|lucro|fatura|margem|resultado|balan[çc]o|cresce|vendas|tarifa|pre[çc]o",
    "C": r"compra|aquisi|vende|venda d|fus[ãa]o|acordo|anuncia|lan[çc]a|investe|investimento|aposta|troca|novo CEO|oferta|leil[ãa]o",
    "F": r"\bIA\b|intelig[êe]ncia artificial|tecnologia|aplicativo|\bapp\b|sistema|agente|automa[çc]|rob[ôo]|algoritmo|nuvem|digital|\bPix\b|ChatGPT|Claude|Gemini|chip",
    "D": r"concorr|rival|disputa|contra|guerra|lideran|market share|participa[çc][ãa]o de mercado",
    "H": (r"recorde|anuncia|estreia|vence|venceu|t[íi]tulo|campe[ãa]o|contrato|renova|transfer|sal[áa]rio|milh[õo]es|bilh[õo]es|descob|revela|lan[çc]a|volta\b|retorno"
          r"|pol[êe]mica|decis[ãa]o|convoca|final\b|ranking|maior|primeir[oa]|hist[óo]ric|audi[êe]ncia|bilheteria|pre[çc]o|obra|estudo|miss[ãa]o|eclipse|fen[ôo]meno"),
    "G": (r"easter egg|segredo|secret|escond|miss[ãa]o|miss[õo]es|mission|mapa|novidade|atualiza|update|lan[çc]a|trailer|revel|reveal|vaz[ao]|DLC|expans"
          r"|c[óo]digo|personage|sequ[êe]ncia|jogadores|recorde|vend[ae]|adia|\bmods?\b|descobr|ve[íi]culo|vehicle|trapa[çc]a|falha|hidden|found|trademark|remake|anuncia|f[ãa]s\b"),
}
# aviso de serviço, promoção e cotação não têm história para contar
SERVICO = (r"veja (como|quais|o que|quem)|confira|saiba|hor[áa]rio|feriado|abre[m]?\b|funciona(m)? n|calend[áa]rio|sorteio|melhor pre[çc]o|\bOFF\b"
           r"|cupom|desconto|ofertas?\b|promo[çc][ãa]o|gr[áa]tis|mais barat|metade do pre[çc]o|sem juros|em at[ée] \d+x|de gra[çc]a|\breview\b|an[áa]lise:|ao vivo|cota[çc][ãa]o|custo-benef|\bA[çc][õo]es\b|Wall Street|fecha(m)? em")
PROPAGANDA = r"branded|patrocinad|publieditorial|publi-|conteudo-de-marca|/achados/"
EDITOR = """Você é o editor-chefe de um canal brasileiro de assuntos com público grande: pessoas públicas, futebol, entretenimento, jogos, IA, tecnologia, empresas, Brasil e ciência. Em tema de pessoa, só fato público com fonte: nada de acusação sem documento nem de vida privada. Escolha a manchete que dá um vídeo de 10 minutos
que uma pessoa comum abriria hoje. Precisa ter um conflito ou uma mudança real, afetar a vida ou despertar a curiosidade de quem não é da
área, e caber em uma pergunta só. Em jogos, vale segredo, missão, novidade ou mudança que o jogador queira ver com os próprios olhos. Aviso de serviço, promoção, cotação, opinião e tema interno de empresa não servem.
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
        jogo, geral = e["setor"] == "jogos", e["setor"] in GERAL
        sinais = {p: _conta(rx, man) for p, rx in SINAIS.items() if p == ("G" if jogo else "H")} if jogo or geral else {p: _conta(rx, man) for p, rx in SINAIS.items() if p not in "GH"}
        forca = min(sum(sinais.values()) / 5, 1)
        if len(setores[e["setor"]]) > 1 and not jogo and not geral:
            sinais["D"] += .5
        listada = cvm.localizar(registro_cvm, e["cvm"]) if e["cvm"] else None
        risco = _conta(RISCO, man)
        notas = {"tendencia": e["calor"] / topo,
                 "historia": forca,
                 "dados": 1.0 if listada else min(0.4 + 0.15 * (len(e["fontes"]) - 1), 1),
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
        ordem = sorted(sinais, key=lambda p: (-sinais[p], p))
        porque = (f"{e['mencoes']} notícias em {len(e['fontes'])} fontes ({', '.join(e['fontes'])}); "
                  + (f"balanços na CVM ({listada['nome']})" if listada else "" if jogo else "sem balanço na CVM, exige outras fontes")
                  + (f"; {risco} manchete(s) com tema policial ou judicial" if risco else ""))
        if base is not None:
            porque += f"; {len(base)} vídeos do nicho sobre ela na semana"
        pautas.append({"empresa": e["empresa"], "setor": e["setor"], "nota": nota,
                       "parcelas": {k: round(v * pesos[k], 1) for k, v in notas.items()},
                       "peso_avaliado": usado, "pilares": ordem, "pilar": ordem[0], "sinais_tecnologia": sinais.get("F", 0), "rivais": rivais,
                       "termos": e.get("termos", [e["empresa"]]), "busca": e.get("busca"), "noticias": man, "cvm": listada, "justificativa": porque,
                       "links": [m["url"] for m in man[:3]],
                       "manchetes": [m["titulo"] for m in man[:3]]})
    return sorted(pautas, key=lambda p: -p["nota"])


def _tema(p):
    if p.get("setor") == "jogos":
        return "jogos"
    if p.get("setor") in GERAL:
        return "geral"
    return "tecnologia" if p.get("setor") in ("tecnologia", "inteligência artificial", "chips") or p.get("pilar") == "F" else "negocios"


def _alternar(pautas):
    """As mais fortes de cada tema, uma de cada vez, para nenhum tema ficar sem medição."""
    filas = {}
    for p in pautas:
        filas.setdefault(_tema(p), []).append(p)
    return [f[n] for n in range(max(map(len, filas.values()), default=0)) for f in filas.values() if n < len(f)]


PORTUGUES = r"\b(n[ãa]o|que|para|uma?|com|voc[êe]|como|é|mais|d[oa]s?|por|em|seu|sua)\b"


def conhecidos(ctx, radar, termos):
    """Vídeos longos em português dos últimos 30 dias que o Radar e o espião já leram: somam à busca sem gastar cota."""
    pads, limite = [re.compile(padrao(t).pattern, re.I) for t in termos], (datetime.now().astimezone() - timedelta(days=30))
    vs = [{"titulo": v["titulo"], "views": v["views"], "url": f"https://youtu.be/{v['id']}", "publicado": v["publicado"], "duracao_s": v["duracao_s"]}
          for v in radar.get("youtube") or [] if (v.get("idioma") or "").startswith("pt")]
    por_canal = {}
    for v in ctx.db.todos("""SELECT v.*, json_extract(c.resumo,'$.pais') pais FROM espiao_videos v JOIN espiao_canais c ON c.canal_id=v.canal_id AND c.em=v.em ORDER BY v.em"""):
        por_canal.setdefault(v["canal_id"], []).append(v)
    for g in por_canal.values():  # muito canal brasileiro não informa o país: aí vale a língua dos títulos
        if g[0]["pais"] == ctx.cfg["canal"]["regiao"] or (not g[0]["pais"] and sum(bool(re.search(PORTUGUES, v["titulo"], re.I)) for v in g) >= len(g) * .35):
            vs += [{"titulo": v["titulo"], "views": v["views"], "url": f"https://youtu.be/{v['youtube_id']}", "publicado": v["publicado"], "duracao_s": v["duracao_s"]} for v in g]
    return [{k: v[k] for k in ("titulo", "views", "url")} for v in vs if 180 < v["duracao_s"] <= 5400 and datetime.fromisoformat(v["publicado"]) >= limite
            and any(p.search(v["titulo"]) for p in pads)]


def medir_publico(ctx, pautas, medir=publico, extras=lambda termos: [], minimo=True):
    """Metade da nota passa a ser quanta gente assiste ao assunto; o que quase ninguém vê sai da lista, a não ser com minimo=False."""
    cfg, saida = ctx.cfg["estrategia"], []
    for p in _alternar(pautas)[:cfg["assuntos_medidos"]]:
        m = medir(ctx, p["termos"], p.get("busca"))
        if "achados" in m:
            m = {**resumo_publico({v["url"]: v for v in extras(p["termos"]) + m["achados"]}.values()), "achados": m["achados"]}
        if minimo and (m["videos"] < cfg["publico_videos_min"] or m["mediana"] < cfg["publico_min"]):
            ctx.aviso(f"Público: {p.get('empresa', p['termos'][0])} ficou fora, com {m['videos']} vídeos em português em 30 dias e mediana de {m['mediana']} visualizações "
                      f"(mínimo: {cfg['publico_videos_min']} vídeos e {cfg['publico_min']})")
            continue
        forca = min(math.log10(m["mediana"] + 1) / 6, 1)
        saida.append({**p, "publico": m, "nota": round(p["nota"] / 2 + 50 * forca),
                      "justificativa": p["justificativa"] + f"; vídeos sobre isso têm mediana de {m['mediana'] // 1000} mil visualizações em 30 dias"})
    return sorted(saida, key=lambda p: -p["nota"])


def barrada(cfg, empresa, titulo, fala=False):
    """Motivo para não usar a manchete, conforme ideias.barrar no config; None quando ela pode entrar. fala: o texto é a fala da peça pronta, e regra `so_manchete` não vale."""
    return next((b["motivo"] for b in cfg["ideias"].get("barrar", []) if not (fala and b.get("so_manchete")) and re.search(b["quem"], f"{empresa} {titulo}", re.I) and re.search(b["o_que"], titulo, re.I)), None)


def noticia(ctx, pauta, pilar):
    """A manchete única que vira o vídeo. Com a chave da Claude, um editor escolhe ou recusa todas; sem ela, vale a mais recente que serve."""
    # no tema geral, manchete policial ou judicial não vira vídeo: acusação sem documento está fora (TEMAS_AMPLOS.md)
    boas = [m for m in pauta["noticias"] if re.search(SINAIS[pilar], m["titulo"], re.I) and not re.search(SERVICO, m["titulo"], re.I) and not (pilar == "H" and re.search(RISCO, m["titulo"], re.I))
            and not re.search(PROPAGANDA, m["url"], re.I) and not barrada(ctx.cfg, pauta["empresa"], m["titulo"])]
    if not boas or not env("ANTHROPIC_API_KEY"):
        return boas[0] if boas else None
    vistos = "\n".join(f"- {x['titulo']} ({x['views']} visualizações)" for x in pauta.get("publico", {}).get("exemplos", []))
    r = llm.gerar_json(ctx, EDITOR, f"Assunto: {pauta['empresa']}\nManchetes:\n" + "\n".join(f"{n}. {m['titulo']} ({m['data'][:10]})" for n, m in enumerate(boas, 1)) +
                       f"\nO que o público viu sobre isso no mês:\n{vistos or '- não medido'}", ESCOLHA, rotulo="a03_editor")
    return {**boas[r["numero"] - 1], "pergunta": r["pergunta"]} if 0 < r["numero"] <= len(boas) else None


def _fechar(p, pilar, n):
    return {**p, "pilar": pilar, "pilar_nome": PILARES[pilar], "noticia": n, "categoria": CATEGORIAS.get(pilar, "27")}


def grupo(video):
    """Tema de um vídeo já feito. Vídeo de jogo gravado antes de existir o pilar G é reconhecido pelo nome do jogo."""
    jogos = {e["nome"] for e in empresas() if e["setor"] == "jogos"}
    return "jogos" if video.get("empresa") in jogos else GRUPOS.get(video.get("pilar"))


def vez(cfg, enviados):
    """Temas em ordem de vez, pela proporção de estrategia.rotacao: primeiro o que está mais atrasado."""
    cotas = cfg["estrategia"]["rotacao"]
    janela = [grupo(v) for v in enviados[:sum(cotas.values()) - 1]]
    # o tema do último vídeo vai para o fim da fila: com cota 2 em 5, ele sairia duas vezes seguidas
    return sorted(cotas, key=lambda g: (janela[:1] == [g], -(cotas[g] - janela.count(g)) / cotas[g], -(janela.index(g) if g in janela else 99), list(cotas).index(g)))


def sem_receita(cfg, nome):
    """Assunto que não rende anúncio (estrategia.sem_receita), como jogo da Rockstar."""
    r = cfg["estrategia"].get("sem_receita")
    return bool(r and re.search(r["quem"], nome or "", re.I))


def cota_cheia(cfg, enviados):
    """O tema sem anúncio já ocupou a parte dele nos últimos vídeos: o próximo tem de ser de tema que paga."""
    r = cfg["estrategia"].get("sem_receita")
    return bool(r) and sum(sem_receita(cfg, v.get("empresa")) for v in enviados[:r["em_cada"] - 1]) >= r["maximo"]


def repetida(cfg, p, enviados, quando=None):
    """O mesmo assunto só volta depois do prazo. A mesma pauta é barrada antes, no caçador de ideias."""
    e = cfg["estrategia"]
    dias = e["dias_sem_repetir_jogo" if p.get("setor") == "jogos" else "dias_sem_repetir_empresa"]
    limite = (quando or datetime.now().astimezone()) - timedelta(days=dias)
    return any(v["empresa"] == p["empresa"] and datetime.fromisoformat(v["criado"].replace("Z", "+00:00")) >= limite for v in enviados)


def escolher(ctx, pautas, enviados=None):
    enviados = ctx.db.enviados() if enviados is None else enviados
    ultimo = enviados[0]["pilar"] if enviados else None
    ordem = vez(ctx.cfg, enviados)
    prontas = demos.livres(ctx.db)
    # demonstração só vira vídeo quando mostra algo que está nas notícias: estar pronta não é motivo
    prontas = [d for d in prontas if atual(d.get("noticia"))]
    if ordem[0] == "tecnologia" and ultimo != "E" and prontas:
        d = prontas[0]
        n = d["noticia"]
        return _fechar({"empresa": d["titulo"], "setor": d["setor"], "nota": None, "demo": d["nome"], "rivais": [], "cvm": None,
                        "justificativa": f"demonstração ligada à notícia: {n['titulo']}", "links": [n["url"]], "manchetes": [n["titulo"]]}, "E", n)
    cheia = cota_cheia(ctx.cfg, enviados)
    for tema in ordem:
        for p in pautas:
            if repetida(ctx.cfg, p, enviados) or (cheia and sem_receita(ctx.cfg, p["empresa"])):
                continue
            pronta = p.get("ideia")  # a ideia ranqueada já traz pilar e notícia
            for pilar in [p["pilar"]] if pronta else p["pilares"]:
                if GRUPOS[pilar] != tema or (pilar == ultimo and tema == "negocios") or (pilar == "D" and not p["rivais"]):
                    continue
                if tema == "tecnologia" and not pronta and not p["sinais_tecnologia"]:
                    continue  # exige notícia de tecnologia sobre a empresa
                if n := p["noticia"] if pronta else noticia(ctx, p, pilar):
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


def medidas(ctx, radar):
    """Assuntos do Radar com nota e público medido."""
    pautas = avaliar(ctx.cfg, radar, cvm.cadastro(ctx.raiz))
    if not pautas:
        raise ErroModulo("O Radar não encontrou assuntos do canal nas notícias")
    if radar.get("youtube") is None:
        ctx.aviso("Notas sem as parcelas de busca e concorrência (30 pontos), que dependem do YouTube")
    try:
        return medir_publico(ctx, pautas, extras=lambda termos: conhecidos(ctx, radar, termos))
    except FaltaCredencial as e:
        if not ctx.dry_run:
            raise
        ctx.aviso(f"Público dos assuntos não medido: {e}")
        return pautas


def executar(ctx, radar, ideias=None, item=None):
    """item: o próximo do calendário. Sem ele, vale a melhor ideia do ranking; sem ranking, o Radar decide sozinho."""
    pautas = ideias["ranking"] if ideias else medidas(ctx, radar)
    escolhida = _fechar(item["pauta"], item["pilar"], item["pauta"]["noticia"]) if item else escolher(ctx, pautas)
    return {"top10": pautas[:10], "escolhida": escolhida, "calendario": calendario(ctx.cfg)}
