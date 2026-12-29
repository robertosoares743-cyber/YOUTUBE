"""Gera uma frase com a voz de verdade. Só roda com VOZ_REAL=1, porque baixa o modelo na primeira vez."""
import os
import wave

import pytest

from src.agents import a07_voz


@pytest.mark.skipif(os.environ.get("VOZ_REAL") != "1", reason="defina VOZ_REAL=1 para testar a voz real")
def test_voz_real(ctx):
    texto = "Em 2025, a receita foi de 29,2 bilhões de reais. Era o prazo."
    r = a07_voz.narrar(ctx, [texto], "amostra")
    assert r["provedor"] == "piper" and r["voz"] == "pt_BR-faber-medium" and r["licenca"].startswith("CC0")
    assert len(r["frases"]) == 2 and 4 < r["duracao"] < 12
    with wave.open(str(ctx.pasta / "amostra.wav")) as w:
        assert w.getframerate() == 22050
