"""Gera um vídeo curto de verdade, sem nenhuma chave, para provar a edição de ponta a ponta."""
import sys
import wave

import numpy as np

from src import gates
from src.agents import a07_voz, a08_editor, a09_publicador, a11_reaproveitador
from src import visual
from src.core import ff

def _tom(ctx, textos, pasta):
    """Fora do Windows não há voz local: um tom com a duração da frase basta para testar a edição."""
    for n, t in enumerate(textos):
        x = np.arange(int(24000 * max(.6, len(t) * .06))) / 24000
        with wave.open(str(pasta / f"{n:04d}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
            w.writeframes((np.sin(2 * np.pi * 220 * x) * 9000).astype(np.int16).tobytes())


def test_video_e_short(ctx, roteiro, dossie, monkeypatch):
    monkeypatch.delenv("GOOGLE_TTS_API_KEY", raising=False)
    monkeypatch.delenv("PEXELS_API_KEY", raising=False)
    if sys.platform != "win32":
        monkeypatch.setattr(a07_voz, "_sapi", _tom)
    roteiro["shorts"] = roteiro["shorts"][:1]
    combo = {"paleta": "marinho_laranja", "ritmo": "medio"}
    base = {"roteiro": roteiro, "dossie": dossie, "combo": combo, "titulo": {"escolhido": "Título"},
            "pauta": {"empresa": "Exemplo", "setor": "varejo", "pilar": "B", "rivais": []}}
    base["voz"] = a07_voz.executar(ctx, roteiro)
    base["edicao"] = a08_editor.executar(ctx, base)
    shorts = a11_reaproveitador.executar(ctx, base)["shorts"]
    meta = a09_publicador.metadados(ctx, base)
    visual.thumbnail(ctx.pasta / "thumbnail.png", combo["paleta"], "Cresceu e perdeu", "R$ 38 bi", [1, 3, 2])
    longo = ff.sondar(ctx.pasta / "longo.mp4")
    assert abs(longo["duracao"] - base["voz"]["longo"]["duracao"]) < 0.3
    ctx.cfg["video"]["duracao_min_s"] = 5
    assert gates.tecnico(ctx.cfg, longo, ff.volume_medio(ctx.pasta / "longo.mp4"),
                         [ff.sondar(ctx.pasta / s["arquivo"]) for s in shorts], ctx.pasta / "thumbnail.png",
                         "Cresceu e perdeu", meta) == []