from datetime import datetime, timedelta, timezone

import pytest

from src import gates, variacao
from src.agents import a01_radar, a03_estrategista, a04_pesquisador, a07_voz, a08_editor, a09_publicador, a10_analista
from src.core import custos
from src.core.erros import TetoCusto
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


def test_21_ganchos():
    assert len(GANCHOS) == 21


def test_variacao_nunca_repete_em_seguida():
    hist = []
    for n in range(12):
        combo = variacao.sortear("ABCD"[n % 4], hist)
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


def test_rotacao_de_pilar(ctx):
    ctx.db.salvar_video("v1", empresa="X", pilar="A", youtube_id="yt1")
    pauta = {"empresa": "Y", "pilares": ["A", "D", "B", "C"], "rivais": []}
    assert a03_estrategista.escolher(ctx, [pauta])["pilar"] == "B"


def test_calendario(ctx):
    for v in a03_estrategista.calendario(ctx.cfg, 4):
        d = datetime.fromisoformat(v)
        assert d.weekday() in (1, 4) and d.hour == 19


def test_checagem_de_fato():
    pag = {"u": "<p>A empresa tinha 1.200 lojas em 2023, segundo o balanço.</p>"}
    f = {"texto": "Eram 1.200 lojas em 2023.", "trecho": "tinha 1.200 lojas em 2023, segundo", "url": "u"}
    assert a04_pesquisador.verificar(f, dict(pag))[0]
    assert not a04_pesquisador.verificar({**f, "texto": "Eram 1.500 lojas em 2023."}, dict(pag))[0]
    assert not a04_pesquisador.verificar({**f, "trecho": "tinha 1.200 lojas em 2023 no Brasil todo"}, dict(pag))[0]


def test_frases():
    assert a07_voz.frases("A Vale S.A. cresceu. Quanto? Muito.") == ["A Vale S.A. cresceu.", "Quanto?", "Muito."]


def test_legendas_cobrem_a_frase():
    srt = a08_editor.legendas([{"texto": "uma frase bem comprida para quebrar em partes", "ini": 1.0, "fim": 5.0}], 20)
    assert srt.startswith("1\n00:00:01,000 -->") and "00:00:05,000" in srt


def test_plano_de_cenas_cobre_todo_o_audio():
    voz = {"duracao": 40.0, "frases": [{"bloco": b, "texto": "x", "ini": i, "fim": i + 4} for b, i in ((0, 0), (0, 5), (1, 14), (1, 30))]}
    cenas = a08_editor.planejar([{"visuais": [{}, {}]}, {"visuais": [{}]}], voz, 8, 30)
    assert sum(c["quadros"] for c in cenas) == 1200 and max(c["quadros"] for c in cenas) <= 241


def test_tres_primeiros_nao_listados(ctx):
    assert a09_publicador.privacidade(ctx, 2)[0] == {"privacyStatus": "unlisted"}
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


def test_short_troca_a_tela_do_gancho():
    from src.agents import a11_reaproveitador
    s = {"gancho": "Isso surpreende.", "titulo": "Título", "visual": {"tipo": "numero", "titulo": "lojas", "texto": "298", "rotulos": [], "series": [], "eventos": []}}
    voz = {"duracao": 12.0, "frases": [{"bloco": 0, "texto": x, "ini": i, "fim": i + 3} for x, i in (("Isso surpreende.", 0), ("Uma frase.", 4), ("São 298 lojas.", 8))]}
    blocos, nova = a11_reaproveitador.telas(s, voz)
    assert [f["bloco"] for f in nova["frases"]] == [0, 1, 1] and len(blocos[1]["visuais"]) == 2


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
