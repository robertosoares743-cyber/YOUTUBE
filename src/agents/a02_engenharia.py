"""Agente 2: padrões dos vídeos vencedores do nicho e dos grandes canais. Só guarda estatística, nunca texto alheio."""
import re
from statistics import median

from ..core.config import env
from ..core.erros import ErroModulo

MARCAS = {
    "pergunta": r"\?", "numero": r"\d", "como": r"^\s*(como|how)\b", "por_que": r"\b(por ?qu[eê]|why)\b",
    "queda": r"\b(quebr|fal[iê]|crise|fim|queda|perd|collaps|fail|fall|crisis|broke|bankrupt|dying|death|worst|problem|trouble|end of)", "dinheiro": r"[R€£]?\$|\b(bilh|milh|lucr|fatur|billion|million|trillion|money|profit|rich)",
    "disputa": r"\b(x|vs|contra|guerra|versus|war|against|beat)\b", "segredo": r"\b(segredo|verdade|secret|truth|insane|crazy|real reason|actually|hidden|easter egg|escondid[oa])\b",
    "lista": r"^\s*(top\s*)?\d+\s+[^\W\d]|\b(top|os|as|the)\s+\d+\b", "novidade": r"\b(novo|nova|novidade|new|lan[çc]ou|chegou|just|update|atualiza\w+|trailer)\b",
    "analise": r"\b(review|an[áa]lise|testei|vale a pena|tested)\b",
}


def _marcas(videos):
    return {k: round(sum(bool(re.search(p, v["titulo"], re.I)) for v in videos) / len(videos), 2) for k, p in MARCAS.items()}


def grandes_canais(ctx):
    """O que separa os vídeos mais vistos dos demais em canais de referência, brasileiros ou não. Usa a coleta do espião quando ela é recente."""
    from . import a12_espiao
    fortes, demais, canais = [], [], 0
    for nome in ctx.cfg["radar"]["canais_referencia"]:
        c = a12_espiao.guardado(ctx, nome) or a12_espiao.coletar_canal(ctx, nome)
        if not c:
            ctx.log("a02").warning("canal de referência não encontrado: %s", nome)
            continue
        vs = sorted((v for v in c["videos"] if v["duracao_s"] >= 240), key=lambda v: -v["views"])
        if len(vs) < 8:
            continue
        canais += 1
        fortes += vs[:len(vs) // 4]
        demais += vs[len(vs) // 4:]
    if not fortes:
        return {"canais": 0}
    a, b = _marcas(fortes), _marcas(demais)
    return {"canais": canais, "videos": len(fortes) + len(demais), "duracao_mediana_min": round(median(v["duracao_s"] for v in fortes) / 60),
            "marcas_no_titulo_dos_mais_vistos": a, "diferenca_para_os_demais": {k: round(a[k] - b[k], 2) for k in a}}


def executar(ctx, radar):
    referencia = None
    if env("YOUTUBE_API_KEY"):
        try:
            referencia = grandes_canais(ctx)
        except ErroModulo as e:
            ctx.aviso(f"Grandes canais não foram lidos: {e}")
    videos = [v for v in (radar.get("youtube") or []) if v["duracao_s"] >= 180]
    if not videos:
        return {"base": 0, "motivo": radar.get("youtube_falta") or "nenhum vídeo longo no período", "grandes_canais": referencia}
    corte = sorted((v["views_hora"] for v in videos), reverse=True)[:max(5, len(videos) // 4)][-1]
    top = [v for v in videos if v["views_hora"] >= corte]
    return {"base": len(videos), "vencedores": len(top),
            "duracao_mediana_s": median(v["duracao_s"] for v in top),
            "titulo_mediana_caracteres": median(len(v["titulo"]) for v in top),
            "marcas_no_titulo": _marcas(top), "grandes_canais": referencia}
