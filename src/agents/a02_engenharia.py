"""Agente 2: padrões dos vídeos vencedores. Só guarda estatística, nunca texto alheio."""
import re
from statistics import median

MARCAS = {
    "pergunta": r"\?", "numero": r"\d", "como": r"^\s*como\b", "por_que": r"\bpor ?qu[eê]\b",
    "queda": r"\b(quebr|fal[iê]|crise|fim|queda|perd)", "dinheiro": r"R\$|\b(bilh|milh|lucr|fatur)",
    "disputa": r"\b(x|vs|contra|guerra)\b",
}


def executar(ctx, radar):
    videos = [v for v in (radar.get("youtube") or []) if v["duracao_s"] >= 180]
    if not videos:
        return {"base": 0, "motivo": radar.get("youtube_falta") or "nenhum vídeo longo no período"}
    corte = sorted((v["views_hora"] for v in videos), reverse=True)[:max(5, len(videos) // 4)][-1]
    top = [v for v in videos if v["views_hora"] >= corte]
    freq = {k: round(sum(bool(re.search(p, v["titulo"], re.I)) for v in top) / len(top), 2)
            for k, p in MARCAS.items()}
    return {"base": len(videos), "vencedores": len(top),
            "duracao_mediana_s": median(v["duracao_s"] for v in top),
            "titulo_mediana_caracteres": median(len(v["titulo"]) for v in top),
            "marcas_no_titulo": freq}