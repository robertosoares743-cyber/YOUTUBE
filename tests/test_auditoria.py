"""Travas e registros que nasceram das correções da auditoria de 28/12/2026 (AUDITORIA_CORRECOES.md)."""
import copy
import json
from types import SimpleNamespace as N

import pytest

from src import direcao, gates, pacote, registro
from src.agents import a07_voz, a09_publicador
from src.core import fala
from src.core.erros import ErroModulo

DIC = {"rockstar": "Róquistar", "take-two": "Têik Tu", "internet": ""}


def test_palavra_estrangeira_so_passa_depois_de_conferida(roteiro):
    roteiro["blocos"][1]["narracao"] += " A Rockstar pertence à Take-Two, diz a Bloomberg."
    erros = gates.pronuncia(roteiro, DIC)
    assert len(erros) == 1 and "Bloomberg" in erros[0] and "Rockstar" not in erros[0]
    assert gates.pronuncia(roteiro, {**DIC, "bloomberg": "Blúmberg"}) == []


def test_pronuncia_so_olha_o_que_a_voz_le(roteiro):
    roteiro["shorts"][0].update(titulo="A Bloomberg contou US$ 5", texto_capa="Kotaku", destaque_capa="US$ 5", resumo="Lido na Bloomberg.")
    assert gates.pronuncia(roteiro, DIC) == []
    roteiro["shorts"][0]["gancho"] = "A Bloomberg contou."
    roteiro["shorts"][1]["narracao"] += " Foram US$ 5."
    assert [e.split(":")[0] for e in gates.pronuncia(roteiro, DIC)] == ["short 1", "short 2"]


def test_voz_le_a_grafia_conferida_e_sigla_curta_nao_e_suspeita():
    assert fala.falavel("A Rockstar e a Take-Two na internet.", DIC) == "A Róquistar e a Têik Tu na internet."
    assert fala.suspeitas("O PIX, a CVM e o GTA no Kotaku", DIC) == ["Kotaku"]
    assert "rockstar" in fala.conferidas() and fala.suspeitas("A Rockstar lançou GTA VI no PlayStation e no Xbox.") == []


def test_frase_na_tela_precisa_de_fato(roteiro):
    v = roteiro["blocos"][1]["visuais"][0]
    v.update(tipo="documento", texto="A empresa prometeu devolver o dinheiro a todos", fatos=[])
    assert "sem fato" in gates.tela(roteiro)[0]
    v["fatos"] = ["F2"]
    assert gates.tela(roteiro) == []
    v.update(texto="Só um rótulo", fatos=[])
    assert gates.tela(roteiro) == []


def _com_cta(roteiro):
    r = copy.deepcopy(roteiro)
    r["blocos"][1]["narracao"] += " Se isso já ajudou, se inscreva: amanhã sai a conta completa."
    r["cta"] = "Se inscreva: no próximo vídeo, a empresa que fez o caminho contrário."
    for b in (r["blocos"][1], r["blocos"][2]):
        b["visuais"].append({**b["visuais"][0], "tipo": "cena", "titulo": "Inscreva-se: amanhã tem a conta completa", "series": [], "rotulos": [], "fatos": []})
    return r


def test_pedido_de_inscricao_no_padrao_passa(roteiro):
    r = _com_cta(roteiro)
    assert gates.cta(r) == []
    assert gates.posicao_cta(r) == {"meio": [2], "final": True, "shorts": []}


def test_pedido_generico_no_comeco_ou_em_dobro_reprova(roteiro):
    assert any("falta o pedido de inscrição no meio" in e for e in gates.cta(roteiro))  # o roteiro antigo, só com pergunta no fim
    r = _com_cta(roteiro)
    r["gancho"] += " Já se inscreva no canal."
    assert any("primeiros 30 segundos" in e for e in gates.cta(r))
    r = _com_cta(roteiro)
    r["cta"] = "Conte nos comentários e se inscreva para mais conteúdo."
    erros = " | ".join(gates.cta(r))
    assert "mais de um pedido" in erros and "motivo concreto" in erros and "genérico" in erros
    r = _com_cta(roteiro)
    r["blocos"][1]["visuais"].pop()
    assert any("não aparece na tela" in e for e in gates.cta(r))


def test_short_faz_um_pedido_so_e_na_ultima_frase(roteiro):
    r = _com_cta(roteiro)
    r["shorts"][0]["narracao"] = "Mande para um amigo. A receita foi de R$ 38 bilhões em 2024."
    r["shorts"][1]["narracao"] += " Comente e se inscreva: amanhã tem mais."
    r["shorts"][2]["narracao"] += " Se inscreva no canal."
    erros = gates.cta(r)
    assert any(e.startswith("short 1: o pedido só pode ser a última frase") for e in erros)
    assert any(e.startswith("short 2: mais de um pedido") for e in erros)
    assert any(e.startswith("short 3: pedido de inscrição sem motivo") for e in erros)


def test_titulo_em_molde_repetido_reprova():
    antigos = ["O número que resume: GTA VI como negócio", "Por que o Pix incomoda os Estados Unidos?"]
    assert "molde repetido" in gates.formula(["O número que resume: o Pix"], antigos)[0]
    assert gates.formula(["Quanto custa GTA VI no Japão?", "GTA VI: pagar agora ou esperar?"], antigos) == []
    assert "começam iguais" in gates.formula(["Verdade ou exagero sobre o Pix", "Verdade ou exagero sobre a IA"], [])[0]


def test_mesma_peca_nao_sai_em_duas_contas(ctx):
    pecas = [{"conta": "Pixel Aceso", "titulo": "GTA 6 Online: por que a Rockstar está segurando?"},
             {"conta": "Império em Jogo", "titulo": "Por que o Pix incomoda os Estados Unidos?"}]
    texto = "Em novembro a Take-Two publicou a lista dos seus lançamentos e da Rockstar só havia uma linha no documento inteiro, o próprio jogo."
    guardados = [("Pixel Aceso", "GTA 6 Online", texto, ["Cadê o online"]), (None, "Roteiro antigo", "outro assunto " * 20, [])]
    eu = "Império em Jogo"
    assert gates.entre_contas(ctx.cfg, eu, ["Preço de GTA VI no Brasil"], ["texto novo " * 30], ["R$ 449"], pecas, guardados) == []
    erros = gates.entre_contas(ctx.cfg, eu, ["GTA 6 Online: por que a Rockstar está segurando tanto?"], [texto], ["Cadê o online"], pecas, guardados)
    assert len(erros) == 3 and "outra conta" in erros[0] and "repete trechos" in erros[1] and "capa" in erros[2]
    assert gates.entre_contas(ctx.cfg, eu, ["Por que o Pix incomoda os Estados Unidos?"], ["x"], [], pecas, []) == []  # a própria conta não conta


def test_foto_e_video_reais_contam_em_separado(roteiro):
    for n, b in enumerate(roteiro["blocos"]):
        b["visuais"] = [{**b["visuais"][0], "tipo": "foto", "broll": "oficial:jogo/cena" if n == 0 else "prédio", "trecho": ""}]
    roteiro["shorts"] = []
    (onde, foto, video), = direcao.foto_e_video(roteiro, lambda v: v["broll"].startswith("oficial:"))
    assert onde == "vídeo" and 0 < video < foto and abs(foto + video - 1) < 1e-9
    assert "vídeo real" in gates.movimento([("vídeo", .9, .05)], .15)[0].replace("imagem real em movimento", "vídeo real")
    assert gates.movimento([("Short 1", .5, .4)], .15) == []
    assert gates.movimento([("vídeo", .9, 0)], .15)  # não haver vídeo oficial deixou de ser desculpa (auditoria de 29/12/2026)


def test_cadencia_segura_o_segundo_longo_do_dia(ctx):
    a09_publicador.cadencia(ctx, 0, "2026-12-29")
    with pytest.raises(ErroModulo, match="cadência"):
        a09_publicador.cadencia(ctx, 1, "2026-12-29")
    ctx.cfg["publicacao"]["lote_extra"] = {"dia": "2026-12-29", "longos": 2, "ordem": "pode postar os três"}
    a09_publicador.cadencia(ctx, 2, "2026-12-29")
    with pytest.raises(ErroModulo):
        a09_publicador.cadencia(ctx, 1, "2026-12-30")  # a ordem vale só para o dia dela


def test_do_decimo_short_do_dia_em_diante_nao_sai_nem_com_lote(ctx):
    """O teto estava só na documentação: em 30/12/2026 o 10º Short do dia foi ao ar."""
    ctx.cfg["publicacao"]["lote_extra"] = {"dia": "2026-12-30", "shorts": 8, "ordem": "crie 10 shorts e poste"}
    a09_publicador.cadencia(ctx, 8, "2026-12-30", "shorts")
    with pytest.raises(ErroModulo, match="Shorts no ar"):
        a09_publicador.cadencia(ctx, 9, "2026-12-30", "shorts")


def test_video_recusado_pelo_youtube_volta_a_privado():
    mudou = []
    yt = lambda st: N(videos=lambda: N(list=lambda **k: N(execute=lambda: {"items": [{"status": st}]}),
                                        update=lambda **k: N(execute=lambda: mudou.append(k["body"]))))
    assert a09_publicador.verificar(yt({"uploadStatus": "processed"}), "v", lambda *a: True) == {"processado": True, "situacao": "processed"}
    with pytest.raises(ErroModulo, match="recusou"):
        a09_publicador.verificar(yt({"uploadStatus": "rejected", "rejectionReason": "copyright"}), "v", lambda *a: True)
    assert mudou == [{"id": "v", "status": {"privacyStatus": "private"}}]


def test_ficha_da_voz_traz_motor_voz_e_licenca(ctx):
    f = a07_voz.ficha(ctx.cfg)
    assert f["motor"] == "Piper" and f["voz"] == "pt_BR-faber-medium" and f["licenca"].startswith("CC0")
    with pytest.raises(ErroModulo, match="licença"):
        a07_voz.modelo_piper("pt_BR-desconhecida-medium")


def _video(vid, titulo, dur, views, status="processed"):
    return {"id": vid, "snippet": {"title": titulo, "publishedAt": "2026-12-28T17:00:00Z", "thumbnails": {"maxres": {}}},
            "status": {"uploadStatus": status, "privacyStatus": "public"}, "contentDetails": {"duration": dur}, "statistics": {"viewCount": str(views)}}


def test_registro_por_peca_traz_conta_formato_verificacao_e_metricas(tmp_path):
    a = registro.peca(_video("a" * 11, "GTA VI custa caro? #Shorts", "PT38S", 200), "Império em Jogo", {"views": 100, "retencao": 60.0, "inscritos": 2})
    b = registro.peca(_video("b" * 11, "Por que o Pix incomoda os Estados Unidos?", "PT10M44S", 50), "Império em Jogo")
    c = registro.peca(_video("c" * 11, "GTA 6 Online", "PT10M", 7, "rejected"), "Pixel Aceso")
    assert (a["formato"], a["tema"], a["duracao_s"], a["verificacao"]) == ("Short", "GTA VI", 38, "ok")
    assert (b["formato"], b["tema"], b["duracao_s"]) == ("longo", "negócios e tecnologia", 644) and c["verificacao"].startswith("rejected")
    linha = next(r for r in registro.resumo([a, b, c]) if r["grupo"] == "Short")
    assert linha["retencao"] == 60.0 and linha["inscritos_100"] == 2.0 and linha["medidas"] == 1
    d = {"canal": {"conta": "Império em Jogo", "inscritos": 19, "views": 250, "monetizado": False}, "medido_ate": "2026-12-26", "pecas": [a, b, c]}
    registro.gravar(tmp_path, d, "28/12/2026, 21h00")
    texto = (tmp_path / "REGISTRO_PECAS.md").read_text(encoding="utf-8")
    assert "Faltam 981 inscritos" in texto and "1 de 2 peças (50%)" in texto and "| Pixel Aceso | longo |" in texto
    assert registro.hoje(registro.pecas(tmp_path), "Império em Jogo", "longo", "2026-12-28") == 1
    assert registro.hoje(registro.pecas(tmp_path), "Império em Jogo", "longo", "2026-12-29") == 0


def test_pacote_guarda_conta_voz_e_pedido_de_inscricao(tmp_path, roteiro, dossie, ctx):
    r = _com_cta(roteiro)
    ficha = {"conta": "Império em Jogo", "voz": a07_voz.ficha(ctx.cfg), "cta": gates.posicao_cta(r), "capa": {"longo": "Cresceu e perdeu", "shorts": []}}
    pasta = pacote.gravar(tmp_path, "20261229-0900", "Título", r, dossie, {}, ficha)
    md = (pasta / "roteiro.md").read_text(encoding="utf-8")
    assert "- **Conta:** Império em Jogo" in md and "Piper, pt_BR-faber-medium. Licença: CC0" in md and "bloco(s) 2" in md
    assert json.loads((pasta / "peca.json").read_text(encoding="utf-8"))["conta"] == "Império em Jogo"
    (conta, titulo, texto, capas), = pacote.guardados(tmp_path)
    assert (conta, titulo, capas) == ("Império em Jogo", "Título", ["Cresceu e perdeu"]) and "R$ 38 bilhões" in texto
    assert pacote.guardados(tmp_path, fora="20261229-0900") == []


def test_traducao_acompanha_a_original_e_nao_muda_numero(ctx):
    from src import internacional as i
    frases = [{"texto": "GTA VI vendeu US$ 3,79 bilhões em 1 dia.", "ini": 0.0, "fim": 3.0}, {"texto": "É recorde.", "ini": 3.3, "fim": 4.2}]
    boa = {"titulo": "How GTA VI sold $3.79 billion", "descricao": "Sources below.", "frases": ["GTA VI sold $3.79 billion in 1 day.", "It is a record."]}
    assert i.conferir(ctx.cfg, frases, boa, "en") == []
    assert "números" in i.conferir(ctx.cfg, frases, {**boa, "frases": ["GTA VI sold $4 billion in 1 day.", "It is a record."]}, "en")[0]
    assert "frases" in i.conferir(ctx.cfg, frases, {**boa, "frases": ["One."]}, "en")[0]
    assert any("fora de internacional.idiomas" in e for e in i.conferir(ctx.cfg, frases, boa, "de"))
    assert i.viaja(ctx.cfg, "jogos") and not i.viaja(ctx.cfg, "negocios")
    assert i.legenda(frases, boa["frases"]).startswith("1\n00:00:00,000 --> 00:00:03,000\nGTA VI sold")
    # legenda em inglês em todo vídeo (pedido de 29/12/2026): só a faixa opcional, sem título, descrição nem voz
    assert ctx.cfg["internacional"]["legenda_em_todos"] is True
    so = {"frases": boa["frases"]}
    assert i.conferir(ctx.cfg, frases, so, "en", so_legenda=True) == [] and i.conferir(ctx.cfg, frases, so, "en") != []
    assert "números" in i.conferir(ctx.cfg, frases, {"frases": ["GTA VI sold $4 billion in 1 day.", "It is a record."]}, "en", so_legenda=True)[0]
    ctx.salvar("longo.en", so)
    r = i.gerar(ctx, "longo", {"frases": frases, "duracao": 4.3}, so_legenda=True)
    assert r["so_legenda"] and (ctx.pasta / "longo.en.srt").read_text(encoding="utf-8").count("-->") == 2 and not (ctx.pasta / "longo.en.wav").exists()


def test_dublagem_tem_a_duracao_da_peca_e_recusa_frase_que_nao_cabe(ctx):
    import wave

    import numpy as np

    from src import internacional as i
    frases = [{"texto": "a", "ini": 0.0, "fim": 2.0}, {"texto": "b", "ini": 2.3, "fim": 4.0}]
    som = lambda seg: (lambda t, ritmo: np.full(int(seg * ritmo * 22050), 1000, np.int16))
    r = i.dublar(ctx, frases, ["x", "y"], 4.3, "en_US-joe-medium", ctx.pasta / "p.en.wav", som(1.5))
    with wave.open(str(ctx.pasta / "p.en.wav")) as w:
        assert abs(w.getnframes() / 22050 - 4.3) < 0.01 and r["apertadas"] == [] and r["licenca"].startswith("CC0")
    assert i.dublar(ctx, frases, ["x", "y"], 4.3, "en_US-joe-medium", ctx.pasta / "p.en.wav", som(2.4))["apertadas"] == [1, 2]
    with pytest.raises(ErroModulo, match="Encurte"):
        i.dublar(ctx, frases, ["x", "y"], 4.3, "en_US-joe-medium", ctx.pasta / "p.en.wav", som(5))


def test_tema_sem_anuncio_fica_em_um_de_cada_cinco_videos(ctx):
    from src.agents import a03_estrategista as a03
    assert ctx.cfg["estrategia"]["sem_receita"] == {"quem": "GTA|Rockstar|Red Dead", "maximo": 1, "em_cada": 5}
    assert a03.sem_receita(ctx.cfg, "GTA VI") and a03.sem_receita(ctx.cfg, "Rockstar Games") and not a03.sem_receita(ctx.cfg, "Nubank")
    pagos = [{"empresa": e, "pilar": "A"} for e in ("Nubank", "OpenAI", "Nvidia", "Roblox")]
    assert not a03.cota_cheia(ctx.cfg, pagos)
    assert a03.cota_cheia(ctx.cfg, [{"empresa": "GTA VI", "pilar": "G"}] + pagos[:3])
    assert a03.cota_cheia(ctx.cfg, pagos[:3] + [{"empresa": "GTA VI", "pilar": "G"}])
    assert not a03.cota_cheia(ctx.cfg, pagos + [{"empresa": "GTA VI", "pilar": "G"}])


def test_tema_geral_entra_pelo_pilar_h_e_barra_manchete_policial(ctx, monkeypatch):
    """TEMAS_AMPLOS.md (29/12/2026): pessoa pública e futebol viram pauta; acusação sem documento, não."""
    from src.core import demos
    from src.agents import a03_estrategista
    monkeypatch.setattr(demos, "livres", lambda db: [])
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    man = [{"titulo": "Jogador é investigado pela polícia após denúncia", "url": "https://x/1", "data": "2026-12-29"},
           {"titulo": "Jogador renova contrato e bate recorde de salário", "url": "https://x/2", "data": "2026-12-28"}]
    radar = {"empresas": [{"empresa": "Neymar", "setor": "futebol", "calor": 5, "mencoes": 2, "fontes": ["ge"], "manchetes": man, "cvm": None}], "youtube": None}
    p = a03_estrategista.avaliar(ctx.cfg, radar, [])[0]
    assert p["pilares"] == ["H"] and a03_estrategista._tema(p) == "geral"
    for n, pilar in enumerate("FGA"):  # depois de tecnologia, jogos e negócios, a vez é do tema geral
        ctx.db.salvar_video(f"v{n}", criado=f"2026-12-{n + 1:02d}T10:00:00-03:00", empresa=f"E{n}", pilar=pilar, youtube_id=f"yt{n}")
    e = a03_estrategista.escolher(ctx, [p])
    assert e["pilar"] == "H" and e["noticia"]["url"] == "https://x/2" and e["categoria"] == "24"
    assert a03_estrategista.noticia(ctx, {**p, "noticias": man[:1]}, "H") is None


def test_produto_so_em_short_e_so_em_tema_financeiro(roteiro):
    """Pedido do Matheus, 30/12/2026: tela dividida com o produto só em Short, nunca em vídeo longo, e só se o conteúdo for financeiro."""
    from src.core.config import carregar
    cfg = carregar()
    limpo = copy.deepcopy(roteiro)
    assert gates.produto(cfg, limpo) == []  # sem produto, nada a cobrar
    longo = copy.deepcopy(roteiro)
    longo["blocos"][1]["narracao"] += " Para anotar tudo, use a nossa planilha."
    assert any("vídeo longo" in e for e in gates.produto(cfg, longo))
    dividido = copy.deepcopy(roteiro)
    dividido["blocos"][0]["divisao"] = "metade"
    assert any("vídeo longo" in e for e in gates.produto(cfg, dividido))
    pix = copy.deepcopy(roteiro)
    pix["shorts"][0].update(titulo="Quem perde dinheiro quando você paga com Pix", gancho="Quando você paga com Pix, alguém deixa de ganhar.", divisao="metade",
                            narracao="A loja pagava 2,2% no cartão de crédito e 0,22% no Pix. A taxa é dividida entre o banco e a maquininha.")
    assert gates.produto(cfg, pix) == []
    # quantia no título também é assunto de dinheiro, desde que a fala continue sobre dinheiro
    quantia = copy.deepcopy(pix)
    quantia["shorts"][0].update(titulo="1 milhão são 11 dias. E 1 bilhão?", narracao="Agora em dinheiro, gastando mil reais por dia: 1 milhão acaba em mil dias.")
    assert gates.produto(cfg, quantia) == []
    quantia["shorts"][0].update(gancho="O vídeo passou de 1 bilhão de visualizações.", narracao="Ninguém esperava isso de um gato.")
    assert any("não é financeiro" in e for e in gates.produto(cfg, quantia))
    # o produto é só visual: a voz não fala dele, e a tela diz onde está o link
    falado = copy.deepcopy(pix)
    falado["shorts"][0]["narracao"] += " Nesta planilha você anota tudo."
    assert any("só visual" in e for e in gates.produto(cfg, falado))
    mudo = copy.deepcopy(cfg)
    mudo["produto"]["telas"].pop("comentario")
    assert any("comentário fixado" in e for e in gates.produto(mudo, pix))
    for aviso in ("publicidade • números de exemplo", "Números de exemplo", "Publicidade"):  # pedido de 30/12/2026
        etiqueta = copy.deepcopy(cfg)
        etiqueta["produto"]["telas"]["dinheiro"] = aviso
        assert any("linha de aviso" in e for e in gates.produto(etiqueta, pix)), aviso
    # tentar burlar: título financeiro com assunto de jogo; título de outra coisa; tema sem anúncio
    jogo = copy.deepcopy(pix)
    jogo["shorts"][0].update(titulo="O dinheiro escondido no mapa", gancho="Tem uma porta que ninguém abre.", narracao="O jogador abre a porta e acha a fase secreta.")
    assert any("não é financeiro" in e for e in gates.produto(cfg, jogo))
    outro = copy.deepcopy(pix)
    outro["shorts"][0].update(titulo="O novo celular dobra")
    assert any("não é financeiro" in e for e in gates.produto(cfg, outro))
    gta = copy.deepcopy(pix)
    gta["shorts"][0].update(titulo="Quanto dinheiro a Rockstar guardou no banco", gancho="A Rockstar guarda muito.", narracao="A Rockstar tem dinheiro no banco e paga juros.")
    assert any("sem anúncio" in e for e in gates.produto(cfg, gta))


# ---- Short avulso, sem vídeo longo (ordem do Matheus, 30/12/2026) ----

def _avulso(ctx, monkeypatch):
    ctx.pasta.mkdir(parents=True, exist_ok=True)
    (ctx.pasta / "short1.mp4").write_bytes(b"video")
    s = {"titulo": "A regra do Pix", "gancho": "Olhe.", "narracao": "Fim.", "visuais": [], "arquivo": "short1.mp4"}
    entrada = {"roteiro": {"shorts": [s]}, "shorts": [s], "metadados": {"titulo": s["titulo"], "tags": [], "descricoes": ["Olhe."]}}
    enviados = []
    monkeypatch.setattr(a09_publicador, "_enviar", lambda yt, arq, t, d, tags, st, *a: enviados.append(st) or "abc")
    for nome in ("leitura", "_capa_do_short", "_comentario_do_canal", "verificar", "conferir_canal"):
        monkeypatch.setattr(a09_publicador, nome, lambda *a, **k: None)
    for nome in ("_ultimos", "_legendas_do_short"):  # sem rede: o canal está vazio e as legendas entraram
        monkeypatch.setattr(a09_publicador, nome, lambda *a, **k: [])
    return entrada, enviados


def test_short_avulso_exige_selo_e_respeita_a_cadencia(ctx, monkeypatch):
    entrada, enviados = _avulso(ctx, monkeypatch)
    ctx.cfg["publicacao"]["lote_extra"] = {}
    with pytest.raises(ErroModulo, match="recusada"):
        a09_publicador.avulso(ctx, None, entrada, 0)
    a09_publicador.selar(ctx, entrada)
    with pytest.raises(ErroModulo, match="cadência"):
        a09_publicador.avulso(ctx, None, entrada, 3)
    assert not enviados
    assert a09_publicador.avulso(ctx, None, entrada, 2)["shorts"][0]["id"] == "abc" and enviados[0]["privacyStatus"] == "public"
    a09_publicador.avulso(ctx, None, entrada, 3)
    assert len(enviados) == 1  # ao retomar, não envia de novo


def test_short_avulso_agendado_nao_sai_publico_antes_da_hora(ctx, monkeypatch):
    from datetime import datetime, timezone
    entrada, enviados = _avulso(ctx, monkeypatch)
    a09_publicador.selar(ctx, entrada)
    ctx.cfg["publicacao"]["agendamento"] = False  # ordem do Matheus, 30/12/2026
    with pytest.raises(ErroModulo, match="pendente de postagem"):
        a09_publicador.avulso(ctx, None, entrada, 0, datetime(2026, 12, 31, 11, tzinfo=timezone.utc))
    assert not enviados
    ctx.cfg["publicacao"]["agendamento"] = True
    a09_publicador.avulso(ctx, None, entrada, 0, datetime(2026, 12, 31, 11, tzinfo=timezone.utc))
    assert enviados[0]["privacyStatus"] == "private" and enviados[0]["publishAt"].startswith("2026-12-31T11:00")


def test_agendamento_esta_desligado_no_projeto():
    import yaml
    from pathlib import Path
    assert yaml.safe_load((Path(__file__).resolve().parents[1] / "config.yaml").read_text(encoding="utf-8"))["publicacao"]["agendamento"] is False


def test_pendente_so_vai_ao_ar_uma_vez_e_dentro_do_limite(ctx, monkeypatch):
    entrada, _ = _avulso(ctx, monkeypatch)
    mudou = []
    yt = N(videos=lambda: N(list=lambda **k: N(execute=lambda: {"items": [{"status": {"privacyStatus": "private", "license": "youtube"}}]}),
                            update=lambda **k: N(execute=lambda: mudou.append(k["body"]["status"]))))
    ctx.salvar("05_roteiro", entrada["roteiro"])
    ctx.salvar("09_shorts", [{"n": 1, "id": "abc", "pendente": True}])
    with pytest.raises(ErroModulo, match="recusada"):
        a09_publicador.publicar_pendente(ctx, yt, 0)
    a09_publicador.selar(ctx, entrada)
    with pytest.raises(ErroModulo, match="cadência"):
        a09_publicador.publicar_pendente(ctx, yt, 9)
    assert not mudou
    a09_publicador.publicar_pendente(ctx, yt, 0)
    a09_publicador.publicar_pendente(ctx, yt, 0)
    assert len(mudou) == 1 and mudou[0]["privacyStatus"] == "public" and mudou[0]["containsSyntheticMedia"] and "publishAt" not in mudou[0]


def test_versao_refeita_nao_vai_ao_ar_nem_conta_como_repetida(ctx, monkeypatch, tmp_path):
    """30/12/2026: sorvete e Steam foram refeitos no padrão. A versão antiga, privada no canal, não pode sair junto com a nova."""
    entrada, _ = _avulso(ctx, monkeypatch)
    ctx.raiz = tmp_path
    ctx.salvar("05_roteiro", entrada["roteiro"])
    ctx.salvar("09_shorts", [{"n": 1, "id": "abc", "pendente": True}])
    a09_publicador.selar(ctx, entrada)
    velha = tmp_path / "roteiros" / ctx.video_id
    velha.mkdir(parents=True)
    (velha / "05_roteiro.json").write_text(json.dumps(entrada["roteiro"]), encoding="utf-8")
    assert len(pacote.guardados(tmp_path)) == 1
    (velha / "substituido_por.txt").write_text("nova", encoding="utf-8")
    assert pacote.guardados(tmp_path) == []
    with pytest.raises(ErroModulo, match="foi refeita"):
        a09_publicador.publicar_pendente(ctx, None, 0)


def test_descricao_do_short_avulso_nao_promete_video_completo(ctx):
    s = {"titulo": "x", "gancho": "Olhe.", "narracao": "", "visuais": [], "fontes": [{"fonte": "Banco Central", "url": "https://bcb.gov.br/x"}]}
    d = a09_publicador.descricao_short(ctx, s, "x", None)
    assert "Vídeo completo" not in d and "- Banco Central: https://bcb.gov.br/x" in d


def test_envio_retoma_o_mesmo_pedido_quando_a_rede_cai(tmp_path, monkeypatch):
    """30/12/2026: a rede caiu no meio do envio e ficou no canal um vídeo de duração zero com horário marcado."""
    import ssl
    from src.agents import a09_publicador as pub
    monkeypatch.setattr(pub.time, "sleep", lambda s: None)
    arq = tmp_path / "s.mp4"
    arq.write_bytes(b"x" * 100)

    class Pedido:
        chamadas, falhas = 0, 2

        def next_chunk(self, num_retries=0):
            Pedido.chamadas += 1
            if Pedido.chamadas <= Pedido.falhas:
                raise ssl.SSLEOFError("caiu")
            return None, {"id": "abc"}

    class YT:
        pedidos = 0

        def videos(self):
            return self

        def insert(self, **k):
            YT.pedidos += 1
            return Pedido()

    assert pub._enviar(YT(), arq, "t", "d", [], {}) == "abc" and YT.pedidos == 1
    Pedido.chamadas, Pedido.falhas = 0, 99
    with pytest.raises(ErroModulo, match="internet caiu"):
        pub._enviar(YT(), arq, "t", "d", [], {})


def test_queda_de_dns_nao_derruba_a_postagem(ctx, tmp_path, monkeypatch):
    """ServerNotFoundError não é OSError: saía cru, com o Short 1 no ar e o 2 sem subir."""
    import httplib2
    monkeypatch.setattr(a09_publicador.time, "sleep", lambda s: None)
    arq = tmp_path / "s.mp4"
    arq.write_bytes(b"x")

    def cai(*a, **k):
        raise httplib2.ServerNotFoundError("sem DNS")
    yt = N(videos=lambda: N(insert=lambda **k: N(next_chunk=cai), list=lambda **k: N(execute=cai)), commentThreads=lambda: N(list=lambda **k: N(execute=cai)))
    with pytest.raises(ErroModulo, match="internet caiu"):
        a09_publicador._enviar(yt, arq, "t", "d", [], {})
    (ctx.pasta / "c.jpg").write_bytes(b"x")
    assert "sem DNS" in a09_publicador._capa_do_short(ctx, yt, {"capa": "c.jpg"}, {"n": 1, "id": "a"})
    assert "sem DNS" in a09_publicador._comentario_do_canal(ctx, yt, 1, {"comentario": "E você?"}, {"id": "a"})
    monkeypatch.setattr(a09_publicador, "comentarios_escritos", lambda c: {"T": "E você?"})
    assert a09_publicador.comentar_no_ar(ctx, yt, [{"id": "a", "snippet": {"title": "T", "description": ""}, "status": {"privacyStatus": "public"}}]) == []
    entrada, enviados = _avulso(ctx, monkeypatch)
    s2 = {**entrada["shorts"][0], "titulo": "Outro"}
    entrada = {"roteiro": {"shorts": [*entrada["shorts"], s2]}, "shorts": [*entrada["shorts"], s2], "metadados": {"titulo": "x", "tags": [], "descricoes": ["a", "b"]}}
    a09_publicador.selar(ctx, entrada)
    monkeypatch.setattr(a09_publicador, "verificar", cai)
    assert a09_publicador.avulso(ctx, None, entrada)["pendente"] == [f"verificação do short {n}: sem rede (sem DNS)" for n in (1, 2)] and len(enviados) == 2

    def recusado(*a):
        raise ErroModulo("o YouTube recusou")
    monkeypatch.setattr(a09_publicador, "verificar", recusado)
    with pytest.raises(ErroModulo, match="recusou"):  # vídeo recusado continua parando tudo
        a09_publicador.avulso(ctx, None, entrada)


def _erro_http(status):
    from googleapiclient.errors import HttpError
    return HttpError(N(status=status, reason="quota"), b'{"error": {"message": "sem cota"}}')


def test_erro_da_api_na_verificacao_nao_segura_o_segundo_short(ctx, monkeypatch):
    entrada, enviados = _avulso(ctx, monkeypatch)
    ctx.cfg["publicacao"]["lote_extra"] = {}
    s2 = {**entrada["shorts"][0], "titulo": "Outro"}
    entrada = {"roteiro": {"shorts": [*entrada["shorts"], s2]}, "shorts": [*entrada["shorts"], s2], "metadados": {"titulo": "x", "tags": [], "descricoes": ["a", "b"]}}
    a09_publicador.selar(ctx, entrada)

    def sem_cota(*a):
        raise _erro_http(403)
    monkeypatch.setattr(a09_publicador, "verificar", sem_cota)
    r = a09_publicador.avulso(ctx, None, entrada)
    assert len(enviados) == 2 and [p.split(":")[0] for p in r["pendente"]] == ["verificação do short 1", "verificação do short 2"] and "sem cota" in r["pendente"][0]


@pytest.mark.parametrize("erro", [_erro_http(403), OSError("caiu")])
def test_video_recusado_que_nao_fechou_para_tudo_e_diz_isso(erro):
    def falha():
        raise erro
    yt = N(videos=lambda: N(list=lambda **k: N(execute=lambda: {"items": [{"status": {"uploadStatus": "rejected", "rejectionReason": "copyright"}}]}), update=lambda **k: N(execute=falha)))
    with pytest.raises(ErroModulo, match="não voltou a privado"):
        a09_publicador.verificar(yt, "v", lambda *a: True)


def test_todo_short_leva_comentario_proprio(ctx, roteiro):
    """Pedido do Matheus, 30/12/2026: "postou, cria comentario"."""
    assert gates.comentario(ctx.cfg, roteiro) == []
    for ruim, motivo in (("", "falta o comentário"), ("Que número grande.", "pergunta"), ("Gostou? Se inscreva no canal.", "pedido"),
                         ("Viu em https://x.com/a?", "link"), ("Sabia que foram 99 bilhões?", "99")):
        roteiro["shorts"][1]["comentario"] = ruim
        erros = gates.comentario(ctx.cfg, roteiro)
        assert len(erros) == 1 and erros[0].startswith("short 2") and motivo in erros[0], (ruim, erros)
    roteiro["shorts"][1]["divisao"] = "metade"  # o do produto usa o comentário do config.yaml
    assert gates.comentario(ctx.cfg, roteiro) == []
