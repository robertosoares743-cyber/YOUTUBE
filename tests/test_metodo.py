"""Os cinco passos do planejamento, sem rede."""
import copy
import json
from datetime import datetime, timedelta, timezone

import pytest

from src import gates, pipeline, relatorio, variacao
from src.agents import a03_estrategista, a06_titulo_thumb, a10_analista, a12_espiao, a13_ideias, a14_anatomia, a15_calendario, a16_busca
from src.core import youtube
from src.core.db import Banco
from src.core.erros import ErroModulo, FaltaCredencial, GateReprovado

AGORA = datetime.now(timezone.utc)
dias = lambda n: (AGORA - timedelta(days=n)).isoformat()


# ---------- cota e banco

def test_cota_registra_e_para_no_teto(ctx):
    ctx.cfg["cota"]["teto_diario"] = 150
    youtube.gastar(ctx, "search", 100)
    with pytest.raises(ErroModulo, match="teto de 150"):
        youtube.gastar(ctx, "search", 100)
    assert youtube.cota_hoje(ctx.db) == 100


def test_banco_antigo_ganha_a_coluna_do_molde(tmp_path):
    import sqlite3
    con = sqlite3.connect(tmp_path / "x.db")
    con.execute("CREATE TABLE videos(id TEXT PRIMARY KEY, criado TEXT, titulo TEXT)")
    con.execute("INSERT INTO videos VALUES('v','2026-01-01','Antigo')")
    con.commit()
    con.close()
    db = Banco(tmp_path / "x.db")
    db.salvar_video("v", molde="m1")
    assert db.todos("SELECT titulo, molde FROM videos") == [{"titulo": "Antigo", "molde": "m1"}]


# ---------- jogos e rotação

def test_jogo_vai_para_o_pilar_e_a_categoria_de_jogos(ctx, monkeypatch):
    from src.core import demos
    monkeypatch.setattr(demos, "livres", lambda db: [])
    monkeypatch.setattr(a03_estrategista, "env", lambda k: None)
    man = [{"titulo": "Jogadores acham easter egg em Minecraft", "url": "https://x/1", "data": dias(1), "fonte": "A"}]
    radar = {"youtube": None, "empresas": [{"empresa": "Minecraft", "setor": "jogos", "cvm": None, "termos": ["Minecraft"], "calor": 3, "mencoes": 1, "fontes": ["A"], "manchetes": man}]}
    pautas = a03_estrategista.avaliar(ctx.cfg, radar, [])
    assert pautas[0]["pilares"] == ["G"]
    p = a03_estrategista.escolher(ctx, pautas)
    assert (p["pilar"], p["categoria"], p["pilar_nome"]) == ("G", "20", "Jogos em alta")
    assert variacao.sortear("G", [])["gancho"] in variacao.GANCHOS_PILAR["G"]


def test_rotacao_do_config_e_respeitada(ctx):
    hist = []
    for n in range(15):
        tema = a03_estrategista.vez(ctx.cfg, hist)[0]
        hist.insert(0, {"pilar": {"tecnologia": "F", "jogos": "G", "negocios": "A", "geral": "H"}[tema], "empresa": f"E{n}"})
    temas = [a03_estrategista.grupo(v) for v in hist][:10]  # os 10 mais recentes, já fora da largada
    assert [temas.count(t) for t in ("tecnologia", "jogos", "negocios", "geral")] == [2, 2, 2, 4]  # sem nicho desde 29/12/2026 (TEMAS_AMPLOS.md)
    assert all(a != b for a, b in zip(temas, temas[1:]))
    assert a03_estrategista.grupo({"pilar": "F", "empresa": "GTA VI"}) == "jogos"


def test_publico_soma_o_que_ja_foi_lido_sem_repetir_video(ctx):
    c = {**a12_espiao.enriquecer(_canal(titulo=lambda i: f"GTA 6 parte {i}", views=lambda i: 90000), AGORA), "pais": "BR"}
    a12_espiao._guardar(ctx, c, "jogos", dias(0))
    a12_espiao._guardar(ctx, {**c, "id": "EN", "pais": "US", "videos": [{**v, "id": "en" + v["id"]} for v in c["videos"]]}, "jogos", dias(0))
    extras = lambda t: a03_estrategista.conhecidos(ctx, {"youtube": None}, t)
    achados = extras(["GTA 6"])
    assert len(achados) == 14  # só os dos últimos 30 dias, e só o canal brasileiro
    medir = lambda *a: {"videos": 1, "mediana": 5, "exemplos": [], "achados": [achados[0]]}
    r = a03_estrategista.medir_publico(ctx, [{"nota": 80, "justificativa": "x", "termos": ["GTA 6"]}], medir, extras)
    assert r[0]["publico"]["videos"] == 14 and r[0]["publico"]["mediana"] == 90000
    a03_estrategista.medir_publico(ctx, [{"nota": 80, "justificativa": "x", "termos": ["Raro"], "empresa": "Raro"}], lambda *a: {"videos": 0, "mediana": 0})
    assert any("Raro ficou fora" in a for a in ctx.avisos)


# ---------- passo 1

def _canal(nome="Canal", inscritos=1000, n=20, views=lambda i: 1000, titulo=lambda i: f"Vídeo comum {i}", dur=600):
    return {"id": nome, "nome": nome, "endereco": nome.lower(), "inscritos": inscritos, "videos": [
        {"id": f"{nome}{i}", "titulo": titulo(i), "publicado": dias(3 + i * 2), "duracao_s": dur, "views": views(i)} for i in range(n)]}


def test_espiao_mede_contra_o_proprio_canal():
    c = a12_espiao.enriquecer(_canal(views=lambda i: 5000 if i == 4 else 1000), AGORA)
    v = c["videos"][4]
    assert v["relativo"] == 5 and v["views_por_inscrito"] == 5 and v["views_hora"] > 0
    r = a12_espiao.resumir(c)
    assert r["longos_por_semana"] == pytest.approx(20 / 38 * 7, abs=.1) and r["duracao_mediana_min"] == 10


def test_espiao_acha_o_que_vive_o_que_morreu_e_a_lacuna():
    # um em cada quatro fala de portal e vai bem; drone ia bem e parou de render
    titulo = lambda i: f"Portal secreto {i}" if i % 5 == 0 else f"Drone barato {i}" if i % 5 == 1 else f"Vídeo comum {i}"
    views = lambda i: 3000 if i % 5 == 0 else (300 if i < 15 else 2000) if i % 5 == 1 else 1000
    canais = [a12_espiao.enriquecer(_canal(n, n=30, views=views, titulo=titulo), AGORA) for n in ("X", "Y", "Z")]
    a = a12_espiao.analisar_tema(canais, [])
    assert "portal secreto" in [x["assunto"] for x in a["vivos"]]
    assert "drone barato" in [x["assunto"] for x in a["mortos"]]
    assert a["formatos"]["numero"] if "numero" in a["formatos"] else True
    assert a12_espiao.analisar_tema([a12_espiao.enriquecer(_canal(n=5), AGORA)], [])["motivo"]


def test_espiao_guarda_historico_reaproveita_e_compara(ctx):
    antes = a12_espiao.enriquecer(_canal(inscritos=1000), AGORA)
    a12_espiao._guardar(ctx, antes, "ia", dias(5))
    assert a12_espiao.guardado(ctx, "canal") is None  # passou do intervalo
    depois = a12_espiao.enriquecer(_canal(inscritos=1500), AGORA)
    hoje = dias(0)
    r = a12_espiao._guardar(ctx, depois, "ia", hoje)
    assert len(a12_espiao.guardado(ctx, "canal")["videos"]) == 20
    assert a12_espiao.evoluir(ctx.db, "Canal", r, hoje)["inscritos"] == 500
    a12_espiao._guardar(ctx, antes, "ia", dias(40))
    a12_espiao.limpar(ctx)  # os vídeos vencem em 30 dias; o retrato do canal fica
    assert not ctx.db.todos("SELECT 1 FROM espiao_videos WHERE em < ?", (dias(30),)) and len(ctx.db.todos("SELECT 1 FROM espiao_canais")) == 3


def test_espiao_sem_chave_diz_o_que_falta(ctx, monkeypatch):
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    with pytest.raises(FaltaCredencial, match="YOUTUBE_API_KEY"):
        a12_espiao.executar(ctx)


# ---------- passo 2

def _pauta(nome="Minecraft", setor="jogos", pilares=("G",), titulos=("Jogadores acham easter egg em Minecraft",), publico=True, **k):
    return {"empresa": nome, "setor": setor, "pilares": list(pilares), "rivais": [], "termos": [nome], "cvm": None, "nota": 50, "mencoes": len(titulos), "sinais_tecnologia": 1,
            "noticias": [{"titulo": t, "url": f"https://x/{nome}/{n}".replace(" ", ""), "fonte": f"F{n}", "data": dias(1)} for n, t in enumerate(titulos)],
            "publico": {"videos": 10, "mediana": 400000, "exemplos": [{"titulo": "v", "views": 9, "url": "https://youtu.be/a"}]} if publico else None, **k}


def test_ideia_sem_evidencia_ou_repetida_fica_fora(ctx):
    feitos = [{"empresa": "Pix", "titulo": "Por que o Pix incomoda os Estados Unidos?", "criado": dias(2), "pilar": "F"},
              {"empresa": "Outro", "titulo": "Jogadores acham easter egg secreto em Minecraft", "criado": dias(90), "pilar": "G"}]
    boas, fora = a13_ideias.montar(ctx.cfg, [
        _pauta("Pix", "pagamentos", "F", ("Pix ganha novo sistema",)), _pauta("Zelda", titulos=("Zelda ganha novidade no mapa",), publico=False),
        _pauta(titulos=("Jogadores acham easter egg em Minecraft", "Minecraft ganha missão nova de Natal"))], None, feitos)
    assert [i["noticia"]["titulo"] for i in boas] == ["Minecraft ganha missão nova de Natal"]
    motivos = " ".join(f["motivo"] for f in fora)
    assert "pouco tempo" in motivos and "sem evidência" in motivos and "parecida com vídeo" in motivos
    assert boas[0]["evidencias"][0]["url"].startswith("https://") and sum(boas[0]["parcelas"].values()) == pytest.approx(boas[0]["nota"], abs=1)


def test_jogo_da_rockstar_libera_segredo_e_barra_vazamento(ctx):
    for titulo in ("All Unreleased GTA VI Vehicles List Revealed", "Jogador de GTA 6 descobre grande falha", "O final de GTA 6 explicado", "Mod de Red Dead 2 surpreende", "Música de GTA 6 ganha clipe"):
        assert a03_estrategista.barrada(ctx.cfg, "GTA VI", titulo), titulo
    for empresa, titulo in (("GTA VI", "GTA 6 bate recorde de vendas"), ("GTA VI", "GTA 6 tem easter egg escondido"), ("Red Dead", "Missão de Red Dead 2 surpreende"), ("GTA VI", "Rockstar Trademarks GTA VI Online Launcher"), ("Elden Ring", "Elden Ring tem easter egg escondido")):
        assert not a03_estrategista.barrada(ctx.cfg, empresa, titulo), titulo
    assert a03_estrategista.noticia(ctx, {"empresa": "GTA VI", "noticias": [{"titulo": "GTA 6 tem segredo vazado", "url": "https://x"}]}, "G") is None


def test_nota_sobe_com_publico_e_prova_do_nicho(ctx):
    p = _pauta()
    prova = [{"id": "v", "titulo": "Minecraft", "relativo": 6.0, "canal": "C", "views": 1, "url": "https://youtu.be/v"}]
    sem, com = (a13_ideias.pontuar(ctx.cfg, p, p["noticias"][0], "G", x) for x in ([], prova))
    assert com[0] > sem[0] and "6,0 vezes" in com[2] and "400.000" in com[2]


def test_formulacao_escrita_por_uma_sessao(ctx, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    boas, _ = a13_ideias.montar(ctx.cfg, [_pauta(titulos=("Jogadores acham easter egg em Minecraft", "Minecraft ganha missão nova de Natal"))], None, [])
    assert a13_ideias.formular(ctx, boas)[0][0].get("formulacao") is None and any("ANTHROPIC_API_KEY" in a for a in ctx.avisos)
    f = {"serve": True, "pergunta": "O que há lá?", "titulo": "O quarto que Minecraft não quer que você ache", "texto_thumbnail": "Porta 13", "gatilho": "curiosidade", "hipotese": "x"}
    ctx.salvar("13_formulacao", {"ideias": [{**f, "url": boas[0]["noticia"]["url"]}, {**f, "url": boas[1]["noticia"]["url"], "serve": False}]})
    ok, fora = a13_ideias.formular(ctx, boas)
    assert len(ok) == 1 and ok[0]["formulacao"]["texto_thumbnail"] == "Porta 13" and len(fora) == 1


# ---------- passo 3

ANATOMIA = {"gancho": {"formula": "numero_choque", "fim_s": 12}, "promessa": {"abre_s": 15, "adiada_s": [200, 390], "entrega_s": 540},
            "loops": [{"abre_s": 15, "fecha_s": 540, "tipo": "pergunta"}, {"abre_s": 130, "fecha_s": 260, "tipo": "misterio"}],
            "mini_ganchos_s": [60, 110, 170, 230, 300, 360, 420, 480], "viradas_s": [250, 430], "cta": [{"s": 300, "tipo": "patrocinio"}, {"s": 590, "tipo": "inscrever"}],
            "blocos": [{"ini_s": a, "fim_s": b, "funcao": f} for a, b, f in ((0, 60, "contexto"), (60, 200, "passo"), (200, 280, "virada"), (280, 320, "patrocinio"), (320, 520, "prova"), (520, 600, "resposta"))]}
VIDEO = {"id": "abc", "url": "https://youtu.be/abc", "canal": "C", "duracao_s": 600, "tema": "jogos", "views": 10, "relativo": 4.0}


def _falas():
    return [{"t": t, "texto": "mas veja este número 42 por que ele importa" if t % 50 == 0 else "uma fala comum sobre qualquer coisa do dia"} for t in range(0, 600, 5)]


@pytest.mark.parametrize("nome,texto", [
    ("a.srt", "\n\n".join(f"{n}\n00:00:{n:02d},500 --> 00:00:{n + 1:02d},000\nfala {n}" for n in range(1, 8))),
    ("a.vtt", "WEBVTT\n\n" + "\n\n".join(f"00:{n:02d}.500 --> 00:{n + 1:02d}.000 align:start\n<c>fala</c> {n}" for n in range(1, 8))),
    ("a.txt", "\n".join(f"0:{n:02d}\nfala {n}" for n in range(1, 8))), ("b.txt", "\n".join(f"0:{n:02d} fala {n}" for n in range(1, 8))),
    ("a.json", json.dumps([{"t": n, "texto": f"fala {n}"} for n in range(1, 8)]))])
def test_le_legenda_em_todos_os_formatos(tmp_path, nome, texto):
    (tmp_path / nome).write_text(texto, encoding="utf-8")
    falas = a14_anatomia.ler_legenda(tmp_path / nome)
    assert len(falas) == 7 and falas[0]["texto"] == "fala 1" and int(falas[-1]["t"]) == 7


def test_legenda_copiada_ignora_o_tempo_por_extenso(tmp_path):
    arq = tmp_path / "v.txt"
    arq.write_text("\n".join(f"{n}:03\n{n} minutos e 3 segundos\nfala número {n}" for n in range(2, 9)), encoding="utf-8")
    assert [f["texto"] for f in a14_anatomia.ler_legenda(arq)] == [f"fala número {n}" for n in range(2, 9)]


def test_medicao_sem_interpretar():
    m = a14_anatomia.medir(_falas(), 600)
    assert m["palavras_por_minuto"] > 80 and len(m["numeros_s"]) == 12 and m["virada_s"][:2] == [0, 50] and sum(m["ritmo_por_decimo"]) == pytest.approx(10, abs=.1)


def test_analise_incoerente_ou_com_texto_e_barrada():
    assert a14_anatomia.validar(ANATOMIA, 600) == []
    assert a14_anatomia.validar({**ANATOMIA, "resumo": "o vídeo conta que"}, 600)
    assert a14_anatomia.validar({**ANATOMIA, "loops": [{"abre_s": 10, "fecha_s": 12, "tipo": "pergunta"}]}, 600)
    assert a14_anatomia.validar({**ANATOMIA, "loops": [{"abre_s": 10, "fecha_s": 90, "tipo": "uma frase copiada do vídeo"}]}, 600)
    assert a14_anatomia.validar({**ANATOMIA, "viradas_s": [900]}, 600) and a14_anatomia.validar({}, 600)
    assert a14_anatomia.validar({**ANATOMIA, "blocos": ANATOMIA["blocos"][:3]}, 600)


def test_molde_vira_plano_e_varia_a_cada_uso(ctx):
    m = a14_anatomia.fazer_molde(ANATOMIA, a14_anatomia.medir(_falas(), 600), VIDEO)
    assert m["referencia"]["url"] == VIDEO["url"] and "patrocinio" not in [b["funcao"] for b in m["blocos"]]
    assert sum(b["parte"] for b in m["blocos"]) == pytest.approx(1, abs=.01) and 4 <= len(m["blocos"]) <= 8 and m["tempo_com_loop_aberto"] > .8
    assert "fala" not in json.dumps(m, ensure_ascii=False)
    planos = [a14_anatomia.aplicar(ctx.cfg, m, n) for n in range(3)]
    tamanhos = [[b["palavras"] for b in p["blocos"]] for p in planos]
    assert tamanhos[0] != tamanhos[1] != tamanhos[2] and all(abs(sum(t) - 1800) < 10 for t in tamanhos)
    p = planos[0]
    assert p["blocos"][0]["parte"] == "comeco" and p["blocos"][-1]["parte"] == "fim" and p["entrega_bloco"] == len(p["blocos"])
    assert any(l["abre_bloco"] < l["fecha_bloco"] for l in p["loops"]) and "abre no bloco" in a14_anatomia.instrucoes(p)


def test_anatomia_do_arquivo_ao_banco(ctx, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(a14_anatomia, "SEMENTES", ctx.raiz / "nada.json")
    esp = {"virais": [VIDEO]}
    r = a14_anatomia.executar(ctx, esp)
    assert r["referencias"][0]["situacao"] == "falta a legenda" and "data/legendas/abc.txt" in r["faltam"][0]
    pasta = ctx.raiz / "data" / "legendas"
    (pasta / "abc.json").write_text(json.dumps(_falas()), encoding="utf-8")
    assert "ANTHROPIC_API_KEY" in a14_anatomia.executar(ctx, esp)["referencias"][0]["motivo"]
    (pasta / "abc.anatomia.json").write_text(json.dumps(ANATOMIA), encoding="utf-8")
    r = a14_anatomia.executar(ctx, esp)
    assert r["referencias"][0]["situacao"] == "molde novo"
    guardado = ctx.db.todos("SELECT * FROM moldes")
    assert guardado[0]["video_ref"] == VIDEO["url"] and "fala comum" not in guardado[0]["dados"]
    assert a14_anatomia.plano(ctx, {"molde": r["moldes"][0]["id"]})["molde"] == r["moldes"][0]["id"] and a14_anatomia.plano(ctx, {}) is None


def test_moldes_que_vem_com_o_projeto_sao_validos(ctx):
    a14_anatomia.semear(ctx.db)
    for m in a14_anatomia.moldes(ctx.db):
        assert a14_anatomia.aplicar(ctx.cfg, m)["blocos"] and m["referencia"]["url"].startswith("https://youtu.be/")


def test_gate_do_molde_e_da_copia(ctx, roteiro):
    plano = {"blocos": [{"n": n, "palavras": 20} for n in (1, 2, 3)], "loops": [{"abre_bloco": 1, "fecha_bloco": 3}]}
    assert gates.molde(roteiro, None) == [] and any("loop" in e for e in gates.molde(roteiro, plano))
    roteiro["loops"] = [{"pergunta": "Bastou?", "abre_bloco": 1, "fecha_bloco": 3}]
    assert gates.molde(roteiro, plano) == []
    roteiro["loops"][0]["fecha_bloco"] = 1
    assert any("atravessa" in e for e in gates.molde(roteiro, plano))
    roteiro["blocos"][1]["narracao"] += " palavra" * 90
    assert any("bloco 2" in e for e in gates.molde(roteiro, plano))
    assert gates.copia(roteiro, [{"texto": "Em 2024 a receita chegou a R$ 38 bilhões e subiu"}]) and not gates.copia(roteiro, [{"texto": "outra coisa"}])


# ---------- passo 4

def _titulos():
    c = lambda letra, titulo, texto, gatilho, destaque="": {"letra": letra, "titulo": titulo, "texto_thumbnail": texto, "destaque_thumbnail": destaque, "foto_thumbnail": "calculator",
                                                            "gatilho": gatilho, "hipotese": "quem viu a notícia quer saber o motivo"}
    return {"combinacoes": [c("A", "Por que a receita recorde não bastou?", "Não bastou", "contraste"), c("B", "A receita de R$ 38 bilhões que virou problema", "Virou problema", "numero", "R$ 38 bi"),
                            c("C", "Quem ficou com a receita da empresa?", "Cadê o dinheiro", "curiosidade")], "escolhida": "A", "motivo": "x", "abertura_descricao": "x", "hashtags": [], "tags": []}


def test_gate_das_combinacoes(roteiro, dossie):
    t = _titulos()
    t["combinacoes"][1]["destaque_thumbnail"] = "38 bilhões"
    assert gates.combinacoes(t, roteiro, dossie) == []
    for campo, valor, erro in (("titulo", "A receita de R$ 90 bilhões que sumiu", "sem fonte"), ("titulo", "O segredo que mudou o Brasil inteiro", "não cita"), ("hipotese", "", "hipótese"),
                               ("titulo", "Você não vai acreditar nesta receita", "isca"), ("texto_thumbnail", "um dois três quatro cinco", "celular")):
        ruim = json.loads(json.dumps(t))
        ruim["combinacoes"][0][campo] = valor
        assert any(erro in e for e in gates.combinacoes(ruim, roteiro, dossie)), erro
    assert gates.combinacoes({**t, "combinacoes": t["combinacoes"][:1]}, roteiro, dossie)


def test_combinacoes_viram_capas_e_registro(ctx, roteiro, dossie, monkeypatch):
    t = _titulos()
    t["combinacoes"][1]["destaque_thumbnail"] = "38 bilhões"
    ctx.salvar("06_titulo", t)
    monkeypatch.setattr(a06_titulo_thumb.fotos, "buscar", lambda *a: {"arquivo": "f", "obra": "Foto", "autor": "Z", "licenca": "CC0", "url": "u"})
    monkeypatch.setattr(a06_titulo_thumb.animacao, "capa", lambda destino, *a, **k: destino.write_bytes(b"png"))
    r = a06_titulo_thumb.executar(ctx, {"roteiro": roteiro, "dossie": dossie, "combo": {"paleta": "grafite_azul"}})
    assert r["escolhido"].startswith("Por que a receita") and r["texto_thumbnail"] == "Não bastou" and r["credito_capa"]["autor"] == "Z"
    assert all((ctx.pasta / f"thumbnail_{x}.png").exists() for x in "ABC")
    a06_titulo_thumb.publicada(ctx, r["escolhido"])
    assert [(l["letra"], l["veredito"]) for l in a10_analista.hipoteses(ctx.db)] == [("A", "sem CTR ainda")]
    t["escolhida"] = "Z"
    ctx.salvar("06_titulo", t)
    with pytest.raises(GateReprovado):
        a06_titulo_thumb.executar(ctx, {"roteiro": roteiro, "dossie": dossie, "combo": {}})


def test_ctr_confirma_ou_nega_a_hipotese(ctx):
    for n, (gatilho, ctr) in enumerate((("numero", 8), ("numero", 9), ("curiosidade", 4), ("curiosidade", 5), ("conflito", 6))):
        ctx.db.salvar_video(f"v{n}", youtube_id=f"y{n}", pilar="F", gancho="aposta")
        ctx.db.exe("INSERT INTO combinacoes(video_id,letra,titulo,gatilho,hipotese,publicada) VALUES(?,?,?,?,?,1)", (f"v{n}", "A", f"T{n}", gatilho, "h"))
        ctx.db.exe("INSERT INTO metricas VALUES(?,?,?,?,?,?,?)", (f"v{n}", "7d", dias(0), 10, 1, 40, ctr))
    v = {l["video_id"]: l["veredito"] for l in a10_analista.hipoteses(ctx.db)}
    assert v["v1"] == "confirmada" and v["v2"] == "não confirmada" and v["v4"] == "dentro da média"
    assert a10_analista.aprender_combinacoes(ctx.db)[0].startswith("CTR por gatilho de título e capa: numero foi melhor (2 vídeos), 1,9 vezes")


# ---------- passo 5

def _ranking(n=12):
    temas = [("jogos", "G", "jogos"), ("tecnologia", "F", "tecnologia"), ("negocios", "A", "varejo"), ("negocios", "B", "bancos")]
    return [{**_pauta(f"Assunto {i}", temas[i % 4][2], temas[i % 4][1]), "ideia": True, "pilar": temas[i % 4][1], "tema": temas[i % 4][0], "nota": 90 - i, "justificativa": "x", "links": [],
             "manchetes": [], "formulacao": None} | {"noticia": {"titulo": f"Notícia {i}", "url": f"https://x/n{i}", "fonte": "F", "data": dias(1)}} for i in range(n)]


def _molde(ctx, nome, tema="jogos"):
    m = {**a14_anatomia.fazer_molde(ANATOMIA, a14_anatomia.medir(_falas(), 600), VIDEO), "id": nome, "tema": tema}
    a14_anatomia._salvar(ctx.db, m, ANATOMIA)


def test_calendario_respeita_rotacao_e_nunca_repete_o_molde_em_seguida(ctx):
    for m in ("m1", "m2", "m3"):
        _molde(ctx, m)
    r = a15_calendario.executar(ctx, {"ranking": _ranking()})
    itens = a15_calendario.ler(ctx.db)
    assert len(r["itens"]) == len(itens) == 7 and len({i["data"] for i in itens}) == 7 and {i["status"] for i in itens} == {"ideia"}
    assert len({i["ideia"]["noticia"]["url"] for i in itens}) == 7
    temas = [i["tema"] for i in itens[:5]]
    assert sorted(temas) == ["jogos", "jogos", "negocios", "tecnologia", "tecnologia"]
    for a, b in zip(itens, itens[1:]):
        assert variacao.trio(a) != variacao.trio(b) and a["molde"] != b["molde"] and a["gancho"] != b["gancho"]


def test_status_do_calendario_segue_o_pipeline(ctx):
    a15_calendario.executar(ctx, {"ranking": _ranking()})
    item = a15_calendario.proximo(ctx)
    p = a03_estrategista.executar(ctx, {}, {"ranking": _ranking()}, item)["escolhida"]
    assert p["empresa"] == item["pauta"]["empresa"] and p["categoria"] in ("20", "27")
    assert a15_calendario.combo(ctx, p, item) == item["combo"]
    a15_calendario.marcar(ctx, "em produção", item["id"])
    assert a15_calendario.proximo(ctx)["id"] != item["id"]
    a15_calendario.executar(ctx, {"ranking": _ranking()})  # refazer o calendário não mexe no que está em produção
    itens = a15_calendario.ler(ctx.db)
    assert [i["status"] for i in itens].count("em produção") == 1 and len({i["ideia"]["noticia"]["url"] for i in itens}) == len(itens)
    ctx.db.salvar_video(ctx.video_id, youtube_id="y", publicado=dias(0), empresa=p["empresa"], pilar=p["pilar"], criado=dias(0))
    a15_calendario.atualizar(ctx)
    assert [i["status"] for i in a15_calendario.ler(ctx.db)].count("publicado") == 1


def test_item_que_falhou_vai_para_o_fim_da_fila(ctx):
    a15_calendario.executar(ctx, {"ranking": _ranking()})
    item = a15_calendario.proximo(ctx)
    a15_calendario.marcar(ctx, "em produção", item["id"])
    a15_calendario.marcar(ctx, "ideia", motivo="dossiê com poucos fatos")
    assert a15_calendario.proximo(ctx)["id"] != item["id"]
    r = a15_calendario.executar(ctx, {"ranking": _ranking(5)})
    com_data = [i["data"] for i in r["itens"] if i["data"]]
    assert len(com_data) == len(set(com_data))  # a pauta que voltou nunca divide a data com outra
    volta = next(i for i in r["itens"] if i["id"] == item["id"])
    assert volta["motivo"] and volta["data"] == max(com_data)


def test_ciclo_usa_a_pauta_e_o_molde_do_calendario_e_devolve_se_parar(ctx, roteiro, monkeypatch, tmp_path):
    visto = {}
    def falta(texto):
        raise FaltaCredencial(texto)
    monkeypatch.setattr(pipeline, "RAIZ", tmp_path)
    monkeypatch.setattr(pipeline, "contexto", lambda *a: ctx)
    monkeypatch.setattr(pipeline, "preparar", lambda c: None)
    monkeypatch.setattr(pipeline.relatorio, "escrever", lambda *a: tmp_path / "r.md")
    fala = {"a10_analista": lambda c: {}, "a01_radar": lambda c: {"empresas": [], "youtube": []}, "a12_espiao": lambda c: falta("sem chave"), "a02_engenharia": lambda *a: {},
            "a13_ideias": lambda *a: {"ranking": _ranking()}, "a14_anatomia": lambda c, *a: a14_anatomia.semear(c.db) or {}, "a04_pesquisador": lambda *a: {},
            "a03_estrategista": lambda c, radar, ideias, item: {"escolhida": item["pauta"]},
            "a05_roteirista": lambda c, base: visto.update(base) or falta("ANTHROPIC_API_KEY ausente")}
    for nome, f in fala.items():
        monkeypatch.setattr(getattr(pipeline, nome), "executar", f)
    monkeypatch.setattr(pipeline.a04_pesquisador, "checar", lambda *a: {"fatos": [{}] * 8})
    marcados = []
    marcar = a15_calendario.marcar
    monkeypatch.setattr(pipeline.a15_calendario, "marcar", lambda c, status, *a, **k: marcados.append(status) or marcar(c, status, *a, **k))
    fim = pipeline.ciclo()[2]
    assert fim["status"] == "parado" and "ANTHROPIC" in fim["motivo"] and marcados == ["em produção", "ideia"]
    assert any("12_espionagem parou" in a for a in ctx.avisos)  # passo que ajuda não segura o ciclo
    item = next(l for l in a15_calendario.ler(ctx.db) if l["video_id"] == ctx.video_id)  # falta de chave não tira a vez da pauta
    assert item["status"] == "ideia" and item["motivo"] is None and visto["molde"]["molde"] == item["molde"] and visto["molde"]["blocos"]


def test_gate_barra_trio_repetido(ctx):
    c = {**variacao.sortear("G", [], ["m1"]), "pilar": "G"}
    assert any("pilar, gancho e molde" in e for e in gates.variacao(ctx.cfg, c, [c]))


# ---------- relatório

def test_relatorio_do_planejamento(ctx, monkeypatch):
    monkeypatch.setattr(a14_anatomia, "SEMENTES", ctx.raiz / "nada.json")
    canais = [a12_espiao.enriquecer(_canal(n), AGORA) for n in ("X", "Y", "Z")]
    esp = {"em": dias(0), "canais": [{"tema": "ia", "nome": c["nome"], **a12_espiao.resumir(c), "evolucao": None, "melhores": []} for c in canais],
           "temas": {"ia": a12_espiao.analisar_tema(canais, [])}, "sem_cobertura": [], "virais": [], "falhas": []}
    _molde(ctx, "m1")
    ideias = {"ranking": [{**i, "parcelas": {k: 1.0 for k in ctx.cfg["ideias"]["pesos"]}, "evidencias": [{"tipo": "notícia", "url": "https://x"}]} for i in _ranking(3)], "recusadas": [], "vencedora": None}
    d = {"12_espionagem": esp, "13_ideias": ideias, "14_anatomia": a14_anatomia.executar(ctx), "15_calendario": a15_calendario.executar(ctx, ideias)}
    texto = relatorio.metodo(ctx, d).read_text(encoding="utf-8")
    assert all(t in texto for t in ("## 1. Canais", "## 2. Ideias", "## 3. Moldes", "## 4. Título", "## 5. Calendário", "`m1`"))
    publico = (ctx.raiz / "planejamento" / f"{datetime.now():%Y-%m-%d}.md").read_text(encoding="utf-8")
    assert "## 5. Calendário" in publico and "Canais: X, Y, Z." in publico and "Inscritos" not in publico
    assert "views" not in (ctx.raiz / "planejamento" / "calendario.json").read_text(encoding="utf-8")


# ---------- títulos sugeridos de fora (pautas.yaml)

def _sugestao(assunto, titulo, n=2, **k):
    return {"origem": "MESTRE", "assunto": assunto, "setor": "jogos", "termos": [assunto], "pilar": "G", "titulo": titulo, "pergunta": "O quê?", "texto_thumbnail": "Capa",
            "gatilho": "curiosidade", "hipotese": "h", "noticia": {"titulo": f"{assunto} em alta", "url": f"https://x/{assunto}", "data": dias(n)[:10], "fonte": "A"}} | k


def test_titulo_sugerido_passa_pelas_mesmas_barreiras(ctx, monkeypatch):
    import yaml
    lista = [_sugestao("Zelda", "Por que Zelda voltou ao topo?"), _sugestao("Roblox", "Se o Roblox é grátis, quem paga a conta?"), _sugestao("Mario", "Testei o novo Mario"),
             _sugestao("GTA VI", "O final de GTA 6 explicado"), _sugestao("Pong", "Por que Pong ainda vende?", n=60), _sugestao("Doom", "Por que Doom roda em tudo?", setor="tecnologia"),
             {"origem": "Lista de truques", "fora": "sem assunto único"}]
    (ctx.raiz / "pautas.yaml").write_text(yaml.safe_dump(lista, allow_unicode=True), encoding="utf-8")

    def medir(ctx, ps, **k):
        if ps[0]["empresa"] == "Roblox":
            raise ErroModulo("youtube", "teto")
        return [{**ps[0], "publico": {"videos": 9, "mediana": 50000, "exemplos": []}}]
    monkeypatch.setattr(a03_estrategista, "medir_publico", medir)
    feitos = [{"empresa": "Doom", "titulo": "Doom em tudo", "criado": dias(2), "pilar": "G"}]
    boas, fora = a13_ideias.candidatas(ctx, {"youtube": None}, None, feitos)
    assert [i["formulacao"]["titulo"] for i in boas] == ["Por que Zelda voltou ao topo?"] and boas[0]["nota"] > 0 and boas[0]["evidencias"]
    motivos = {f["pauta"]: f["motivo"] for f in fora}
    assert "falta medir" in motivos["Se o Roblox é grátis, quem paga a conta?"] and "bastidor" in motivos["Testei o novo Mario"]
    assert "Rockstar" in motivos["O final de GTA 6 explicado"] and "30 dias" in motivos["Por que Pong ainda vende?"]
    assert "pouco tempo" in motivos["Por que Doom roda em tudo?"] and motivos["Lista de truques"] == "sem assunto único"


def test_pautas_do_projeto_tem_tudo_que_o_agente_le():
    import yaml
    from src.core.config import RAIZ
    for c in yaml.safe_load((RAIZ / "pautas.yaml").read_text(encoding="utf-8")):
        if not c.get("fora"):
            assert {"assunto", "setor", "termos", "pilar", "titulo", "pergunta", "texto_thumbnail", "gatilho", "hipotese", "noticia", "fatos"} <= set(c)
            assert len(c["titulo"]) <= 60 and c["noticia"]["url"].startswith("https://") and all(f.get("url") or f["texto"] for f in c["fatos"])


def test_trava_de_monetizacao_vale_para_qualquer_assunto(ctx):
    barra = lambda t: a03_estrategista.barrada(ctx.cfg, "Roblox", t)
    assert barra("Como ganhar dinheiro no Roblox dormindo") and barra("Roblox: gameplay completo sem comentários")
    assert not barra("Roblox quer ganhar dinheiro com anúncios") and not barra("Jogo de pirata bate recorde no Roblox")


def test_canal_brasileiro_sem_pais_conta_pela_lingua(ctx):
    base = a12_espiao.enriquecer(_canal(titulo=lambda i: f"Por que o Roblox não para de crescer {i}", views=lambda i: 30000), AGORA)
    a12_espiao._guardar(ctx, {**base, "pais": None}, "tecnologia", dias(0))
    a12_espiao._guardar(ctx, {**base, "id": "EN", "pais": None, "videos": [{**v, "id": "en" + v["id"], "titulo": "Why Roblox keeps growing"} for v in base["videos"]]}, "tecnologia", dias(0))
    achados = a03_estrategista.conhecidos(ctx, {"youtube": None}, ["Roblox"])
    assert achados and all("Por que" in v["titulo"] for v in achados)


# ---------- monetização

@pytest.mark.parametrize("frase, motivo", [
    ("Que merda de lançamento.", "palavrão"), ("O chefe termina decapitado na tela.", "violência"), ("Veja como invadir uma conta da PSN.", "acesso não autorizado"),
    ("Baixe o mod menu e vença.", "trapaça"), ("Pare de tomar o remédio.", "saúde"), ("Comente EU QUERO que eu mando o link.", "engajamento")])
def test_fala_que_tira_anuncio_reprova(roteiro, frase, motivo):
    roteiro["blocos"][1]["narracao"] += " " + frase
    assert any(motivo in e for e in gates.linguagem(roteiro))


def test_assunto_serio_tratado_com_cuidado_passa(roteiro):
    roteiro["blocos"][1]["narracao"] += (" Golpistas roubam contas por mensagem falsa. Veja como proteger a sua. O programa executou a ordem. "
                                         "O estudo ouviu um médico. Comente qual jogo vem agora.")
    assert gates.linguagem(roteiro) == []


def test_ler_a_noticia_reprova(roteiro, dossie):
    lida = "A empresa informou nesta quinta que vai fechar todas as lojas do interior do estado até o fim do próximo mês"
    dossie["fatos"][0]["trecho"] = lida
    roteiro["blocos"][1]["narracao"] += " As lojas do interior do estado vão fechar."
    assert gates.fatos(roteiro, dossie) == []
    roteiro["blocos"][1]["narracao"] += " " + lida + "."
    assert any("trecho da notícia" in e for e in gates.fatos(roteiro, dossie))


def test_tema_sem_anuncio_nao_vira_pauta(ctx):
    barra = lambda t: a03_estrategista.barrada(ctx.cfg, "OpenAI", t)
    assert barra("IA cria nudes falsos de atriz") and barra("Como hackear a IA do vizinho") and not barra("IA ajuda a barrar golpes no WhatsApp")


# ---------- pauta aprovada pelo dono

def test_pauta_aprovada_entra_sem_publico_medido_mas_nao_passa_das_travas(ctx, monkeypatch):
    import yaml
    dia = dias(-3)[:10]
    lista = [_sugestao("Roblox", "Se o Roblox é grátis, quem paga a conta?", aprovada=dia), _sugestao("GTA VI", "O final de GTA 6 explicado", aprovada=dia),
             _sugestao("Pong", "Por que Pong ainda vende?", n=60, aprovada=dia)]
    (ctx.raiz / "pautas.yaml").write_text(yaml.safe_dump(lista, allow_unicode=True), encoding="utf-8")

    def medir(*a, **k):
        assert k["minimo"] is False
        raise ErroModulo("youtube", "teto")
    monkeypatch.setattr(a03_estrategista, "medir_publico", medir)
    boas, fora = a13_ideias.candidatas(ctx, {"youtube": None}, None, [])
    assert [(i["empresa"], i["dia"]) for i in boas] == [("Roblox", dia)]
    assert "público não medido" in boas[0]["justificativa"] and "aprovada pelo dono" in boas[0]["justificativa"]
    assert len(fora) == 2


def test_dia_marcado_pelo_dono_e_respeitado_mesmo_fora_da_janela(ctx):
    for m in ("m1", "m2", "m3"):
        _molde(ctx, m)
    livres = a03_estrategista.calendario(ctx.cfg, 12)
    r = _ranking()
    r[8] |= {"dia": livres[2][:10], "nota": 1}
    r[9] |= {"dia": livres[10][:10], "nota": 1}
    a15_calendario.executar(ctx, {"ranking": r})
    datas = {i["ideia"]["empresa"]: i["data"] for i in a15_calendario.ler(ctx.db)}
    assert datas["Assunto 8"] == livres[2] and datas["Assunto 9"] == livres[10] and len(datas) == 8 and len(set(datas.values())) == 8


def test_busca_escolhe_termo_medido_e_tira_tag_que_o_video_nao_responde(ctx, roteiro):
    roteiro["historia"]["termos"] = ["GTA VI"]
    roteiro["gancho"], roteiro["blocos"][0]["narracao"] = "GTA VI esconde carros de cinema.", "O carro do Paul Walker está numa garagem."
    for n, (t, v) in enumerate([("GTA 6: carros escondidos", 9000), ("Carros escondidos no GTA VI", 5000), ("Mapa do GTA 6", 100)]):
        ctx.db.exe("INSERT INTO radar_videos VALUES(?,?,?,?)", (f"r{n}", dias(0), t, v))
    t = {"escolhido": "Os carros escondidos em GTA VI", "abertura_descricao": "Veja onde estão.", "tags": ["gta 6 carros escondidos", "gta 6 dinheiro infinito", "gta 6 paul walker"]}
    r = a16_busca.executar(ctx, t, roteiro)
    assert r["principal"]["termo"] == "gta 6 carros escondidos" and r["principal"]["mediana"] == 7000 and r["principal"]["videos"] == 2
    assert r["nao_respondidos"] == ["gta 6 dinheiro infinito"] and "gta 6 dinheiro infinito" not in r["tags"]
    sem = next(m for m in r["secundarios"] if m["termo"] == "gta 6 paul walker")
    assert not sem["medido"] and sem["mediana"] is None and sem["justificativa"].startswith("não verificado")
    assert any("começo da descrição" in a for a in r["ajustes"]) and any("capítulo" in a for a in r["ajustes"]) and not any("título" in a for a in r["ajustes"])
    assert ctx.ler("06_busca") == r and a16_busca.analisar(ctx.db, {**t, "tags": r["tags"]}, roteiro)["tags"] == r["tags"]


def test_busca_que_ja_trouxe_publico_passa_na_frente(ctx, roteiro):
    t = {"escolhido": "A receita recorde", "tags": ["receita recorde", "receita 2024"]}
    ctx.db.exe("INSERT INTO buscas VALUES('v1','7d','receita em 2024',40)")
    ctx.db.exe("INSERT INTO buscas VALUES('v1','24h','receita em 2024',10)")
    r = a16_busca.analisar(ctx.db, t, roteiro)
    assert r["principal"]["termo"] == "receita 2024" and r["principal"]["no_canal"] == 40 and "receita em 2024 (40 visualizações)" in a16_busca.historico(ctx.db)


def test_titulo_e_refeito_uma_vez_pela_busca(ctx, roteiro, dossie, monkeypatch):
    base = {**_titulos(), "tags": ["receita"], "abertura_descricao": "Os números vieram bons."}
    base["combinacoes"][1]["destaque_thumbnail"] = "38 bilhões"
    pedidos = []
    monkeypatch.setattr(a06_titulo_thumb.llm, "gerar_json", lambda c, s, p, e, rotulo: pedidos.append(p) or ({**base, "abertura_descricao": "A receita subiu."} if len(pedidos) > 1 else base))
    r = a06_titulo_thumb._escrever(ctx, {"roteiro": roteiro, "dossie": dossie, "pauta": {"empresa": "X"}, "engenharia": {}})
    assert len(pedidos) == 2 and "busca principal" in pedidos[1] and r["abertura_descricao"] == "A receita subiu."


def _medidos(db, dim, valores):
    for n, (g, ret) in enumerate(valores):
        db.salvar_video(f"m{n}", **{dim: g}, youtube_id=f"y{n}", publicado=dias(9), titulo=f"T{n}")
        db.exe("INSERT INTO metricas VALUES(?,?,?,?,?,?,?)", (f"m{n}", "7d", dias(0), 10, 1, ret, None))


def test_retencao_do_canal_muda_nota_e_rodizio(ctx):
    ideias = [{"pilar": p, "pilar_nome": p, "nota": 60, "parcelas": {}, "justificativa": ""} for p in "GF"]
    assert [i["nota"] for i in a13_ideias.pelo_canal(ctx.db, copy.deepcopy(ideias))] == [60, 60] and a15_calendario.melhor_molde(ctx.db) is None
    _medidos(ctx.db, "pilar", [("G", 50), ("G", 50), ("F", 40), ("F", 40)])
    r = a13_ideias.pelo_canal(ctx.db, ideias)
    assert [(i["pilar"], i["nota"]) for i in r] == [("G", 62), ("F", 58)] and "segura 50%" in r[0]["justificativa"]
    hist = [{**dict.fromkeys(variacao.DIMENSOES, "x"), "molde": m} for m in ("b", "a")]
    assert variacao.sortear("G", hist, ["a", "b"], "b")["molde"] == "a"  # o melhor também não se repete em seguida
    assert variacao.sortear("G", [{**hist[0], "molde": "c"}, *hist], ["a", "b", "c"], "b")["molde"] == "b"


def test_metricas_manuais_completam_sem_apagar(ctx):
    _medidos(ctx.db, "pilar", [("G", 50)])
    arq = ctx.raiz / "data" / "metricas_manuais.csv"
    arq.parent.mkdir(exist_ok=True)
    arq.write_text("youtube_id;janela;views;minutos;retencao;ctr\ny0;7d;;;;4,8\nnada;7d;1;;;\ny0;30d;1;;;\n", encoding="utf-8")
    assert a10_analista.manuais(ctx) == 1 and sum("ignorada" in a for a in ctx.avisos) == 2
    m = ctx.db.todos("SELECT * FROM metricas")[0]
    assert (m["views"], m["retencao"], m["ctr"]) == (10, 50, 4.8)


def test_analista_guarda_origem_e_busca(ctx, monkeypatch):
    ctx.db.salvar_video("v1", youtube_id="y1", publicado=dias(2), titulo="T")

    class Falso:
        def reports(self): return self
        def query(self, **k): self.k = k; return self
        def execute(self):
            d = self.k.get("dimensions")
            assert self.k["filters"].startswith("video==y1")
            if d == "insightTrafficSourceDetail":
                assert self.k["filters"].endswith(";insightTrafficSourceType==YT_SEARCH") and self.k["maxResults"] == 25
                return {"rows": [["gta 6 carros", 7]]}
            return {"rows": [["YT_SEARCH", 7, 3], ["SHORTS", 5, 1]] if d else [[12, 4, 41]] if "Percentage" in self.k["metrics"] else [[300, 4.2]]}
    monkeypatch.setattr(a10_analista.youtube, "analytics", lambda: Falso())
    r = a10_analista.executar(ctx)
    assert r["medidos"][0]["origens"] == {"YT_SEARCH": 7, "SHORTS": 5} and r["medidos"][0]["ctr"] == 4.2
    assert a16_busca.procurados(ctx.db) == [{"termo": "gta 6 carros", "views": 7}]


def test_segunda_conta_tem_login_separado(tmp_path, monkeypatch):
    monkeypatch.setattr(youtube, "RAIZ", tmp_path)
    monkeypatch.setattr(youtube, "TOKEN", tmp_path / "secrets" / "token.json")
    monkeypatch.delenv("YOUTUBE_CLIENT_SECRETS", raising=False)
    (tmp_path / "secrets" / "outra").mkdir(parents=True)
    (tmp_path / "secrets" / "client_secret.json").write_text("{}")
    with pytest.raises(FaltaCredencial):
        youtube.cliente_oauth("outra")  # não cai no arquivo do canal principal
    novo = tmp_path / "secrets" / "outra" / "client_secret_123.json"
    novo.write_text("{}")
    assert youtube.cliente_oauth("outra") == novo
    assert youtube.cliente_oauth() == tmp_path / "secrets" / "client_secret.json"
    with pytest.raises(FaltaCredencial, match="--conta outra"):
        youtube.credenciais(conta="outra")
    with pytest.raises(ErroModulo):
        youtube.pasta_conta("../fora")


def test_conferir_recusa_a_segunda_conta_no_mesmo_canal():
    class Falso:
        def __init__(self, i): self.i = i
        def channels(self): return self
        def list(self, **k): return self
        def execute(self):
            return {"items": [{"id": self.i, "snippet": {"title": "T"}, "status": {}, "statistics": {}}] if self.i else []}
    assert youtube.conferir("outra", lambda c: Falso(c or "principal"))["id"] == "outra"
    with pytest.raises(ErroModulo, match="canal principal"):
        youtube.conferir("outra", lambda c: Falso("mesmo"))
    with pytest.raises(ErroModulo, match="não tem canal"):
        youtube.conferir("outra", lambda c: Falso(None))
