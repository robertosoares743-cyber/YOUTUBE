"""Gera um vídeo curto de verdade, sem nenhuma chave, para provar a edição de ponta a ponta."""
import wave

import numpy as np
import pytest
from PIL import Image

from src import gates
from src.agents import a07_voz, a08_editor, a09_publicador, a11_reaproveitador
from src import animacao
from src.core import ff, fotos

def _tom(ctx, textos, pasta):
    """Um tom com a duração da frase basta para testar a edição; a voz real tem teste próprio."""
    for n, t in enumerate(textos):
        x = np.arange(int(24000 * max(.6, len(t) * .06))) / 24000
        with wave.open(str(pasta / f"{n:04d}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
            w.writeframes((np.sin(2 * np.pi * 220 * x) * 9000).astype(np.int16).tobytes())


@pytest.mark.parametrize("pilar", ["E", "F", "B"])
def test_video_e_short(ctx, roteiro, dossie, monkeypatch, pilar):
    monkeypatch.delenv("GOOGLE_TTS_API_KEY", raising=False)
    monkeypatch.delenv("PEXELS_API_KEY", raising=False)
    monkeypatch.setattr(a07_voz, "_local", _tom)
    img = ctx.raiz / "foto.jpg"
    Image.fromarray(np.random.default_rng(1).integers(0, 255, (600, 900, 3), dtype=np.uint8)).resize((1800, 1200)).save(img)
    monkeypatch.setattr(fotos, "buscar", lambda c, t, u=(), so_deitada=False: {"arquivo": str(img), "obra": f'Foto "{t}"', "autor": "Ana", "licenca": "CC BY 4.0", "url": f"https://x/{t}"})
    (ctx.pasta / "telas" / "rodando").mkdir(parents=True)
    for q in range(3):
        Image.new("RGB", (1600, 900), (20 * q, 40, 60)).save(ctx.pasta / "telas" / "rodando" / f"{q:04d}.jpg")
    extra = {"B": {"tipo": "foto", "broll": "loja", "texto": "R$ 38 bi"}, "E": {"tipo": "tela", "texto": "rodando", "foco": [.2, .2, .7, .7]},
             "F": {"tipo": "documento", "titulo": "Balanço", "texto": "A receita *chegou a R$ 38 bilhões* em 2024."}}[pilar]
    roteiro["cta"] = "Se inscreva: no próximo vídeo, a empresa que fez o caminho contrário."  # convite no padrão, na 1ª linha da descrição
    roteiro["blocos"][0]["visuais"][0]["broll"] = "mercado"
    roteiro["blocos"][1]["visuais"] = [extra]
    roteiro["shorts"] = [{**roteiro["shorts"][0], "visuais": [extra], "texto_capa": "Vendeu", "destaque_capa": "R$ 38 bi"}]
    combo = {"paleta": "marinho_laranja", "ritmo": "medio"}
    base = {"roteiro": roteiro, "dossie": dossie, "combo": combo, "titulo": {"escolhido": "Título", "abertura_descricao": "A loja vendeu mais do que nunca naquele ano. E mesmo assim perdeu.",
                                                                    "hashtags": ["negócios", "IA", "varejo"], "tags": ["como empresas ganham dinheiro"] * 2},
            "pauta": {"empresa": "Exemplo", "setor": "varejo", "pilar": pilar, "rivais": []}}
    base["voz"] = a07_voz.executar(ctx, roteiro)
    base["edicao"] = a08_editor.executar(ctx, base)
    shorts = a11_reaproveitador.executar(ctx, base)["shorts"]
    assert gates.capas_dos_shorts(ctx.pasta, shorts, roteiro) == []
    with Image.open(ctx.pasta / shorts[0]["fundo_capa"]) as im:  # a primeira cena à vista, e não entrando ou se apagando
        assert im.size == (1080, 1920) and np.asarray(im.convert("L")).max() > 150
    meta = a09_publicador.metadados(ctx, base)
    animacao.capa(ctx.pasta / "thumbnail.png", combo["paleta"], "Cresceu e perdeu", "R$ 38 bi", str(img))
    longo = ff.sondar(ctx.pasta / "longo.mp4")
    assert abs(longo["duracao"] - base["voz"]["longo"]["duracao"] - ctx.cfg["video"]["abertura_s"]) < 0.3
    d = meta["descricao"]
    assert d.startswith(roteiro["cta"] + "\n\nA loja vendeu") and "CC BY 4.0" in d and "#IA" in d and ("fictícios" in d) == (pilar == "E")
    base["edicao"]["capitulos"] = [{"t": 60 * n, "titulo": f"Parte {n}"} for n in range(3)]  # o vídeo de teste é curto demais para capítulos
    meta = a09_publicador.metadados(ctx, base)
    ctx.cfg["video"]["duracao_min_s"] = 5
    assert gates.tecnico(ctx.cfg, longo, ff.volume_medio(ctx.pasta / "longo.mp4"),
                         [ff.sondar(ctx.pasta / s["arquivo"]) for s in shorts], ctx.pasta / "thumbnail.png",
                         "Cresceu e perdeu", meta) == []