"""Visual novo, de 29/12/2026: prova na tela, nada parado, foto só quando a voz fala dela."""
import json
from datetime import datetime, timezone
from types import SimpleNamespace

import numpy as np
import pytest

from src import animacao, criacao, direcao, gates, marca
from src.agents import a08_editor, a09_publicador
from src.core import ff, fotos, gravador, livres
from src.core.erros import ErroModulo


def _peca(*cenas, fala):
    return {"gancho": "", "cta": "", "blocos": [{"narracao": fala, "visuais": [direcao.completar(c) for c in cenas]}], "shorts": []}


def test_foto_parecida_nao_entra_nem_de_fundo():
    """Pedido do Matheus, 29/12/2026: "ele incluiu foto de um PS4 enquanto falava de um jogo"."""
    fala = "O jogo novo vendeu muito em um dia. A Rockstar fica no centro de Nova York mesmo. O PlayStation 5 custa caro hoje."
    r = lambda broll, trecho, tipo="foto": _peca({"tipo": "tela", "texto": "x", "trecho": "O jogo novo vendeu"} if trecho[:6] != "O jogo" else {"tipo": tipo, "broll": broll, "trecho": trecho},
                                                 *([{"tipo": tipo, "broll": broll, "trecho": trecho}] if trecho[:6] != "O jogo" else []), fala=fala)
    nomes = {"rockstar": "rockstar"}
    for broll in ("PlayStation 4", "game controller", "crowd"):
        assert "não é do assunto" in direcao.relevancia(r(broll, "O jogo novo vendeu"), nomes)[0]
    assert direcao.relevancia(r("game controller", "O jogo novo vendeu", "numero"), nomes)  # fundo atrás de número
    assert direcao.relevancia(r("animação:sol|game controller", "O jogo novo vendeu"), nomes)  # foto reserva da animação
    assert direcao.relevancia(r("Rockstar", "A Rockstar fica no"), nomes) == []
    assert direcao.relevancia(r("PlayStation 5", "O PlayStation 5 custa"), nomes) == []
    assert direcao.relevancia(r("PlayStation 4", "O PlayStation 5 custa"), nomes)


def test_pagina_e_video_livre_provam_o_que_a_voz_diz():
    fala = "A empresa teve prejuízo de 10 bilhões. As máquinas gastam muita energia aqui."
    r = _peca({"tipo": "tela", "texto": "p", "trecho": "A empresa teve prejuízo"}, {"tipo": "foto", "broll": "livre:sala@2", "trecho": "As máquinas gastam muita"}, fala=fala)
    assert direcao.relevancia(r, {}, {"sala": {"fala": "maquina"}}, {"p": 'página: "perdeu US$ 10 bilhões no ano"'}) == []
    ruim = direcao.relevancia(r, {}, {"sala": {"fala": "praia"}}, {"p": 'página: "abre loja na Bahia"'})
    assert len(ruim) == 2 and "prova" in ruim[0] and "não mostra" in ruim[1]


def test_foto_que_ninguem_olhou_nao_entra(monkeypatch):
    lista = [{"titulo": "Nvidia.jpg", "url": "u", "autor": "a", "licenca": "CC0"}]
    monkeypatch.setattr(fotos, "candidatas", lambda c, t: lista)
    monkeypatch.setattr(fotos, "_arquivo", lambda c, f: "x.jpg")
    with pytest.raises(ErroModulo, match="ninguém olhou"):
        fotos.buscar(None, "Nvidia")
    lista[0]["escolhida"] = True
    assert fotos.buscar(None, "Nvidia")["arquivo"] == "x.jpg"


def test_item_aparece_na_palavra_que_o_nomeia():
    voz = {"duracao": 10.0, "frases": [{"bloco": 0, "ini": 0.0, "fim": 10.0, "texto": "Quem paga a conta primeiro sao os assinantes e depois entram os investidores."}]}
    v = direcao.completar({"tipo": "cena", "acao": "lista", "icones": ["bank"], "rotulos": ["Assinantes", "Investidores", "Outros"], "trecho": "Quem paga a conta"})
    c = a08_editor.planejar([{"visuais": [v]}], voz, 30)[0]["visual"]["horas"]
    assert 3 < c[0] < c[1] < 9 and c[2] is None
    p = animacao.Palco((960, 540), "grafite_azul")
    p.horas = c
    q = p.etapas(3, 10)
    assert q[0] <= 1.2 and q[1] == pytest.approx(min(c[1], 8.8)) and q == sorted(q)


def _roteiro_bom():
    fala = ["A conta do banco perdeu 10 milhões de reais em um dia. Quem paga?", "Os clientes pagam a tarifa. Ela custa 30 reais.", "Só que a tarifa caiu para 12 reais em maio.", "O banco pagou a conta com o caixa."]
    return {"formato": "conta", "historia": {"termos": ["banco"]}, "gancho": "O banco perdeu 10 milhões em um dia.", "cta": "",
            "embalagem": {"titulo": "Como o banco perdeu 10 milhões", "capa": "10 milhões", "promessa": "entender quem paga", "desejo": {"motivo": "numero", "para": "quero saber quem paga essa conta"}, "demanda": [{"url": "https://y", "views": 90000, "media_canal": 20000}]},
            "blocos": [{"narracao": f, "visuais": []} for f in fala], "shorts": [{"titulo": "O banco perdeu 10 milhões", "desejo": {"motivo": "numero", "para": "quero saber quem ficou com isso"}, "gancho": "O banco perdeu 10 milhões.", "narracao": "Só que foi em um dia. Se inscreva: o próximo mostra quem ficou com esses 10 milhões.", "visuais": []}]}


def test_criacao_cobra_embalagem_gancho_virada_numero_e_volta():
    formatos = {"conta": {}}
    assert criacao.conferir(_roteiro_bom(), formatos) == []
    def ruim(muda):
        r = _roteiro_bom()
        muda(r)
        return " ".join(criacao.conferir(r, formatos))
    assert "formato da casa" in ruim(lambda r: r.update(formato=""))
    assert "antes do roteiro" in ruim(lambda r: r.update(embalagem={}))
    assert "não provou demanda" in ruim(lambda r: r["embalagem"].update(demanda=[{"url": "https://y", "views": 460, "media_canal": 258}]))
    assert "não confirmam" in ruim(lambda r: r["embalagem"].update(titulo="O segredo do foguete", capa="foguete"))
    assert "saudação" in ruim(lambda r: r.update(gancho="Olá, pessoal, o banco perdeu 10 milhões."))
    assert "virada" in ruim(lambda r: r["blocos"][2].update(narracao="A tarifa caiu para 12 reais em maio."))
    assert "vaga" in ruim(lambda r: r["blocos"][1].update(narracao="Muitas pessoas pagam a tarifa."))
    assert "não chama a primeira" in ruim(lambda r: r["shorts"][0].update(narracao="Foi em um dia. Se inscreva: amanhã tem outro caso."))


def test_numero_e_item_na_tela_sao_os_falados():
    fala = "A empresa perdeu 30 milhões ontem. Os assinantes e os investidores pagam."
    r = _peca({"tipo": "numero", "texto": "R$ 30 milhões", "trecho": "A empresa perdeu 30"}, {"tipo": "cena", "acao": "lista", "icones": ["bank"], "rotulos": ["Assinantes", "Investidores"], "trecho": "Os assinantes e os"}, fala=fala)
    assert criacao.sincronia(r) == []
    r["blocos"][0]["visuais"][0]["texto"], r["blocos"][0]["visuais"][1]["rotulos"] = "R$ 45 milhões", ["Governo", "Bancos"]
    assert len(criacao.sincronia(r)) == 2


def test_lote_novo_so_depois_de_ler_o_anterior(ctx):
    agora_ = datetime(2026, 12, 29, tzinfo=timezone.utc)
    ctx.db.salvar_video("a", titulo="Velho", youtube_id="y", publicado="2026-12-24T00:00:00+00:00", status="enviado")
    registro_ = lambda dia: (ctx.raiz / "REGISTRO_PECAS.json").write_text(json.dumps({"gerado": f"{dia}/12/2026, 20h00", "pecas": []}), encoding="utf-8")
    with pytest.raises(ErroModulo, match="registro"):  # sem registro, os Shorts nunca foram lidos
        a09_publicador.leitura(ctx, agora_)
    registro_("28")
    with pytest.raises(ErroModulo, match="sem métrica"):
        a09_publicador.leitura(ctx, agora_)
    ctx.db.exe("INSERT INTO metricas VALUES('a','72h','x',10,1,30,NULL)")
    a09_publicador.leitura(ctx, agora_)
    registro_("25")
    with pytest.raises(ErroModulo, match="48 horas"):
        a09_publicador.leitura(ctx, agora_)


def test_video_livre_exige_ficha_e_licenca_comercial(tmp_path):
    pasta, ctx = tmp_path / "data" / "livres", SimpleNamespace(raiz=tmp_path)
    pasta.mkdir(parents=True)
    (pasta / "sala.mp4").write_bytes(b"x")
    ficha = {"obra": "Tour", "autor": "Fulano", "licenca": "CC BY 3.0", "url": "https://exemplo", "legenda": "centro de dados nos EUA"}
    grava = lambda f: (pasta / "fichas.json").write_text(json.dumps({"sala": f}), encoding="utf-8")
    grava(ficha)
    assert livres.buscar(ctx, "sala@2.5")["desde"] == 2.5
    for ruim in ({**ficha, "licenca": "CC BY-NC 4.0"}, {**ficha, "autor": ""}):
        grava(ruim)
        with pytest.raises(ErroModulo):
            livres.buscar(ctx, "sala")


def test_desenho_a_traco_aparece_aos_poucos():
    v = direcao.completar({"tipo": "cena", "acao": "desenha", "titulo": "Caminho", "icones": ["pessoa", "servidor", "nao-existe"], "rotulos": ["Pergunta", "Máquina"]})
    assert v["icones"] == ["pessoa", "servidor"]
    claros = []
    for t in (0, .4, 3.5):
        p = animacao.Palco((960, 540), "grafite_azul")
        claros.append(int((p.desenhar(v, t, 4, 0)[120:330, :, :3].min(axis=2) > 200).sum()))
    assert claros[0] < claros[1] < claros[2]
    for d in animacao.TRACOS.values():
        assert not animacao._traco_svg(d).isEmpty()


AVISOS = ("Tela do site tal, tradução nossa", "destaque nosso", "imagem meramente ilustrativa", "Atenção: esta cena está em inglês", "o vídeo não tem relação com o texto", "Dados fictícios",
          "Tradução livre", "Foto ilustrativa", "esta cena não representa o fato", "sem relação com o vídeo", "legenda traduzida", "imagem para fins didáticos", "as imagens a seguir são de outro lugar")


@pytest.mark.parametrize("aviso", AVISOS)
def test_aviso_de_bastidor_nao_acompanha_o_video(aviso):
    """Pedido do Matheus, 29/12/2026: frase avisando que a cena está em inglês "não deve acompanhar o vídeo"."""
    fala = "A OpenAI faturou 10 bilhões de dólares em três meses."
    assert direcao.avisos(_peca({"tipo": "tela", "texto": "p", "unidade": "CNN Brasil, 04/08/2026", "trecho": "A OpenAI faturou"}, fala=fala)) == []
    for campo in ("unidade", "titulo"):
        assert "bastidor" in direcao.avisos(_peca({"tipo": "documento", "texto": "x", campo: aviso, "trecho": "A OpenAI faturou"}, fala=fala))[0]
    assert direcao.avisos(_peca({"tipo": "tela", "texto": "p", "trecho": "A OpenAI faturou"}, fala=f"{fala} {aviso}."))
    assert direcao.avisos(_peca(fala="O curso de inglês da empresa custa 30 reais. A OpenAI publicou um vídeo novo.")) == []


CENTRADAS = {
    "barras_h": {"tipo": "barras_h", "rotulos": ["Um", "Dois"], "series": [{"nome": "", "valores": [9, 4]}]},
    "linha_tempo": {"tipo": "linha_tempo", "icones": ["calendar"], "rotulos": ["2024", "2026"], "eventos": ["Começo", "Final"]},
    "desenha": {"tipo": "cena", "acao": "desenha", "icones": ["predio", "dinheiro"], "rotulos": ["Banco", "Conta"]},
    "fluxo": {"tipo": "cena", "acao": "fluxo", "icones": ["bank", "bank"], "rotulos": ["Banco", "Conta"]},
    "lista": {"tipo": "cena", "acao": "lista", "icones": ["bank"], "rotulos": ["Banco", "Conta"]},
    "comparacao": {"tipo": "cena", "acao": "comparacao", "icones": ["bank", "bank"], "rotulos": ["Banco", "Conta"]},
    "numero": {"tipo": "numero", "texto": "R$ 30 milhões", "titulo": "em um dia"},
    "parte": {"tipo": "numero", "texto": "46%", "titulo": "do mercado"},
    "grade": {"tipo": "grade", "unidade": "milhões", "icones": ["bank"], "rotulos": ["Pagam", "usam"], "series": [{"nome": "", "valores": [10, 20]}]},
    "documento": {"tipo": "documento", "titulo": "Nota de abril", "texto": "Uma frase curta que ocupa a folha inteira do documento agora."},
}


@pytest.mark.parametrize("tam", [(640, 360), (324, 576)])
@pytest.mark.parametrize("nome", CENTRADAS)
def test_tudo_centralizado(nome, tam):
    """Pedido do Matheus, 29/12/2026: "trabalhar sempre centralizado ao meio, frase, escrita, imagem"."""
    p = animacao.Palco(tam, "grafite_azul")
    v = direcao.completar(CENTRADAS[nome])
    fundo = p.desenhar(v, -animacao.ADIANTE, 7, 5).copy().astype(int)  # a mesma cena antes de qualquer desenho: sobra só o fundo
    quadro = p.desenhar(v, 5, 7, 5, "CNN Brasil, 04/08/2026", "O capítulo").astype(int)
    mudou = np.flatnonzero((abs(quadro - fundo).max(axis=2) > (90 if nome == "lista" else 45)).any(axis=0))
    # na lista, a faixa de vidro clareia mais de um lado que do outro: ali se mede só o ícone, o texto e o selo
    assert abs((mudou[0] + mudou[-1]) / 2 - tam[0] / 2) < tam[0] * .035, (mudou[0], mudou[-1])


def test_nenhum_corte_abre_em_tela_vazia():
    p = animacao.Palco((960, 540), "grafite_azul")
    vazio = p.desenhar(direcao.completar({"tipo": "cena", "acao": "destaque", "icones": ["bank"]}), -.4, 5, 0).copy().astype(int)
    v = direcao.completar({"tipo": "barras", "titulo": "A conta de três meses", "unidade": "US$ bilhões", "rotulos": ["Entrou", "Saiu"], "series": [{"nome": "", "valores": [10, 10.9]}]})
    assert (abs(p.desenhar(v, 0, 5, 0).astype(int) - vazio).max(axis=2) > 60).sum() > 800


def test_numero_nao_passa_por_valor_errado_no_comeco():
    escritos = []
    p = animacao.Palco((960, 540), "grafite_azul")
    chamada = p.chamada
    p.chamada = lambda s, *a, **k: (escritos.append(s), chamada(s, *a, **k))[1]
    v = direcao.completar({"tipo": "numero", "titulo": "de prejuízo", "texto": "US$ 10,9 bilhões"})
    for t in (0, .1, .5, 2):
        p.desenhar(v, t, 4, 0)
    assert all("US$ 1 " not in s and "US$ 0" not in s for s in escritos) and escritos[-1] == "US$ 10,9 bilhões"


def test_selo_diz_se_e_prova_ou_conta():
    for origem, palavra in (("Olhar Digital, 10/11/2026", "PROVA"), ("Conta do canal: 100 menos 8,5", "CONTA")):
        p, escritos = animacao.Palco((960, 540), "grafite_azul"), []
        p.escrita = lambda s, *a, **k: escritos.append(s)
        p.selo(origem, 2)
        assert escritos[0] == palavra


def test_musica_cala_antes_do_numero():
    cenas = [{"ini": i * 300, "quadros": 300, "visual": {"tipo": t, "acao": ""}} for i, t in enumerate(("tela", "numero", "numero", "foto", "numero"))]
    assert a08_editor._viradas(cenas, 30) == [10, 40]
    assert "between(t,9.30,10.00)" in a08_editor.silencio(cenas, 30)
    assert a08_editor.silencio([], 30) == "(1-min(1,0))" and a08_editor.tensao([], 30) == "0"


def test_imagem_congelada_reprova(tmp_path):
    ff.ffmpeg(["-f", "lavfi", "-i", "color=c=blue:s=320x180:d=5:r=10", tmp_path / "parado.mp4"])
    ff.ffmpeg(["-f", "lavfi", "-i", "testsrc=s=320x180:d=5:r=10", tmp_path / "vivo.mp4"])
    assert gates.estatico([("a.mp4", ff.congelados(tmp_path / "parado.mp4", 2))])
    assert not gates.estatico([("a.mp4", ff.congelados(tmp_path / "vivo.mp4", 2))])


def test_capa_nao_tampa_o_assunto(tmp_path):
    from PIL import Image
    Image.new("RGB", (1600, 1000), "#ff0000").save(tmp_path / "f.png")
    animacao.capa(tmp_path / "c.png", "grafite_azul", "por dia", "118 milhões", str(tmp_path / "f.png"))
    im = np.asarray(Image.open(tmp_path / "c.png").convert("RGB")).astype(int)
    assert im.shape == (720, 1280, 3) and (im[:300, :, 0] > 200).all() and (im[:300, :, 1] < 60).all()  # a foto fica inteira em cima do texto
    letra = np.flatnonzero((im[430:] > 150).all(axis=2).any(axis=0))
    assert abs((letra[0] + letra[-1]) / 2 - 640) < 12


def test_acento_da_linha_de_baixo_nao_encosta_na_de_cima_da_capa(tmp_path):
    """Em 01/01/2027 o circunflexo de "PRA QUÊ?" entrou no pé de "ENRUGA". Só a capa com acento embaixo muda de lugar."""
    from PIL import Image
    Image.new("RGB", (1080, 1920), (30, 60, 90)).save(tmp_path / "f.png")
    def linhas(cima, baixo):
        animacao.capa_vertical(tmp_path / "c.png", "ameixa_magenta", cima, baixo, str(tmp_path / "f.png"))
        q = np.asarray(Image.open(tmp_path / "c.png").convert("RGB")).astype(int)
        return np.flatnonzero((q.min(axis=2) > 230).any(axis=1)), np.flatnonzero(((q[..., 0] > 230) & (q[..., 1] > 190) & (q[..., 2] < 80)).any(axis=1))
    for par in (("Enruga", "pra quê?"), ("Força,", "programação"), ("Um furo", "à toa?")):
        branca, amarela = linhas(*par)
        assert amarela[0] - branca[-1] > 2 * 230 * .055 + 10 and branca[0] > 285, par  # sobram os dois contornos e uma folga
    (sem, _), (com, _), (cedilha, _) = linhas("Enruga", "que?"), linhas("Enruga", "quê?"), linhas("Enruga", "roça?")
    assert com[-1] < sem[-1] == cedilha[-1] == linhas("Só", "que?")[0][-1]  # cedilha e acento na linha de cima não mudam nada


def test_gravador_grifa_a_frase_e_recusa_frase_que_nao_existe(tmp_path):
    (tmp_path / "p.html").write_text("<title>Matéria</title><article><h1>Título</h1>" + "<p>linha qualquer</p>" * 40 + "<p>A receita foi de <b>10 bilhões</b> no trimestre.</p></article>", encoding="utf-8")
    url = (tmp_path / "p.html").as_uri()
    try:
        n = gravador.gravar(url, tmp_path / "q", "receita foi de 10 bilhões", 2)
    except Exception as e:  # noqa: BLE001
        if "Executable doesn't exist" in str(e) or "not found" in str(e):
            pytest.skip("sem o Chrome nesta máquina")
        raise
    from PIL import Image
    assert n == 2 * animacao.QPS_TELA == len(list((tmp_path / "q").glob("*.jpg")))  # a ficha.json fica ao lado dos quadros
    fim = np.asarray(Image.open(tmp_path / "q" / f"{n - 1:04d}.jpg").convert("RGB")).astype(int)
    assert ((fim[..., 0] > 230) & (fim[..., 1] > 190) & (fim[..., 2] < 120)).sum() > 500
    with pytest.raises(ErroModulo):
        gravador.gravar(url, tmp_path / "z", "frase inventada", 1)


# ---- Auditoria de furos de 29/12/2026: cada teste é uma burla que passava ----

def _entrada(ctx):
    for nome in ("longo.mp4", "thumbnail.png", "s1.mp4"):
        (ctx.pasta / nome).write_bytes(nome.encode())
    return {"metadados": {"titulo": "T", "descricao": "D", "tags": []}, "pauta": {"pilar": "F"}, "shorts": [{"arquivo": "s1.mp4", "titulo": "S"}]}


@pytest.mark.parametrize("escrito", ["traduzido do inglês", "Fonte em inglês", "Reprodução", "conteúdo simulado", "Imagem gerada por IA", "Imagem: sala de máquinas"])
def test_aviso_escrito_na_imagem_reprova_ate_quando_a_fala_podia_dizer(escrito):
    fala = "A OpenAI faturou 10 bilhões de dólares em três meses."
    assert direcao.avisos(_peca({"tipo": "documento", "texto": "x", "unidade": escrito, "trecho": "A OpenAI faturou"}, fala=fala))
    assert direcao.avisos(_peca({"tipo": "tela", "texto": "p", "unidade": "CNN Brasil, 04/08/2026, arte sobre a página", "trecho": "A OpenAI faturou"}, fala=fala))
    assert direcao.avisos(_peca(fala="A tradução automática ficou melhor, e um texto gerado por IA engana muita gente.")) == []


def test_script_da_sessao_nao_publica_sem_passar_nas_travas(ctx, monkeypatch):
    e = _entrada(ctx)
    monkeypatch.setattr(a09_publicador.youtube, "canal", lambda *a: pytest.fail("chegou ao YouTube"))
    with pytest.raises(ErroModulo, match="não passou pelas travas"):
        a09_publicador.executar(ctx, e)
    ctx.salvar("10_gates", {"relevancia": ["a foto 'PS4' não é do assunto"]})
    a09_publicador.selar(ctx, e)
    with pytest.raises(ErroModulo, match="PS4"):
        a09_publicador.executar(ctx, e)


@pytest.mark.parametrize("troca", ["longo.mp4", "thumbnail.png", "s1.mp4", "titulo", "short"])
def test_peca_trocada_depois_de_aprovada_nao_sobe(ctx, troca):
    e = _entrada(ctx)
    ctx.salvar("10_gates", {"fatos": []})
    a09_publicador.selar(ctx, e)
    a09_publicador.exigir_selo(ctx, e)
    if troca == "titulo":
        e["metadados"]["titulo"] = "Outro"
    elif troca == "short":
        e["shorts"][0]["titulo"] = "Outro"
    else:
        (ctx.pasta / troca).write_bytes(b"outro arquivo")
    with pytest.raises(ErroModulo, match="mudou depois"):
        a09_publicador.exigir_selo(ctx, e)


def test_pagina_sem_ficha_ou_de_outro_assunto_reprova():
    fala = "A OpenAI faturou 10 bilhões de dólares em três meses."
    r = _peca({"tipo": "tela", "texto": "p", "trecho": "A OpenAI faturou"}, fala=fala)
    assert "falta a ficha" in direcao.relevancia(r, {}, {}, {})[0]
    assert direcao.relevancia(r, {}, {}, {"p": "roteiro de viagem pela Europa"})
    assert direcao.relevancia(r, {}, {}, {"p": "balanço com a receita da OpenAI, 29/12/2026"}) == []


def test_pagina_repetida_e_fila_de_paginas_reprovam():
    fala = " ".join(f"Frase numero{n} aqui dita agora." for n in range(8))
    cenas = lambda nomes: [{"tipo": "tela", "texto": x, "trecho": f"Frase numero{n} aqui"} for n, x in enumerate(nomes)]
    assert any("aparece 3 vezes" in x for x in direcao.repeticao(_peca(*cenas("abacadef"), fala=fala)))
    assert any("duas vezes seguidas" in x for x in direcao.repeticao(_peca(*cenas("aabcdefg"), fala=fala)))
    assert any("páginas seguidas" in x for x in direcao.repeticao(_peca(*cenas("abcdefgh"), fala=fala)))
    boas = cenas("abcdefgh")
    boas[4] = {"tipo": "numero", "texto": "4", "trecho": boas[4]["trecho"]}
    assert direcao.repeticao(_peca(*boas, fala=fala)) == []
    curto = {"titulo": "t", "gancho": "", "narracao": fala, "visuais": [direcao.completar(c) for c in cenas("abacdefg")[:4]]}
    assert any("Short 1" in x for x in direcao.repeticao({**_peca(*boas, fala=fala), "shorts": [curto]}))


def test_recortes_da_mesma_materia_contam_como_uma_fonte():
    fala = " ".join(f"Frase numero{n} aqui dita agora." for n in range(4))
    r = lambda *sites: _peca(*[{"tipo": "tela", "texto": f"t{n}", "unidade": f"{s}, 10/11/2026", "trecho": f"Frase numero{n} aqui"} for n, s in enumerate(sites)], fala=fala)
    assert "páginas de Olhar Digital" in direcao.repeticao(r("Olhar Digital", "Olhar Digital", "Exame", "CNN Brasil"))[0]
    assert direcao.repeticao(r("Olhar Digital", "Canaltech", "Exame", "CNN Brasil")) == []


def test_cena_que_demora_reprova():
    fala = " ".join(f"p{n}" for n in range(25))
    seq = lambda tipo, onde: [x for x in direcao._sequencia([direcao.completar({"tipo": tipo, "texto": "10", "trecho": "p0 p1 p2"})], fala, onde) if "o limite é" in x]
    assert seq("tela", "bloco 1") and not seq("numero", "bloco 1") and seq("numero", "short 1")


def test_capa_so_do_assunto_e_igual_a_prometida():
    r = {"historia": {"assunto": "A conta do ChatGPT", "termos": ["ChatGPT"]}, "gancho": "O ChatGPT perdeu dinheiro.", "blocos": [{"narracao": "A OpenAI explica."}],
         "shorts": [{"titulo": "A conta"}], "embalagem": {"titulo": "Por que o ChatGPT dá prejuízo?", "capa": "118 milhões por dia"}}
    t = {"escolhido": "Por que o ChatGPT dá prejuízo?", "texto_thumbnail": "por dia", "destaque_thumbnail": "118 milhões", "foto_thumbnail": "ChatGPT|OpenAI"}
    assert gates.capa_do_assunto(t, r, {}) == []
    assert "foto parecida" in gates.capa_do_assunto({**t, "foto_thumbnail": "money bag"}, r, {})[0]
    assert "título publicado" in gates.capa_do_assunto({**t, "escolhido": "O ChatGPT acabou"}, r, {})[0]
    assert "texto publicado" in gates.capa_do_assunto({**t, "texto_thumbnail": "faliu"}, r, {})[0]
    r["shorts"][0]["texto_capa"] = "imagem ilustrativa"
    assert "bastidor" in gates.capa_do_assunto(t, r, {})[0]


def test_demanda_e_lida_no_youtube_e_nao_digitada():
    r = lambda **k: {"embalagem": {"demanda": [{"url": "https://youtu.be/zX6lxVfqLCI", "views": 50000, "media_canal": 1000, **k}]}}
    ler = lambda views, canal="outro": lambda vid: {"views": views, "canal": canal}
    assert criacao.demanda_real(r(), ler(50000), "nosso") == []
    assert "a embalagem diz 50000" in criacao.demanda_real(r(), ler(460), "nosso")[0]
    assert "nosso canal" in criacao.demanda_real(r(), ler(50000, "nosso"), "nosso")[0]
    assert "não é um vídeo" in criacao.demanda_real(r(), lambda v: None)[0] and "não é um vídeo" in criacao.demanda_real(r(url="https://y"), ler(9))[0]


def test_video_tres_vezes_acima_vira_molde(ctx):
    from src.agents import a10_analista
    for n, views in enumerate((40, 50, 60, 400)):
        ctx.db.salvar_video(str(n), titulo=f"V{n}", youtube_id=f"y{n}", publicado="2026-12-20T00:00:00+00:00", status="enviado", pilar="A", gancho="g", molde="m")
        ctx.db.exe("INSERT INTO metricas VALUES(?,'72h','x',?,1,30,NULL)", (str(n), views))
    d = a10_analista.destaques(ctx.db)
    assert len(d) == 1 and "V3" in d[0]


def test_logo_aprovado_e_o_mesmo_no_canal_e_no_video():
    """Logo A (Matheus, 30/12/2026): coroa com o play vazado, no meio do quadro, na foto do canal e na coroa dos vídeos."""
    x, y, larg, alt = marca.COROA
    assert (x + larg / 2, y + alt / 2) == (400, 400)
    assert max(((a - 400) ** 2 + (b - 400) ** 2) ** .5 for a, b in marca.COROA_PONTOS) < 360  # cabe no corte redondo
    assert sum(a for a, _ in marca.PLAY) / 3 == 400
    p = animacao.Palco((400, 400), "grafite_azul")
    p.c.clear(0)
    p.coroa(50, 50, 300, "#ffffff")
    p.tela.flushAndSubmit()
    assert p.quadro[50 + 191, 200, 3] == 0 and p.quadro[50 + 240, 200, 3] == 255  # play vazado, corpo cheio


# ---- Tela dividida com o produto (aprovada pelo Matheus em 30/12/2026) ----

FRASES = [{"bloco": 0, "texto": "Quando você paga com Pix, alguém deixa de ganhar.", "ini": 0.0, "fim": 2.4},
          {"bloco": 0, "texto": "Hoje, o Pix faz mais da metade dos pagamentos do país.", "ini": 2.7, "fim": 30.0}]


def _anuncio(duracao=30.0):
    from src import anuncio
    from src.core.config import carregar
    return anuncio, anuncio.Anuncio(carregar()["produto"], FRASES, duracao)


def test_anuncio_ocupa_o_short_inteiro_sem_buraco_e_ensina_a_comprar():
    from src import anuncio
    from src.core.config import carregar
    produto = carregar()["produto"]
    for duracao in (18.0, 30.0, 55.0):
        cenas = anuncio.roteiro_visual(produto, duracao)
        assert cenas[0][0] == 0 and abs(cenas[-1][0] + cenas[-1][1] - duracao) < 1e-6
        assert all(abs(a[0] + a[1] - b[0]) < 1e-6 for a, b in zip(cenas, cenas[1:]))
        assert [c[2] for c in cenas][-3:] == ["nome", "perfil", "comentario"]  # curto ou longo, termina dizendo onde comprar


def test_anuncio_comeca_dividido_se_mexe_e_fica_no_meio():
    anuncio, a = _anuncio()
    ouro, roxo = anuncio.FAIXA, np.array([0x6d, 0x28, 0xd9])
    q = a.quadro(0.0)
    assert q.shape == (anuncio.FAIXA + anuncio.BAIXO, 1080, 4)
    assert (np.abs(q[ouro + 20, :, :3].astype(int) - roxo).sum(axis=1) < 12).all()  # a faixa do produto está lá desde o primeiro quadro
    for ini, d, nome, _ in a.cenas:
        x, y = (a.quadro(ini + d * f)[ouro + anuncio.TOPO:].astype(int) for f in (.45, .6))
        assert np.abs(x - y).max() > 40, f"a cena {nome} está parada"
    topo = a.quadro(10.0)[ouro:ouro + 140, :, :3].astype(int)
    cols = np.where((np.abs(topo - roxo).sum(axis=2) > 120).any(axis=0))[0]
    assert abs((cols[0] + cols[-1]) / 2 - 540) < 8 and cols[0] > 60


def test_produto_entra_sozinho_so_no_short_financeiro_e_com_o_link_no_perfil(monkeypatch):
    from types import SimpleNamespace as N

    from src import anuncio
    from src.core.config import carregar
    ctx = N(cfg=carregar(), conta=None)
    pix = {"titulo": "Quem perde dinheiro com o Pix", "gancho": "Alguém perde com o Pix.", "narracao": "A taxa do cartão vai para o banco.", "visuais": []}
    jogo = {**pix, "titulo": "A porta secreta do mapa", "narracao": "O jogador acha a fase escondida."}
    monkeypatch.setattr(anuncio, "perfil", lambda: {"conferido": "2026-12-31", "link": [0, 0, 1, 1]})
    assert anuncio.cabe(ctx, pix) and not anuncio.cabe(ctx, jogo)
    assert not anuncio.cabe(N(cfg=ctx.cfg, conta="roberto"), pix)  # o produto não vai para o canal dos outros
    assert anuncio.pendencias({"shorts": [{**pix, "divisao": "metade"}]}) == []
    monkeypatch.setattr(anuncio, "perfil", lambda: {"conferido": "", "link": [0, 0, 1, 1]})
    assert not anuncio.cabe(ctx, pix)  # sem o link no perfil, o Short sai normal
    assert "python main.py produto" in anuncio.pendencias({"shorts": [{**pix, "divisao": "metade"}]})[0]


def test_gravador_espera_o_texto_que_chega_depois_e_grava_na_medida_da_metade(tmp_path):
    """A página de normas do Banco Central busca o texto depois de abrir."""
    from PIL import Image
    pag = tmp_path / "p.html"
    pag.write_text("<meta charset=utf-8><title>Norma</title><p id=a>Carregando</p><script>setTimeout(() => { a.textContent = 'O limite é de 7 mil reais por pessoa.' }, 6500)</script>",
                   encoding="utf-8")
    assert gravador.gravar(pag.as_uri(), tmp_path / "q", "limite é de 7 mil", 1, meia=True) == 15
    with Image.open(tmp_path / "q" / "0014.jpg") as im:
        assert im.size == (1280, 892)


def test_gravador_abre_o_texto_recolhido_sem_sair_da_pagina(tmp_path):
    """01/01/2027: a frase do AutoPapo ficava atrás do "continuar lendo" e a gravação era recusada."""
    (tmp_path / "outra.html").write_text("<meta charset=utf-8><title>Outra</title><p>outra página</p>", encoding="utf-8")
    pag = tmp_path / "p.html"
    pag.write_text("<meta charset=utf-8><title>Vidro</title><p>A borda preta.</p><a href=outra.html>Leia mais</a><p id=r style='display:none'>Ela protege da radiação.</p>"
                   "<div><div onclick=\"r.style.display='block'\">CONTINUAR LENDO</div></div>", encoding="utf-8")
    assert gravador.gravar(pag.as_uri(), tmp_path / "q", "protege da radiação", 1, em_pe=True) == 15


def test_credito_da_foto_nao_sai_com_palavra_partida():
    assert fotos.curto("Edifício 'Sede' do Banco Central do Brasil em Brasília", 50) == "Edifício 'Sede' do Banco Central do Brasil"
    assert fotos.curto("Banco Central", 50) == "Banco Central"


def test_travas_de_imagem_leem_peca_so_de_short():
    foto = {"tipo": "foto", "broll": "Banco Central", "trecho": "O Banco Central vai liberar"}
    icone = {"tipo": "numero", "texto": "7 mil", "trecho": "O Banco Central vai liberar"}
    peca = lambda v: {"gancho": "", "cta": "", "blocos": [], "shorts": [{"gancho": "O Banco Central vai liberar sete mil na hora.", "narracao": "", "visuais": [v]}]}
    assert direcao.realidade(peca(foto), .6) == []
    assert any("o Short 1" in e or "Short 1" in e for e in direcao.realidade(peca(icone), .6))
    assert direcao.relevancia(peca(foto), {}) == [] and direcao.repeticao(peca(foto)) == []


def test_foto_com_assunto_fora_do_meio_vem_para_o_meio(tmp_path):
    """A torre do Banco Central fica à direita na foto; na metade de cima da tela dividida não sobrava largura para centralizar."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1000, 1500), "#000000")
    ImageDraw.Draw(im).rectangle((530, 0, 630, 1500), fill="#ffffff")
    im.save(tmp_path / "f.png")
    q = np.asarray(animacao._cobrir(str(tmp_path / "f.png"), 1080, 900, 0, .58)).astype(int)[300, :, 0]
    branco = np.flatnonzero(q > 128)
    assert abs((branco[0] + branco[-1]) / 2 - len(q) / 2) < 6


def test_barra_em_mil_reais_mostra_o_valor_completo(monkeypatch):
    palco, ditos = animacao.Palco((1080, 900), "grafite_azul"), []
    monkeypatch.setattr(palco, "chamada", lambda texto, *a, **k: ditos.append(texto))
    v = {"tipo": "barras_h", "acao": "corrida", "titulo": "", "unidade": "R$ mil", "icones": [], "rotulos": ["A", "B"], "series": [{"nome": "", "valores": [7, 5]}]}
    palco.barras_h(v, 4, 4.8)
    assert ditos == ["R$ 7 mil", "R$ 5 mil"]


def test_gravador_tira_o_aviso_da_frente_e_acha_o_titulo_visivel(tmp_path):
    """30/12/2026: aviso de notificação cobriu a frase grifada, e a cópia escondida do título ganhou o grifo no lugar da visível."""
    import numpy as np
    from PIL import Image
    pag = tmp_path / "p.html"
    pag.write_text("""<meta charset=utf-8><title>Prova</title><body style="margin:20px;font:24px Arial"><h1 style="display:none">a cesta custa mil reais</h1>
    <h1>a cesta custa mil reais</h1><p style="height:1500px">texto</p><div id=a></div>
    <script>setTimeout(()=>{const s=a.attachShadow({mode:'open'});s.innerHTML='<div style="position:fixed;inset:0;background:#0000ff">aviso</div>'},5600)</script>""", encoding="utf-8")
    n = gravador.gravar(pag.as_uri(), tmp_path / "q", "a cesta custa mil reais", 3, meia=True)
    with Image.open(tmp_path / "q" / f"{n - 1:04d}.jpg") as im:
        q = np.asarray(im.convert("RGB")).astype(int)
    assert ((q[..., 0] > 230) & (q[..., 1] > 190) & (q[..., 2] < 120)).mean() > .02, "o grifo não apareceu"
    assert not ((q[..., 2] > 200) & (q[..., 0] < 60)).any(), "o aviso ficou na frente"


def test_foto_pequena_e_deitada_fica_inteira_no_short(tmp_path):
    """Foto livre pequena não é esticada até borrar: na tela em pé ela aparece inteira, com ela mesma desfocada atrás."""
    from PIL import Image
    arq = tmp_path / "caca.png"
    im = Image.new("RGB", (800, 544), "#3070c0")
    im.paste("#ff0000", (0, 0, 24, 544))    # as duas beiradas precisam aparecer
    im.paste("#00ff00", (776, 0, 800, 544))
    im.save(arq)
    f = animacao._cobrir(str(arq), 1080, 1920)
    assert f.size == (round(1080 * animacao.FOLGA), round(1920 * animacao.FOLGA))
    meio = round(f.height * .45)
    assert f.getpixel((8, meio))[0] > 200 and f.getpixel((f.width - 8, meio))[1] > 200
    assert animacao._cobrir(str(arq), 1920, 1080).getpixel((960, 10)) == (0x30, 0x70, 0xc0)  # no longo nada muda


def test_aviso_em_caixa_fechada_nao_cobre_a_pagina():
    """O convite de notificação que mora numa caixa fechada e se reabre sozinho some da gravação (página do TNH1, 30/12/2026)."""
    from playwright.sync_api import sync_playwright
    from src.core import gravador
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pag = nav.new_page()
        pag.set_content("""<p>os cinco caças perseguiram 21 objetos</p><span>Continua após a publicidade</span><div id=x></div><script>
          const x = document.getElementById('x'), abre = () => x.setAttribute('style', 'display:block!important');
          x.attachShadow({mode: 'open'}).innerHTML = '<b style="position:fixed;top:0;left:0;width:300px;height:200px;background:red">Receba nossos avisos</b>';
          abre(); new MutationObserver(() => { if (x.style.display !== 'block') abre(); }).observe(x, {attributes: true});</script>""")
        assert pag.evaluate(gravador.MARCAR, "os cinco caças")
        pag.evaluate(gravador.LIMPAR)
        pag.evaluate(gravador.ABRIR)
        pag.wait_for_timeout(100)
        assert pag.evaluate("document.getElementById('x').shadowRoot.children.length") == 0 and pag.evaluate(gravador.VISTA)
        assert pag.evaluate("getComputedStyle(document.querySelector('body > span')).visibility") == "hidden"
        nav.close()


def test_gravador_tira_os_links_promovidos_do_meio_da_materia(tmp_path):
    """31/12/2026: a página da Lagoa Misteriosa saía com um bloco de anúncios logo acima da frase grifada."""
    from playwright.sync_api import sync_playwright

    from src.core import gravador
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome", headless=True)
        pag = nav.new_page()
        pag.set_content('<article><p>Antes</p><div id="taboola-mid-article">Links promovidos</div><div class="OUTBRAIN"><p>o lago tem 220 metros</p></div></article>')
        assert pag.evaluate(gravador.MARCAR, "o lago tem 220 metros")
        pag.evaluate(gravador.ABRIR)
        assert not pag.is_visible("#taboola-mid-article") and pag.is_visible(".OUTBRAIN p")  # a frase citada nunca some junto
        nav.close()
