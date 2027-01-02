"""Página de prova no Short: traduzida, limpa, grande e sem ficar parada (auditoria de 01/01/2027)."""
import json
import re
import subprocess
from contextlib import nullcontext
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image

from src import animacao, cena3d, direcao
from src.core import gravador
from src.core.erros import ErroModulo

INGLES = """<html lang="en-US"><meta charset=utf-8><title>News</title><body style="font:18px Georgia"><nav><a href=#>World and more</a></nav>
<h1>Missing teen was found in the chimney of a cabin</h1><aside>Sign up for the newsletter</aside><p>Another story about the town.</p>
<p>John Doe <b>disappeared in 2008</b> after he left home, his father Mike said.</p><h2>More from the news</h2></body></html>"""
BRASIL = """<html lang="pt-BR"><meta charset=utf-8><title>Pneu</title><body style="font:16px Arial"><nav>Menu do site</nav><h1>Por que o pneu novo tem pelinhos</h1>
<p>Outro parágrafo da matéria.</p><div class=newsletter><form>Receba a newsletter<input></form></div><div style="height:300px;background:#ccc">PUBLICIDADE</div>
<div><p>Os fios não afetam a tração do pneu novo na rua.</p></div><h3>Leia também: outra manchete</h3></body></html>"""


@pytest.fixture
def filma(tmp_path, monkeypatch):
    """Grava uma página local e devolve (ficha, textos que passaram pela janela, último quadro)."""
    def roda(html, nome="q", segundos=2.4, **k):
        (tmp_path / "p.html").write_text(html, encoding="utf-8")
        vistos, conta = set(), gravador.ingles
        with monkeypatch.context() as m:
            m.setattr(gravador, "ingles", lambda t: (vistos.add(t), conta(t))[1])
            n = gravador.gravar((tmp_path / "p.html").as_uri(), tmp_path / nome, segundos=segundos, em_pe=True, **k)
        with Image.open(tmp_path / nome / f"{n - 1:04d}.jpg") as im:
            return json.loads((tmp_path / nome / "ficha.json").read_text(encoding="utf-8")), " | ".join(vistos), np.asarray(im.convert("RGB")).astype(int)
    return roda


def test_trecho_em_ingles_vira_portugues_e_o_resto_some(filma):
    ficha, _, q = filma(INGLES, traducoes=[("disappeared in 2008 after he left home", "desapareceu em 2008, depois de sair de casa")])
    assert ficha["trecho"].startswith("disappeared") and ficha["traducao"].startswith("desapareceu") and ficha["idioma"] == "en-US"
    assert ficha["em_ingles_visivel"] is False
    assert ((q[..., 0] > 230) & (q[..., 1] > 190) & (q[..., 2] < 120)).mean() > .03  # o grifo cai na tradução


def test_janela_traduzida_nao_mostra_nome_nem_manchete():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome", headless=True)
        pag = nav.new_page()
        pag.set_content(INGLES)
        assert pag.evaluate(gravador.TRADUZIR, ["disappeared in 2008 after he left home", "desapareceu em 2008"])
        assert pag.evaluate(gravador.MARCAR, "desapareceu em 2008")
        pag.evaluate(gravador.ISOLAR, False)
        assert pag.evaluate("document.body.innerText").split("\n") == ["… desapareceu em 2008 …"]
        assert not pag.evaluate(gravador.TRADUZIR, ["frase que não existe", "x"])
        nav.close()


def test_ingles_sem_traducao_fica_marcado_na_ficha(filma):
    assert filma(INGLES, frase="after he left home, his father", segundos=1)[0]["em_ingles_visivel"] is True
    assert gravador.ingles("The remains of 18-year-old man reported missing") and not gravador.ingles("o protege da radiação ultravioleta")


def test_pagina_inglesa_sem_palavrinha_de_ligacao_tambem_reprova(filma):
    html = '<html lang="en"><body style="font:16px Arial"><h1>Missing teen found dead inside cabin chimney</h1><p>Officials identified Joshua Maddux yesterday.</p></body></html>'
    ficha, visto, _ = filma(html, frase="identified Joshua Maddux yesterday", segundos=1)
    assert ficha["em_ingles_visivel"] is True and "Missing teen" not in visto  # quem diz é o idioma da página; a contagem empatava em 0 a 0
    html = html.replace("<p>", "<p>He disappeared in 2008.</p><p>")
    assert filma(html, "outro", frase="identified Joshua Maddux yesterday", segundos=1, traducoes=[("disappeared in 2008", "sumiu em 2008")])[0]["em_ingles_visivel"] is True  # traduziram outro trecho, não o grifado


def test_texto_claro_de_fundo_escuro_sai_escuro_no_branco(filma, tmp_path):
    def tinta(html, nome):
        fim = filma(html, nome, frase="não afetam a tração do pneu")[2]
        with Image.open(tmp_path / nome / "0000.jpg") as im:
            return [int((q.max(axis=2) < 80).sum()) for q in (np.asarray(im.convert("RGB")).astype(int), fim)]
    certo = tinta(BRASIL, "a")
    foto = BRASIL.replace("<h1>", '<div style="position:relative"><img src="data:," style="position:absolute;width:390px;height:90px;background:#123"><h1 style="position:relative;color:#fff">').replace("</h1>", "</h1></div>")
    irma = BRASIL.replace("<nav>", '<div style="position:absolute;z-index:-1;inset:0;height:900px;background:#101010"></div><nav>').replace("font:16px Arial", "font:16px Arial;color:#eee")
    for nome, html in (("b", foto), ("c", irma), ("d", BRASIL.replace("font:16px Arial", "font:16px Arial;background:#101010;color:#eee"))):
        assert tinta(html, nome) == pytest.approx(certo, rel=.06), nome  # título e parágrafo inteiros, do primeiro ao último quadro


def _na_pagina(html, *passos):
    """Roda os passos do gravador [(script, argumento)] numa página solta e devolve o que o último respondeu."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome", headless=True)
        pag = nav.new_page()
        pag.set_content(html)
        r = [pag.evaluate(*x) for x in passos]
        nav.close()
        return r[-1]


def test_faixa_escura_do_logo_branco_continua():
    html = BRASIL.replace("<nav>", '<header style="background:#111"><svg class=logo width=100 height=30><rect fill="#fff" width=100 height=30 /></svg></header><nav>')
    assert _na_pagina(html, (gravador.MARCAR, "não afetam a tração"), (gravador.ISOLAR, True), ("getComputedStyle(document.querySelector('header')).backgroundColor",)) == "rgb(17, 17, 17)"
    junto = BRASIL.replace("<nav>", "<svg class=logo width=100 height=30><rect fill='#fff' width=100 height=30 /></svg><nav>").replace("font:16px Arial", "font:16px Arial;background:#101010;color:#eee")
    assert _na_pagina(junto, (gravador.MARCAR, "não afetam a tração"), (gravador.ISOLAR, True), ("getComputedStyle(document.querySelector('.logo')).backgroundColor",)) == "rgb(16, 16, 16)"  # o fundo escuro era do site todo


def test_titulo_fica_maior_que_o_paragrafo_em_site_de_letra_relativa():
    html = BRASIL.replace("<body", "<style>html{font-size:62.5%}body{font-size:1rem!important}p{font-size:2rem}h1{font-size:4rem}</style><body")
    titulo, texto = _na_pagina(html, (gravador.MARCAR, "não afetam a tração"), (gravador.ISOLAR, True), ("['h1', 'div p'].map(x => parseFloat(getComputedStyle(document.querySelector(x)).fontSize))",))
    assert titulo == pytest.approx(1.3 * texto)


def test_duas_traducoes_no_mesmo_paragrafo(filma):
    html = INGLES.replace("after he left home, his father Mike said.", "after he left home, and his body was found in a chimney in 2015.")
    pares = [("was found in a chimney", "foi achado numa chaminé"), ("disappeared in 2008", "sumiu em 2008")]  # fora de ordem de propósito
    ficha, visto, q = filma(html, traducoes=pares)
    assert "… sumiu em 2008 … foi achado numa chaminé …" in visto and ficha["traducao"] == "foi achado numa chaminé" and not ficha["em_ingles_visivel"]
    assert ((q[..., 0] > 230) & (q[..., 1] > 190) & (q[..., 2] < 120)).mean() > .02

    visto = filma(html, "sobra", traducoes=[("disappeared in 2008", "sumiu em 2008"), ("in 2008", "em 2008")])[1]  # um trecho dentro do outro não se repete
    assert "em 2008 em 2008" not in visto


def test_pagina_deitada_traduzida_tambem_anda(tmp_path):
    (tmp_path / "p.html").write_text(INGLES, encoding="utf-8")
    n = gravador.gravar((tmp_path / "p.html").as_uri(), tmp_path / "q", segundos=1.4, traducoes=[("disappeared in 2008", "sumiu em 2008")])
    topo = []
    for k in (0, n - 1):
        with Image.open(tmp_path / "q" / f"{k:04d}.jpg") as im:
            topo.append(np.flatnonzero((np.asarray(im.convert("L")) < 80).any(axis=1))[0])
    assert topo[0] - topo[1] > 80 * 1.6  # a câmera desce os 90 pontos previstos; antes, só 9


def test_pagina_brasileira_mostra_so_o_titulo_e_o_paragrafo(filma):
    ficha, visto, q = filma(BRASIL, frase="não afetam a tração do pneu")
    assert ficha == {"url": ficha["url"], "trecho": "não afetam a tração do pneu", "traducao": "", "idioma": "pt-BR", "em_ingles_visivel": False}
    assert "Por que o pneu novo tem pelinhos" in visto and "Os fios não afetam" in visto
    assert not any(x in visto for x in ("Menu", "newsletter", "PUBLICIDADE", "Outro parágrafo", "Leia também"))
    assert q.shape[1] == 1120 and abs(q.shape[0] - 1002) <= 1  # 400 x 358 com 2,8 pontos: letra grande e nítida


def test_gravacao_nova_troca_a_antiga_so_quando_da_certo(filma, tmp_path):
    filma(BRASIL, frase="não afetam a tração", segundos=2)
    with pytest.raises(ErroModulo):
        filma(BRASIL, traducoes=[("frase que não está lá", "x")], segundos=1)
    assert len(list((tmp_path / "q").glob("*.jpg"))) == 30  # a falha não mexeu na que já valia
    filma(BRASIL, frase="não afetam a tração", segundos=1)
    assert len(list((tmp_path / "q").glob("*.jpg"))) == 15 == len(animacao._gravacao(str(tmp_path / "q")))  # sem sobra da antiga, e a ficha não é quadro
    assert sorted(x.name for x in tmp_path.iterdir()) == ["p.html", "q"]


# ---- a janela na cena ----

@pytest.fixture
def palco(tmp_path):
    """Gravação falsa: a faixa amarela cresce do quadro 15 ao 34, como o grifo de verdade."""
    (tmp_path / "telas" / "p").mkdir(parents=True)
    for n in range(39):
        im = Image.new("RGB", (1120, 1002), "#ffffff")
        if n > 15:
            im.paste("#ffd84d", (100, 400, 100 + round(900 * min(1, (n - 15) / 19)), 480))
        im.save(tmp_path / "telas" / "p" / f"{n:04d}.jpg")
    (tmp_path / "telas" / "p" / "ficha.json").write_text('{"trecho": "a frase grifada"}', encoding="utf-8")
    Image.new("RGB", (1080, 1920), "#ff0000").save(tmp_path / "antes.jpg")
    return lambda tam=(540, 960): animacao.Palco(tam, "grafite_azul", pasta=tmp_path)


TELA = direcao.completar({"tipo": "tela", "texto": "p", "unidade": "AutoPapo"})
grifo = lambda q: int(((q[..., 0] > 230) & (q[..., 1] > 190) & (q[..., 2] < 120)).any(axis=0).sum())


def test_grifo_anda_com_a_fala_e_a_janela_cresce(palco):
    p = palco()
    a, b, c = (p.desenhar(TELA, t, 5, t)[..., :3].astype(int).copy() for t in (2, 3, 4.6))
    assert 0 < grifo(a) < grifo(b) - 40 < grifo(c) - 40  # aos 3 s ainda está andando, e antes ele já tinha acabado aos 2,3
    larga = lambda q: int((q[500].min(axis=1) > 240).sum())
    assert larga(c) > larga(a) and larga(c) < 540


def test_gravacao_sem_grifo_passa_no_tempo_dela(palco, tmp_path):
    a = grifo(palco().desenhar(TELA, 2, 5, 2))
    for ficha in ('{"trecho": ""}', None):
        arq = tmp_path / "telas" / "p" / "ficha.json"
        arq.write_text(ficha, encoding="utf-8") if ficha else arq.unlink()
        assert grifo(palco().desenhar(TELA, 2, 5, 2)) > 1.5 * a  # quadro 30, e não o 20: rolagem e vídeo de tela não entram em câmera lenta


def test_fundo_da_pagina_e_a_cena_anterior_quando_ela_vem(palco, tmp_path):
    p = palco()
    sem = p.desenhar(TELA, 1, 4, 1)[930, 270, :3].astype(int).copy()
    p.fundo_img = str(tmp_path / "antes.jpg")
    com = p.desenhar(TELA, 1, 4, 1)[930, 270, :3].astype(int).copy()
    p.fundo_img = str(tmp_path / "nao-existe.jpg")
    assert com[0] > 80 and com[0] > 4 * com[2] and sem[2] > sem[0] and (p.desenhar(TELA, 1, 4, 1)[930, 270, :3] == sem).all()
    assert com[0] < 140  # escuro, para a página aparecer


def test_titulo_da_pagina_nao_encosta_na_janela_nem_na_legenda(palco):
    for titulo in ("A família não sabe", "Pegaram bolinhas 12% mais rápido na água"):
        p, v = palco((1080, 1920)), {**TELA, "titulo": titulo}
        sem, com = (p.desenhar(x, 3.9, 4, 3.9)[..., :3].astype(int).copy() for x in ({**v, "titulo": " "}, v))
        linhas = np.flatnonzero((abs(com - sem).max(axis=2) > 60).any(axis=1))
        janela = np.flatnonzero((com[:, 540] > 240).all(axis=1) & (com[:, 200] > 240).all(axis=1))
        assert linhas[0] > 120 and linhas[-1] < janela[0] - 60 and janela[-1] < 1400
    for titulo in ("", "A família não sabe"):  # com foco a janela é mais alta, e mesmo assim para antes da legenda
        q = palco((1080, 1920)).desenhar({**TELA, "titulo": titulo, "foco": [0, 0, .6, .6]}, 3.9, 4, 3.9)[..., :3]
        assert 1200 < np.flatnonzero((q[:, 900] > 240).all(axis=1))[-1] < 1390


# ---- selo, palavra grande e foto ----

def _escritos(p, *a, **k):
    s, escrita = [], p.escrita
    p.escrita = lambda t, *x, **y: (s.append(t), escrita(t, *x, **y))[1]
    p.desenhar(*a, **k)
    p.escrita = escrita
    return s


def test_selo_do_short_diz_o_que_e_e_deixa_a_abertura_limpa():
    p, v = animacao.Palco((540, 960), "grafite_azul"), direcao.completar({"tipo": "3d", "broll": "3d:chamine"})
    assert _escritos(p, v, 1, 3, 1, "CBS News", limpo=True, palavra="FONTE")[:2] == ["FONTE", "CBS News"]
    assert _escritos(p, v, 1, 3, 1, "CBS News", primeira=True, limpo=True) == []
    assert _escritos(p, {**v, "emenda": True}, 2.9, 3, 1, "CBS News", limpo=True) == []
    assert _escritos(p, v, 1, 3, 1, "Foto: FBI", limpo=True)[:2] == ["FOTO", "FBI"]
    largura = lambda aberto: int(p.desenhar(v, .12, 3, 0, "CBS News", limpo=True, aberto=aberto)[..., 3].any(axis=0).sum())
    assert largura(True) > 2 * largura(False)  # já aberto na cena anterior: não se escreve de novo
    linhas = np.flatnonzero(p.desenhar(v, 2, 3, 0, "CBS News", limpo=True)[..., 3].any(axis=1))
    assert abs(linhas[-1] / 960 - .71) < .01  # acima da legenda, que subiu


def test_selo_do_video_deitado_aceita_fonte():
    p, v = animacao.Palco((960, 540), "grafite_azul"), direcao.completar({"tipo": "foto", "broll": "animação:retro"})
    assert [_escritos(p, v, 1, 3, 1, "Take-Two, 10-K", palavra=x)[0] for x in ("FONTE", "FOTO", "")] == ["FONTE", "FOTO", "PROVA"]


def test_palavra_grande_tem_contorno_so_no_short():
    for tam, tem in (((540, 960), True), ((960, 540), False)):
        p = animacao.Palco(tam, "grafite_azul")
        p.c.clear(animacao.cor(animacao.AMARELO))
        p.chamada("PNEU", tam[0] / 2, 300, 120, animacao.AMARELO, 1, "c")
        assert bool((p.quadro[..., :3].max(axis=2) < 40).sum() > 300) == tem


def test_foto_do_short_ja_arranca_andando(tmp_path):
    Image.fromarray(np.random.default_rng(1).integers(0, 255, (60, 40, 3), dtype=np.uint8)).resize((1200, 1800)).save(tmp_path / "f.png")
    anda = {}
    for tam in ((540, 960), (960, 540)):
        p = animacao.Palco(tam, "grafite_azul", foto=str(tmp_path / "f.png"))
        v = direcao.completar({"tipo": "foto", "broll": "x"})
        a, b = (p.desenhar(v, t, 4, t)[..., :3].astype(int).copy() for t in (0, .2))
        anda[tam] = abs(a - b).mean()
    assert anda[540, 960] > 2 * anda[960, 540]


def test_foto_deitada_enche_mais_so_na_cena_que_pede(tmp_path):
    im = Image.new("RGB", (800, 544), "#3070c0")
    im.paste("#ff0000", (0, 0, 24, 544))
    im.save(tmp_path / "c.png")
    alta = lambda e: int((np.asarray(animacao._cobrir(str(tmp_path / "c.png"), 1080, 1920, 0, .5, e)).astype(int)[:, 621, 2] > 185).sum())
    assert alta(.55) > 1.2 * alta(0)


# ---- 3D ----

def test_grao_do_3d_sorteia_de_novo_em_vez_de_escorregar():
    conta = re.search(r"c\+=\((fract\(.+?43758\.5453\))-\.5\)", (cena3d.PASTA / "palco.js").read_text(encoding="utf-8"))[1]
    conta = re.sub(r"\$\{p\.[wh]\}\.", "96.", conta)  # a mesma conta do shader, feita no numpy
    q = np.stack(np.meshgrid(*[(np.arange(96) + .5) / 96] * 2), axis=-1)
    nomes = {"fract": lambda x: x % 1, "sin": np.sin, "floor": np.floor, "dot": lambda a, b: (a * b).sum(-1), "vec2": lambda *a: np.array(a), "q": q}
    a, b = (eval(conta, {**nomes, "s": s}) for s in (7, 8))
    iguais = [abs(np.corrcoef(a[3:-3, 3:-3].ravel(), np.roll(b, (y, x), (0, 1))[3:-3, 3:-3].ravel())[0, 1]) for y in range(-2, 3) for x in range(-2, 3)]
    assert max(iguais) < .1 and .45 < a.mean() < .55


def test_3d_que_falha_no_meio_nao_deixa_ffmpeg_aberto(tmp_path, monkeypatch):
    from playwright import sync_api
    import base64
    import io
    jpg = io.BytesIO()
    Image.new("RGB", (64, 64)).save(jpg, "JPEG")

    class Pagina:
        def __init__(self): self.n = 0
        def evaluate(self, script, *a):
            self.n += "quadro(" in script
            if self.n > 3:
                raise sync_api.Error("o navegador caiu")
            return [base64.b64encode(jpg.getvalue()).decode(), []]  # o quadro e as placas dele
        def __getattr__(self, _): return lambda *a, **k: None

    nav = SimpleNamespace(new_page=lambda **k: Pagina(), close=lambda: None)
    monkeypatch.setattr(sync_api, "sync_playwright", lambda: nullcontext(SimpleNamespace(chromium=SimpleNamespace(launch=lambda **k: nav))))
    abertos, abre = [], subprocess.Popen
    monkeypatch.setattr(cena3d.subprocess, "Popen", lambda *a, **k: (abertos.append(abre(*a, **k)), abertos[-1])[1])
    with pytest.raises(ErroModulo, match="o navegador caiu"):
        cena3d.gravar("chamine", "boca", (64, 64), 10, 30, tmp_path / "x.mp4", {})
    vivos = [f.poll() is None for f in abertos]
    for f in abertos:  # se o teste falhar, não sobra processo
        f.kill()
    assert vivos == [False] * len(cena3d.MODOS)


def test_recorte_em_portugues_pula_o_erro_do_site_sem_virar_traducao(filma):
    """O AutoPapo escreve "aderência do adesivos" ao lado do trecho grifado: o recorte pula esse pedaço, e a descrição não pode dizer que traduzimos."""
    html = BRASIL.replace("Os fios não afetam a tração do pneu novo na rua.", "Os fios sobram do molde. Eles ajuda na saída do ares e não afetam a tração do pneu novo na rua.")
    partes = ["Os fios sobram do molde", "não afetam a tração do pneu"]
    ficha, visto, _ = filma(html, frase=partes[1], traducoes=[(x, x) for x in partes])
    assert ficha["traducao"] == "" and ficha["trecho"] == partes[1] and "Os fios sobram do molde … não afetam a tração do pneu …" in visto
    assert "ajuda" not in visto and "Por que o pneu novo tem pelinhos" in visto  # o título em português continua
    assert filma(INGLES, "en", frase="disappeared in 2008", segundos=1, traducoes=[("disappeared in 2008",) * 2])[0]["em_ingles_visivel"] is True  # recorte não esconde página em inglês
