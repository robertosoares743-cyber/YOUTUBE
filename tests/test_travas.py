"""As travas de 01/01/2027. Cada teste é uma brecha achada na auditoria dos seis Shorts. Sem rede: o YouTube é sempre de mentira."""
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as N

import pytest

from src import cena3d, desejo, direcao, gates, internacional, intro, padrao, pipeline, registro
from src.agents import a09_publicador
from src.core.erros import ErroModulo, GateReprovado
from src.core.fala import por_extenso, simbolos
from src.core.numeros import escritos, extrair, por_palavra

FATO = {"id": "f", "texto": "", "valores": [], "trecho": "", "acusacao": False, "fonte": "Site", "url": "https://x.com.br/a"}


def _fato(**k):
    return {**FATO, **k}


def _short(gancho="Por que isso sumiu?", narracao="Não é defeito.", visuais=(), **k):
    return {"titulo": "Título", "gancho": gancho, "narracao": narracao, "fatos": ["f"], "visuais": [{**direcao.VAZIO, "fatos": ["f"], "trecho": "", **v} for v in visuais], **k}


def _r(*shorts):
    return {"gancho": "", "cta": "", "blocos": [], "shorts": list(shorts)}


# ---- números e voz

@pytest.mark.parametrize("fala", ["Cinco mil pessoas foram lá.", "Foram 11 anos preso.", "Metade dos pilotos viu.", "Só 1/3 voltou.", "É 3x maior.", "Foram 9 mortos.", "Eram quarenta navios."])
def test_numero_pequeno_com_medida_ou_por_extenso_precisa_de_fonte(fala):
    r = _r(_short(narracao=fala))
    assert gates.fatos(r, {"fatos": [_fato(valores=[7.0, 18.0, 2008.0])]})


def test_numero_sustentado_passa_de_qualquer_jeito_que_se_escreva():
    d = {"fatos": [_fato(texto="Foram cinco mil pessoas, o dobro do ano anterior.", valores=[1000.0, 7.0, 46.0], expressoes=["3x"])]}
    for fala in ("Gastando mil reais por 7 dias.", "Quase metade.", "Cinco mil pessoas, o dobro.", "É 3x maior.", "São 3 motivos.", "Tem três camadas.", "Perdeu milhões."):
        assert gates.fatos(_r(_short(narracao=fala)), d) == [], fala
    assert por_palavra("34 mil jogos") == []
    meio = {"fatos": [_fato(texto="Foram 500 mil pessoas.", valores=[500000.0, 1500000.0])]}
    for fala in ("Foi meio milhão de pessoas.", "Foi um milhão e meio.", "Foi 1 milhão e meio.", "Foi 1,5 milhão."):
        assert gates.fatos(_r(_short(narracao=fala)), meio) == [], fala
    for fala in ("Foi um milhão.", "Foram dois milhões e meio.", "Foram 2 milhões e meio.", "Foi meio bilhão."):
        assert gates.fatos(_r(_short(narracao=fala)), meio), fala


@pytest.mark.parametrize("fala, valor", [("três e meio bilhões", 3.5e9), ("dois e meio milhões", 2.5e6), ("3 e meio bilhões", 3.5e9), ("US$ 3 e meio bilhões", 3.5e9)])
def test_e_meio_antes_da_escala_soma_ao_numero(fala, valor):
    assert [n["valor"] for n in [*extrair(fala), *por_palavra(fala)]] == [valor] and 5e8 not in escritos(fala) and 5e5 not in escritos(fala)
    r = _r(_short(narracao=f"Foram {fala} ali."))
    assert gates.fatos(r, {"fatos": [_fato(valores=[valor])]}) == [] and gates.fatos(r, {"fatos": [_fato(valores=[5e8, 5e5, 3.0])]})


@pytest.mark.parametrize("escrito, falado", [("21 mil pessoas", "vinte e uma mil pessoas"), ("200 mil toneladas", "duzentas mil toneladas"), ("1 hora", "uma hora"), ("2 mãos", "duas mãos"),
                                             ("21 gramas", "vinte e um gramas"), ("Reator 2 da usina", "Reator dois da usina"), ("600 mil para os", "seiscentos mil para os"),
                                             ("Em 1902 as ruas", "Em mil novecentos e dois as ruas"), ("Em 2002 outras lojas", "Em dois mil e dois outras lojas"), ("mais de 1500 pessoas", "mais de mil e quinhentas pessoas"),
                                             ("Foram 2 outras vítimas", "Foram duas outras vítimas"), ("Foram 200 outras pessoas", "Foram duzentas outras pessoas"), ("As 2 mesmas fotos", "As duas mesmas fotos"),
                                             ("1.500 outras pessoas", "mil e quinhentas outras pessoas")])
def test_voz_concorda_com_a_palavra_seguinte(escrito, falado):
    assert por_extenso(escrito) == falado


@pytest.mark.parametrize("palavra", ["pelas", "duas", "suas", "minhas", "nossas", "ambas", "quantas", "novas"])
def test_ano_antes_de_palavra_feminina_continua_ano(palavra):
    assert por_extenso(f"Em 2002 {palavra} lojas") == f"Em dois mil e dois {palavra} lojas"
    assert por_extenso("Abriu 2 novas lojas em 2000 cidades") == "Abriu duas novas lojas em duas mil cidades"


@pytest.mark.parametrize("fala, valores", [("50 por cento", []), ("sessenta por cento", [60]), ("por cento e vinte reais", [120]), ("vinte e cinco por cento", [25]), ("50 por cento e dois mil saíram", [2000]),
                                           ("sessenta por cento e dois mil saíram", [60, 2000]), ("cento e dez pessoas", [110])])
def test_cento_de_por_cento_nao_e_cem(fala, valores):
    assert [n["valor"] for n in por_palavra(fala)] == valores and (100 in escritos(fala)) is False


def test_porcentagem_por_extenso_com_fonte_passa_e_sem_fonte_reprova():
    for fala, valor in (("Caiu 50 por cento.", 50.0), ("Caiu sessenta por cento.", 60.0)):
        assert gates.fatos(_r(_short(narracao=fala)), {"fatos": [_fato(valores=[valor])]}) == [] and gates.fatos(_r(_short(narracao=fala)), {"fatos": [_fato(valores=[100.0])]})


def test_simbolo_que_a_voz_le_errado_reprova():
    assert len(simbolos("US$ 200, a 900 km/h e -50 graus")) == 3 and simbolos("caça F-5, de 2-3 anos, 200 mil dólares") == []
    assert any("US$" in e for e in gates.pronuncia(_r(_short(narracao="Pediu US$ 200 mil.")), {}))


# ---- placas do 3D, absolutos, página e grifo

@pytest.fixture
def objeto(tmp_path, monkeypatch):
    monkeypatch.setattr(cena3d, "PASTA", tmp_path)
    (tmp_path / "objetos").mkdir()
    (tmp_path / "objetos" / "x.js").write_text('''export const x = { planos: {
    // o começo
    abre(t, d) {
      naTela("fogão de ferro", 0, 1); etiqueta("a", "4 paraquedas", 0); naTela("?", 0); naTela("água doce", 0.3, 1, "#fff");
      etiqueta(`${n} metros`, 0);
    },
    fecha(t, d) { naTela("1º dia", 0); naTela("500 metros", 0); naTela("racha?", 0) },
  } };''', encoding="utf-8")
    (tmp_path / "palco.js").write_text("palco", encoding="utf-8")


def test_placas_saem_do_codigo_do_plano(objeto):
    assert cena3d.placas("x", "abre") == ["fogão de ferro", "4 paraquedas", "água doce"] and len(cena3d.placas_montadas("x", "abre")) == 1
    assert cena3d.placas("x", "fecha") == ["1º dia", "500 metros", "racha?"] and cena3d.placas("x", "nada") == cena3d.placas("nenhum", "abre") == []


def test_placa_sem_fonte_reprova_e_o_numero_por_extenso_do_fato_vale(objeto):
    r, avisos = _r(_short(visuais=[dict(tipo="3d", broll="3d:x", acao="abre"), dict(tipo="3d", broll="3d:x", acao="fecha")])), []
    d = {"fatos": [_fato(texto="Ele pediu quatro paraquedas e achou água no dia.")]}
    e = gates.placas(r, d, avisos.append)
    assert len(e) == 3 and "fogão de ferro" in e[0] and all("500 metros" in x for x in e[1:])  # o número e a palavra
    assert any("doce" in a for a in avisos) and any("montado no código" in a for a in avisos)
    d["fatos"][0].update(rotulos_ok=["Fogão de ferro", "500 metros"])
    assert gates.placas(r, d) == []


def test_palavra_absoluta_precisa_do_fato_da_cena():
    r = _r(_short(narracao="Todos os carros param. Nem todo furo serve.", visuais=[dict(tipo="foto", trecho="Por que isso sumiu")]))
    assert len(gates.absolutos(r, {"fatos": [_fato(texto="Os carros param.")]})) == 1
    assert gates.absolutos(r, {"fatos": [_fato(texto="Só os carros param.")]}) == []
    assert gates.absolutos(r, {"fatos": [_fato(texto="Os carros param.", absoluto_ok="carros em geral")]}) == []


def test_pagina_em_ingles_reprova_pela_ficha_ou_pela_frase(tmp_path):
    r = _r(_short(visuais=[dict(tipo="tela", texto="p")]))
    ingles, portugues = {"p": 'CBS News: "they are not sure why he was at the cabin"'}, {"p": 'Viva: "a pele dobra por causa do nervo"'}
    assert gates.paginas(tmp_path, r, ingles) and gates.paginas(tmp_path, r, portugues) == []
    ficha = tmp_path / "telas" / "p" / "ficha.json"
    ficha.parent.mkdir(parents=True)
    ficha.write_text(json.dumps({"em_ingles_visivel": False}), encoding="utf-8")
    assert gates.paginas(tmp_path, r, ingles) == []  # traduzida na gravação
    ficha.write_text(json.dumps({"em_ingles_visivel": True}), encoding="utf-8")
    assert gates.paginas(tmp_path, r, portugues)


def test_grifo_e_o_trecho_de_um_fato_da_cena(tmp_path):
    r, d = _r(_short(visuais=[dict(tipo="tela", texto="p")])), {"fatos": [_fato(trecho="ele saiu de casa para andar em 2008")]}
    assert gates.grifo(tmp_path, r, d, {"p": 'UPI: "saiu de casa para andar"'}) == []
    assert gates.grifo(tmp_path, r, d, {"p": 'CBS: "os restos do rapaz foram achados"'})


# ---- tema sensível, saúde, repetição

def test_morte_de_menor_reprova_e_bloco_incompleto_tambem():
    avisos = []
    morte = _fato(texto="O legista considerou a morte acidental.")
    assert gates.sensivel(_r(_short()), {"fatos": [morte]}, avisos.append) == [] and len(avisos) == 1
    assert gates.sensivel(_r(_short()), {"fatos": [_fato(texto="O menino morreu na hora.")]})
    assert gates.sensivel(_r(_short(narracao="Um menino cavou a areia.")), {"fatos": [morte]}) == []
    assert len(gates.sensivel(_r(_short(sensivel={"pessoa_real": True, "nome_na_tela": True})), {"fatos": [morte]})) == 3
    ok = {"pessoa_real": True, "menor": False, "duas_versoes": "não há contestação", "nome_na_tela": False, "comentario_neutro": True}
    assert gates.sensivel(_r(_short(sensivel=ok)), {"fatos": [morte]}) == []


BLOCO = {"pessoa_real": True, "duas_versoes": "não há contestação", "nome_na_tela": False, "comentario_neutro": True}


@pytest.mark.parametrize("fala", ["Ela morreu aos 12 anos.", "Ela morreu aos doze anos de idade.", "O menino foi encontrado morto.", "A menina foi morta no lago.", "O corpo do garoto apareceu. Ele morreu de frio.",
                                  "Ela morreu com apenas 12 anos.", "Ela morreu. Tinha só 12 anos.", "Ela tinha apenas nove anos. Morreu no lago.", "Uma jovem de apenas 16 anos morreu.", "O corpo de uma menina apareceu.",
                                  "Acharam os corpos das duas meninas.", "O corpo da Ana foi achado. Ela tinha 12 anos.", "O corpo do menino tem ossos quebrados.", "O menino foi encontrado morto no Mar Morto.",
                                  "O menino faleceu no hospital.", "As crianças faleceram.", "O bebê estava sem vida.", "A menina perdeu a vida no lago.", "Duas crianças perderam a própria vida.", "O garoto não resistiu.",
                                  "O garoto não resistiu aos ferimentos.", "A menina não resistiu às graves queimaduras.", "O menino se afogou no rio.", "Duas crianças se afogaram.", "A menina foi achada afogada.",
                                  "Acharam o esqueleto de uma criança.", "A ossada do menino estava no poço.", "Os ossos da menina foram encontrados na mata.", "Lá estava o esqueleto do menino."])
def test_morte_de_menor_dita_de_outro_jeito_reprova(fala):
    avisos, d = [], {"fatos": [_fato()]}
    assert "morte de menor" in gates.sensivel(_r(_short(narracao=fala, sensivel=BLOCO)), d)[0]
    assert gates.sensivel(_r(_short(narracao=fala, sensivel={**BLOCO, "menor": False})), d, avisos.append) == [] and "confira" in avisos[0]  # conferido por gente
    assert gates.sensivel(_r(_short(narracao=fala, sensivel={**BLOCO, "menor": True})), d)


@pytest.mark.parametrize("fala", ["Ele morreu depois de mais de 10 anos de busca.", "Depois de 5 anos preso, ele morreu.", "Ele morreu com 5 anos de prisão.", "Ele morreu aos 45 anos.", "Ele morreu com apenas 5 anos de prisão.", "Depois de só 5 anos preso, ele morreu."])
def test_tempo_decorrido_nao_e_idade(fala):
    assert gates.sensivel(_r(_short(narracao=fala, sensivel=BLOCO)), {"fatos": [_fato()]}) == []


@pytest.mark.parametrize("fala", ["O corpo do bebê tem 300 ossos.", "O Mar Morto é tão salgado que uma criança boia sem nadar.", "Isso matou a curiosidade das crianças.",
                                  "O corpo do avião é de alumínio. As crianças olham pela janela.",
                                  "Os ossos da criança crescem até os 18.", "O bebê tem 300 ossos.", "O menino não resistiu ao doce.", "A criança não resistiu e comeu tudo.", "A menina estava com dor nos ossos.",
                                  "O menino achou ossos de dinossauro no quintal.", "Muita gente achou que os ossos do bebê eram 206.", "O esqueleto do bebê é quase todo mole.", "O brinquedo do menino perdeu a vida útil.",
                                  "O menino quase se afogou e virou nadador."])
def test_curiosidade_leve_com_crianca_nao_e_morte(fala):
    assert gates.sensivel(_r(_short(narracao=fala)), {"fatos": [_fato()]}) == []


@pytest.mark.parametrize("fala", ["O piloto faleceu em casa.", "Três homens perderam a vida."])
def test_morte_de_adulto_dita_com_palavra_comum_avisa(fala):
    avisos = []
    assert gates.sensivel(_r(_short(narracao=fala)), {"fatos": [_fato()]}, avisos.append) == [] and "morte ou crime" in avisos[0]


def test_menor_false_sozinho_libera_so_quando_nao_ha_morte():
    avisos, conf = [], lambda fala: gates.sensivel(_r(_short(narracao=fala, sensivel={"menor": False})), {"fatos": [_fato()]}, avisos.append)
    assert conf("O corpo do bebê muda em um ano.") == [] and "confira" in avisos[0]
    assert len(conf("O menino viu: o piloto morreu.")) == 2  # morte de verdade continua devendo as duas versões e o comentário neutro


def test_nenhuma_crianca_morreu_passa_com_o_bloco_conferido():
    assert gates.sensivel(_r(_short(narracao="Nenhuma criança morreu no acidente.", sensivel={**BLOCO, "menor": False})), {"fatos": [_fato()]}) == []


def test_saude_pede_uma_fonte_primaria():
    r = _r(_short(narracao="O nervo manda e o sangue foge."))
    assert gates.fonte_primaria(r, {"fatos": [_fato()]}) and gates.fonte_primaria(_r(_short()), {"fatos": [_fato()]}) == []
    assert gates.fonte_primaria(r, {"fatos": [_fato(fonte="NOAA", url="https://oceanservice.noaa.gov/x")]}) == []


def test_tema_ja_contado_no_canal_reprova_menos_a_propria_peca():
    r = _r(_short(visuais=[dict(tipo="3d", broll="3d:x")]))
    r["shorts"][0]["titulo"] = "Por que a janela do avião tem um furo?"
    no_ar = [{"id": "a", "conta": "C", "titulo": "A janela do avião tem um furo. Por que?"}]
    assert gates.repetido(r, no_ar, "C") and gates.repetido(r, no_ar, "C", {"a"}) == [] and gates.repetido(r, no_ar, "Outra") == []
    assert gates.repetido(r, [], "C", outros=[("velha", "3d:x")])
    r["shorts"][0]["continua_de"] = "velha"
    assert gates.repetido(r, [], "C", outros=[("velha", "3d:x")]) == []


def test_capa_nao_repete_a_primeira_cena(tmp_path):
    from PIL import Image
    Image.new("RGB", (1080, 1920)).save(tmp_path / "c.jpg")
    s = _short(visuais=[dict(tipo="3d", texto="Pra que isso?")], texto_capa="Pra que", destaque_capa="isso?")
    assert "repete" in gates.capas_dos_shorts(tmp_path, [{"capa": "c.jpg"}], _r(s))[0]
    s["destaque_capa"] = "serve?"
    assert gates.capas_dos_shorts(tmp_path, [{"capa": "c.jpg"}], _r(s)) == []


# ---- roteiro

CURIOSO = {"acha": "a ruga é a pele inchando", "descobre": "o nervo manda os vasos fecharem", "responde_em": "quem manda é o nervo", "segunda": "com o nervo machucado, o dedo fica liso"}


def test_curiosidade_declarada_libera_gancho_afirmativo():
    s = _short("Seu dedo enruga na água.", "Não é inchaço: quem manda é o nervo. Ele aperta os vasos. Com o nervo machucado, o dedo fica liso.")
    nao_abre = lambda: any("não abre" in e for e in intro.texto(_r(s)))
    assert nao_abre()
    s["curiosidade"] = dict(CURIOSO)
    assert intro.texto(_r(s)) == [] and not any("curiosidade" in e for e in padrao.roteiro(_r(s)))
    for troca in ({"responde_em": "isto ninguém disse"}, {"segunda": "quem manda é o nervo"}, {"descobre": CURIOSO["acha"]}, {"acha": ""}):
        s["curiosidade"] = {**CURIOSO, **troca}
        assert any("curiosidade" in e for e in intro.texto(_r(s))) and nao_abre()


def test_virada_tem_mais_de_um_jeito_e_contexto_nao_entra_na_terceira_frase():
    for vira in ("Errado: é o nervo.", "Ninguém pôs eles ali.", "Tire isso e o vidro cai.", "Quem machuca o nervo perde as rugas."):
        assert intro.VIRA.search(vira)
    assert not intro.VIRA.search("Ele achou que era errado.")
    s = _short(narracao="Não é lenda. Na noite de 19 de maio de 1986, eles viram.")
    assert intro.texto(_r(s)) and intro.texto(_r(s), novo=False) == []


def test_ritmo_de_lista_lida_frase_repetida_e_sob_reprovam():
    dito = lambda n: " ".join(padrao.roteiro(_r(_short(narracao=n))))
    assert "ritmo monótono" in dito(" ".join(f"Uma frase com seis palavras {n}." for n in range(9)))
    assert "repetida" in dito("Não é isso. O molde abre. O molde abre.") and "debaixo de" in dito("Não é isso: fica sob a pele.")
    variado = dito("Não é isso. O molde tem muitos furos pequenos por onde todo o ar quente escapa. Sai. Depois disso a borracha vaza também. Pronto. Ficou.")
    assert "monótono" not in variado and "repetida" not in variado


def test_quarta_virada_igual_seguida_so_cobra_da_proposta():
    fila = [{"titulo": str(n), "virada": "Não é isso."} for n in range(4)]
    assert len(desejo.viradas_iguais(fila)) == 1 and desejo.viradas_iguais(fila[:3]) == []
    fila[3]["situacao"] = "pendente postagem"
    assert desejo.viradas_iguais(fila) == []
    assert desejo.viradas_iguais([*fila[:2], {"titulo": "m", "virada": "Mas não."}, *fila[:2]]) == []


def test_legenda_em_ingles_compara_valor_e_aceita_medida_declarada():
    cfg = {"voz": {}, "internacional": {"idiomas": ["en"]}}
    conf = lambda pt, en, **k: internacional.conferir(cfg, [{"texto": pt}], {"frases": [en], **k}, "en", so_legenda=True)
    assert conf("Pediu 200 mil dólares.", "He asked for $200,000.") == [] and conf("São 2,7 mil.", "It is 2.7 thousand.") == []
    assert conf("A menos de 2 km.", "Less than a mile.") and conf("A menos de 2 km.", "Less than a mile.", equivale={"1": "2 km = a mile"}) == []


def test_roteiro_fora_do_padrao_para_antes_da_voz(ctx, monkeypatch):
    for nome, usadas in {"gates": (), "direcao": (), "criacao": (), "livres": (), "a15_calendario": ()}.items():
        monkeypatch.setattr(pipeline, nome, _Mudo(getattr(pipeline, nome), *usadas))
    monkeypatch.setattr(pipeline, "preparar", lambda c: None)
    titulo = lambda *a: pytest.fail("gastou com um roteiro fora do padrão")
    monkeypatch.setattr(pipeline.a06_titulo_thumb, "executar", titulo)
    r = {**_r(_short(narracao="Não é defeito. " + "Mais uma palavra aqui. " * 25)), "formato": "x"}
    for nome, x in {"00_analista": {}, "01_radar": {"youtube": []}, "02_engenharia": {}, "03_estrategia": {"escolhida": {"empresa": "X", "pilar": "F"}}, "03_combo": {"gancho": "g"}, "03_molde": {}, "04_bruto": {},
                    "04_dossie": {"fatos": [{}] * 8}, "05_roteiro": r}.items():
        ctx.salvar(nome, x)
    with pytest.raises(GateReprovado) as e:
        pipeline._executar(ctx, {})
    assert any("o padrão vai de 60 a 95" in m for m in e.value.motivos)
    r["shorts"][0]["visuais"] = [{**direcao.VAZIO, "tipo": "3d", "broll": "3d:x", "texto": "Olha", "fatos": [], "trecho": ""}]
    ctx.salvar("05_roteiro", r)
    with pytest.raises(GateReprovado) as e:
        pipeline._executar(ctx, {})
    assert any("grave a página antes da voz" in m for m in e.value.motivos)


# ---- montagem e selo

@pytest.fixture
def montado(ctx, objeto, monkeypatch):
    s = _short(visuais=[dict(tipo="3d", broll="3d:x", acao="abre"), dict(tipo="tela", texto="p")], texto_capa="Cadê o", destaque_capa="furo?")
    (ctx.pasta / "telas" / "p").mkdir(parents=True)
    (ctx.pasta / "telas" / "p" / "0000.jpg").write_bytes(b"quadro")

    def monta(c, entrada):
        (ctx.pasta / "short1.mp4").write_bytes(b"video")
        (ctx.pasta / "short1_capa.jpg").write_bytes(b"capa")
        return {"shorts": [{"arquivo": "short1.mp4", "titulo": s["titulo"], "capa": "short1_capa.jpg"}]}
    monkeypatch.setattr(pipeline.a11_reaproveitador, "executar", monta)
    voz = {"frases": [{"texto": s["gancho"], "ini": 0, "fim": 1}, {"texto": s["narracao"], "ini": 1, "fim": 2}]}
    return _r(s), [voz], pipeline.montar_shorts(ctx, {"roteiro": _r(s), "voz": {"shorts": [voz]}})["shorts"]


def test_video_montado_do_roteiro_atual_passa(ctx, montado):
    assert pipeline.montagem(ctx, *montado) == []


@pytest.mark.parametrize("troca, motivo", [("fala", "voz gravada"), ("cena", "mudou"), ("3d", "mudou"), ("palco", "mudou"), ("pagina", "mudou"), ("mp4", "não é o arquivo"), ("sem", "sem assinatura"), ("sha", "não é o arquivo"), ("falta", "monte de novo"),
                                           ("titulo", "o título mudou"), ("capa", "texto da capa mudou"), ("destaque", "texto da capa mudou"), ("jpg", "não é a capa"), ("sem jpg", "não é a capa"), ("sem capa", "capa sem assinatura")])
def test_mp4_que_nao_veio_deste_roteiro_reprova(ctx, montado, troca, motivo):
    r, vozes, feitos = montado
    {"fala": lambda: r["shorts"][0].update(narracao="Não é mais isso."), "cena": lambda: r["shorts"][0]["visuais"][0].update(texto="Novo"),
     "3d": lambda: (cena3d.PASTA / "objetos" / "x.js").write_text("outro", encoding="utf-8"), "palco": lambda: (cena3d.PASTA / "palco.js").write_text("outro", encoding="utf-8"),
     "pagina": lambda: (ctx.pasta / "telas" / "p" / "0000.jpg").write_bytes(b"outra"), "mp4": lambda: (ctx.pasta / "short1.mp4").write_bytes(b"de outro"),
     "sem": lambda: feitos[0].pop("receita"), "sha": lambda: feitos[0].pop("sha"), "falta": lambda: vozes.append(vozes[0]),
     "titulo": lambda: r["shorts"][0].update(titulo="Outro título"), "capa": lambda: r["shorts"][0].update(texto_capa="Por que"), "destaque": lambda: r["shorts"][0].update(destaque_capa=""),
     "jpg": lambda: (ctx.pasta / "short1_capa.jpg").write_bytes(b"velha"), "sem jpg": lambda: (ctx.pasta / "short1_capa.jpg").unlink(), "sem capa": lambda: feitos[0].pop("sha_capa")}[troca]()
    assert any(motivo in e for e in pipeline.montagem(ctx, r, vozes, feitos))


def test_regra_nova_so_poupa_a_peca_inteira_no_ar():
    r = _r(_short(), _short())
    assert pipeline._toda_no_ar(r, [{"n": 1}, {"n": 2}]) and not pipeline._toda_no_ar(r, [{"n": 1}]) and not pipeline._toda_no_ar(r, [{"n": 1}, {"n": 2, "pendente": True}])


def test_short_mudo_ou_mais_curto_que_a_voz_reprova(ctx, monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules, "src.som", None)  # sem o módulo de som, as duas medidas simples continuam valendo
    monkeypatch.delattr("src.som", raising=False)
    s, x, voz = _short(), {"arquivo": "short1.mp4"}, {"duracao": 20, "frases": []}
    monkeypatch.setattr(pipeline.ff, "volume_medio", lambda a: -91)
    assert len(pipeline._audio(ctx, 1, s, x, voz, {"duracao": 25})) == 2
    monkeypatch.setattr(pipeline.ff, "volume_medio", lambda a: -17)
    assert pipeline._audio(ctx, 1, s, x, voz, {"duracao": 20.2}) == []
    monkeypatch.setitem(sys.modules, "src.som", N(conferir=lambda arq, cenas, cortes, frases=None: ["som: baixo"]))
    monkeypatch.setattr("src.som", sys.modules["src.som"], raising=False)
    assert pipeline._audio(ctx, 1, s, x, voz, {"duracao": 20}) == ["short 1: som: baixo"]


def test_legenda_em_ingles_e_obrigatoria(ctx):
    vozes = [{"frases": [{"texto": "São 7 anos.", "ini": 0, "fim": 1}]}]
    assert "falta a legenda" in pipeline._legenda_en(ctx, vozes)[0]
    (ctx.pasta / "short1.en.srt").write_text("x", encoding="utf-8")
    ctx.salvar("short1.en", {"frases": ["It is 8 years."]})
    assert "não batem" in pipeline._legenda_en(ctx, vozes)[0]
    ctx.salvar("short1.en", {"frases": ["It is 7 years."]})
    assert "gere de novo" in pipeline._legenda_en(ctx, vozes)[0]  # a tradução está certa, mas o arquivo que sobe é outro
    (ctx.pasta / "short1.en.srt").write_text(internacional.legenda(vozes[0]["frases"], ["It is 7 years."]), encoding="utf-8")
    assert pipeline._legenda_en(ctx, vozes) == []
    vozes[0]["frases"][0]["fim"] = 2  # voz refeita: a legenda ficou fora do tempo
    assert "gere de novo" in pipeline._legenda_en(ctx, vozes)[0]


class _Mudo:
    """Módulo de mentira: só as funções citadas são de verdade; as outras não acham nada."""

    def __init__(self, real, *nomes):
        self.real, self.nomes = real, nomes

    def __getattr__(self, nome):
        return getattr(self.real, nome) if nome in self.nomes else lambda *a, **k: []


@pytest.fixture
def travas(ctx, monkeypatch):
    """Uma peça pronta em que só as travas citadas olham de verdade. Devolve a função que confere pelos dois caminhos: Short sozinho e Short com o vídeo longo."""
    for nome, usadas in {"gates": ("formula", "repetido", "paginas", "sensivel"), "direcao": (), "intro": (), "padrao": (), "criacao": (), "anuncio": (), "pacote": (), "livres": (), "montagem": None, "_audio": None, "_demanda": None}.items():
        monkeypatch.setattr(pipeline, nome, (lambda *a: []) if usadas is None else _Mudo(getattr(pipeline, nome), *usadas))
    monkeypatch.setattr(pipeline, "ff", N(sondar=lambda a: {"duracao": 20, "largura": 1080, "altura": 1920, "audio": True}, volume_medio=lambda a: -16, congelados=lambda *a: []))
    monkeypatch.setattr(a09_publicador, "selar", lambda *a: None)
    s = {"titulo": "Quantos anos de salário mínimo dão 1 bilhão?", "gancho": "Um salário mínimo por mês.", "narracao": "Não é o que parece.", "fatos": [], "texto_capa": "", "visuais": [],
         "desejo": {"motivo": "numero", "para": "quem gosta de um número absurdo na tela"}}
    voz = {"duracao": 20, "frases": [{"texto": "Um.", "ini": 0, "fim": 1}]}

    def confere():
        ctx.salvar("05_roteiro", _r(s))
        ctx.salvar("04_dossie", {"fatos": []})
        ctx.salvar("08_shorts", {"shorts": [{"arquivo": "short1.mp4"}]})
        ctx.salvar("07_voz", {"shorts": [voz], "longo": voz})
        d = {k: ctx.ler(k) for k in ("05_roteiro", "04_dossie", "08_shorts", "07_voz")} | {
            "01_radar": {"youtube": []}, "03_combo": {}, "03_estrategia": {"escolhida": {"pilar": "F"}}, "06_titulo": {"escolhido": "O longo", "texto_thumbnail": ""}, "08_edicao": {"creditos": []}, "09_metadados": {}}
        return pipeline.shorts_avulsos(ctx)[1], pipeline._checar(ctx, d)
    return N(s=s, confere=confere)


def test_short_que_sai_com_o_longo_passa_pelas_mesmas_travas(ctx, travas):
    travas.s["visuais"] = [{**direcao.VAZIO, "tipo": "tela", "texto": "p", "trecho": "", "fatos": []}]
    travas.s.pop("desejo")
    ficha = ctx.pasta / "telas" / "p" / "ficha.json"
    ficha.parent.mkdir(parents=True)
    ficha.write_text(json.dumps({"em_ingles_visivel": True}), encoding="utf-8")
    so, junto = travas.confere()
    for r in (so, junto):
        assert "deixa inglês à vista" in r["paginas"][0] and "falta a legenda em inglês" in r["legenda_en"][0] and r["desejo"]
    assert set(pipeline._travas_do_short(ctx, _r(), {"fatos": []}, [], [], {}, [], "C", [], set())) <= set(so) & set(junto)
    assert any(e.startswith("longo: falta") for e in junto["legenda_en"]) and len(so["legenda_en"]) == 1  # o longo também leva a dele


def test_dinheiro_virado_em_numero_absurdo_passa_e_promessa_de_ganho_nao(travas):
    for r in travas.confere():
        assert r["sensivel"] == r["desejo"] == []
    travas.s["narracao"] = "Não é salário: é renda extra."
    for r in travas.confere():
        assert "promessa de ganho" in r["sensivel"][0]


def test_peca_no_registro_nao_repete_o_proprio_titulo(ctx, travas):
    travas.s["titulo"] = "Furo da panela: para que serve?"
    ctx.salvar("09_shorts", [{"n": 1, "id": "meu"}])
    registrada = lambda i: (ctx.raiz / "REGISTRO_PECAS.json").write_text(json.dumps({"pecas": [{"id": i, "titulo": travas.s["titulo"], "conta": "C", "formato": "Short", "publicado": "2026-12-01T00:00:00Z"}]}), encoding="utf-8")
    registrada("meu")
    assert all(r["formula"] == [] for r in travas.confere())
    registrada("outro")
    assert all("molde repetido" in r["formula"][0] for r in travas.confere())


def test_duas_postagens_ao_mesmo_tempo_a_segunda_para(ctx, monkeypatch):
    monkeypatch.setattr(pipeline, "contexto", lambda *a: ctx)
    monkeypatch.setattr(pipeline, "RAIZ", ctx.raiz)
    monkeypatch.setattr(pipeline.youtube, "canal", lambda *a: pytest.fail("chegou ao YouTube"))
    ctx.cfg["publicacao"]["longo_com_ordem"] = {"dia": datetime.now(registro.SP).date().isoformat(), "ordem": "pode"}
    with pipeline.Trava(ctx.raiz / "data" / "ciclo.trava"):
        for chama in (pipeline.postar, pipeline.postar_longo):
            with pytest.raises(ErroModulo, match="em andamento"):
                chama(ctx.video_id)


def _entrada(ctx):
    for nome in ("short1.mp4", "short1_capa.jpg", "short1.srt", "short1.en.srt"):
        (ctx.pasta / nome).write_bytes(b"x")
    s = {"titulo": "A regra", "gancho": "Olhe.", "narracao": "Fim.", "visuais": [], "comentario": "E você?", "arquivo": "short1.mp4", "capa": "short1_capa.jpg"}
    return {"roteiro": {"shorts": [dict(s)]}, "shorts": [s], "metadados": {"titulo": "A regra", "tags": [], "descricoes": ["Olhe."]}}


@pytest.mark.parametrize("troca", ["capa", "legenda", "comentario"])
def test_capa_legenda_e_comentario_entram_no_selo(ctx, troca):
    e = _entrada(ctx)
    a09_publicador.selar(ctx, e)
    a09_publicador.exigir_selo(ctx, e)
    {"capa": lambda: (ctx.pasta / "short1_capa.jpg").write_bytes(b"y"), "legenda": lambda: (ctx.pasta / "short1.en.srt").write_bytes(b"y"),
     "comentario": lambda: e["roteiro"]["shorts"][0].update(comentario="Outro?")}[troca]()
    with pytest.raises(ErroModulo, match="mudou depois"):
        a09_publicador.exigir_selo(ctx, e)


@pytest.mark.parametrize("some", ["short1.mp4", "short1_capa.jpg"])
def test_sem_o_video_ou_a_capa_nao_ha_selo(ctx, some):
    e = _entrada(ctx)
    (ctx.pasta / some).unlink()
    with pytest.raises(ErroModulo, match=some):
        a09_publicador.selar(ctx, e)


# ---- publicação, com o YouTube de mentira

def _video(titulo, horas=0, estado="public", vid="v"):
    return {"id": vid, "snippet": {"title": titulo, "publishedAt": (datetime.now(timezone.utc) - timedelta(hours=horas)).isoformat()}, "status": {"privacyStatus": estado}}


@pytest.fixture
def canal(ctx, monkeypatch):
    enviados, videos, dono = [], [], [ctx.cfg["canal"]["id"]]
    ctx.cfg["publicacao"]["lote_extra"] = {}
    monkeypatch.setattr(a09_publicador, "_ultimos", lambda yt: videos)
    monkeypatch.setattr(a09_publicador, "_enviar", lambda yt, arq, titulo, *a: enviados.append(titulo) or f"id{len(enviados)}")
    for nome in ("leitura", "_capa_do_short", "_comentario_do_canal", "verificar"):
        monkeypatch.setattr(a09_publicador, nome, lambda *a, **k: None)
    monkeypatch.setattr(internacional, "enviar", lambda yt, vid, trad, arq, idioma: None)
    yt = N(channels=lambda: N(list=lambda **k: N(execute=lambda: {"items": [{"id": dono[0]}]})))
    return N(yt=yt, enviados=enviados, videos=videos, dono=dono)


def test_maximo_de_tres_shorts_por_dia_contado_no_canal(ctx, canal):
    e = _entrada(ctx)
    a09_publicador.selar(ctx, e)
    canal.videos += [_video(f"{n} #Shorts") for n in range(3)] + [_video("ontem #Shorts", 30), _video("longo"), _video("privado #Shorts", estado="private")]
    with pytest.raises(ErroModulo, match="cadência: 3 Short"):
        a09_publicador.avulso(ctx, canal.yt, e)
    with pytest.raises(ErroModulo, match="cadência"):
        a09_publicador.avulso(ctx, canal.yt, e, 0)  # quem chama não consegue diminuir a conta
    canal.videos.pop(0)
    with pytest.raises(ErroModulo, match="cadência"):
        a09_publicador.avulso(ctx, canal.yt, e, 3)
    assert canal.enviados == []
    r = a09_publicador.avulso(ctx, canal.yt, e)
    assert canal.enviados == ["A regra #Shorts"] and r["pendente"] == [] and r["shorts"][0]["legenda_pt"] and r["shorts"][0]["legenda_en"]


def test_lote_extra_continua_valendo_so_no_dia_dele(ctx, canal):
    from zoneinfo import ZoneInfo
    e = _entrada(ctx)
    a09_publicador.selar(ctx, e)
    canal.videos += [_video(f"{n} #Shorts") for n in range(3)]
    ctx.cfg["publicacao"]["lote_extra"] = {"dia": datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat(), "shorts": 1, "ordem": "pode"}
    assert a09_publicador.avulso(ctx, canal.yt, e)["shorts"]


def test_video_que_ja_esta_no_canal_ou_foi_refeito_nao_sobe(ctx, canal):
    e = _entrada(ctx)
    a09_publicador.selar(ctx, e)
    canal.videos.append(_video("A regra #Shorts", 300, vid="velho"))
    with pytest.raises(ErroModulo, match="youtu.be/velho"):
        a09_publicador.avulso(ctx, canal.yt, e)
    canal.videos.clear()
    nova = ctx.raiz / "roteiros" / ctx.video_id / "substituido_por.txt"
    nova.parent.mkdir(parents=True)
    nova.write_text("outra", encoding="utf-8")
    with pytest.raises(ErroModulo, match="foi refeita"):
        a09_publicador.avulso(ctx, canal.yt, e)
    assert canal.enviados == []


def test_login_de_outro_canal_nao_publica(ctx, canal):
    e = _entrada(ctx)
    a09_publicador.selar(ctx, e)
    canal.dono[0] = "outro"
    with pytest.raises(ErroModulo, match="outro canal"):
        a09_publicador.avulso(ctx, canal.yt, e)
    ctx.conta = "roberto"  # a ficha desta conta ainda não tem id: o do Império, herdado, não pode valer para ela
    ctx.cfg["contas"]["roberto"].pop("id", None)
    with pytest.raises(ErroModulo, match="falta o id"):
        a09_publicador.conferir_canal(ctx, canal.yt)
    ctx.cfg["contas"]["roberto"]["id"] = "outro"
    a09_publicador.conferir_canal(ctx, canal.yt)


def test_legenda_que_falha_vira_pendencia_e_nao_derruba_a_postagem(ctx, canal, monkeypatch):
    e = _entrada(ctx)
    a09_publicador.selar(ctx, e)

    def cai(yt, vid, trad, arq, idioma):
        raise RuntimeError("fora do ar")
    monkeypatch.setattr(internacional, "enviar", cai)
    r = a09_publicador.avulso(ctx, canal.yt, e)
    assert len(r["pendente"]) == 2 and "legenda en do short 1: fora do ar" in r["pendente"]
    monkeypatch.setattr(internacional, "enviar", lambda *a: None)
    assert a09_publicador.avulso(ctx, canal.yt, e)["pendente"] == [] and len(canal.enviados) == 1  # ao retomar, só a legenda


def test_longo_so_sai_com_ordem_do_dia(ctx, monkeypatch):
    monkeypatch.setattr(pipeline, "contexto", lambda *a: ctx)
    monkeypatch.setattr(pipeline, "_executar", lambda *a: pytest.fail("produziu sem ordem"))
    for ordem in ({}, None, {"dia": "2020-01-01", "ordem": "velha"}):
        ctx.cfg["publicacao"]["longo_com_ordem"] = ordem
        with pytest.raises(ErroModulo, match="aguarda ordem"):
            pipeline.ciclo(False)


def test_nenhum_horario_automatico_produz_ou_posta():
    import yaml
    from src.core.config import RAIZ
    fluxo = (RAIZ / ".github" / "workflows" / "imperio.yml").read_text(encoding="utf-8")
    assert [c["cron"] for c in yaml.safe_load(fluxo)[True]["schedule"]] == ["0 23 * * *"] and 'comando="${MANUAL:-analisar}"' in fluxo


def test_descricao_so_fala_de_investimento_quando_o_tema_e_dinheiro(ctx):
    d = lambda **k: a09_publicador.descricao_short(ctx, {"gancho": "Olhe.", "narracao": "", "visuais": [], **k}, "x", None)
    aviso = ctx.cfg["canal"]["aviso"]
    assert aviso not in d(narracao="O furo da panela.") and aviso in d(narracao="O Pix mudou.")
    for fala in ("Ele pulou com o dinheiro.", "O pneu gasta. Ele gastou.", "O banco do carro.", "Foi por conta de um furo."):
        assert aviso not in d(narracao=fala), fala
    for fala in ("O banco ficou com o dinheiro.", "O dinheiro não cobre: o prejuízo foi grande.", "Quem fica com o dinheiro? São 2 bilhões.", "O salário subiu."):
        assert aviso in d(narracao=fala), fala
    cheia = d(resumo="Os fios são borracha.", hashtags=["pneu", "curiosidade boa", "terceira"])
    assert cheia.split("\n")[2] == "Os fios são borracha." and cheia.endswith("#Pneu #CuriosidadeBoa")


def test_carrossel_so_fala_de_investimento_quando_o_tema_e_dinheiro(ctx, monkeypatch):
    a11 = pipeline.a11_reaproveitador
    monkeypatch.setattr(a11.a08_editor, "montar", lambda *a, **k: {"arquivo": "short1.mp4", "trilha": "t", "fundo_capa": "f.jpg"})
    monkeypatch.setattr(a11.animacao, "capa_vertical", lambda *a: None)
    monkeypatch.setattr(a11.som, "anteriores", lambda p: [])
    monkeypatch.setattr(a11.anuncio, "cabe", lambda c, s: False)

    def texto(fala, blocos=()):
        r = {**_r(_short(narracao=fala)), "tese": "T", "blocos": list(blocos)}
        a11.executar(ctx, {"roteiro": r, "voz": {"shorts": [{"duracao": 1}]}, "combo": {"paleta": "x"}, "dossie": {}, "titulo": {"escolhido": "X"}})
        return (ctx.pasta / "carrossel.md").read_text(encoding="utf-8")
    aviso = ctx.cfg["canal"]["aviso"]
    assert aviso not in texto("O nervo manda.") and aviso not in texto("Ele pulou com o dinheiro.") and aviso in texto("O Pix mudou.")
    assert aviso in texto("O nervo manda.", [{"titulo": "A", "mini_gancho": "B"}])  # o do vídeo longo acompanha a descrição dele


# ---- envio que parou no meio

def test_short_de_peca_com_longo_espera_o_longo_ficar_publico(ctx, canal, monkeypatch):
    estado, itens = {"longo": "private"}, lambda **k: N(execute=lambda: {"items": [{"status": {"privacyStatus": estado[k["id"]]}}] if k["id"] in estado else []})
    canal.yt.videos = lambda: N(list=itens)
    monkeypatch.setattr(pipeline, "contexto", lambda *a: ctx)
    monkeypatch.setattr(pipeline, "RAIZ", ctx.raiz)
    monkeypatch.setattr(pipeline.youtube, "canal", lambda *a: canal.yt)
    e = _entrada(ctx)
    ctx.salvar("05_roteiro", {**_r(_short()), "blocos": [{"titulo": "A"}]})
    monkeypatch.setattr(pipeline, "shorts_avulsos", lambda c: pytest.fail("gastou com as travas"))
    with pytest.raises(ErroModulo, match="não está público"):  # o longo nem subiu
        pipeline.postar(ctx.video_id)
    ctx.db.salvar_video(ctx.video_id, youtube_id="longo", titulo="O longo")
    with pytest.raises(ErroModulo, match="não está público"):
        pipeline.postar(ctx.video_id)
    a09_publicador.selar(ctx, e)
    with pytest.raises(ErroModulo, match="não está público"):  # nem por script que chama o publicador direto
        a09_publicador.avulso(ctx, canal.yt, e)
    assert canal.enviados == []
    estado["longo"] = "public"
    monkeypatch.setattr(pipeline, "shorts_avulsos", lambda c: (e, {}))
    pipeline.postar(ctx.video_id)
    assert canal.enviados == ["A regra #Shorts"]


def test_descricao_do_short_leva_o_link_do_longo_da_peca(ctx, travas):
    travas.confere()
    descricao = lambda: pipeline.shorts_avulsos(ctx)[0]["metadados"]["descricoes"][0]
    assert "Vídeo completo" not in descricao()
    ctx.db.salvar_video(ctx.video_id, youtube_id="longo", titulo="O longo")
    assert "Vídeo completo: https://youtu.be/longo" in descricao()


@pytest.fixture
def perdido(ctx, canal, monkeypatch):
    """O Short subiu, mas a resposta do envio se perdeu: 09_shorts ficou vazio."""
    e, ouvidos = _entrada(ctx), []
    a09_publicador.selar(ctx, e)
    envia = a09_publicador._enviar

    def cai(*a):
        raise ErroModulo("a internet caiu no envio") from OSError("caiu")
    monkeypatch.setattr(a09_publicador, "_enviar", cai)
    with pytest.raises(ErroModulo, match="internet caiu"):
        a09_publicador.avulso(ctx, canal.yt, e)
    monkeypatch.setattr(a09_publicador, "_enviar", envia)
    monkeypatch.setattr(a09_publicador, "_processado", lambda *a: True)
    monkeypatch.setattr(a09_publicador, "_capa_do_short", lambda c, yt, s, feito: ouvidos.append(feito["id"]))
    assert ctx.ler("09_shorts") is None and ctx.ler("09_envio")["titulo"] == "A regra #Shorts"
    return N(avulso=lambda: a09_publicador.avulso(ctx, canal.yt, e), capas=ouvidos)


def test_short_que_subiu_sem_resposta_e_adotado_e_completado(ctx, canal, perdido):
    canal.videos.append(_video("A regra #Shorts", vid="perdido"))
    r = perdido.avulso()
    assert canal.enviados == [] and r["shorts"][0]["id"] == "perdido" and perdido.capas == ["perdido"] and r["shorts"][0]["legenda_en"] and ctx.ler("09_envio") is None
    assert perdido.avulso()["shorts"][0]["id"] == "perdido" and canal.enviados == []


def test_envio_sem_resposta_espera_o_canal_antes_de_mandar_outro(ctx, canal, perdido):
    with pytest.raises(ErroModulo, match="espere 15 minutos"):
        perdido.avulso()
    assert canal.enviados == []
    antes = (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()
    ctx.salvar("09_envio", {**ctx.ler("09_envio"), "hora": antes, "parou": antes})
    assert perdido.avulso()["shorts"][0]["id"] == "id1" and canal.enviados == ["A regra #Shorts"]


@pytest.mark.parametrize("caso", ["privado", "incompleto", "outro titulo", "dois"])
def test_sobra_de_envio_que_nao_da_para_adotar_para_e_pede_conferencia(ctx, canal, perdido, monkeypatch, caso):
    canal.videos.append(_video("A regra #Shorts", vid="a", estado="private" if caso == "privado" else "public"))
    if caso == "incompleto":
        monkeypatch.setattr(a09_publicador, "_processado", lambda *a: False)
    if caso == "outro titulo":  # o título mudou depois do envio que se perdeu
        canal.videos[0]["snippet"]["title"] = "A regra antiga #Shorts"
        ctx.salvar("09_envio", {**ctx.ler("09_envio"), "titulo": "A regra antiga #Shorts"})
    if caso == "dois":
        canal.videos.append(_video("A regra #Shorts", vid="b"))
    with pytest.raises(ErroModulo, match="confira no YouTube Studio"):
        perdido.avulso()
    assert canal.enviados == [] and ctx.ler("09_shorts") is None


def test_video_velho_com_o_mesmo_titulo_nao_e_adotado(ctx, canal, perdido):
    canal.videos.append(_video("A regra #Shorts", 300, vid="velho"))
    antes = (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()
    ctx.salvar("09_envio", {**ctx.ler("09_envio"), "hora": antes, "parou": antes})
    with pytest.raises(ErroModulo, match="já está no canal: https://youtu.be/velho"):
        perdido.avulso()
    assert canal.enviados == []


def test_envio_recusado_pelo_youtube_nao_deixa_espera(ctx, canal, monkeypatch):
    from googleapiclient.errors import HttpError
    e, envia = _entrada(ctx), a09_publicador._enviar
    a09_publicador.selar(ctx, e)

    def nega(*a):
        raise ErroModulo("YouTube recusou o envio") from HttpError(N(status=400, reason="x"), b"{}")
    monkeypatch.setattr(a09_publicador, "_enviar", nega)
    with pytest.raises(ErroModulo, match="recusou o envio"):
        a09_publicador.avulso(ctx, canal.yt, e)
    monkeypatch.setattr(a09_publicador, "_enviar", envia)
    assert a09_publicador.avulso(ctx, canal.yt, e)["shorts"] and len(canal.enviados) == 1


# ---- registro

def test_registro_separa_shorts_por_familia_e_motivo(tmp_path):
    (tmp_path / "fila_shorts.yaml").write_text("itens:\n- {video: a, familia: objeto, desejo: {motivo: segredo}}\n- {video: b, familia: objeto, desejo: {motivo: segredo}}\n- {titulo: sem video}\n", encoding="utf-8")
    agora = datetime(2027, 1, 5, tzinfo=timezone.utc)
    p = lambda i, views, dia, v: {"id": i, "formato": "Short", "views": views, "publicado": f"2027-01-0{dia}T00:00:00Z", "na_virada": v}
    l = registro.por_familia(registro.da_fila(tmp_path, [p("a", 100, 1, 80.0), p("b", 300, 4, 60.0), p("c", 9, 1, None)]), agora)
    assert [(x["grupo"], x["pecas"], x["mediana"], x["na_virada"]) for x in l] == [("família: objeto", 1, 100, 80.0), ("motivo: segredo", 1, 100, 80.0)]  # a de ontem espera 48 horas
