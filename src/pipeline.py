"""Encadeia os 15 agentes. Cada etapa grava seu JSON e pode ser retomada."""
import json
import os
import re
import time
import unicodedata
from datetime import datetime, timedelta

from . import anuncio, criacao, desejo, direcao, gates, intro, padrao, pacote, registro, relatorio, variacao
from .agents import (a01_radar, a02_engenharia, a03_estrategista, a04_pesquisador, a05_roteirista,
                     a06_titulo_thumb, a07_voz, a08_editor, a09_publicador, a10_analista, a11_reaproveitador,
                     a12_espiao, a13_ideias, a14_anatomia, a15_calendario)
from .core import demos, ff, fotos, livres, memoria, youtube
from .core.config import RAIZ, carregar, env
from .core.contexto import Contexto
from .core.db import Banco
from .core.erros import ErroModulo, FaltaCredencial, GateReprovado, TetoCusto


class Trava:
    """Impede dois ciclos ao mesmo tempo. Quem segura é o sistema operacional: se o programa cair, ela se solta."""

    def __init__(self, caminho):
        self.caminho = caminho

    def __enter__(self):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self.arq = open(self.caminho, "a+")
        try:
            if os.name == "nt":
                import msvcrt
                self.arq.seek(0)
                msvcrt.locking(self.arq.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.arq, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.arq.close()
            raise ErroModulo("Já existe um ciclo em andamento") from None

    def __exit__(self, *_):
        self.arq.close()


def apelido(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def contexto(dry_run=True, video_id=None, conta=None):
    """O ciclo de um canal. Com `conta`, usa o nome e a marca dela, e o projeto guarda de quem é."""
    cfg = carregar()
    ctx = Contexto(cfg=cfg, db=Banco(RAIZ / "data" / "imperio.db"),
                   video_id=video_id or datetime.now().strftime("%Y%m%d-%H%M"), dry_run=dry_run, raiz=RAIZ)
    guardada = RAIZ / "output" / ctx.video_id / "conta.json"
    dona = json.loads(guardada.read_text(encoding="utf-8"))["conta"] if guardada.exists() else None
    if conta and dona and conta != dona:
        raise ErroModulo(f"o projeto {ctx.video_id} é da conta {dona}, não da {conta}")
    if conta and not dona:
        if conta not in cfg.get("contas", {}):
            raise ErroModulo(f"conta desconhecida: {conta}. Cadastre em \"contas\", no config.yaml")
        ctx.salvar("conta", {"conta": conta})
    ctx.conta = conta or dona
    if ctx.conta:
        cfg["canal"] = {**cfg["canal"], **cfg["contas"][ctx.conta]}
    os.environ["CANAL_MARCA"] = cfg["canal"].get("marca", "imperio")
    return ctx


def _etapa(ctx, feitos, nome, fn):
    pronto = ctx.ler(nome)
    if pronto is None:
        print(f"  {nome} ...", flush=True)
        t = time.time()
        pronto = fn()
        ctx.salvar(nome, pronto)
        print(f"  {nome} ok ({time.time() - t:.0f}s)", flush=True)
    else:
        print(f"  {nome} já estava pronto", flush=True)
    feitos[nome] = pronto
    return pronto


def _opcional(ctx, d, nome, fn):
    """Módulo que ajuda, mas não segura o ciclo: sem credencial, cota ou resposta, ele para, registra e o resto segue."""
    try:
        return _etapa(ctx, d, nome, fn)
    except (FaltaCredencial, ErroModulo, TetoCusto) as e:
        print(f"  {nome} parou: {e}", flush=True)
        ctx.log(nome).warning("parado: %s", e)
        ctx.aviso(f"{nome} parou: {e}")
        return None


def _legenda_de_referencia(ctx, plano):
    """A legenda que gerou o molde, se ainda estiver na máquina, para conferir que nada foi copiado."""
    pasta, vid = ctx.raiz / "data" / "legendas", (plano or {}).get("referencia", "").rsplit("/", 1)[-1]
    arq = next((a for e in ("srt", "vtt", "json", "txt") if vid and (a := pasta / f"{vid}.{e}").exists()), None)
    return a14_anatomia.ler_legenda(arq) if arq else []


def nome_da_conta(ctx):
    return ctx.cfg["contas"][ctx.conta]["nome"] if ctx.conta else ctx.cfg["canal"]["nome"]


def _eh_video(ctx, v):
    """Imagem real em movimento: vídeo oficial, vídeo livre ou tela gravada quadro a quadro. Print parado conta como foto."""
    if direcao.tres(v):
        return True
    b = v.get("broll", "").split("|")[0].split("@")[0]
    if v["tipo"] == "tela":
        return (ctx.pasta / "telas" / v["texto"]).is_dir()
    pasta = {"oficial": "oficial", "livre": "livres"}.get(b.partition(":")[0])
    return bool(pasta) and (ctx.raiz / "data" / pasta / (b.partition(":")[2] + ".mp4")).exists()


def _demanda(ctx, r):
    """Lê no YouTube os vídeos citados como prova de demanda. Sem chave, só o ensaio passa."""
    def ler(vid):
        itens = youtube.ler(ctx, "videos", part="snippet,statistics", id=vid)
        return itens and {"views": int(itens[0]["statistics"].get("viewCount", 0)), "canal": itens[0]["snippet"]["channelId"]}
    if not env("YOUTUBE_API_KEY"):
        ctx.aviso("Demanda não conferida no YouTube (falta YOUTUBE_API_KEY)")
        return [] if ctx.dry_run else ["demanda: não foi conferida no YouTube (falta YOUTUBE_API_KEY)"]
    return criacao.demanda_real(r, ler, (ctx.cfg["contas"][ctx.conta] if ctx.conta else ctx.cfg["canal"]).get("id", ""))


def _checar(ctx, d):
    r, radar = d["05_roteiro"], d["01_radar"]
    fora = {ctx.video_id, *((ctx.ler("03_estrategia") or {}).get("escolhida", {}).get("substitui") or [])}  # vídeo refeito não concorre com o antigo
    anteriores = [v for v in ctx.db.enviados() if v["id"] not in fora]
    if radar.get("youtube") is None:
        aviso = "comparação com títulos do YouTube não foi feita (falta YOUTUBE_API_KEY)"
        ctx.aviso(f"Gate de similaridade: {aviso}")
        if not ctx.dry_run:
            raise GateReprovado([aviso])
    longo = ff.sondar(ctx.pasta / "longo.mp4")
    shorts = [ff.sondar(ctx.pasta / s["arquivo"]) for s in d["08_shorts"]["shorts"]]
    texto = " ".join(b["narracao"] for b in r["blocos"])
    titulo = d["06_titulo"]
    conta, pecas = nome_da_conta(ctx), registro.pecas(ctx.raiz)
    resultado = {
        "fatos": gates.fatos(r, d["04_dossie"]),
        "portugues": gates.portugues([d["06_titulo"]["escolhido"], *(x for b in [*r["blocos"], *r["shorts"]] for x in re.split(r"(?<=[.!?]) ", b["narracao"])),
                                      *(x for b in [*r["blocos"], *r["shorts"]] for v in b["visuais"] for x in (v["titulo"], v["texto"], v["unidade"], *v["rotulos"], *v["eventos"]))]),
        "interface": gates.interface(ctx.cfg, d["06_titulo"]["escolhido"], r),
        "jogabilidade": gates.jogabilidade(ctx.cfg, [v for b in [*r["blocos"], *r["shorts"]] for v in b["visuais"]]),
        "direitos": gates.direitos(r, [*d["08_edicao"]["creditos"], *(c for s in d["08_shorts"]["shorts"] for c in s.get("creditos", [])),
                                       *([titulo["credito_capa"]] if titulo.get("credito_capa") else [])], ctx.cfg["mostrar"]["jogos"]),
        "realidade": direcao.realidade(r, ctx.cfg["video"]["imagem_real_min"], ctx.cfg["mostrar"]["oficial_max"]),
        "linguagem": gates.linguagem(r, (ctx.ler("03_estrategia") or {}).get("escolhida", {}).get("pilar") == "E"),
        "historia": gates.historia(r, titulo["escolhido"]),
        "revisao": gates.revisado(r),
        "variacao": gates.variacao(ctx.cfg, {**d["03_combo"], "pilar": d["03_estrategia"]["escolhida"]["pilar"]}, anteriores),
        "molde": gates.molde(r, d.get("03_molde")) + gates.copia(r, _legenda_de_referencia(ctx, d.get("03_molde"))),
        "combinacoes": gates.combinacoes(titulo, r, d["04_dossie"]) if titulo.get("combinacoes") else [],
        "similaridade": gates.similaridade(ctx.cfg, titulo["escolhido"], texto,
                                           [v["titulo"] for v in radar.get("youtube") or []] + [v["titulo"] for v in anteriores],
                                           [v["texto"] or "" for v in anteriores]),
        "tecnico": gates.tecnico(ctx.cfg, longo, ff.volume_medio(ctx.pasta / "longo.mp4"), shorts,
                                 ctx.pasta / "thumbnail.png", titulo["texto_thumbnail"], d["09_metadados"]),
        "capas": gates.capas_dos_shorts(ctx.pasta, d["08_shorts"]["shorts"], r),
        "pronuncia": gates.pronuncia(r),
        "tela": gates.tela(r),
        "cta": gates.cta(r),
        "comentario": gates.comentario(ctx.cfg, r),
        "produto": gates.produto(ctx.cfg, r) + anuncio.pendencias(r),
        "formula": gates.formula([titulo["escolhido"], *(s["titulo"] for s in r["shorts"])], [p["titulo"] for p in pecas]),
        "contas": gates.entre_contas(ctx.cfg, conta, [titulo["escolhido"], *(s["titulo"] for s in r["shorts"])],
                                     [texto, *(f"{s['gancho']} {s['narracao']}" for s in r["shorts"])],
                                     [titulo["texto_thumbnail"], *(f"{s.get('texto_capa', '')} {s.get('destaque_capa', '')}".strip() for s in r["shorts"])],
                                     pecas, pacote.guardados(ctx.raiz, ctx.video_id)),
        "movimento": gates.movimento(direcao.foto_e_video(r, lambda v: _eh_video(ctx, v)), ctx.cfg["video"]["video_real_min"]),
        "estatico": gates.estatico([(n, ff.congelados(ctx.pasta / n, ctx.cfg["video"]["parado_max_s"])) for n in ("longo.mp4", *(s["arquivo"] for s in d["08_shorts"]["shorts"]))]),
        "relevancia": direcao.relevancia(r, ctx.cfg["mostrar"]["nomes"], livres.fichas(ctx.raiz), ctx.ler("telas") or {}),
        "criacao": criacao.conferir(r, ctx.cfg["formatos"]) + _demanda(ctx, r),
        "intro": intro.tempos(d["08_shorts"]["shorts"], d["07_voz"]["shorts"]) + intro.parado([(n, intro.movimento(ctx.pasta / n)) for n in ("longo.mp4", *(s["arquivo"] for s in d["08_shorts"]["shorts"]))]),
        "capa": gates.capa_do_assunto(titulo, r, ctx.cfg["mostrar"]["nomes"]),
    }
    ctx.salvar("10_gates", resultado)
    return resultado


def shorts_avulsos(ctx):
    """As travas de uma peça só de Short, sem vídeo longo. Tudo passou: a peça ganha o selo e pode ir ao publicador. Devolve (entrada, resultado)."""
    r, dossie, feitos, conta = ctx.ler("05_roteiro"), ctx.ler("04_dossie"), ctx.ler("08_shorts")["shorts"], nome_da_conta(ctx)
    por_id, pecas = {f["id"]: f for f in dossie["fatos"]}, registro.pecas(ctx.raiz)
    fontes = lambda s: list({f["url"]: f for f in (por_id[i] for i in s["fatos"] if i in por_id) if f.get("url")}.values())
    descricoes = [a09_publicador.descricao_short(ctx, {**s, **x, "fontes": fontes(s)}, s["titulo"], None) for s, x in zip(r["shorts"], feitos)]
    entrada = {"roteiro": r, "shorts": feitos, "metadados": {"titulo": r["shorts"][0]["titulo"], "tags": [*r.get("tags", []), ctx.cfg["canal"]["nome"]], "descricoes": descricoes}}
    fala = lambda s: f"{s['gancho']} {s['narracao']}"
    telas, minimo = ctx.ler("telas") or {}, ctx.cfg["shorts"]
    fora = []
    for n, x in enumerate(feitos, 1):
        m = ff.sondar(ctx.pasta / x["arquivo"])
        if m["duracao"] > minimo["duracao_max_s"] or (m["largura"], m["altura"]) != (1080, 1920) or not m["audio"]:
            fora.append(f"short {n} fora do padrão")
    resultado = {
        "fatos": gates.fatos(r, dossie),
        "portugues": gates.portugues([x for s in r["shorts"] for x in (s["titulo"], *re.split(r"(?<=[.!?]) ", fala(s)),
                                                                       *(y for v in s["visuais"] for y in (v["titulo"], v["texto"], v["unidade"], *v["rotulos"], *v["eventos"])))] + [s["comentario"] for s in r["shorts"] if s.get("comentario")]),
        "direitos": gates.direitos(r, [c for x in feitos for c in x.get("creditos", [])], ctx.cfg["mostrar"]["jogos"]),
        "realidade": direcao.realidade(r, ctx.cfg["video"]["imagem_real_min"], ctx.cfg["mostrar"]["oficial_max"]),
        "linguagem": gates.linguagem(r, False),
        "tecnico": fora,
        "capas": gates.capas_dos_shorts(ctx.pasta, feitos, r),
        "pronuncia": gates.pronuncia(r),
        "tela": gates.tela(r),
        "cta": gates.cta(r),
        "comentario": gates.comentario(ctx.cfg, r),
        "produto": gates.produto(ctx.cfg, r) + anuncio.pendencias(r),
        "formula": gates.formula([s["titulo"] for s in r["shorts"]], [p["titulo"] for p in pecas]),
        "contas": gates.entre_contas(ctx.cfg, conta, [s["titulo"] for s in r["shorts"]], [fala(s) for s in r["shorts"]],
                                     [f"{s.get('texto_capa', '')} {s.get('destaque_capa', '')}".strip() for s in r["shorts"]], pecas, pacote.guardados(ctx.raiz, ctx.video_id)),
        "movimento": gates.movimento(direcao.foto_e_video(r, lambda v: _eh_video(ctx, v)), ctx.cfg["video"]["video_real_min"]),
        "estatico": gates.estatico([(x["arquivo"], ff.congelados(ctx.pasta / x["arquivo"], ctx.cfg["video"]["parado_max_s"])) for x in feitos]),
        "relevancia": direcao.relevancia(r, ctx.cfg["mostrar"]["nomes"], livres.fichas(ctx.raiz), telas),
        "direcao": direcao.conferir(r, telas=telas),
        "desejo": desejo.pecas(r),
        "intro": intro.texto(r) + intro.imagem(r) + intro.tempos(feitos, ctx.ler("07_voz")["shorts"]) + intro.parado([(x["arquivo"], intro.movimento(ctx.pasta / x["arquivo"])) for x in feitos]),
        "padrao": [] if ctx.conta else padrao.roteiro(r) + padrao.pronto(r, feitos, ctx.ler("07_voz")["shorts"]),  # a base aprovada é deste canal
    }
    ctx.salvar("10_gates", resultado)
    if not any(resultado.values()):
        a09_publicador.selar(ctx, entrada)
    return entrada, resultado


def ciclo(dry_run=True, retomar=None):
    ctx = contexto(dry_run, retomar)
    d, fim = {}, {"status": "concluido", "motivo": None}
    try:
        with Trava(RAIZ / "data" / "ciclo.trava"):
            _executar(ctx, d)
    except (FaltaCredencial, TetoCusto) as e:  # não é culpa da pauta: ela guarda o lugar na fila
        fim = {"status": "parado", "motivo": str(e), "externo": True}
    except GateReprovado as e:
        fim = {"status": "rascunho", "motivo": "; ".join(e.motivos)}
    except ErroModulo as e:
        fim = {"status": "parado", "motivo": str(e)}
    except Exception as e:
        ctx.log("pipeline").exception("falha inesperada")
        fim = {"status": "erro", "motivo": f"{type(e).__name__}: {e}"}
    if fim["status"] != "concluido" and "03_combo" in d:
        linha = ctx.db.todos("SELECT youtube_id FROM videos WHERE id=?", (ctx.video_id,))
        if not (linha and linha[0]["youtube_id"]):
            ctx.db.salvar_video(ctx.video_id, status=fim["status"])
            a15_calendario.marcar(ctx, "ideia", motivo=None if fim.get("externo") else fim["motivo"])
    arq = relatorio.escrever(ctx, d, fim)
    return ctx, d, fim, arq


def preparar(ctx):
    """Confere o que falta antes de gastar com IA e lembra o que o canal já tem."""
    if ctx.cfg["voz"]["provedor"] == "google" and not env("GOOGLE_TTS_API_KEY") and ctx.ler("07_voz") is None:
        raise FaltaCredencial("GOOGLE_TTS_API_KEY ausente: crie a chave ou use voz.provedor: local no config.yaml")
    if not ctx.dry_run and not env("YOUTUBE_API_KEY"):
        raise FaltaCredencial("YOUTUBE_API_KEY ausente: sem ela o vídeo não passa na checagem de similaridade")
    if not ctx.dry_run or youtube.TOKEN.exists():
        try:
            memoria.sincronizar(ctx, a03_estrategista.PILARES)
        except (ErroModulo, FaltaCredencial) as e:
            if not ctx.dry_run:
                raise
            ctx.aviso(f"Memória do canal não conferida: {e}")


def _executar(ctx, d):
    et = lambda nome, fn: _etapa(ctx, d, nome, fn)
    preparar(ctx)
    et("00_analista", lambda: a10_analista.executar(ctx))
    antigo = ctx.ler("01_radar")
    if antigo and antigo.get("youtube") is None and env("YOUTUBE_API_KEY"):
        (ctx.pasta / "01_radar.json").unlink()  # a chave chegou depois: refaz a comparação
    radar = et("01_radar", lambda: a01_radar.executar(ctx))
    item, ideias = None, None
    if ctx.ler("03_estrategia") is None:  # execução com pauta já escolhida segue direto
        espionagem = _opcional(ctx, d, "12_espionagem", lambda: a12_espiao.executar(ctx))
    eng = et("02_engenharia", lambda: a02_engenharia.executar(ctx, radar))
    if ctx.ler("03_estrategia") is None:
        ideias = _opcional(ctx, d, "13_ideias", lambda: a13_ideias.executar(ctx, radar, espionagem))
        _opcional(ctx, d, "14_anatomia", lambda: a14_anatomia.executar(ctx, espionagem, ideias))
        if ideias and ideias["ranking"]:
            _opcional(ctx, d, "15_calendario", lambda: a15_calendario.executar(ctx, ideias))
        item = a15_calendario.proximo(ctx)
    estr = et("03_estrategia", lambda: {**a03_estrategista.executar(ctx, radar, ideias, item), "item_calendario": item and item["id"]})
    pauta = estr["escolhida"]
    combo = et("03_combo", lambda: a15_calendario.combo(ctx, pauta, item))
    plano = et("03_molde", lambda: a14_anatomia.plano(ctx, combo) or {})
    ctx.db.salvar_video(ctx.video_id, empresa=pauta["empresa"], pilar=pauta["pilar"], status="em produção", **combo)
    a15_calendario.marcar(ctx, "em produção", estr.get("item_calendario"))
    bruto = et("04_bruto", lambda: a04_pesquisador.executar(ctx, estr))
    dossie = et("04_dossie", lambda: a04_pesquisador.checar(ctx, bruto))
    if len(dossie["fatos"]) < 8:
        raise GateReprovado([f"dossiê com só {len(dossie['fatos'])} fatos confirmados; precisa de 8"])
    if pauta.get("demo"):
        demos.gravar_telas(ctx, pauta["demo"])
    base = {"pauta": pauta, "dossie": dossie, "combo": combo, "engenharia": eng, "telas": ctx.ler("telas") or {}, "molde": plano}
    base["roteiro"] = et("05_roteiro", lambda: a05_roteirista.executar(ctx, base))
    falhas = gates.fatos(base["roteiro"], dossie) + gates.linguagem(base["roteiro"], pauta["pilar"] == "E") + gates.historia(base["roteiro"]) + gates.revisado(base["roteiro"]) + gates.molde(base["roteiro"], plano) + direcao.conferir(base["roteiro"], ctx.cfg["video"]["imagem_real_min"], base["telas"]) + direcao.autoria(base["roteiro"], ctx.cfg["video"].get("imagem_propria_min", 0)) + direcao.realidade(base["roteiro"], ctx.cfg["video"]["imagem_real_min"], ctx.cfg["mostrar"]["oficial_max"]) + direcao.relevancia(base["roteiro"], ctx.cfg["mostrar"]["nomes"], livres.fichas(ctx.raiz), base["telas"]) + criacao.conferir(base["roteiro"], ctx.cfg["formatos"])
    if falhas:
        raise GateReprovado(falhas)
    combo["paleta"] = ctx.cfg["formatos"][base["roteiro"]["formato"]]["paleta"]  # a cor é do formato, não do sorteio
    base["titulo"] = d["06_titulo"] = a06_titulo_thumb.executar(ctx, base)
    ctx.salvar("06_titulo", base["titulo"])
    if falhas := gates.historia(base["roteiro"], base["titulo"]["escolhido"]):  # antes de gastar com voz e imagem
        raise GateReprovado(falhas)
    ctx.db.salvar_video(ctx.video_id, titulo=base["titulo"]["escolhido"], tese=base["roteiro"]["tese"],
                        texto=" ".join(b["narracao"] for b in base["roteiro"]["blocos"]))
    if env("ANTHROPIC_API_KEY"):  # olhar as fotos antes de usar evita imagem fora do assunto
        fotos.curar(ctx, [t for x in (*base["roteiro"]["blocos"], *base["roteiro"]["shorts"]) for v in x["visuais"] for t in direcao.termos_de_foto(direcao.completar(v))])
    base["voz"] = et("07_voz", lambda: a07_voz.executar(ctx, base["roteiro"]))
    base["edicao"] = et("08_edicao", lambda: a08_editor.executar(ctx, base))
    base["shorts"] = et("08_shorts", lambda: a11_reaproveitador.executar(ctx, base))["shorts"]
    base["metadados"] = et("09_metadados", lambda: a09_publicador.metadados(ctx, base))
    d["10_gates"] = _checar(ctx, d)
    falhas = [m for lista in d["10_gates"].values() for m in lista]
    if falhas:
        raise GateReprovado(falhas)
    ficha = {"conta": nome_da_conta(ctx), "voz": a07_voz.ficha(ctx.cfg, base["voz"]["longo"]["provedor"]), "cta": gates.posicao_cta(base["roteiro"]),
             "capa": {"longo": base["titulo"]["texto_thumbnail"], "shorts": [f"{s.get('texto_capa', '')} {s.get('destaque_capa', '')}".strip() for s in base["roteiro"]["shorts"]]},
             "imagem_real": [{"peca": onde, "foto": round(f, 2), "video": round(v, 2)} for onde, f, v in direcao.foto_e_video(base["roteiro"], lambda v: _eh_video(ctx, v))]}
    pacote.gravar(ctx.raiz, ctx.video_id, base["titulo"]["escolhido"], base["roteiro"], dossie, d["10_gates"], ficha)
    if ctx.dry_run:
        d["11_publicacao"] = {"simulado": True}
        ctx.db.salvar_video(ctx.video_id, status="pronto (dry-run)")
        return
    a09_publicador.selar(ctx, base)
    pub = et("11_publicacao", lambda: a09_publicador.executar(ctx, base))
    ctx.db.salvar_video(ctx.video_id, status=pub["privacidade"])
    a06_titulo_thumb.publicada(ctx, base["titulo"]["escolhido"])
    a15_calendario.marcar(ctx, "publicado")


PASSOS = ("espionar", "ideias", "anatomia", "calendario")


def recente(ctx, nome, horas):
    """Resultado de uma execução das últimas horas, para não gastar cota de novo com a mesma pergunta."""
    if (pronto := ctx.ler(nome)) is not None:
        return pronto
    limite = (datetime.now() - timedelta(hours=horas)).timestamp()
    achados = [p for p in (ctx.raiz / "output").glob(f"*/{nome}.json") if p.stat().st_mtime >= limite]
    if not achados:
        return None
    ctx.salvar(nome, json.loads(max(achados, key=lambda p: p.stat().st_mtime).read_text(encoding="utf-8")))
    return ctx.ler(nome)


def metodo(passo, video_id=None, videos=()):
    """Roda os passos de planejamento até o pedido, sem produzir vídeo. Cada um grava o seu JSON; o relatório junta tudo."""
    ctx, d = contexto(True, video_id), {}
    def rodar(nome, fn, horas=12):
        d[nome] = (recente(ctx, nome, horas) if horas else None) or fn()
        ctx.salvar(nome, d[nome])
        return d[nome]
    fim = PASSOS.index(passo)
    esp = rodar("12_espionagem", lambda: a12_espiao.executar(ctx), 0 if fim == 0 else 24 * ctx.cfg["espionagem"]["intervalo_dias"])
    ideias = None
    if fim >= 1 and not videos:
        radar = recente(ctx, "01_radar", 12)
        if not radar or radar.get("youtube") is None:
            ctx.salvar("01_radar", radar := a01_radar.executar(ctx))
        d["01_radar"] = radar
        ideias = rodar("13_ideias", lambda: a13_ideias.executar(ctx, radar, esp), 0 if fim == 1 else 12)
    if fim >= 2:
        rodar("14_anatomia", lambda: a14_anatomia.executar(ctx, esp, ideias, videos), 0)
    if fim >= 3:
        rodar("15_calendario", lambda: a15_calendario.executar(ctx, ideias), 0)
    return ctx, d, relatorio.metodo(ctx, d)


def radar_apenas():
    ctx = contexto()
    radar = a01_radar.executar(ctx)
    estr = a03_estrategista.executar(ctx, radar)
    ctx.salvar("01_radar", radar)
    ctx.salvar("03_estrategia", estr)
    return ctx, {"01_radar": radar, "03_estrategia": estr}