"""Combinação de molde de cada vídeo. É o gate contra conteúdo em massa."""
from .ganchos import GANCHOS

DIMENSOES = ("gancho", "ordem", "grafico", "paleta", "ritmo")
ORDENS = {
    "A": ["origem>auge>virada>queda>licao", "queda>origem>auge>virada>hoje", "virada>antes>depois>numeros>licao"],
    "B": ["cliente>receita>custos>margem>risco", "margem>receita>custos>concorrencia>futuro", "mito>fontes_de_receita>quem_paga>numeros>risco"],
    "C": ["dilema>contexto>opcoes>decisao>resultado", "resultado>decisao>contexto>criticas>balanco", "contexto>pros>contras>decisao>efeito"],
    "E": ["problema>pedido>construcao>erro>medicao>o_que_muda", "resultado>pedido>construcao>medicao>limites>o_que_muda", "teste>problema>construcao>erro>medicao>custo"],
    "F": ["cena_do_cliente>antes>como_funciona>numeros>limites>o_que_muda", "promessa>como_funciona>numeros>o_que_deu_errado>o_que_muda", "problema>tentativas>sistema>numeros>quem_ganha>risco"],
    "G": ["misterio>pistas>caminho>descoberta>o_que_significa", "novidade>o_que_mudou>como_aproveitar>o_que_falta>o_que_vem", "boato>o_que_se_sabe>prova>como_ver>o_que_muda"],
    "D": ["placar>empresa1>empresa2>choque>veredito", "choque>historia>armas>numeros>placar", "mercado>estrategias>fraquezas>numeros>placar"],
}
GRAFICOS = {"A": ["linha", "linha_tempo", "barras"], "B": ["barras_h", "barras", "linha"],
            "C": ["linha_tempo", "barras", "linha"], "D": ["barras", "linha", "barras_h"],
            "E": ["barras_h", "grade", "barras"], "F": ["barras", "grade", "linha_tempo"],
            "G": ["linha_tempo", "grade", "barras_h"]}
GANCHOS_PILAR = {
    "A": ["contraste_datas", "comeco_pelo_fim", "ponto_virada", "numero_choque", "ausencia", "paradoxo"],
    "B": ["pergunta_dinheiro", "um_real", "custo_oculto", "mito_quebrado", "produto_cotidiano", "documento", "relogio"],
    "C": ["decisao_sala", "aposta", "consequencia", "ponto_virada", "promessa_direta"],
    "E": ["desafio", "resultado_primeiro", "erro_escondido", "custo_oculto", "promessa_direta", "relogio"],
    "F": ["bastidor", "numero_choque", "paradoxo", "produto_cotidiano", "mito_quebrado", "escala"],
    "G": ["promessa_direta", "numero_choque", "mito_quebrado", "contraste_datas", "paradoxo", "comeco_pelo_fim", "escala", "sem_resposta", "detalhe_escondido", "e_se"],
    "D": ["placar", "rival_inesperado", "linha_que_cruza", "escala", "paradoxo"],
}
PALETAS = {
    "grafite_azul": {"fundo": "#191919", "destaque": "#338ced"},
    "marinho_laranja": {"fundo": "#111c2b", "destaque": "#e76624"},
    "petroleo_agua": {"fundo": "#0f2022", "destaque": "#00a888"},
    "ameixa_magenta": {"fundo": "#20161f", "destaque": "#e24d8b"},
    "noite_violeta": {"fundo": "#14122a", "destaque": "#8b6cff"},
    "cobalto_ambar": {"fundo": "#0c2046", "destaque": "#f2a516"},
}
RITMOS = {"calmo": 7, "medio": 6, "rapido": 5}  # segundos por cena, em média


def _menos_usado(opcoes, historico, dim, melhor=None):
    usados = [h[dim] for h in historico]
    return min(opcoes, key=lambda o: (usados.count(o) - (o == melhor), -(usados.index(o) if o in usados else 999), opcoes.index(o)))


def sortear(pilar, historico, moldes=(), melhor=None):
    """historico: vídeos do mais novo ao mais antigo. moldes: ids dos moldes de retenção que servem ao assunto.
    melhor: o molde que mais segurou o público; ganha uma vez a mais no rodízio, sem repetir em seguida."""
    fontes = {"gancho": GANCHOS_PILAR[pilar], "ordem": ORDENS[pilar], "grafico": GRAFICOS[pilar],
              "paleta": list(PALETAS), "ritmo": list(RITMOS)}
    combo = {}
    for dim, opcoes in fontes.items():
        ultimo = historico[0][dim] if historico else None
        combo[dim] = _menos_usado([o for o in opcoes if o != ultimo], historico, dim)
    if moldes:
        ultimo = historico[0].get("molde") if historico else None
        combo["molde"] = _menos_usado([m for m in moldes if m != ultimo] or list(moldes), [{"molde": h.get("molde")} for h in historico], "molde", melhor)
    return combo


def trio(v):
    """Pilar, gancho e molde: juntos, nunca se repetem em vídeos seguidos."""
    return v.get("pilar"), v.get("gancho"), v.get("molde")


def diferencas(a, b):
    return sum(a.get(d) != b.get(d) for d in DIMENSOES)


assert all(g in GANCHOS for lista in GANCHOS_PILAR.values() for g in lista)