"""Abertura, filtro de tema e 3D (PAUTA_DESEJO.md, ESTUDO_TOP50.md e INTRO_3D.md, 30/12/2026)."""
import copy
import subprocess
from pathlib import Path

import numpy as np
import pytest
import yaml

from src import animacao, cena3d, desejo, direcao, intro, padrao, registro
from src.core.erros import ErroModulo
from src.core.ff import ferramenta
from src.variacao import PALETAS

RAIZ = Path(__file__).resolve().parents[1]
CENAS = [("Por que a janela do avião tem um furo?", dict(tipo="3d", broll="3d:janela_aviao", acao="furo", texto="Um furo?")),
         ("Não é defeito: a janela já sai assim de fábrica.", dict(tipo="foto", broll="livre:janela_real@1")),
         ("Ela tem três camadas, e o furo fica na do meio.", dict(tipo="3d", broll="3d:janela_aviao", acao="camadas"))]


def peca(**muda):
    s = dict(titulo="Por que a janela do avião tem um furo?", gancho=CENAS[0][0], narracao=" ".join(f for f, _ in CENAS[1:]), fatos=[],
             desejo={"motivo": "segredo", "para": "Eu já vi esse furo e nunca soube o motivo."},
             visuais=[{**direcao.VAZIO, **v, "trecho": " ".join(f.replace(":", "").replace(",", "").split()[:4])} for f, v in CENAS])
    return {"blocos": [], "gancho": "", "cta": "", "shorts": [{**s, **muda}]}


def test_abertura_boa_passa():
    r = peca()
    assert intro.texto(r) + intro.imagem(r) + desejo.pecas(r) + direcao.conferir(r) + direcao.realidade(r, .6) == []


@pytest.mark.parametrize("muda,motivo", [
    (dict(gancho="O Banco Central publicou os números do mês."), "não abre nada"),
    (dict(gancho="Você sabia que a janela do avião tem um furo?"), "não seguram"),
    (dict(gancho="Segundo a pesquisa, por que a janela tem um furo?"), "contexto na gancho"),
    (dict(narracao="A janela tem três camadas. O furo fica na do meio."), "falta a virada"),
    (dict(gancho="Por que a janela do avião que leva você e a sua família para as férias tem sempre um furo?"), "palavras")])
def test_abertura_ruim_reprova(muda, motivo):
    assert motivo in " ".join(intro.texto(peca(**muda)))


def test_short_nao_abre_com_pagina_nem_sem_palavra_na_tela():
    r = peca()
    r["shorts"][0]["visuais"][0].update(tipo="tela", texto="g1", broll="", acao="")
    assert "nunca página" in " ".join(intro.imagem(r))
    r = peca()
    r["shorts"][0]["visuais"][0]["texto"] = ""
    assert "sem som" in " ".join(intro.imagem(r))


def test_tempos_da_voz_e_do_corte():
    voz = lambda a, b, c: [{"frases": [{"ini": a, "fim": b, "texto": "Por que tem um furo?"}, {"ini": b, "fim": c, "texto": "Não é defeito."}]}]
    assert intro.tempos([{"cortes": [0, 2.1]}], voz(0, 1.9, 5)) == []
    erros = " ".join(intro.tempos([{"cortes": [0, 6]}], voz(.9, 4.5, 12)))
    assert all(x in erros for x in ("a voz começa", "a promessa termina", "a virada", "primeiro corte"))


def test_primeiro_segundo_parado_reprova(tmp_path):
    for nome, fonte in (("parado", "color=c=gray:s=180x320:r=30:d=1.2"), ("vivo", "testsrc2=s=180x320:r=30:d=1.2")):
        subprocess.run([ferramenta("ffmpeg"), "-v", "error", "-y", "-f", "lavfi", "-i", fonte, "-pix_fmt", "yuv420p", str(tmp_path / f"{nome}.mp4")], check=True)
    assert intro.parado([("a", intro.movimento(tmp_path / "parado.mp4"))]) and not intro.parado([("b", intro.movimento(tmp_path / "vivo.mp4"))])


def test_3d_so_com_objeto_e_plano_que_existem_e_com_prova_real():
    r = peca()
    r["shorts"][0]["visuais"][0]["acao"] = "explodir"
    assert "não tem o plano" in " ".join(direcao.conferir(r))
    r["shorts"][0]["visuais"][0].update(acao="furo", broll="3d:submarino")
    assert "não existe na biblioteca" in " ".join(direcao.conferir(r))
    r = peca()
    r["shorts"][0]["visuais"][1].update(tipo="3d", broll="3d:janela_aviao", acao="volta")
    assert "mostra o real" in " ".join(direcao.realidade(r, .6))


@pytest.mark.parametrize("titulo,gancho,motivo,falha", [
    ("Salário mínimo muda em janeiro", "O que muda no salário mínimo?", "historia", "utilidade pública"),
    ("Qual a sua cor preferida?", "Qual a sua cor preferida?", "segredo", "pergunta boba"),
    ("O dinheiro do Banco Central", "O dinheiro sumiu.", "numero", "não há número grande"),
    ("A Terra para de girar", "A Terra para de girar.", "e_se", "interrogação")])
def test_tema_sem_desejo_reprova(titulo, gancho, motivo, falha):
    assert falha in " ".join(desejo.conferir(titulo, gancho, {"motivo": motivo, "para": "uma frase com mais de cinco palavras"}))
    assert desejo.conferir(titulo, gancho, None)


def test_fila_do_repositorio_passa_no_filtro_e_respeita_o_limite_de_dinheiro():
    itens = yaml.safe_load((RAIZ / "fila_shorts.yaml").read_text(encoding="utf-8"))["itens"]
    assert desejo.fila(itens) == []
    assert intro.texto({"shorts": [{"gancho": i["gancho"], "narracao": i["virada"]} for i in itens]}) == []
    x = copy.deepcopy(itens[:3])
    for i in x:
        i["dinheiro"] = True
    assert "o limite é 1" in " ".join(desejo.fila(x))
    assert "duas fontes" in " ".join(desejo.fila([{**itens[0], "fontes": itens[0]["fontes"][:1]}]))


def test_3d_grava_em_movimento_e_com_a_mesma_cor_das_outras_cenas(tmp_path):
    tam, cor = (270, 480), []
    cena3d.gravar("janela_aviao", "furo", tam, 12, 30, tmp_path / "t.mp4", PALETAS["cobalto_ambar"])
    base = dict(tam=tam, paleta="cobalto_ambar", logos={}, pasta=str(tmp_path), fps=30, quadros=12, ini=0, estilo="", origem="", capitulo="", primeira=False)
    v = direcao.completar(peca()["shorts"][0]["visuais"][0])
    animacao.gravar({**base, "visual": v, "video": str(tmp_path / "t.mp4"), "saida": str(tmp_path / "a.mp4")})
    animacao.gravar({**base, "visual": {**direcao.VAZIO, "tipo": "documento", "titulo": "Carta", "texto": "Um texto"}, "saida": str(tmp_path / "b.mp4")})
    for n in "ab":
        cor.append(subprocess.run([ferramenta("ffprobe"), "-v", "error", "-select_streams", "v", "-show_entries", "stream=pix_fmt,color_range,color_space,color_transfer,color_primaries,chroma_location",
                                   "-of", "csv=p=0", str(tmp_path / f"{n}.mp4")], capture_output=True, text=True).stdout.strip())
    assert cor[0] == cor[1] and "bt709" in cor[0] and "tv" in cor[0]
    assert intro.movimento(tmp_path / "a.mp4", .4, 10) > intro.MUDOU


def test_registro_mede_a_abertura():
    class An:
        def reports(self): return self
        def query(self, **k):
            self.k = k
            return self
        def execute(self):
            return {"rows": [[200, 80]] if "engagedViews" in self.k["metrics"] else [[i / 100, 1 - i / 200] for i in range(1, 101)]}
    assert registro.abertura(An(), {"id": "x", "formato": "Short", "duracao_s": 30}, "2026-12-30") == {"ficou": 40.0, "na_abertura": 95.5, "na_virada": 90.5}  # contra o primeiro ponto da curva


BASE = [("Por que a janela do avião tem um furo?", dict(tipo="3d", broll="3d:janela_aviao", acao="furo", texto="Um furo?")),
        ("Não é defeito: a janela já sai assim de fábrica.", dict(tipo="foto", broll="livre:janela_real@1")),
        ("Ela tem três camadas, e o furo fica na do meio, bem pequeno, perto da borda de baixo.", dict(tipo="3d", broll="3d:janela_aviao", acao="camadas")),
        ("Lá em cima, a camada de fora segura sozinha toda a pressão da cabine durante o voo.", dict(tipo="3d", broll="3d:janela_aviao", acao="pressao")),
        ("Se ela quebrar, a do meio assume o lugar como reserva.", dict(tipo="tela", broll="", texto="reserva")),
        ("Agora você já sabe por que a janela tem um furo.", dict(tipo="3d", broll="3d:janela_aviao", acao="volta"))]


def aprovada():
    return {"shorts": [dict(gancho=BASE[0][0], narracao=" ".join(f for f, _ in BASE[1:]), visuais=[{**direcao.VAZIO, **v} for _, v in BASE])]}


def montada(cortes=(0, 2, 5, 9, 14, 18), total=21, virada=5):
    return [{"cortes": list(cortes), "duracao": total}], [{"frases": [{"ini": 0, "fim": 2}, {"ini": 2.3, "fim": virada}]}]


def test_peca_na_forma_aprovada_passa():
    r = aprovada()
    assert padrao.roteiro(r) == [] and padrao.pronto(r, *montada()) == []


@pytest.mark.parametrize("muda,falha", [
    (lambda s: s.update(gancho="Por que a janela do avião que leva você tem um furo?"), "gancho com 12"),
    (lambda s: s.update(gancho="A janela do avião custa 12 mil reais."), "não deixa curiosidade"),
    (lambda s: s.update(narracao=s["narracao"].replace("Não é defeito: a janela", "A janela")), "a virada vem logo"),
    (lambda s: s.update(narracao=s["narracao"].replace("por que a janela tem um furo", "tudo")), "não volta ao gancho"),
    (lambda s: s.update(narracao="Não é defeito. A janela tem um furo."), "palavras de fala"),
    (lambda s: s["visuais"][0].update(tipo="foto"), "abre com 'foto'"),
    (lambda s: s["visuais"][0].update(texto="Por que tem um furo?"), "de 1 a 3 palavras"),
    (lambda s: s["visuais"][-1].update(broll="3d:bilhao"), "volta ao mesmo objeto"),
    (lambda s: s["visuais"][3].update(acao="camadas"), "plano 3D repetido"),
    (lambda s: s["visuais"][4].update(tipo="foto"), "falta a página real")])
def test_fora_da_forma_aprovada_reprova(muda, falha):
    r = aprovada()
    muda(r["shorts"][0])
    assert falha in " ".join(padrao.roteiro(r))


@pytest.mark.parametrize("medida,falha", [
    (dict(total=40), "40 s"), (dict(virada=8), "a virada precisa"), (dict(cortes=(0, 2, 5, 12, 14, 18)), "cena de 7.0 s"),
    (dict(cortes=(0, 1, 6, 8, 10, 16)), "do vídeo em 3D"), (dict(cortes=(0, 2)), "2 cortes para 6 cenas")])
def test_video_montado_fora_da_forma_reprova(medida, falha):
    assert falha in " ".join(padrao.pronto(aprovada(), *montada(**medida)))


def test_ganchos_da_fila_cabem_no_padrao():
    itens = yaml.safe_load((RAIZ / "fila_shorts.yaml").read_text(encoding="utf-8"))["itens"]
    r = {"shorts": [{"gancho": i["gancho"], "narracao": i["virada"], "visuais": []} for i in itens]}
    assert [x for x in padrao.roteiro(r) if "gancho com" in x or "curiosidade" in x or "a virada" in x] == []


def test_placa_do_3d_nao_encosta_no_selo_no_titulo_nem_na_borda(tmp_path):
    """Em 01/01/2027 quatro dos seis Shorts prontos tinham placa encostada no selo da fonte ou em cima do título da emenda, e nenhuma trava via."""
    tam = (1080, 1920)
    diz = lambda caixa, t=1.0, **k: " ".join(cena3d.esbarros([(t, ["vapor", *caixa])], tam, **k))
    assert diz((300, 300, 700, 400), selo=1305, titulo=(3.5, 384)) == ""          # antes de o título voltar, o alto é da placa
    assert "encosta no selo" in diz((300, 1210, 700, 1302), selo=1305)
    assert "encosta" not in diz((300, 1210, 700, 1302))                            # sem selo na cena, o lugar é livre
    assert "cobre o título" in diz((300, 300, 700, 400), t=3.6, titulo=(3.5, 384))
    assert "sai pela borda" in diz((-4, 500, 300, 600)) and "sai pela borda" in diz((800, 500, 1090, 600))
    assert "sai pela borda" in diz((300, -6, 700, 90)) and "sai pela borda" in diz((300, 1850, 700, 1924))  # no alto e embaixo também
    assert diz((0, 0, 1080, 1920)) == ""
    with pytest.raises(ErroModulo, match="para_brisa/solta.*encosta no selo"):     # a caixa vem mesmo do desenho: com o selo posto no alto, a placa bate nele
        cena3d.gravar("para_brisa", "solta", (270, 480), 60, 30, tmp_path / "t.mp4", PALETAS["cobalto_ambar"], passo=6, ditas=[("sem", .2), ("borda", .5)], selo=60)


@pytest.mark.parametrize("tam", [(1080, 1920), (1080, 900), (1920, 1080)])
def test_medida_do_selo_e_do_titulo_bate_com_o_desenho(tam):
    """A trava do 3D usa esta conta; aqui ela é comparada com os pixels desenhados, no Short em pé, no Short com produto e no vídeo deitado."""
    curta, longa = "NSC", "Administração Federal de Aviação dos Estados Unidos; " * 3
    def linhas(desenha):
        p = animacao.Palco(tam, "cobalto_ambar")
        desenha(p)
        return np.flatnonzero((p.quadro[..., 3] > 200).any(axis=1))  # a sombra atrás das letras é mais fraca
    topo = {o: animacao.topo_do_selo(tam, o, "FONTE") for o in (curta, longa)}
    for o, y in topo.items():
        assert abs(linhas(lambda p: p.selo(o, 2, "FONTE"))[0] - y) <= 1
    assert topo[curta] - topo[longa] > 30 * min(tam) / 1080 and animacao.topo_do_selo(tam) == topo[curta]  # duas linhas: começa mais alto
    for v in (dict(texto="Um furo?"), dict(titulo="Por que a janela tem isso"), dict(texto="Um furo?", titulo="Por que a janela tem isso")):
        v, fim = {**direcao.VAZIO, "tipo": "3d", "no_alto": True, **v}, animacao.fim_do_titulo(tam, {**direcao.VAZIO, **v})
        assert fim - .03 * tam[1] < linhas(lambda p: p.foto_(v, 1, 3))[-1] <= fim
