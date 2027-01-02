import copy
import json
from datetime import datetime, timedelta, timezone

import pytest

from conftest import VIS

from src import direcao, gates, pacote, variacao
from src.agents import a01_radar, a03_estrategista, a04_pesquisador, a05_roteirista, a07_voz, a08_editor, a09_publicador, a10_analista
from src.core import custos
from src.core.erros import ErroModulo, GateReprovado, TetoCusto
from src.core.numeros import casa, extrair, reais
from src.ganchos import GANCHOS


@pytest.mark.parametrize("texto,valor", [("R$ 3,2 bilhões", 3.2e9), ("1.234,5", 1234.5), ("15%", 15), ("2 mil lojas", 2000), ("em 2024", 2024)])
def test_extrair(texto, valor):
    assert extrair(texto)[0]["valor"] == pytest.approx(valor)


def test_arredondamento_so_ate_a_precisao_escrita():
    ref = [{"valor": 3.187e9}]
    assert casa(extrair("R$ 3,2 bilhões")[0], ref)
    assert not casa(extrair("R$ 3,3 bilhões")[0], ref)
    assert not casa(extrair("R$ 3,20 bilhões")[0], ref)


def test_reais():
    assert reais(1.5e9) == "R$ 1,5 bilhão"
    assert reais(-2.3e6) == "-R$ 2,3 milhões"


def test_28_ganchos():
    assert len(GANCHOS) == 28


def test_variacao_nunca_repete_em_seguida():
    hist = []
    for n in range(12):
        combo = variacao.sortear("ABCDEF"[n % 6], hist)
        if hist:
            assert variacao.diferencas(combo, hist[0]) >= 3
        hist.insert(0, combo)


def test_gate_variacao_barra_repeticao(ctx):
    c = variacao.sortear("A", [])
    assert gates.variacao(ctx.cfg, c, [c])


def test_roteiro_valido_passa(roteiro, dossie):
    assert gates.fatos(roteiro, dossie) == []
    assert gates.linguagem(roteiro) == []


def test_numero_sem_fonte_reprova(roteiro, dossie):
    roteiro["blocos"][0]["narracao"] = "A receita foi de R$ 50 bilhões."
    assert any("R$ 50 bilhões" in e for e in gates.fatos(roteiro, dossie))


def test_grafico_inventado_reprova(roteiro, dossie):
    roteiro["blocos"][0]["visuais"][0]["series"][0]["valores"][1] = 45.0
    assert any("gráfico sem fonte" in e for e in gates.fatos(roteiro, dossie))


def test_termo_criminal_exige_fato(roteiro, dossie):
    roteiro["blocos"][1]["narracao"] = "A empresa fraudou o mercado."
    assert any("criminal" in e for e in gates.fatos(roteiro, dossie))


@pytest.mark.parametrize("frase", ["Compre essas ações agora.", "Vale a pena investir nela.", "É lucro garantido."])
def test_recomendacao_reprova(roteiro, frase):
    roteiro["cta"] = frase
    assert gates.linguagem(roteiro)


def test_similaridade(ctx):
    assert gates.similaridade(ctx.cfg, "Como o iFood ganha dinheiro", "a b", ["Como o iFood ganha dinheiro"], [])
    assert not gates.similaridade(ctx.cfg, "Como o iFood ganha dinheiro", "a b", ["A queda da Americanas"], [])


def test_radar_cruza_e_ignora_palavra_parcial():
    ref = datetime.now(timezone.utc)
    n = lambda t, f: {"titulo": t, "fonte": f, "url": t, "data": ref.isoformat()}
    emp = [{"nome": "Gol", "termos": ["Gol Linhas"], "setor": "aviação"}, {"nome": "Oi", "termos": ["Oi"], "setor": "telecom"}]
    r = a01_radar.cruzar([n("Gol Linhas amplia rotas", "A"), n("Gol Linhas troca CEO", "B"), n("Oito bancos sobem", "A")], emp, ref)
    assert [x["empresa"] for x in r] == ["Gol"]
    assert r[0]["mencoes"] == 2 and r[0]["fontes"] == ["A", "B"]


def test_duracao_iso():
    assert a01_radar.segundos("PT1H2M3S") == 3723


def test_rotacao_de_pilar(ctx, monkeypatch):
    from src.core import demos
    monkeypatch.setattr(demos, "livres", lambda db: [])
    man = [{"titulo": "Empresa usa IA", "url": "https://x"}, {"titulo": "Lucro em queda após compra", "url": "https://x"}]
    pauta = {"empresa": "Y", "pilares": ["F", "A", "D", "B", "C"], "rivais": [], "sinais_tecnologia": 2, "noticias": man}
    jogo = {"setor": "jogos", "pilares": ["G"], "rivais": [], "sinais_tecnologia": 0, "noticias": [{"titulo": "Easter egg novo", "url": "https://x"}]}
    vistos = []
    for n in range(10):  # sem pauta do tema geral no dia, a vez dele passa para os outros três, sem nenhum sumir
        p = a03_estrategista.escolher(ctx, [{**pauta, "empresa": f"E{n}"}, {**jogo, "empresa": f"J{n}"}])["pilar"]
        vistos.append(p)
        ctx.db.salvar_video(f"v{n}", criado=f"2026-12-{n + 1:02d}T10:00:00-03:00", empresa=f"E{n}", pilar=p, youtube_id=f"yt{n}")
    temas = [a03_estrategista.GRUPOS[p] for p in vistos]
    assert [temas.count(t) for t in ("tecnologia", "jogos", "negocios")] == [4, 3, 3]
    ctx.db.exe("DELETE FROM videos")
    assert a03_estrategista.escolher(ctx, [{**pauta, "pilares": ["A"], "empresa": "Z"}])["pilar"] == "A"  # sem jogo nem tecnologia nas notícias, negócio entra


def test_demonstracao_pronta_vira_video_uma_vez(ctx, monkeypatch):
    from src.core import demos
    d = {"titulo": "Teste", "setor": "finanças", "nome": "teste"}
    monkeypatch.setattr(demos, "livres", lambda db: [d] if not db.enviados() else [])
    with pytest.raises(ErroModulo):  # estar pronta não basta
        a03_estrategista.escolher(ctx, [])
    d["noticia"] = {"titulo": "Claude ganha função nova", "url": "https://x", "data": "2020-01-01"}
    with pytest.raises(ErroModulo):  # notícia velha também não
        a03_estrategista.escolher(ctx, [])
    d["noticia"]["data"] = datetime.now().date().isoformat()
    p = a03_estrategista.escolher(ctx, [])
    assert p["demo"] == "teste" and p["links"] == ["https://x"]


def test_assunto_sem_publico_nao_vira_video(ctx):
    base = {"nota": 90, "justificativa": "x"}
    medidas = {"nota fiscal": {"videos": 0, "mediana": 0}, "Pix": {"videos": 6, "mediana": 1_100_000}, "raro": {"videos": 9, "mediana": 900}}
    r = a03_estrategista.medir_publico(ctx, [{**base, "termos": [t]} for t in medidas], lambda c, t, b=None: medidas[t[0]])
    assert [p["termos"] for p in r] == [["Pix"]]


def test_aviso_de_servico_nao_vira_video(ctx, monkeypatch):
    monkeypatch.setattr(a03_estrategista, "env", lambda k: None)
    m = lambda t: {"titulo": t, "url": "https://x", "data": "2026-12-25"}
    p = {"empresa": "Pix", "noticias": [m("Bancos abrem no dia 25 de dezembro? Veja como fica o Pix no Natal"), m("Soundbar com IA tem melhor preço"),
                                      {**m("PayZu leva Pix para o WhatsApp"), "url": "https://x/branded-content/payzu"}]}
    assert a03_estrategista.noticia(ctx, p, "F") is None
    p["noticias"].append(m("Bradesco usa IA para sugerir valores em transferências via Pix"))
    assert a03_estrategista.noticia(ctx, p, "F")["titulo"].startswith("Bradesco")


def test_historia_unica_do_titulo_ao_fim(roteiro):
    assert gates.historia(roteiro, "Por que a receita não bastou?") == []
    assert any("título" in e for e in gates.historia(roteiro, "A nota dos cinco zeros"))
    roteiro["blocos"][1]["narracao"] = "Entre 2013 e 2015, outra empresa caiu num golpe."
    assert any("bloco 2" in e for e in gates.historia(roteiro))
    roteiro["blocos"][2]["parte"] = "meio"
    assert any("começo, meio e fim" in e for e in gates.historia(roteiro))
    del roteiro["historia"]
    assert gates.historia(roteiro)


def test_abertura_entra_depois_do_gancho():
    frases = [{"bloco": 0, "texto": "x", "ini": i, "fim": i + 5} for i in (0.0, 12.0, 24.0, 40.0)]
    cenas = [{"ini": i * 30} for i in (0, 12, 24, 40)]
    assert a08_editor.hora_da_abertura(cenas, frases, 30, 25) == 24
    v = a08_editor.adiar({"duracao": 50, "frases": frases}, 4, 23.6)
    assert [f["ini"] for f in v["frases"]] == [0, 12, 28, 44] and v["duracao"] == 54


def test_imagem_real_e_obrigatoria(roteiro):
    from src import direcao
    for b in roteiro["blocos"]:
        b["visuais"][0]["trecho"] = " ".join(b["narracao"].split()[:3])
    roteiro["blocos"][0]["visuais"][0]["trecho"] = " ".join(roteiro["gancho"].split()[:3])
    assert any("imagem real" in e for e in direcao.conferir(roteiro))
    for b in roteiro["blocos"]:
        b["visuais"][0] |= {"tipo": "foto", "broll": "warehouse"}  # foto escurecida atrás de ícone não conta: a imagem real ocupa a tela
    assert not any("imagem real" in e for e in direcao.conferir(roteiro))


def test_foto_antiga_ou_politica_fica_fora():
    from src.core import fotos
    f = {"licenca": "CC0", "mime": "image/jpeg", "w": 3000, "h": 2000, "ano": 2016, "titulo": "Desk (Unsplash).jpg"}
    assert fotos._serve(f) and not fotos._serve({**f, "ano": 1950}) and not fotos._serve({**f, "titulo": "Protest sign.jpg"})
    assert not fotos._serve({**f, "licenca": "CC BY-SA 4.0"}) and fotos._bate("office desk", "Desks in an office.jpg") == 1


def test_calendario(ctx):
    vagas = a03_estrategista.calendario(ctx.cfg, 4)
    assert len({v[:10] for v in vagas}) == 4 and (datetime.fromisoformat(vagas[-1]) - datetime.fromisoformat(vagas[0])).days == 3  # todo dia
    for v in vagas:
        d = datetime.fromisoformat(v)
        assert d.hour == 19


def test_checagem_de_fato():
    pag = {"u": "<p>A empresa tinha 1.200 lojas em 2023, segundo o balanço.</p>"}
    f = {"texto": "Eram 1.200 lojas em 2023.", "trecho": "tinha 1.200 lojas em 2023, segundo", "url": "u"}
    assert a04_pesquisador.verificar(f, dict(pag))[0]
    assert not a04_pesquisador.verificar({**f, "texto": "Eram 1.500 lojas em 2023."}, dict(pag))[0]
    assert not a04_pesquisador.verificar({**f, "trecho": "tinha 1.200 lojas em 2023 no Brasil todo"}, dict(pag))[0]


def test_frases():
    assert a07_voz.frases("A Vale S.A. cresceu. Quanto? Muito.") == ["A Vale S.A. cresceu.", "Quanto?", "Muito."]


def test_legenda_do_short_acende_a_palavra_falada():
    f = [{"texto": "Foi para 56% em um ano, no Brasil.", "ini": 0.0, "fim": 6.0}]
    itens = a08_editor.legendas(f, 26, "#FFC93C").strip().split("\n\n")
    acesas = [i.split('">')[1].split("</font>")[0] for i in itens]
    assert acesas == f[0]["texto"].split() and itens[-1].split(" --> ")[1].startswith("00:00:06,000")
    dura = [a08_editor._peso(p) for p in acesas]
    assert dura[2] == max(dura)  # número demora mais do que os três caracteres dele
    assert "font" not in a08_editor.legendas(f, 26)


def test_legendas_cobrem_a_frase():
    srt = a08_editor.legendas([{"texto": "uma frase bem comprida para quebrar em partes", "ini": 1.0, "fim": 5.0}], 20)
    assert srt.startswith("1\n00:00:01,000 -->") and "00:00:05,000" in srt


def test_plano_de_cenas_cobre_todo_o_audio():
    voz = {"duracao": 40.0, "frases": [{"bloco": b, "texto": "x", "ini": i, "fim": i + 4} for b, i in ((0, 0), (0, 5), (1, 14), (1, 30))]}
    cenas = a08_editor.planejar([{"visuais": [{}, {}]}, {"visuais": [{}]}], voz, 30)
    assert sum(c["quadros"] for c in cenas) == 1200 and [c["ini"] for c in cenas] == [0, 150, 420]


def test_cena_entra_na_palavra_falada():
    voz = {"duracao": 12.0, "frases": [{"bloco": 0, "texto": "O banco abriu contas e depois comprou a corretora", "ini": 0, "fim": 10}]}
    vis = [{"trecho": "O banco abriu"}, {"trecho": "depois comprou"}, {"trecho": "não existe"}]
    cenas = a08_editor.planejar([{"visuais": vis}], voz, 30)
    assert 130 < cenas[1]["ini"] < 165 and sum(c["quadros"] for c in cenas) == 360


def test_tres_primeiros_nao_listados(ctx):
    assert a09_publicador.privacidade(ctx, 2)[0] == {"privacyStatus": "unlisted"}
    ctx.cfg["publicacao"]["agendamento"] = False
    assert a09_publicador.privacidade(ctx, 3) == ({"privacyStatus": "private"}, None)  # sem agendamento, espera a ordem de postar
    ctx.cfg["publicacao"]["agendamento"] = True
    st, vaga = a09_publicador.privacidade(ctx, 3)
    assert st == {"privacyStatus": "private", "publishAt": vaga}


def test_teto_de_custo(ctx):
    custos.registrar(ctx, "x", 29.5)
    custos.reservar(ctx, 0.4, "x")
    with pytest.raises(TetoCusto):
        custos.reservar(ctx, 0.6, "x")


def test_analista_janelas(ctx):
    ref = datetime.now(timezone.utc)
    ctx.db.salvar_video("v", youtube_id="y", publicado=(ref - timedelta(hours=80)).isoformat())
    assert a10_analista.pendentes(ctx.db, ref)[0][1] == "72h"

def test_creditar_junta_anos():
    assert a08_editor.creditar(["CVM, DFP 2020", "CVM, DFP 2021", "CVM, DFP 2022", "Exame", "Exame"]) == "CVM, DFP 2020 a 2022; Exame"


def test_fato_sem_origem_oficial_nao_se_autodeclara_verificado(ctx):
    falso = {"texto": "Lucro de R$ 9 bilhões.", "trecho": "", "url": "ftp://x", "verificado": True, "metodo": "confie"}
    d = a04_pesquisador.checar(ctx, {"fatos": [falso]})
    assert d["fatos"] == [] and len(d["descartados"]) == 1


def test_publicar_exige_comparacao_com_youtube(ctx, monkeypatch):
    from src import pipeline
    from src.core.erros import GateReprovado
    ctx.dry_run = False
    with pytest.raises(GateReprovado):
        pipeline._checar(ctx, {"05_roteiro": {}, "01_radar": {"youtube": None}})


def test_percentual_sem_zero_negativo():
    assert a04_pesquisador.pct(-0.04) == "0,0" and a04_pesquisador.pct(-6.06) == "-6,1"


def test_visual_acompanha_a_fala():
    falas = ["A loja abriu em 1957.", "Vendia fiado.", "Depois veio a fusão.", "O prejuízo foi de 2,6 bilhões.", "Foi um susto."]
    vis = [{"titulo": "Primeira loja", "rotulos": ["1957"]}, {"titulo": "A fusão"}, {"titulo": "Prejuízo", "series": [{"valores": [-2.6]}]}]
    assert a08_editor.casar(falas, vis) == [0, 2, 3, 5]


def _cena(trecho, acao="destaque", **k):
    from src import direcao
    return {**direcao.VAZIO, "trecho": trecho, "acao": acao, "icones": ["airplane"], **k}


def test_direcao_barra_tela_parada_e_repetida():
    from src import direcao
    fala = "A empresa abriu a primeira rota em um avião alugado e depois cresceu por todo o país com passagens baratas"
    bom = [_cena("A empresa abriu", "destaque"), _cena("depois cresceu", "cresce")]
    assert direcao._sequencia(bom, fala, "b") == []
    assert any("iguais" in e for e in direcao._sequencia([bom[0], _cena("depois cresceu")], fala, "b"))
    assert any("não encontrado" in e for e in direcao._sequencia([bom[0], _cena("depois sumiu", "cai")], fala, "b"))
    assert any("no ar" in e for e in direcao._sequencia([bom[0]], fala + " " + fala, "b"))
    assert any("catálogo" in e for e in direcao._sequencia([bom[0], _cena("depois cresceu", "cresce", icones=["inexistente"])], fala, "b"))


@pytest.mark.parametrize("setor,ic", [
    ("bancos", ["maquininha", "bank", "credit-card"]), ("aviação", ["airplane", "luggage", "fuel-pump"]),
    ("energia", ["turbina-eolica", "torre-energia", "plataforma-petroleo"]), ("tecnologia", ["aplicativo", "robot", "laptop"]),
    ("alimentos", ["cow", "hamburger", "beer-mug"]), ("saúde", ["pill", "hospital", "syringe"])])
def test_todas_as_acoes_desenham_em_qualquer_setor(setor, ic):
    from src import animacao, direcao
    assert set(ic) <= set(animacao.CATALOGO)
    for tam in ((320, 180), (180, 320)):
        palco = animacao.Palco(tam, "petroleo_agua")
        vazio = palco.desenhar(direcao.completar({"tipo": "cena", "acao": "destaque"}) | {"icones": [ic[0]]}, 0, 5, 1).copy()
        for acao in animacao.ACOES:
            q = palco.desenhar({**direcao.VAZIO, "acao": acao, "icones": list(animacao.TRACOS)[:3] if acao == "desenha" else ic, "rotulos": ["Um", "Dois", "Três"]}, 2.5, 5, 1)
            assert abs(q.astype(int) - vazio).max() > 60, (setor, acao)


def test_logo_sem_licenca_livre_fica_de_fora():
    from src.core import logos
    assert all(logos.LIVRES.match(x) for x in ("Public domain", "CC0", "CC BY 4.0"))
    assert not any(logos.LIVRES.match(x) for x in ("CC BY-SA 4.0", "Fair use", ""))


def test_efeitos_nao_se_atropelam(tmp_path):
    cenas = [{"visual": {"tipo": "numero", "acao": "cai"}, "ini": n * 90, "quadros": 90} for n in range(10)]
    assert a08_editor.sons(tmp_path / "e.wav", cenas, 30, 30.0) == 5


class _Pedido:
    def __init__(self, r):
        self.r = r

    def execute(self):
        return self.r


class _Recurso:
    def __init__(self, r):
        self.r = r

    def list(self, **_):
        return _Pedido(self.r)

    def list_next(self, *_):
        return None


def test_memoria_vem_do_canal(ctx):
    from types import SimpleNamespace
    from src.core import memoria
    aviso = ctx.cfg["canal"]["aviso"]
    video = lambda i, titulo, desc, **st: {"id": i, "status": {"privacyStatus": "unlisted", **st}, "snippet": {
        "title": titulo, "description": desc, "publishedAt": "2026-12-20T12:00:00Z", "tags": ["Casas Bahia", a03_estrategista.PILARES["A"]]}}
    itens = [video("v1", "Longo", aviso), video("v2", "Curto #Shorts", aviso), video("v3", "Vídeo pessoal", "férias"),
             video("v4", "Agendado", aviso, publishAt="2026-12-29T22:00:00Z")]
    yt = SimpleNamespace(channels=lambda: _Recurso({"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "U"}}}]}),
                         playlistItems=lambda: _Recurso({"items": [{"contentDetails": {"videoId": v["id"]}} for v in itens]}),
                         videos=lambda: _Recurso({"items": itens}))
    assert memoria.sincronizar(ctx, a03_estrategista.PILARES, yt) == 2
    linhas = {v["youtube_id"]: v for v in ctx.db.enviados()}
    assert set(linhas) == {"v1", "v4"} and linhas["v1"]["empresa"] == "Casas Bahia" and linhas["v1"]["pilar"] == "A"
    assert linhas["v4"]["publicado"] == "2026-12-29T19:00:00-03:00"
    assert variacao.sortear("B", ctx.db.enviados())["gancho"] in GANCHOS and a10_analista.aprender(ctx.db) == []
    itens.clear()  # o dono apagou tudo no YouTube
    assert memoria.sincronizar(ctx, a03_estrategista.PILARES, yt) == 0 and ctx.db.enviados() == []


def test_publicar_sem_chave_para_antes_de_gastar(ctx, monkeypatch):
    from src import pipeline
    from src.core.erros import FaltaCredencial
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    monkeypatch.setenv("GOOGLE_TTS_API_KEY", "x")
    ctx.dry_run = False
    with pytest.raises(FaltaCredencial):
        pipeline.preparar(ctx)


def test_chaves_preservam_o_arquivo(tmp_path):
    from src.core import chaves
    arq = tmp_path / ".env"
    arq.write_text("# nota\nYOUTUBE_API_KEY=\nOUTRA=1\n", encoding="utf-8")
    chaves.gravar(arq, {"YOUTUBE_API_KEY": "abc", "PEXELS_API_KEY": "def"})
    assert arq.read_text(encoding="utf-8") == "# nota\nYOUTUBE_API_KEY=abc\nOUTRA=1\nPEXELS_API_KEY=def\n"


@pytest.mark.parametrize("escrito,falado", [
    ("R$ 38 bilhões", "trinta e oito bilhões de reais"), ("R$ 0,64", "sessenta e quatro centavos"), ("GTA VI", "gê tê á seis"), ("R$ 1.234,50", "mil duzentos e trinta e quatro reais e cinquenta centavos"),
    ("4,07 bilhões", "quatro vírgula zero sete bilhões"), ("298 lojas", "duzentas e noventa e oito lojas"),
    ("em 1952.", "em mil novecentos e cinquenta e dois."), ("33,1%.", "trinta e três vírgula um por cento."),
    ("21 dias", "vinte e um dias"), ("R$ 70 mil", "setenta mil reais"), ("R$ 1 milhão", "um milhão de reais"),
    ("100 lojas", "cem lojas"), ("G1 disse", "G1 disse")])
def test_numeros_por_extenso(escrito, falado):
    from src.core.fala import por_extenso
    assert por_extenso(escrito) == falado


def test_analista_descobre_a_cena_que_perde_publico():
    cenas = [[30 + 10 * n, ("mapa", "barras", "numero")[n % 3], ""] for n in range(27)]
    curva, r = [], 1.0
    for n in range(101):
        t = n * 3
        curva.append((n / 100, r))
        if t >= 30 and int((t - 30) // 10) % 3 == 2:
            r -= .02
    licao = a10_analista.cenas_que_seguram(curva, {"duracao": 300.0, "cenas": cenas})
    assert "perderam: numero" in licao


def test_numeros_de_fonte_em_ingles():
    from src.core.numeros import casa, em_portugues, extrair
    refs = extrair(em_portugues("They stole $1,234.5 million, or 0.8% of 17.3 billion, in 2019."))
    for t in ("US$ 1.234,5 milhões", "0,8%", "17,3 bilhões", "2019"):
        assert casa(extrair(t)[0], refs), t
    assert not casa(extrair("8%")[0], refs)


def test_acusacao_nunca_vem_com_foto_de_gente(roteiro):
    from src import direcao
    v = roteiro["shorts"][0]["visuais"][0]
    roteiro["shorts"][0]["narracao"] += " O executivo se declarou culpado na Justiça."
    v.update(broll="businessman|office building")
    assert any("mostra gente" in m for m in direcao.conferir(roteiro))
    v.update(broll="office building")
    assert not any("mostra gente" in m for m in direcao.conferir(roteiro))


def test_siglas_e_abreviaturas_na_fala():
    from src.core.fala import por_extenso
    assert por_extenso("Horizonte Ltda no fim") == "Horizonte limitada no fim"
    assert por_extenso("A APQC e a NF") == "A á pê quê cê e a êne éfe"
    assert por_extenso("a SELIC, o PIX e a IA") == "a SELIC, o PIX e a IA"


def test_trava_impede_dois_ciclos_e_ignora_arquivo_velho(tmp_path):
    from src.core.erros import ErroModulo
    from src.pipeline import Trava
    arq = tmp_path / "ciclo.trava"
    arq.write_text("5288")  # sobrou de um programa que caiu
    with Trava(arq):
        with pytest.raises(ErroModulo):
            Trava(arq).__enter__()
    with Trava(arq):
        pass


def test_logo_de_multinacional_com_nome_curto(monkeypatch):
    from src.core import logos
    def pedir(url, **p):
        if p["action"] == "wbsearchentities":
            return {"search": [{"id": "Q1", "label": "Visa", "description": "Corporação multinacional americana de serviços financeiros"},
                               {"id": "Q2", "label": "Visa", "description": "documento de viagem"}]}
        if p["action"] == "wbgetentities":
            assert p["ids"] == "Q1"
            return {"entities": {"Q1": {"claims": {"P154": [{"rank": "normal", "mainsnak": {"datavalue": {"value": "Visa logo.svg"}}}]}}}}
        return {"query": {"pages": [{"title": "File:Visa logo.svg"}]}}
    monkeypatch.setattr(logos, "_pedir", pedir)
    assert [p["title"] for p in logos._candidatos("Visa")] == ["File:Visa logo.svg"]


def test_foto_nao_insiste_quando_o_acervo_pede_pausa_longa(monkeypatch):
    import requests
    from src.core import fotos
    pedidos = []
    def get(url, **k):
        r = requests.Response()
        r.status_code, r.headers["Retry-After"] = 429, "600"
        pedidos.append(url)
        return r
    monkeypatch.setattr(fotos.requests, "get", get)
    monkeypatch.setattr(fotos.time, "sleep", lambda s: None)
    with pytest.raises(requests.HTTPError):
        fotos._baixar("https://exemplo.test/a.jpg")
    assert len(pedidos) == 1


def test_sigla_upi_e_soletrada():
    from src.core.fala import por_extenso
    assert por_extenso("a UPI da Índia") == "a u pê i da Índia"


def test_grafico_nao_arredonda_o_numero_da_fonte():
    from src import animacao
    assert [animacao.escrever(x, animacao.casas_de(x, [2.2, 0.22])) for x in (2.2, 0.22)] == ["2,2", "0,22"]
    assert [animacao.escrever(x, animacao.casas_de(x, [6, 43.5])) for x in (6, 43.5)] == ["6,0", "43,5"]
    assert animacao.escrever(43, animacao.casas_de(43, [6, 43])) == "43"


def test_descricao_encurta_creditos_sem_perder_autoria():
    foto = lambda n, autor, lic: {"obra": f'Foto "{n}"', "autor": autor, "licenca": lic, "url": f"https://commons.wikimedia.org/?curid={n}"}
    itens = [foto(1, "Ana from Recife, Brazil", "CC BY 2.0"), foto(2, "Ana from Recife, Brazil", "CC BY 2.0"), foto(3, "P &amp; B", "CC BY 3.0 br"), foto(4, "Zé", "CC0"),
             {"obra": "Mapa", "autor": "IBGE", "licenca": "uso livre com citação", "url": "https://ibge.test"}]
    texto = "\n".join(a09_publicador.creditos(itens, curto=True))
    assert "CC BY 2.0 (https://creativecommons.org/licenses/by/2.0/): Ana 1, 2" in texto and "/by/3.0/br/): P & B 3" in texto
    assert "Mapa: IBGE" in texto and "Zé" not in texto and "Demais fotos" in texto
    assert 'Foto "1": Ana from Recife, Brazil (CC BY 2.0) https://' in "\n".join(a09_publicador.creditos(itens))


def test_limite_de_envios_do_youtube_e_explicado(tmp_path):
    from types import SimpleNamespace as N

    from googleapiclient.errors import HttpError
    (tmp_path / "short2.mp4").write_bytes(b"x")
    corpo = b'{"error": {"message": "exceeded", "errors": [{"reason": "uploadLimitExceeded", "domain": "youtube.video"}]}}'
    enviado = {}

    def insert(**k):
        enviado.update(k["body"]["snippet"])

        def next_chunk(num_retries=0):
            raise HttpError(N(status=400, reason="exceeded"), corpo)
        return N(next_chunk=next_chunk)
    yt = N(videos=lambda: N(insert=insert))
    with pytest.raises(ErroModulo, match="limite de envios.*continua daqui"):
        a09_publicador._enviar(yt, tmp_path / "short2.mp4", "t", "d", [], {}, "20")
    assert enviado["categoryId"] == "20"


def test_bastidor_nao_entra_na_narracao(roteiro):
    assert not gates.linguagem(roteiro)
    for frase in ("Então, em vez de só contar, a gente testou.", "Um guia diz que ela aparece depois.", "E este canal usa o Claude."):
        r = {**roteiro, "blocos": [{**roteiro["blocos"][0], "narracao": frase}, *roteiro["blocos"][1:]]}
        assert any("bastidor" in e for e in gates.linguagem(r)), frase
        assert not gates.linguagem(r, demonstracao=True)


def test_moeda_so_com_dinheiro_na_fala():
    from src import direcao
    cena = {"tipo": "cena", "acao": "fluxo", "titulo": "Dentro da sala", "texto": "", "unidade": "", "icones": ["key"], "rotulos": ["Chave", "Botão"],
            "series": [], "eventos": [], "fatos": [], "broll": "room", "foco": [], "trecho": "Ligue a chave e aperte"}
    r = lambda fala: {"gancho": "", "cta": "", "blocos": [{"titulo": "a", "narracao": fala, "visuais": [cena]}], "shorts": []}
    assert any("moedas" in e for e in direcao.conferir(r("Ligue a chave e aperte o botão da televisão."), 0))
    assert not any("moedas" in e for e in direcao.conferir(r("Ligue a chave e aperte o botão que paga a conta."), 0))


def test_animacao_propria_entra_no_lugar_da_foto_e_fica_fora_dos_creditos(monkeypatch):
    from src import cenas_proprias
    monkeypatch.setattr(cenas_proprias, "arquivo", lambda nome, vertical=False: f"{nome}{'_v' if vertical else ''}.mp4" if nome in cenas_proprias.CENAS else None)
    v = {"tipo": "foto", "broll": "animação:retro|animação:sol", "trecho": "x"}
    a = a08_editor.imagem_real(None, v, True, None, 0, [])
    b = a08_editor.imagem_real(None, v, False, None, 1, [a["url"]])
    assert (a["arquivo"], b["arquivo"]) == ("retro_v.mp4", "sol.mp4")
    with pytest.raises(ErroModulo, match="nenhuma foto livre"):  # animação já usada e sem outra opção: nunca vira cena vazia
        a08_editor.imagem_real(None, {**v, "broll": "animação:retro"}, True, None, 2, [a["url"]])
    assert a09_publicador.creditos([a, b]) == []
    assert cenas_proprias.quadro("retro", 1920, 1080, 1.0).shape == cenas_proprias.quadro("painel", 1920, 1080, 1.0).shape == (1080, 1920, 3)


def test_cada_lado_da_comparacao_tem_sempre_a_mesma_cor():
    from src import animacao
    cores = lambda titulo, *r: animacao.cores_das_barras({"titulo": titulo, "rotulos": list(r)}, "#ffffff")
    claude, chatgpt = cores("IA nas empresas", "Claude", "ChatGPT")
    assert claude != chatgpt
    assert cores("Pesquisa", "OpenAI", "Anthropic") == [chatgpt, claude]
    assert cores("Quem paga por qual", "Os dois", "Só o Claude", "Só o ChatGPT") == ["#ffffff", claude, chatgpt]
    assert cores("Grandes clientes do Claude", "2025", "2026") == [claude, claude]
    assert cores("Claude contra ChatGPT", "2025", "2026") == ["#ffffff", "#ffffff"]


def test_metade_da_imagem_tem_de_ser_nossa():
    from src import direcao
    fala = "um dois três quatro cinco seis sete oito"
    r = lambda *b: {"blocos": [{"narracao": fala, "visuais": [{"tipo": "foto", "trecho": "um dois três", "broll": b[0]}, {"tipo": "foto", "trecho": "cinco seis sete", "broll": b[1]}]}], "gancho": "", "cta": ""}
    assert "0%" in direcao.autoria(r("sala", "prédio"), .5)[0]
    assert direcao.autoria(r("animação:retro|sala", "prédio"), .5) == []


def test_direitos_barram_imagem_de_jogo_e_licenca_que_nao_monetiza():
    r = lambda broll: {"blocos": [{"visuais": [{"tipo": "foto", "trecho": "o carro escondido", "broll": broll}]}]}
    foto = lambda licenca, obra="Foto \"Miami\"": [{"obra": obra, "autor": "a", "licenca": licenca, "url": licenca + obra}]
    assert gates.direitos(r("Miami à noite"), foto("CC BY 2.0") + foto("CC0") + foto("própria") + foto("Public domain")) == []
    assert "imagem de jogo" in gates.direitos(r("GTA VI gameplay|Miami"), [])[0]
    for ruim in ("CC BY-NC 2.0", "CC BY-SA 4.0", "All rights reserved"):
        assert "não serve" in gates.direitos(r("Miami"), foto(ruim))[0]
    assert "parece imagem de jogo" in gates.direitos(r("Miami"), foto("CC BY 4.0", "Foto \"GTA trailer\""))[0]


def test_autoria_mede_cada_short_e_nao_so_o_longo():
    from src import direcao
    fala = "A cidade antiga voltou para o jogo e ninguém esperava por isso"
    foto = lambda broll: [{"tipo": "foto", "trecho": "A cidade antiga", "broll": broll}]
    r = {"gancho": "", "cta": "", "blocos": [{"narracao": fala, "visuais": foto("animação:retro|sala")}],
         "shorts": [{"gancho": fala, "narracao": "Veja.", "visuais": foto("animação:noite|rua")}, {"gancho": fala, "narracao": "Veja.", "visuais": foto("rua")}]}
    erros = direcao.autoria(r, .5)
    assert len(erros) == 1 and "Short 2" in erros[0]


def test_corrida_solta_as_barras_juntas_e_a_menor_para_antes(monkeypatch):
    from src import animacao
    ditos = []
    palco = animacao.Palco((1280, 720), "petroleo_agua")
    monkeypatch.setattr(palco, "chamada", lambda texto, *a, **k: ditos.append(texto))
    v = {"tipo": "barras_h", "acao": "corrida", "titulo": "", "unidade": "US$ bilhões", "icones": [], "rotulos": ["A", "B"], "series": [{"nome": "", "valores": [4.0, 1.0]}]}

    def valores(t):
        ditos.clear()
        palco.barras_h(v, t, 8)
        return [float(x.replace(",", ".")) for x in ditos if x[:1].isdigit()]
    cedo, meio, fim = valores(1.5), valores(3.8), valores(8)
    assert cedo[0] == cedo[1] < 1          # mesmo passo na largada
    assert meio[1] == 1 < meio[0] < 4      # a menor já parou, a maior continua
    assert fim == [4, 1]


def test_preco_em_reais_mostra_os_centavos_e_bilhao_segue_curto():
    from src import animacao
    casas = lambda unidade, x, todos: animacao.escrever(x, animacao.casas_do_valor({"unidade": unidade}, x, todos))
    assert casas("R$, preço da pré-venda", 449.9, [449.9, 549.9]) == "449,90"
    assert casas("R$ bilhões", 3.5, [3.5, 1]) == "3,5" and casas("R$", 80, [80, 100]) == "80"


def test_video_de_ia_precisa_mostrar_a_ia_em_uso(ctx):
    r = lambda *nomes: {"blocos": [{"visuais": [{"tipo": "tela", "texto": n} for n in nomes]}]}
    assert gates.interface(ctx.cfg, "Por que o Pix incomoda os Estados Unidos?", r()) == []
    assert "precisa de 4" in gates.interface(ctx.cfg, "Por que as empresas pagam mais pelo Claude?", r("a", "a", "b", "c"))[0]
    assert gates.interface(ctx.cfg, "O que o ChatGPT faz com a sua conta?", r("a", "b", "c", "d")) == []


def test_jogabilidade_so_entra_de_editora_que_aceita_anuncio(ctx):
    v = lambda u: [{"tipo": "tela", "trecho": "olhe a rua", "texto": "rua", "unidade": u}]
    assert gates.jogabilidade(ctx.cfg, v("Jogabilidade própria: Epic Games") + v("Dados de exemplo")) == []
    assert "rockstargames" in gates.jogabilidade(ctx.cfg, v("Jogabilidade própria: Rockstar"))[0]
    assert "não está" in gates.jogabilidade(ctx.cfg, v("Jogabilidade própria"))[0]


def test_tela_do_site_da_empresa_nao_conta_como_imagem_nossa():
    from src import direcao
    assert not direcao.propria({"tipo": "tela", "unidade": "Tela do site claude.com, tradução nossa", "broll": ""})
    assert direcao.propria({"tipo": "tela", "unidade": "Dados de exemplo", "broll": ""})


def test_texto_em_ingles_nao_passa_e_nome_de_jogo_passa():
    assert gates.portugues(["The Last of Us chegou ao Brasil", "O Claude Code no terminal", "Por que a Nvidia quer a própria IA?"]) == []
    assert "traduza" in gates.portugues(["Can you find the bug and fix it for this store?"])[0]


def test_todo_video_e_short_precisam_de_imagem_real_desde_a_primeira_cena():
    from src import direcao
    fala = "um dois três quatro cinco seis sete oito nove dez"
    cenas = lambda a, b: [{"tipo": "foto", "trecho": "um dois três", "broll": a}, {"tipo": "foto", "trecho": "oito nove dez", "broll": b}]
    r = lambda longo, short: {"gancho": "", "cta": "", "blocos": [{"narracao": fala, "visuais": cenas(*longo)}], "shorts": [{"gancho": fala, "narracao": "", "visuais": cenas(*short)}]}
    real, nossa = ("Eclipse verde", "animação:noite|rua"), ("animação:noite|rua", "Eclipse verde")
    assert direcao.realidade(r(real, real), .6) == []
    erros = direcao.realidade(r(real, nossa), .6)
    assert any("30% de Short 1" in e for e in erros) and any("primeira cena" in e for e in erros)


def test_material_oficial_tem_teto_e_nao_se_repete():
    from src import direcao
    fala = "um dois três quatro cinco seis sete oito nove dez"
    r = lambda b: {"gancho": "", "cta": "", "blocos": [{"narracao": fala, "visuais": [{"tipo": "foto", "trecho": "um dois três", "broll": "oficial:gta6/a"}, {"tipo": "foto", "trecho": "seis sete oito", "broll": b}]}]}
    assert direcao.realidade(r("Miami"), .6) == []
    erros = direcao.realidade(r("oficial:gta6/a"), .6)
    assert any("o limite é 60%" in e for e in erros) and any("mais de uma vez" in e for e in erros)


def test_imagem_oficial_so_de_editora_com_regra_lida_e_marca_video_sem_anuncio(tmp_path):
    import json as j
    from types import SimpleNamespace
    from src.core import oficial
    pasta = tmp_path / "data" / "oficial" / "gta6"
    (pasta / "jogo").mkdir(parents=True)
    (pasta / "jogo" / "rua.mp4").write_bytes(b"x")
    (pasta / "origem.json").write_text(j.dumps({"obra": "Imagens de GTA VI", "autor": "Rockstar Games", "editora": "Rockstar", "url": "https://x"}), encoding="utf-8")
    ctx = SimpleNamespace(raiz=tmp_path)
    c = oficial.buscar(ctx, "gta6/jogo/rua@2.5")
    assert c["arquivo"].endswith("rua.mp4") and c["desde"] == 2.5
    with pytest.raises(Exception, match="falta a imagem oficial"):
        oficial.buscar(ctx, "gta6/jogo/outra")
    r = {"blocos": [{"visuais": [{"tipo": "foto", "trecho": "a rua", "broll": "oficial:gta6/jogo/rua"}]}]}
    assert gates.direitos(r, [c], {"Rockstar": {"anuncio": False}}) == []
    assert "leia a regra" in gates.direitos(r, [c], {})[0]
    assert gates.sem_anuncio({"mostrar": {"jogos": {"Rockstar": {"anuncio": False}}}}, [c]) == ["Rockstar"]
    assert gates.sem_anuncio({"mostrar": {"jogos": {"Rockstar": {"anuncio": True}}}}, [c]) == []


# ---------- roteiro: contexto, duas passadas e revisão

def _sem_tela(r):
    return {**r, "loops": [], "blocos": [{k: v for k, v in b.items() if k != "visuais"} for b in r["blocos"]],
            "shorts": [{k: v for k, v in s.items() if k != "visuais"} for s in r["shorts"]]}


def test_contexto_do_roteirista_traz_a_historia_inteira(dossie):
    dossie.update(resumo="A receita cresceu, o caixa não.", aconteceu={"o_que": "A empresa vendeu mais e lucrou menos.", "quando": "2024", "quem": "A varejista X", "lados": "X culpa os juros.", "agora": "Renegocia a dívida."})
    dossie["fatos"].append({"id": "F3", "texto": "A dívida foi renegociada.", "quando": "2023-05", "fonte": "x"})
    p = {"empresa": "X", "manchetes": ["Receita da X cresce"], "noticia": {"titulo": "X cresce", "data": "2024-03-01", "url": "https://x", "pergunta": "A receita bastou?"}}
    t = a05_roteirista.contexto(p, dossie)
    for parte in ("A receita cresceu, o caixa não.", "vendeu mais e lucrou menos", "A varejista X", "X culpa os juros", "Renegocia a dívida", "- Receita da X cresce", "2024-03-01", "A receita bastou?"):
        assert parte in t, parte
    assert t.index("- 2023: ") < t.index("- 2023-05: ") < t.index("- 2024: ")
    assert a05_roteirista.quando({"texto": "Saiu em 19 de novembro de 2026."}) == "2026-11-19" and a05_roteirista.quando({"texto": "Sem data."}) == ""


def _llm(monkeypatch, respostas):
    pedidos = []
    def gerar(ctx, sistema, pedido, schema, busca=False, rotulo="llm"):
        pedidos.append((rotulo, pedido, schema))
        fila = respostas[rotulo]
        return copy.deepcopy(fila.pop(0) if len(fila) > 1 else fila[0])
    monkeypatch.setattr(a05_roteirista.llm, "gerar_json", gerar)
    return pedidos


def test_desvio_refaz_so_a_parte_com_problema(ctx, roteiro, dossie, monkeypatch):
    texto = _sem_tela(roteiro)
    novo = {**texto["blocos"][1], "parte": "fim", "narracao": "A varejista X vendeu mais: a receita foi a R$ 38 bilhões em 2024. E aí veio a conta."}
    desvio = {"onde": "[bloco 2]", "trecho": "Em 2024 a receita", "motivo": "não diz de qual empresa"}
    pedidos = _llm(monkeypatch, {"a05_roteirista": [texto], "a05_revisor": [{"desvios": [desvio]}, {"desvios": []}], "a05_checador": [{"desvios": []}], "a05_conserto": [novo]})
    r = a05_roteirista.escrever(ctx, "base", dossie, lambda r: [])
    assert [p[0] for p in pedidos].count("a05_roteirista") == 1 and [p[0] for p in pedidos].count("a05_conserto") == 1
    assert r["blocos"][1]["narracao"] == novo["narracao"] and r["blocos"][1]["parte"] == "meio"
    assert [r["blocos"][n] for n in (0, 2)] == [texto["blocos"][n] for n in (0, 2)] and r["shorts"] == texto["shorts"] and r["tese"] == texto["tese"]
    c = r["revisao"]["correcoes"][0]
    assert c["onde"] == "bloco 2" and "não diz de qual empresa" in c["motivos"][0] and c["antes"] != c["depois"] == novo["narracao"]
    assert gates.revisado(r) == []


def test_afirmacao_sem_fato_volta_para_reescrita(ctx, roteiro, dossie, monkeypatch):
    texto = _sem_tela(roteiro)
    desvio = {"onde": "short 1", "trecho": "A receita foi", "motivo": "nenhum fato diz a causa"}
    pedidos = _llm(monkeypatch, {"a05_roteirista": [texto], "a05_revisor": [{"desvios": []}], "a05_checador": [{"desvios": [desvio]}, {"desvios": []}], "a05_conserto": [texto["shorts"][0]]})
    a05_roteirista.escrever(ctx, "base", dossie, lambda r: [])
    lido = next(p[1] for p in pedidos if p[0] == "a05_checador")
    assert "Em 2024, a receita foi de R$ 38,0 bilhões." in lido and "Em 2023" not in lido  # só os fatos citados na parte
    assert "nenhum fato diz a causa" in next(p[1] for p in pedidos if p[0] == "a05_conserto")


def test_historia_errada_refaz_o_roteiro_e_desiste_com_motivo(ctx, roteiro, dossie, monkeypatch):
    desvio = {"onde": "historia", "trecho": "", "motivo": "a pergunta não interessa a ninguém"}
    pedidos = _llm(monkeypatch, {"a05_roteirista": [_sem_tela(roteiro)], "a05_revisor": [{"desvios": [desvio]}], "a05_checador": [{"desvios": []}]})
    with pytest.raises(GateReprovado) as e:
        a05_roteirista.escrever(ctx, "base", dossie, lambda r: [])
    assert "não interessa" in str(e.value.motivos) and [p[0] for p in pedidos].count("a05_roteirista") == 3 and "a05_conserto" not in [p[0] for p in pedidos]


def test_roteirista_pede_o_tamanho_do_padrao_e_para_sem_pagina_gravada(ctx, roteiro, dossie, monkeypatch):
    from src import padrao
    pedidos = _llm(monkeypatch, {"a05_roteirista": [_sem_tela(roteiro)], "a05_revisor": [{"desvios": []}], "a05_checador": [{"desvios": []}], "a05_conserto": [_sem_tela(roteiro)["shorts"][0]]})
    p = {"empresa": "X", "pilar": "F", "pilar_nome": "Histórias"}
    combo = {"ordem": "o", "gancho": next(iter(a05_roteirista.GANCHOS)), "grafico": "barras", "ritmo": next(iter(a05_roteirista.RITMOS))}
    entrada = {"pauta": p, "dossie": dossie, "combo": combo, "telas": {}}
    with pytest.raises(ErroModulo, match="falta gravar a página"):
        a05_roteirista.executar(ctx, entrada)
    assert pedidos == []  # nada gasto com IA
    with pytest.raises(GateReprovado) as e:
        a05_roteirista.executar(ctx, {**entrada, "telas": {"p": 'Site: "a receita"'}})
    assert f"de {padrao.FALA[0]} a {padrao.FALA[1]} palavras" in pedidos[0][1] and "70 a 110" not in pedidos[0][1]
    assert any("o padrão vai de" in m for m in e.value.motivos)  # a fala fora do padrão volta já na primeira passada
    ctx.conta = "roberto"  # o padrão é só deste canal
    with pytest.raises(GateReprovado) as e:
        a05_roteirista.executar(ctx, entrada)
    assert not any("padrão aprovado" in m for m in e.value.motivos)


def test_direcao_nao_consegue_mudar_a_narracao(ctx, roteiro, monkeypatch):
    texto = _sem_tela(roteiro)
    texto["revisao"] = {"assinatura": gates.assinatura(texto)}
    tela = {"visuais": [VIS], "narracao": "Outra história."}
    curto = {"blocos": [tela], "shorts": [tela]}
    pedidos = _llm(monkeypatch, {"a05_direcao": [curto, {"blocos": [tela] * 3, "shorts": [tela] * 3}]})
    r = a05_roteirista.dirigir(ctx, texto, "tela", lambda r: [])
    assert len(pedidos) == 2 and "devolva 3 blocos e 3 Shorts" in pedidos[1][1]
    assert direcao.falas(r) == direcao.falas(texto) and gates.assinatura(r) == gates.assinatura(texto) and r["blocos"][0]["visuais"] == [VIS]
    assert "narracao" not in str(a05_roteirista.ESQUEMA_TELA) and "visuais" not in str(a05_roteirista.ESQUEMA)


def test_roteiro_sem_revisao_ou_mudado_depois_dela_nao_passa(roteiro):
    assert "sem revisão" in gates.revisado(roteiro)[0]
    roteiro["revisao"] = {"assinatura": gates.assinatura(roteiro)}
    assert gates.revisado(roteiro) == []
    roteiro["shorts"][0]["narracao"] += " Mais uma frase."
    assert "mudou depois" in gates.revisado(roteiro)[0]


def test_pacote_do_roteiro_so_tem_texto(tmp_path, roteiro, dossie):
    dossie["descartados"] = [{"texto": "fora"}]
    roteiro["revisao"] = {"por": "revisor", "assinatura": "x", "correcoes": [{"onde": "bloco 2", "motivos": ["faltava dizer quem"], "antes": "Ela caiu.", "depois": "A X caiu."}]}
    for _ in range(2):  # gravar de novo substitui
        p = pacote.gravar(tmp_path, "20261226-1000", "Título", roteiro, dossie, {"fatos": []})
    assert sorted(a.name for a in p.iterdir()) == ["04_dossie.json", "05_roteiro.json", "10_gates.json", "roteiro.md"] and len(list(p.parent.iterdir())) == 1
    md = (p / "roteiro.md").read_text(encoding="utf-8")
    assert "Crescer não bastou." in md and "faltava dizer quem" in md and "https://x/2" in md and "Olhe este número." in md
    assert "descartados" not in (p / "04_dossie.json").read_text(encoding="utf-8")


def test_descricao_junta_as_contas_do_canal_e_limpa_o_autor():
    f = lambda n, u: {"fonte": n, "url": u}
    linhas = a09_publicador._fontes([f("CNBC", "https://a"), f("Conta do canal: 3 menos 2", "https://a"), f("Conta do canal: 4 dividido por 2", "https://a"),
                                     f("CNBC", "https://a"), f("Conta do canal: 5 mais 5", "https://b")])
    assert linhas == ["CNBC: https://a", "Conta do canal: 5 mais 5: https://b", "Contas do canal, com os números dessas fontes: 3 menos 2; 4 dividido por 2"]
    foto = {"obra": 'Foto "x"', "licenca": "CC BY 3.0", "url": "https://commons.wikimedia.org/?curid=7",
            "autor": "No machine-readable author provided. Averette assumed (based on copyright claims)."}
    assert a09_publicador._agrupados([foto])[1].endswith(": Averette 7")


def test_cada_conta_tem_nome_e_marca_proprios(tmp_path, monkeypatch):
    from src import marca, pipeline
    monkeypatch.setenv("CANAL_MARCA", "imperio")
    monkeypatch.setattr(pipeline, "RAIZ", tmp_path)
    monkeypatch.setattr(pipeline, "Banco", lambda c: None)
    padrao = pipeline.contexto(True, "a")
    assert padrao.conta is None and padrao.cfg["canal"]["nome"] == "Império em Jogo" and marca.atual() is marca.MARCAS["imperio"]
    pixel = pipeline.contexto(True, "b", conta="roberto")
    assert pixel.cfg["canal"]["nome"] == "Pixel Aceso" and pixel.cfg["canal"]["aviso"] and marca.atual() is marca.MARCAS["pixel"]
    pipeline.contexto(True, "a")
    assert marca.atual() is marca.MARCAS["imperio"]
    assert pipeline.contexto(True, "b").conta == "roberto"  # o projeto lembra de quem é
    with pytest.raises(ErroModulo):
        pipeline.contexto(True, "c", conta="ninguem")


def test_toda_marca_se_desenha_com_letras_proprias():
    from src import marca
    for m in marca.MARCAS.values():
        assert "<" in m["simbolo"]() and all(marca.palavra(*m[k])[1] > 0 for k in ("nome", "sub"))


def _canal_falso(monkeypatch, recusa=(), processando=()):
    """YouTube de mentira: guarda o que seria enviado e recusa a capa dos vídeos pedidos."""
    from types import SimpleNamespace as N

    from googleapiclient.errors import HttpError

    from src.core.config import carregar
    capas, ids = [], iter(["longo", "s1", "s2", "s3"])
    ok = lambda r=None: N(execute=lambda: r or {})

    def capa(videoId, media_body):
        def execute():
            if videoId in recusa:
                raise HttpError(N(status=403, reason="forbidden"), b'{"error": {"message": "canal sem capa liberada"}}')
            capas.append((videoId, media_body._filename.replace("\\", "/").rsplit("/", 1)[-1]))
        return N(execute=execute)
    dono = lambda **k: ok({"items": [{"id": carregar()["canal"]["id"]}]})  # o login é do canal certo
    yt = N(channels=lambda: N(list=dono), thumbnails=lambda: N(set=capa), captions=lambda: N(insert=lambda **k: ok()), playlistItems=lambda: N(insert=lambda **k: ok(), list=lambda **k: ok({"items": []})),
           videos=lambda: N(list=lambda **k: ok({"items": [{"status": {"privacyStatus": "public", "uploadStatus": "uploaded"},
                                                                 "processingDetails": {"processingStatus": "processing" if k["id"] in processando else "succeeded"}}]})))
    monkeypatch.setattr(a09_publicador, "time", N(monotonic=iter(range(0, 10**6, 400)).__next__, sleep=lambda s: None))
    enviados = []
    monkeypatch.setattr(a09_publicador.youtube, "canal", lambda *a: yt)
    monkeypatch.setattr(a09_publicador, "_playlist", lambda *a: "p")
    monkeypatch.setattr(a09_publicador, "pagina_publica", lambda *a: None)  # sem rede nos testes
    monkeypatch.setattr(a09_publicador, "_ultimos", lambda yt: [])
    monkeypatch.setattr("src.internacional.enviar", lambda *a: None)
    monkeypatch.setattr(a09_publicador, "_enviar", lambda y, arq, *a: enviados.append(arq.name) or next(ids))
    return capas, enviados


def _publicavel(ctx):
    (ctx.pasta / "thumbnail.png").write_bytes(b"x")
    (ctx.pasta / "longo.srt").write_text("x")
    for n in range(1, 4):
        (ctx.pasta / f"short{n}_capa.jpg").write_bytes(b"x")
        (ctx.pasta / f"short{n}.mp4").write_bytes(b"x")
        for fim in (".srt", ".en.srt"):  # o Short que sai com o longo também leva as duas legendas
            (ctx.pasta / f"short{n}{fim}").write_text("x")
    entrada = {"metadados": {"titulo": "T", "descricao": "D", "tags": []}, "pauta": {"pilar": "F"},
               "shorts": [{"arquivo": f"short{n}.mp4", "capa": f"short{n}_capa.jpg", "titulo": f"S{n}"} for n in (1, 2, 3)]}
    agora_ = a09_publicador.datetime.now(a09_publicador.registro.SP).strftime("%d/%m/%Y, %Hh%M")
    (ctx.raiz / "REGISTRO_PECAS.json").write_text(json.dumps({"gerado": agora_, "pecas": []}), encoding="utf-8")
    ctx.salvar("10_gates", {"fatos": []})
    a09_publicador.selar(ctx, entrada)
    return entrada


def test_cada_short_publicado_recebe_a_propria_capa(ctx, monkeypatch):
    capas, _ = _canal_falso(monkeypatch)
    r = a09_publicador.executar(ctx, _publicavel(ctx))
    assert capas == [("longo", "thumbnail.png"), ("s1", "short1_capa.jpg"), ("s2", "short2_capa.jpg"), ("s3", "short3_capa.jpg")]
    assert r["pendente"] == [] and all(s["capa"] for s in ctx.ler("09_shorts"))


def test_capa_recusada_vira_pendencia_e_a_retomada_so_envia_o_que_falta(ctx, monkeypatch):
    entrada = _publicavel(ctx)  # capa que falta no disco nem chega aqui: o selo recusa (test_travas)
    capas, enviados = _canal_falso(monkeypatch, recusa=("s1", "s3"))
    r = a09_publicador.executar(ctx, entrada)
    assert len(enviados) == 4 and capas[1:] == [("s2", "short2_capa.jpg")]  # uma capa recusada não segura os outros Shorts
    assert [p.split(":")[0] for p in r["pendente"]] == ["capa do short 1", "capa do short 3"]
    capas, enviados = _canal_falso(monkeypatch)
    assert a09_publicador.executar(ctx, entrada)["pendente"] == []
    assert enviados == [] and capas == [("s1", "short1_capa.jpg"), ("s3", "short3_capa.jpg")]


def test_short_enviado_privado_espera_a_ordem_e_vai_ao_ar_por_postar(ctx, monkeypatch):
    """Ele ficava sem "pendente": postar() dizia que tinha publicado e o vídeo continuava privado."""
    from types import SimpleNamespace as N

    from src import pipeline
    for n in range(5):
        ctx.db.salvar_video(f"v{n}", youtube_id=f"y{n}")
    entrada = _publicavel(ctx)
    _canal_falso(monkeypatch)
    a09_publicador.executar(ctx, entrada)
    assert [s["pendente"] for s in ctx.ler("09_shorts")] == [True] * 3 and not pipeline._toda_no_ar({"shorts": [1, 2, 3]}, ctx.ler("09_shorts"))
    yt, mudou, ditos = a09_publicador.youtube.canal(), [], []
    videos = N(list=yt.videos().list, update=lambda part, body: N(execute=lambda: mudou.append((body["id"], body["status"]["privacyStatus"]))))
    yt.videos = lambda: videos
    monkeypatch.setattr(a09_publicador, "_comentar", lambda c, y, vid, texto: ditos.append(texto) or "c")
    monkeypatch.setattr(pipeline, "contexto", lambda *a: ctx)
    monkeypatch.setattr(pipeline, "RAIZ", ctx.raiz)
    ctx.salvar("05_roteiro", {"shorts": [{"titulo": f"S{n}", "comentario": "E você?"} for n in (1, 2, 3)]})
    ctx.salvar("08_shorts", {"shorts": [{"titulo": "S1", "divisao": "metade"}, {"titulo": "S2"}, {"titulo": "S3"}]})
    pipeline.postar(ctx.video_id)
    assert mudou == [(f"s{n}", "public") for n in (1, 2, 3)] and not any("pendente" in s for s in ctx.ler("09_shorts"))
    assert ditos == [ctx.cfg["produto"]["comentario"], "E você?", "E você?"]  # quem diz qual leva o produto é a montagem


@pytest.fixture
def a_postar(ctx, monkeypatch):
    """Três Shorts que subiram privados com o longo, num canal de mentira que guarda o estado de cada vídeo. `cai` diz em quais a resposta se perde depois de o vídeo abrir."""
    from types import SimpleNamespace as N

    import httplib2

    from src import pipeline
    for n in range(5):
        ctx.db.salvar_video(f"v{n}", youtube_id=f"y{n}")
    ctx.cfg["publicacao"]["lote_extra"] = {}
    entrada = _publicavel(ctx)
    _canal_falso(monkeypatch, processando=("s1", "s2", "s3"))  # as capas ficam para depois
    assert sum("capa do short" in p for p in a09_publicador.executar(ctx, entrada)["pendente"]) == 3
    capas, _ = _canal_falso(monkeypatch)
    estado, textos, cai, sem_comentario, abriu, ditos = {"longo": "public", **{f"s{n}": "private" for n in (1, 2, 3)}}, {}, set(), set(), [], []
    hoje = a09_publicador.datetime.now(a09_publicador.timezone.utc).isoformat()

    def abre(vid):
        estado[vid] = "public"
        abriu.append(vid)
        if vid in cai:
            raise httplib2.ServerNotFoundError("sem rede")

    def comenta(c, y, vid, texto):
        if vid in sem_comentario:
            raise httplib2.ServerNotFoundError("sem rede")
        ditos.append(vid)
        return "c"
    videos = N(list=lambda part, id: N(execute=lambda: {"items": [{"status": {"privacyStatus": estado[id], "uploadStatus": "processed"}, "processingDetails": {"processingStatus": "succeeded"}}] if id in estado else []}),
               update=lambda part, body: N(execute=lambda: abre(body["id"])))
    a09_publicador.youtube.canal().videos = lambda: videos
    monkeypatch.setattr(a09_publicador, "_ultimos", lambda y: [{"id": f"s{n}", "snippet": {"title": f"S{n} #Shorts", "publishedAt": hoje, "description": textos.get(n, "Vídeo completo: https://youtu.be/longo")},
                                                                "status": {"privacyStatus": estado[f"s{n}"]}} for n in (1, 2, 3)])
    monkeypatch.setattr(a09_publicador, "_comentar", comenta)
    monkeypatch.setattr(pipeline, "contexto", lambda *a: ctx)
    monkeypatch.setattr(pipeline, "RAIZ", ctx.raiz)
    ctx.salvar("05_roteiro", {"shorts": [{"titulo": f"S{n}", "comentario": "E você?"} for n in (1, 2, 3)]})
    ctx.salvar("08_shorts", {"shorts": entrada["shorts"]})
    return N(postar=lambda: pipeline.postar(ctx.video_id)[1], estado=estado, textos=textos, cai=cai, sem_comentario=sem_comentario, abriu=abriu, ditos=ditos, capas=capas)


def test_queda_de_rede_ao_abrir_o_short_nao_trava_a_retomada(ctx, a_postar):
    a_postar.cai.add("s3")
    a_postar.sem_comentario.add("s1")
    r = a_postar.postar()
    assert any("short 3: não há certeza" in p for p in r["pendente"]) and [bool(s.get("pendente")) for s in ctx.ler("09_shorts")] == [False, False, True]
    assert a_postar.abriu == ["s1", "s2", "s3"] and a_postar.ditos == ["s2"]
    a_postar.sem_comentario.clear()
    r = a_postar.postar()  # os três já contam na cadência do dia, e nenhum abre de novo
    assert a_postar.abriu == ["s1", "s2", "s3"] and a_postar.ditos == ["s2", "s1", "s3"] and not any("pendente" in s for s in ctx.ler("09_shorts"))
    assert all(p.startswith("fixar o comentário") for p in r["pendente"])


def test_queda_no_primeiro_short_nao_segura_os_outros_e_conta_no_dia(ctx, a_postar):
    a_postar.cai.add("s1")
    a_postar.postar()
    assert a_postar.abriu == ["s1", "s2", "s3"]
    ctx.salvar("09_shorts", [{**s, "pendente": True} for s in ctx.ler("09_shorts")])
    a_postar.estado["s1"], ctx.cfg["publicacao"]["shorts_por_dia"] = "private", 2
    a_postar.ditos.clear()
    for s in (feitos := ctx.ler("09_shorts")):
        s.pop("comentario", None)
    ctx.salvar("09_shorts", feitos)
    with pytest.raises(ErroModulo, match="cadência"):
        a_postar.postar()
    assert a_postar.ditos == ["s2", "s3"] and len(a_postar.abriu) == 3  # o dia cheio barra o que está fechado, não o comentário dos que já abriram


def test_capa_que_ficou_pendente_entra_quando_o_short_vai_ao_ar(ctx, a_postar):
    a_postar.postar()
    assert a_postar.capas == [(f"s{n}", f"short{n}_capa.jpg") for n in (1, 2, 3)] and all(s["capa"] for s in ctx.ler("09_shorts"))


@pytest.mark.parametrize("longo", ["private", None])
def test_short_que_aponta_para_longo_fora_do_ar_nao_sai(ctx, a_postar, longo):
    a_postar.estado.pop("longo")
    if longo:
        a_postar.estado["longo"] = longo
    with pytest.raises(ErroModulo, match="não está público"):
        a_postar.postar()
    assert a_postar.abriu == [] and all(s["pendente"] for s in ctx.ler("09_shorts"))
    a_postar.textos.update({1: "Sem link", 2: "Sem link"})
    with pytest.raises(ErroModulo, match="não está público"):
        a_postar.postar()  # basta um com o link
    a_postar.textos[3] = None  # descrição que não veio vale como se tivesse o link, pelo banco
    with pytest.raises(ErroModulo, match="não está público"):
        a_postar.postar()
    a_postar.textos[3] = "Sem link"
    a_postar.postar()
    assert a_postar.abriu == ["s1", "s2", "s3"]


def test_longo_privado_so_vai_ao_ar_com_a_ordem_do_dia_e_sozinho(ctx, monkeypatch):
    from types import SimpleNamespace as N
    entrada, hoje = _publicavel(ctx), a09_publicador.datetime.now(a09_publicador.registro.SP)
    _canal_falso(monkeypatch)
    a09_publicador.executar(ctx, entrada)
    yt, mudou, canal = a09_publicador.youtube.canal(), [], []
    videos = N(list=yt.videos().list, update=lambda part, body: N(execute=lambda: mudou.append(body["id"])))
    yt.videos = lambda: videos
    monkeypatch.setattr(a09_publicador, "_ultimos", lambda y: canal)
    pub = ctx.cfg["publicacao"]
    pub["lote_extra"] = {}
    for ordem in ({}, {"dia": "2020-01-01", "ordem": "velha"}, {"dia": hoje.date().isoformat()}):
        pub["longo_com_ordem"] = ordem
        with pytest.raises(ErroModulo, match="aguarda ordem"):
            a09_publicador.publicar_longo(ctx, yt)
    pub["longo_com_ordem"] = {"dia": hoje.date().isoformat(), "ordem": "pode postar o longo"}
    canal.append({"id": "outro", "snippet": {"title": "Outro longo", "publishedAt": hoje.isoformat()}, "status": {"privacyStatus": "public"}})
    with pytest.raises(ErroModulo, match="cadência"):
        a09_publicador.publicar_longo(ctx, yt)
    canal.clear()
    ctx.salvar("10_gates", {"fatos": ["número sem fonte"]})
    with pytest.raises(ErroModulo, match="número sem fonte"):
        a09_publicador.publicar_longo(ctx, yt)
    assert mudou == []
    ctx.salvar("10_gates", {"fatos": []})
    a09_publicador.publicar_longo(ctx, yt)
    assert mudou == ["longo"] and all(s["pendente"] for s in ctx.ler("09_shorts"))  # os Shorts dele esperam a própria ordem


@pytest.fixture
def longo_pela_metade(ctx, monkeypatch):
    """O longo subiu privado e a capa, a legenda em português e a playlist falharam. O canal de mentira anota, na ordem, o que foi aplicado e quando abriu."""
    from types import SimpleNamespace as N

    from googleapiclient.errors import HttpError

    from src import internacional
    (ctx.pasta / "longo.en.srt").write_text("x")
    entrada, hoje, feito, fora, na_lista = _publicavel(ctx), a09_publicador.datetime.now(a09_publicador.registro.SP), [], {"capa", "pt-BR", "playlist"}, []
    _canal_falso(monkeypatch)
    yt, estado = a09_publicador.youtube.canal(), {"longo": "private"}

    def aplica(nome):
        if nome in fora:
            raise HttpError(N(status=503, reason="fora do ar"), b"{}")
        feito.append(nome)
        return {}
    passo = lambda nome: N(execute=lambda: aplica(nome))
    velha = yt.thumbnails
    yt.thumbnails = lambda: N(set=lambda videoId, media_body: passo("capa") if videoId == "longo" else velha().set(videoId=videoId, media_body=media_body))
    yt.playlistItems = lambda: N(insert=lambda **k: passo("playlist"), list=lambda **k: N(execute=lambda: {"items": na_lista}))
    lista = yt.videos().list
    yt.videos = lambda: N(list=lista, update=lambda part, body: N(execute=lambda: feito.append("abriu") or estado.update({body["id"]: "public"})))
    monkeypatch.setattr(internacional, "enviar", lambda y, vid, trad, arq, idioma: vid == "longo" and aplica(idioma))
    ctx.cfg["publicacao"].update(lote_extra={}, longo_com_ordem={"dia": hoje.date().isoformat(), "ordem": "pode postar o longo"})
    ctx.salvar("03_estrategia", {"escolhida": entrada["pauta"]})
    a09_publicador.executar(ctx, entrada)
    monkeypatch.setattr(a09_publicador, "_ultimos", lambda y: [{"id": "longo", "snippet": {"title": "T", "publishedAt": hoje.isoformat()}, "status": {"privacyStatus": estado["longo"]}}])
    assert feito == ["en"] and ctx.ler("09_passos") == ["legenda_en"]
    return N(publicar=lambda: a09_publicador.publicar_longo(ctx, yt), feito=feito, fora=fora, na_lista=na_lista)


def test_postar_longo_aplica_antes_de_abrir_o_que_falhou_no_envio(ctx, longo_pela_metade):
    longo_pela_metade.fora.clear()
    assert longo_pela_metade.publicar()["pendente"] == [] and longo_pela_metade.feito == ["en", "capa", "pt-BR", "playlist", "abriu"]
    longo_pela_metade.publicar()
    assert longo_pela_metade.feito.count("abriu") == longo_pela_metade.feito.count("capa") == 1  # já no ar e completo: não faz nada


def test_postar_longo_avisa_o_que_ainda_falta_e_completa_com_ele_no_ar(ctx, longo_pela_metade):
    r = longo_pela_metade.publicar()
    assert [p.split(":")[0] for p in r["pendente"]] == ["thumbnail", "legendas", "playlist"] and longo_pela_metade.feito == ["en", "abriu"]
    longo_pela_metade.fora.clear()
    longo_pela_metade.na_lista.append({"id": "x"})  # a resposta tinha se perdido: o vídeo já está na playlist
    assert longo_pela_metade.publicar()["pendente"] == [] and longo_pela_metade.feito == ["en", "abriu", "capa", "pt-BR"]


def test_longo_antigo_sem_registro_dos_passos_nao_tem_a_capa_trocada(ctx, longo_pela_metade):
    (ctx.pasta / "09_passos.json").unlink()
    longo_pela_metade.fora.clear()
    assert "confira no YouTube Studio" in longo_pela_metade.publicar()["pendente"][0] and longo_pela_metade.feito == ["en", "abriu"]


def test_segundo_longo_do_dia_nao_sobe_mesmo_com_registro_atrasado(ctx, monkeypatch):
    entrada = _publicavel(ctx)
    ctx.cfg["publicacao"]["lote_extra"] = {}
    _canal_falso(monkeypatch)
    a09_publicador.executar(ctx, entrada)
    ctx.video_id = "t2"
    entrada, hoje = _publicavel(ctx), a09_publicador.datetime.now(a09_publicador.registro.SP).isoformat()
    _, enviados = _canal_falso(monkeypatch)
    with pytest.raises(ErroModulo, match="cadência"):  # quem diz é o banco
        a09_publicador.executar(ctx, entrada)
    ctx.db.exe("DELETE FROM videos")
    monkeypatch.setattr(a09_publicador, "_ultimos", lambda yt: [{"id": "x", "snippet": {"title": "Longo", "publishedAt": hoje}, "status": {"privacyStatus": "private"}}])
    with pytest.raises(ErroModulo, match="cadência"):  # e aqui, o YouTube
        a09_publicador.executar(ctx, entrada)
    assert enviados == []


def test_versao_refeita_nao_sobe_com_o_longo_e_as_legendas_vao_junto(ctx, monkeypatch):
    entrada, legendas = _publicavel(ctx), []
    (ctx.pasta / "longo.en.srt").write_text("x")
    _, enviados = _canal_falso(monkeypatch)
    a09_publicador.selar(ctx, entrada)
    monkeypatch.setattr("src.internacional.enviar", lambda yt, vid, trad, arq, idioma: legendas.append((vid, idioma)))
    nova = ctx.raiz / "roteiros" / ctx.video_id / "substituido_por.txt"
    nova.parent.mkdir(parents=True)
    nova.write_text("outra", encoding="utf-8")
    with pytest.raises(ErroModulo, match="foi refeita"):
        a09_publicador.executar(ctx, entrada)
    assert enviados == []
    nova.unlink()
    a09_publicador.executar(ctx, entrada)
    assert legendas == [("longo", "pt-BR"), ("longo", "en"), *((f"s{n}", i) for n in (1, 2, 3) for i in ("pt-BR", "en"))]


def test_short_com_produto_ganha_comentario_e_pede_para_fixar(ctx, monkeypatch):
    """Pedido do Matheus, 30/12/2026. Só o Short com o produto é comentado, uma vez só, e nunca em outra conta."""
    from types import SimpleNamespace as N
    entrada = _publicavel(ctx)
    entrada["roteiro"] = {"shorts": [{"gancho": "Esta planilha é minha.", "narracao": "x"}, {"gancho": "Outro tema.", "narracao": "y"}, {"gancho": "Outro.", "narracao": "z"}]}
    a09_publicador.selar(ctx, entrada)
    feitos = []

    def comenta():
        yt = a09_publicador.youtube.canal()
        yt.commentThreads = lambda: N(insert=lambda part, body: N(execute=lambda: feitos.append(body["snippet"]) or {"id": "c1"}),
                                      list=lambda **k: N(execute=lambda: {"items": []}))
    _canal_falso(monkeypatch)
    comenta()
    r = a09_publicador.executar(ctx, entrada)
    assert [f["videoId"] for f in feitos] == ["s1"] and "https://" in feitos[0]["topLevelComment"]["snippet"]["textOriginal"]
    assert len(r["pendente"]) == 1 and r["pendente"][0].startswith("fixar o comentário do short 1")
    a09_publicador.executar(ctx, entrada)
    assert len(feitos) == 1  # ao retomar, não comenta de novo
    ctx.conta = "roberto"
    assert a09_publicador._comentario_do_canal(ctx, None, 1, entrada["roteiro"]["shorts"][0], {"id": "s9"}) is None


def test_descricao_do_short_com_produto_diz_que_o_link_esta_no_perfil(ctx):
    """Pedido do Matheus, 30/12/2026."""
    com = a09_publicador.descricao_short(ctx, {"gancho": "Alguém perde com o Pix.", "divisao": "metade"}, "T", "https://youtu.be/x")
    assert com.split("\n")[0] == "Alguém perde com o Pix." and "Organização Financeira 2027" in com.split("\n")[2] and "link do perfil" in com.split("\n")[2]
    assert "Organização Financeira" not in a09_publicador.descricao_short(ctx, {"gancho": "O novo celular dobra."}, "T", "https://youtu.be/x")
    ctx.conta = "roberto"
    assert "Organização Financeira" not in a09_publicador.descricao_short(ctx, {"gancho": "Pix.", "divisao": "metade"}, "T", "https://youtu.be/x")


def test_short_agendado_ganha_o_comentario_quando_entra_no_ar(ctx):
    """Agendado, ele está privado e o YouTube recusa comentário: a rotina diária comenta depois, uma vez só."""
    from types import SimpleNamespace as N
    dono, texto = "canal1", ctx.cfg["produto"]["descricao"]
    video = lambda i, st, d: {"id": i, "snippet": {"title": i, "description": d}, "status": {"privacyStatus": st}}
    videos = [video("novo", "public", texto), video("agendado", "private", texto), video("outro", "public", "Sem produto."), video("feito", "public", texto)]
    fio = lambda quem, t: {"id": "c-" + quem, "snippet": {"topLevelComment": {"snippet": {"authorChannelId": {"value": quem}, "textDisplay": t}}}}
    comentarios = {"novo": [fio("alguem", "veja cakto-rho.vercel.app")], "feito": [fio(dono, ctx.cfg["produto"]["comentario"])]}
    ok = lambda r: N(execute=lambda: r)

    def inserir(part, body):
        vid = body["snippet"]["videoId"]
        comentarios[vid].append(fio(dono, body["snippet"]["topLevelComment"]["snippet"]["textOriginal"]))
        return ok({"id": "c-novo"})
    yt = N(channels=lambda: N(list=lambda **k: ok({"items": [{"id": dono, "contentDetails": {"relatedPlaylists": {"uploads": "u"}}}]})),
           playlistItems=lambda: N(list=lambda **k: ok({"items": [{"contentDetails": {"videoId": v["id"]}} for v in videos]})),
           videos=lambda: N(list=lambda **k: ok({"items": videos})),
           commentThreads=lambda: N(list=lambda videoId, **k: ok({"items": comentarios[videoId]}), insert=inserir))
    assert [t for t, _ in a09_publicador.comentar_no_ar(ctx, yt)] == ["novo", "feito"]
    a09_publicador.comentar_no_ar(ctx, yt)
    assert len(comentarios["novo"]) == 2 and len(comentarios["feito"]) == 1 and set(comentarios) == {"novo", "feito"}
    ctx.conta = "roberto"
    assert a09_publicador.comentar_no_ar(ctx, None) == []


def test_todo_short_no_ar_ganha_o_comentario_do_roteiro_e_o_plantao_espera_o_agendado(ctx, monkeypatch):
    """Pedido do Matheus, 30/12/2026: "Fixe o comentário em todo shorts que postar, postou, cria comentario"."""
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace as N
    pasta = ctx.raiz / "roteiros" / "teste-comentario"
    pasta.mkdir(parents=True)
    (pasta / "05_roteiro.json").write_text(json.dumps({"shorts": [{"titulo": "No ar", "comentario": "Você iria?"}, {"titulo": "Depois", "comentario": "E agora?"}]}), encoding="utf-8")
    agora = datetime.now(timezone.utc)
    video = lambda i, t, st, **k: {"id": i, "snippet": {"title": t, "description": "x", "publishedAt": agora.isoformat()}, "status": {"privacyStatus": st, **k}}
    videos = [video("a", "No ar #Shorts", "public"), video("b", "Depois #Shorts", "private", publishAt=(agora + timedelta(minutes=5)).isoformat()),
              video("c", "Sem texto #Shorts", "public"), video("d", "Longo", "public")]
    escritos, ok = {}, lambda r: N(execute=lambda: r)

    def inserir(part, body):
        escritos.setdefault(body["snippet"]["videoId"], []).append(body["snippet"]["topLevelComment"]["snippet"]["textOriginal"])
        return ok({"id": "c1"})
    fio = lambda t: {"id": "c1", "snippet": {"topLevelComment": {"snippet": {"authorChannelId": {"value": "dono"}, "textDisplay": t}}}}
    yt = N(channels=lambda: N(list=lambda **k: ok({"items": [{"id": "dono", "contentDetails": {"relatedPlaylists": {"uploads": "u"}}}]})),
           playlistItems=lambda: N(list=lambda **k: ok({"items": [{"contentDetails": {"videoId": v["id"]}} for v in videos]})),
           videos=lambda: N(list=lambda **k: ok({"items": videos})),
           commentThreads=lambda: N(list=lambda videoId, **k: ok({"items": [fio(t) for t in escritos.get(videoId, [])]}), insert=inserir))
    esperas = []

    def dormir(s):
        esperas.append(s)
        videos[1]["status"] = {"privacyStatus": "public"}
    monkeypatch.setattr(a09_publicador.time, "sleep", dormir)
    feitos = a09_publicador.acompanhar(ctx, yt, agora + timedelta(hours=1))
    assert [t for t, _ in feitos] == ["No ar #Shorts", "Depois #Shorts"] and escritos == {"a": ["Você iria?"], "b": ["E agora?"]}
    assert len(esperas) == 1 and 300 < esperas[0] < 400 and any("Sem texto" in x for x in ctx.avisos)
    a09_publicador.comentar_no_ar(ctx, yt)
    assert escritos == {"a": ["Você iria?"], "b": ["E agora?"]}  # uma vez só


def test_capa_do_short_espera_o_youtube_processar(ctx, monkeypatch):
    """Capa enviada antes do fim do processamento some da página do canal (28/12/2026)."""
    entrada = _publicavel(ctx)
    capas, _ = _canal_falso(monkeypatch, processando=("s2",))
    r = a09_publicador.executar(ctx, entrada)
    assert [v for v, _ in capas] == ["longo", "s1", "s3"]
    assert r["pendente"] == ["capa do short 2: o YouTube ainda não terminou de processar o vídeo"]
    capas, enviados = _canal_falso(monkeypatch)
    assert a09_publicador.executar(ctx, entrada)["pendente"] == []
    assert enviados == [] and capas == [("s2", "short2_capa.jpg")]


def test_short_sem_capa_propria_nao_passa(ctx, roteiro):
    from PIL import Image
    shorts = [{"capa": f"c{n}.jpg"} for n in range(3)]
    for n in range(3):
        Image.new("RGB", (1080, 1920)).save(ctx.pasta / f"c{n}.jpg")
    assert gates.capas_dos_shorts(ctx.pasta, shorts, roteiro) == []
    Image.new("RGB", (1280, 720)).save(ctx.pasta / "c0.jpg")
    roteiro["shorts"][1].update(texto_capa="uma capa com", destaque_capa="cinco palavras")
    del shorts[2]["capa"]
    assert gates.capas_dos_shorts(ctx.pasta, shorts, roteiro) == ["short 1: capa fora de 1080x1920", "short 2: capa com mais de 4 palavras", "short 3 sem capa própria"]


def test_numero_da_capa_do_short_precisa_de_fonte(roteiro, dossie):
    assert gates.fatos(roteiro, dossie) == []
    roteiro["shorts"][0].update(texto_capa="Receita de", destaque_capa="R$ 99 bi")
    assert any("short 1" in e for e in gates.fatos(roteiro, dossie))


def test_capa_do_short_mostra_a_foto_e_o_texto_no_miolo(tmp_path):
    import numpy as np
    from PIL import Image

    from src import animacao
    Image.new("RGB", (900, 1600), (30, 120, 200)).save(tmp_path / "f.png")
    animacao.capa_vertical(tmp_path / "c.jpg", "marinho_laranja", "Sem o", "disco?", str(tmp_path / "f.png"))
    animacao.capa_vertical(tmp_path / "s.jpg", "marinho_laranja", "", "", str(tmp_path / "f.png"))
    com, sem = (np.asarray(Image.open(tmp_path / x).convert("RGB")).astype(int) for x in ("c.jpg", "s.jpg"))
    assert com.shape == (1920, 1080, 3) and abs(sem - (30, 120, 200)).max() < 12  # sem texto, só a foto
    amarelo = np.argwhere((com[..., 0] > 220) & (com[..., 1] > 180) & (com[..., 2] < 90))
    assert len(amarelo) > 5000 and amarelo[:, 0].min() > 285 and amarelo[:, 0].max() < 1635 and amarelo[:, 1].min() > 40 and amarelo[:, 1].max() < 1040
    assert (tmp_path / "c.jpg").stat().st_size < 2_000_000
