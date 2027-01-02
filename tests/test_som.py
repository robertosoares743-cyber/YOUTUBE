"""O som do Short: trilha, efeitos ligados à fala e a conferência do arquivo pronto. Nada aqui ouve: tudo é medido."""
import json
import wave

import numpy as np
import pytest

from src import cena3d, direcao, som
from src.agents import a07_voz, a08_editor
from src.core.ff import ffmpeg

SR = 48000
FRASES = [{"bloco": 0, "texto": t, "ini": i, "fim": f} for t, i, f in (("Por que o pneu tem fios?", 0, 2.4), ("Não é para grudar na pista.", 2.78, 5.0), ("O molde fecha.", 5.24, 7.0), ("Cada fio é um furo.", 7.24, 9.0))]


def _cenas(*vis, d=90):
    return [{"visual": {**direcao.VAZIO, **v}, "ini": n * d, "quadros": d} for n, v in enumerate(vis)]


def _3d(objeto, plano):
    return {"tipo": "3d", "broll": f"3d:{objeto}", "acao": plano}


def _fala(s, db, sr=SR, semente=1):
    """Ruído no formato da voz, no volume pedido."""
    x = np.random.default_rng(semente).normal(size=int(s * sr))
    x = np.sqrt(som._faixa(x, sr, 200, 5000)) * np.sign(x)
    return x / np.sqrt(np.mean(x ** 2)) * 10 ** (db / 20)


def test_frases_saem_no_mesmo_volume():
    alta, baixa = (_fala(1.5, db, 22050) for db in (-14, -24))
    niveis = [som.nivel(som.nivelar((x.clip(-1, 1) * 32767).astype(np.int16), 22050) / 32768, 22050) for x in (alta, baixa)]
    assert all(abs(n - som.NIVEL) < .3 for n in niveis)
    estalo = np.zeros(22050, np.int16)
    estalo[1000:1010] = 30000
    assert abs(som.nivelar(estalo, 22050)).max() <= 32767 * .981  # voz muito baixa sobe só até onde não estoura


def test_pausa_respira_antes_da_virada_so_no_short(ctx):
    cfg, t = ctx.cfg["voz"], ["Por que enruga?", "Não é só inchaço.", "Para quê?", "O nervo manda enrugar.", "Mas ninguém sabe.", "A dúvida continua até hoje."]
    p = [a07_voz._pausa(cfg, t, [0] * 6, n, True) for n in range(6)]
    assert p[0] == p[3] == max(p) and p[5] == min(p) and p[2] < p[1]  # antes da virada respira; no fim emenda; pergunta corre
    donos = [0, 0, 0, 1, 1, 1]
    assert [a07_voz._pausa(cfg, t, donos, n, False) for n in range(6)] == [cfg["pausa_s"] * (2.5 if n == 2 else 1) for n in range(6)]


def test_trilha_muda_com_o_formato_e_nao_repete_as_ultimas(tmp_path):
    a = som.trilha(tmp_path / "a.wav", "misterio", 9.0, 7)
    b = som.trilha(tmp_path / "b.wav", "misterio", 9.0, 7, evitar=[a])
    assert a[0] == b[0] == "misterio" and a != b and som.trilha(tmp_path / "c.wav", "bastidor", 3.0, 7)[0] == "prova"
    assert som.trilha(tmp_path / "d.wav", "misterio", 9.0, 7) == a and (tmp_path / "a.wav").read_bytes() == (tmp_path / "d.wav").read_bytes()
    x = som._ler(tmp_path / "a.wav")
    assert abs(len(x) / SR - 9.0) < .01
    assert som._faixa(x, SR, 300, 20000).mean() > .1 * np.mean(x ** 2)  # existe no alto-falante do celular
    blocos = [np.sqrt(np.mean(x[i:i + SR // 10] ** 2)) for i in range(0, len(x) - SR // 10, SR // 10)]
    assert min(blocos) > .2 * np.mean(blocos)  # sem buraco entre os acordes


def test_trilhas_anteriores_vem_das_pastas_vizinhas(tmp_path):
    for nome, marca in (("20270101-1200", ["prova", 52, 92]), ("20270101-1300", ["segredo", 57, 104]), ("20270101-1500", ["misterio", 50, 76])):
        (tmp_path / nome).mkdir()
        (tmp_path / nome / "08_shorts.json").write_text(json.dumps({"shorts": [{"trilha": marca}]}), encoding="utf-8")
    (tmp_path / "20270101-1400").mkdir()
    assert som.anteriores(tmp_path / "20270101-1400") == [["prova", 52, 92], ["segredo", 57, 104]]


def test_viradas_pela_fala():
    assert som.viradas(FRASES) == [2.78]
    longe = [*FRASES, {"texto": "Mas sobra ar.", "ini": 9.2, "fim": 10}, {"texto": "A prova: o molde.", "ini": 11, "fim": 12}]
    assert som.viradas(longe) == [2.78, 9.2]  # a terceira está a menos de 6 s
    assert "between(t,2.48,2.76)" in som.volume_da_trilha(FRASES)


def test_todo_short_tem_som_na_virada_e_no_fim(tmp_path):
    cenas = _cenas(_3d("janela_aviao", "furo"), _3d("caravela", "volta"), {"tipo": "tela"}, {"tipo": "foto"}, _3d("bilhao", "x"), d=45)
    feitos = som.sonorizar(tmp_path / "e.wav", cenas, 30, 7.5)
    assert ("corte", 1.5) in feitos and ("corte", 6.0) in feitos and {"caneta", "papel", "mar"} <= {n for n, _ in feitos}
    x = som._ler(tmp_path / "e.wav")
    topo = np.argmax(np.convolve(x[int(5.5 * SR):int(6.4 * SR)] ** 2, np.ones(2400), "same")) / SR + 5.5
    assert abs(topo - 6.0) < .08  # o sopro tem o topo em cima do corte, na pausa da voz


def test_corte_comum_espera_folga(tmp_path):
    cenas = _cenas(*[_3d("bilhao", "x")] * 10, d=30)
    assert [t for _, t in som.sonorizar(tmp_path / "e.wav", cenas, 30, 10.0)] == [0, 1, 3, 5, 7, 9]


def test_som_cai_na_palavra_dita():
    v = {**direcao.VAZIO, **_3d("para_brisa", "encaixa")}
    assert som.da_cena(v, 4.0, [("colado", 2.1)])[0] == [("impacto", 2.0)]
    assert som.da_cena(v, 4.0)[0] == [("impacto", 2.0)] and som.da_cena(v, 3.0)[0] == [("impacto", 1.5)]


def test_caneta_acompanha_o_grifo():
    """O grifo do Short acaba em 1 + max(.6, d - 1.7) (animacao.tela_), e o som acaba com ele."""
    for d in (1.6, 1.93, 2.53, 3.63, 4.9):
        [(nome, t)], _ = som.da_cena({**direcao.VAZIO, "tipo": "tela"}, d)
        assert nome == "caneta" and t == som.GRIFO and abs(t + len(som.onda(nome, 1, d - t)) / SR - (1 + max(.6, d - 1.7))) < .01, d


def test_pagina_sem_grifo_nao_ganha_caneta_ate_o_fim(tmp_path):
    def acaba(**k):
        som.sonorizar(tmp_path / "e.wav", [{"ini": 0, "quadros": 30, "visual": {**direcao.VAZIO, "tipo": "cena"}}, {"ini": 30, "quadros": 30, "visual": {**direcao.VAZIO, "tipo": "cena"}},
                                             {"ini": 60, "quadros": 171, "visual": {**direcao.VAZIO, "tipo": "tela"}, **k}, {"ini": 231, "quadros": 30, "visual": {**direcao.VAZIO, "tipo": "cena"}}], 30, 8.7)
        x = np.frombuffer(wave.open(str(tmp_path / "e.wav")).readframes(10 ** 9), np.int16).reshape(-1, wave.open(str(tmp_path / "e.wav")).getnchannels())[:, 0]
        return np.flatnonzero(abs(x[int(3.3 * SR):int(7.2 * SR)]) > 60).max(initial=0) / SR + 1.3
    assert acaba(grifo=False) < 2.2 and acaba(grifo=True) > 4.5


def test_todo_plano_com_som_existe_e_todo_efeito_toca():
    planos = cena3d.objetos()
    assert [k for k in som.SONS if k[1] not in planos.get(k[0], [])] == []
    for (o, p), f in som.SONS.items():
        for d in (1.5, 4.0):
            for nome, t in som.da_cena({**direcao.VAZIO, **_3d(o, p)}, d)[0]:
                x = som.onda(nome, 1, d - t)
                assert np.isfinite(x).all() and .01 < abs(x).max() < .6, (o, p, nome)
    with pytest.raises(ValueError):
        som.onda("buzina")


def _short(pasta, efeitos=True, baixa=0):
    """Um Short de mentira, só o som, pela mesma mistura do editor."""
    voz = np.zeros(int(9.12 * SR))
    for n, f in enumerate(FRASES):
        x = _fala(f["fim"] - f["ini"], som.NIVEL - (baixa if n == 2 else 0), semente=n)
        voz[int(f["ini"] * SR):int(f["ini"] * SR) + len(x)] = x
    cenas = [{"visual": {**direcao.VAZIO, **_3d("bilhao", "x")}, "ini": round(max(0, f["ini"] - .12) * 30), "quadros": 60} for f in FRASES]
    som._salvar(pasta / "v.wav", voz, SR)
    som.trilha(pasta / "t.wav", "segredo", 9.12, 3)
    som.sonorizar(pasta / "e.wav", cenas if efeitos else [], 30, 9.12)
    ffmpeg(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-i", "v.wav", "-i", "t.wav", "-i", "e.wav", "-filter_complex",
            "[1:a]aresample=48000[f];" + som.mistura(FRASES) + "[voz][m][e]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
            "-map", "[a]", "-t", "9.12", "pronto.wav"], cwd=pasta)
    return pasta / "pronto.wav", cenas, [c["ini"] / 30 for c in cenas]


def test_conferir_aprova_o_certo_e_reprova_virada_muda(tmp_path):
    arq, cenas, cortes = _short(tmp_path)
    assert som.conferir(arq, cenas, cortes, FRASES) == [] == som.conferir(arq, cenas, cortes)
    assert any("não é deste roteiro" in e for e in som.conferir(arq, cenas[:-1], cortes))
    mudo = som.conferir(*_short(tmp_path, efeitos=False), FRASES)
    assert any("a virada está sem efeito" in e for e in mudo) and any("o fim está sem efeito" in e for e in mudo)


def test_conferir_reprova_voz_que_some_e_arquivo_baixo(tmp_path):
    arq, cenas, cortes = _short(tmp_path, baixa=22)
    erros = som.conferir(arq, cenas, cortes, FRASES)
    assert any("quase não se ouve na cena 3" in e for e in erros) and any("LU entre a frase" in e for e in erros)
    ffmpeg(["-i", "pronto.wav", "-af", "volume=-12dB", "baixo.wav"], cwd=tmp_path)
    assert any("volume em" in e for e in som.conferir(tmp_path / "baixo.wav", cenas, cortes))


def test_conferir_aceita_corte_no_meio_da_frase(tmp_path):
    """Com a voz falando por cima do corte não há pausa para medir: a fala já é o som dali."""
    som._salvar(tmp_path / "v.wav", _fala(9, -14), SR)
    frases = [{"ini": 0, "fim": 4.0}, {"ini": 4.3, "fim": 8.9}]
    assert not any("sem efeito" in e for e in som.conferir(tmp_path / "v.wav", [0] * 3, [0, 2.0, 6.0], frases))


def test_conferir_avisa_arquivo_que_acaba_antes_da_voz(tmp_path):
    som._salvar(tmp_path / "v.wav", _fala(9, -14), SR)
    erro, frases = "som: o arquivo acaba antes da última frase", [{"ini": 0, "fim": 4.0}, {"ini": 4.3, "fim": 9.05}]
    conferir = lambda f: som.conferir(tmp_path / "v.wav", [0] * 2, [0, 4.15], f)
    assert erro in conferir([*frases, {"ini": 9.2, "fim": 11}]) and erro not in conferir(frases)  # 0,05 s é arredondamento


def test_legenda_em_pe_sem_palavra_sozinha_nem_numero_solto():
    for f in ("O rapaz de 18 anos só tinha saído para andar.", "Ele tinha pedido 200 mil dólares.", "Os tentáculos podem chegar a 30 metros.", "Por que este bicho azul queima até depois de morto?"):
        linhas = a08_editor.quebrar(f, 26)
        assert sum(linhas, []) == f.split() and all(len(x) > 1 and len(" ".join(x)) <= 26 for x in linhas)
        assert not any(x[-1].isdigit() or x[-1] == "mil" for x in linhas)
    assert a08_editor.quebrar("Paralelepipedamentoconstitucionalissimo", 26) == [["Paralelepipedamentoconstitucionalissimo"]]


def test_relogio_anda_com_a_legenda():
    """A palavra que a placa do 3D espera acende na legenda na mesma hora, mesmo depois de número e vírgula."""
    f = [{"texto": "Em 1980, ele pediu 200 mil dólares.", "ini": 1.0, "fim": 5.0}]
    srt = a08_editor.legendas(f, 26, "#FFC93C").strip().split("\n\n")
    hora = {b.split('">')[1].split("</font>")[0]: b.split("\n")[1][6:12].replace(",", ".") for b in srt}
    relogio = dict(a08_editor._relogio(f))
    assert abs(relogio["200"] - float(hora["200"])) < .01 and abs(relogio["dolares"] - float(hora["dólares."])) < .01


def test_selo_da_foto_diz_quem_fotografou():
    foto, origens = {"autor": "Pixelschubser", "licenca": "CC BY 2.5"}, {"F1": "CBS News"}
    v = {**direcao.VAZIO, "tipo": "foto", "fatos": ["F1"]}
    assert a08_editor._selo(v, foto, origens) == ("Pixelschubser", "FOTO")
    assert a08_editor._selo({**v, "tipo": "3d"}, {"autor": "arte do próprio canal", "licenca": "própria"}, origens) == ("CBS News", "FONTE")
    assert a08_editor._selo({**v, "broll": "animação:retro"}, {"autor": "arte do próprio canal", "licenca": "própria"}, origens) == ("CBS News", "FONTE")  # desenho nosso não é foto
    assert a08_editor._selo({**v, "tipo": "tela"}, None, origens) == ("CBS News", "PROVA")
    assert a08_editor._selo(v, {"autor": "Rockstar", "licenca": "x", "editora": "r"}, origens)[0] == "CBS News; Rockstar, imagem oficial"


def test_instante_da_capa(monkeypatch):
    usados = []
    monkeypatch.setattr(a08_editor.animacao, "gravar", lambda p: None)
    monkeypatch.setattr(a08_editor, "ffmpeg", lambda args, cwd=None: usados.append(args[3]))
    for v in (_3d("bilhao", "x"), _3d("para_brisa", "pontos"), {**_3d("bilhao", "x"), "capa_em": .2}):
        a08_editor.fundo_da_capa({"visual": {**direcao.VAZIO, **v}, "quadros": 100, "fps": 30, "pasta": "."})
    assert [int(u.split(",")[1].rstrip(")")) for u in usados] == [81, 34, 18]


@pytest.mark.parametrize("tam,produto,quadro", [((1080, 1920), False, (1080, 1920)), ((1080, 1920), True, (1080, 900)), ((1920, 1080), False, (1920, 1080))])
def test_3d_sabe_onde_entram_o_selo_e_o_titulo_em_todo_formato(ctx, monkeypatch, tam, produto, quadro):
    """No Short com produto e no vídeo deitado os dois também são desenhados por cima do 3D, e a gravação não recebia a medida deles."""
    from concurrent.futures import ThreadPoolExecutor
    medidas, longa = {}, "Administração Federal de Aviação dos Estados Unidos; " * 3
    monkeypatch.setattr(a08_editor, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(a08_editor.cena3d, "gravar", lambda o, plano, q, *a, selo=None, titulo=None, **k: medidas.__setitem__(plano, (q, selo, titulo)))
    monkeypatch.setattr(a08_editor.animacao, "gravar", lambda p: None)
    monkeypatch.setattr(a08_editor.anuncio, "gravar", lambda *a: None)
    monkeypatch.setattr(a08_editor, "ffmpeg", lambda *a, **k: None)
    fala = ["Por que o vidro tem pontinhos?", "Não é enfeite: o vidro pode se soltar.", "O para-brisa é colado na lataria.", "A tinta barra o sol."]
    voz = {"arquivo": "v.wav", "duracao": 12.0, "nivel": som.NIVEL, "frases": [{"bloco": 0, "texto": t, "ini": 3.0 * n, "fim": 3.0 * n + 2.7} for n, t in enumerate(fala)]}
    muda = [dict(texto="Pra quê?", fatos=["F1"]), dict(fatos=["F1"]), dict(titulo="colado", fatos=["F2"]), dict(texto="Pra quê?", emenda=True)]
    vis = [{**_3d("para_brisa", p), "trecho": t[:14], "fatos": [], **m} for p, t, m in zip(("pontos", "solta", "encaixa", "barra"), fala, muda)]
    a08_editor.montar(ctx, "x", [{"visuais": vis}], voz, {"paleta": "grafite_azul", "ritmo": "medio"}, {"fatos": [{"id": "F1", "fonte": "NSC"}, {"id": "F2", "fonte": longa}]}, tam, produto=produto)
    topo, fim = (lambda o: a08_editor.animacao.topo_do_selo(quadro, o, "FONTE")), (lambda **v: a08_editor.animacao.fim_do_titulo(quadro, {**direcao.VAZIO, **v}))
    assert medidas["pontos"] == (quadro, None if quadro == (1080, 1920) else topo("NSC"), (0, fim(texto="x")))  # só o Short em pé abre sem selo
    assert medidas["solta"] == (quadro, topo("NSC"), None)
    assert medidas["encaixa"] == (quadro, topo(longa), (0, fim(titulo="x"))) and topo(longa) < topo("NSC") and fim(titulo="x") > fim(texto="x")
    assert medidas["barra"][1] is None and 1.5 < medidas["barra"][2][0] < 3 and medidas["barra"][2][1] == fim(texto="x")  # o título da emenda só volta no fim


def test_montagem_entrega_palavras_selo_e_fundo(ctx, monkeypatch):
    """O que o editor manda para quem desenha: a hora das palavras, o selo que não reabre, o 3D atrás da página e a legenda acima do título do YouTube."""
    from concurrent.futures import ThreadPoolExecutor
    ditas, pedidos, comandos = {}, {}, []
    monkeypatch.setattr(a08_editor, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(a08_editor.cena3d, "gravar", lambda o, plano, *a, ditas=(), **k: ditas_de(plano, ditas))
    ditas_de = lambda plano, d: ditas.__setitem__(plano, dict(d))
    monkeypatch.setattr(a08_editor.animacao, "gravar", lambda p: pedidos.__setitem__(p["saida"], p))
    monkeypatch.setattr(a08_editor, "ffmpeg", lambda args, cwd=None: comandos.append([str(a) for a in args]))
    fala = ["Por que o vidro tem pontinhos?", "Não é enfeite: o vidro pode se soltar.", "O para-brisa é colado na lataria.", "A tinta barra o sol."]
    voz = {"arquivo": "v.wav", "duracao": 12.0, "nivel": som.NIVEL, "frases": [{"bloco": 0, "texto": t, "ini": 3.0 * n, "fim": 3.0 * n + 2.7} for n, t in enumerate(fala)]}
    vis = [{**_3d("para_brisa", p), "trecho": t[:14], "fatos": ["F1"]} for p, t in zip(("pontos", "solta", "encaixa"), fala)] + [{"tipo": "tela", "texto": "uv", "trecho": fala[3][:10], "fatos": []}]
    x = a08_editor.montar(ctx, "short1", [{"visuais": vis}], voz, {"paleta": "grafite_azul", "ritmo": "medio"}, {"fatos": [{"id": "F1", "fonte": "NSC"}]}, (1080, 1920), formato="segredo")
    c = [pedidos[f"c{n:04d}.mp4"] for n in range(4)]
    assert 1 < ditas["encaixa"]["colado"] < 2 and "colado" not in ditas["pontos"]
    assert [p["aberto"] for p in c] == [False, False, True, False] and {p["palavra"] for p in c[:3]} == {"FONTE"}  # na primeira cena não há selo
    assert [bool(p["fundo_img"]) for p in c] == [False, False, False, True] and "MarginV=66" in c[0]["estilo"]
    assert x["trilha"][0] == "segredo" and x["efeitos"] == len(x["sons"]) and ("impacto", round(c[2]["ini"] + ditas["encaixa"]["colado"] - .1, 2)) in x["sons"]
    assert "sidechaincompress" in " ".join(comandos[-2]) and "-stream_loop" not in comandos[-2]
