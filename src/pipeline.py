"""Encadeia os 11 agentes. Cada etapa grava seu JSON e pode ser retomada."""
import json
import os
import re
import time
import unicodedata
from datetime import datetime

from . import direcao, gates, relatorio, variacao
from .agents import (a01_radar, a02_engenharia, a03_estrategista, a04_pesquisador, a05_roteirista,
                     a06_titulo_thumb, a07_voz, a08_editor, a09_publicador, a10_analista, a11_reaproveitador)
from .core import demos, ff, fotos, memoria, youtube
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


def contexto(dry_run=True, video_id=None):
    cfg = carregar()
    return Contexto(cfg=cfg, db=Banco(RAIZ / "data" / "imperio.db"),
                    video_id=video_id or datetime.now().strftime("%Y%m%d-%H%M"), dry_run=dry_run)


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
    resultado = {
        "fatos": gates.fatos(r, d["04_dossie"]),
        "linguagem": gates.linguagem(r, (ctx.ler("03_estrategia") or {}).get("escolhida", {}).get("pilar") == "E"),
        "historia": gates.historia(r, titulo["escolhido"]),
        "variacao": gates.variacao(ctx.cfg, d["03_combo"], anteriores),
        "similaridade": gates.similaridade(ctx.cfg, titulo["escolhido"], texto,
                                           [v["titulo"] for v in radar.get("youtube") or []] + [v["titulo"] for v in anteriores],
                                           [v["texto"] or "" for v in anteriores]),
        "tecnico": gates.tecnico(ctx.cfg, longo, ff.volume_medio(ctx.pasta / "longo.mp4"), shorts,
                                 ctx.pasta / "thumbnail.png", titulo["texto_thumbnail"], d["09_metadados"]),
    }
    ctx.salvar("10_gates", resultado)
    return resultado


def ciclo(dry_run=True, retomar=None):
    ctx = contexto(dry_run, retomar)
    d, fim = {}, {"status": "concluido", "motivo": None}
    try:
        with Trava(RAIZ / "data" / "ciclo.trava"):
            _executar(ctx, d)
    except FaltaCredencial as e:
        fim = {"status": "parado", "motivo": str(e)}
    except GateReprovado as e:
        fim = {"status": "rascunho", "motivo": "; ".join(e.motivos)}
    except (TetoCusto, ErroModulo) as e:
        fim = {"status": "parado", "motivo": str(e)}
    except Exception as e:
        ctx.log("pipeline").exception("falha inesperada")
        fim = {"status": "erro", "motivo": f"{type(e).__name__}: {e}"}
    if fim["status"] != "concluido" and "03_combo" in d:
        linha = ctx.db.todos("SELECT youtube_id FROM videos WHERE id=?", (ctx.video_id,))
        if not (linha and linha[0]["youtube_id"]):
            ctx.db.salvar_video(ctx.video_id, status=fim["status"])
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
    eng = et("02_engenharia", lambda: a02_engenharia.executar(ctx, radar))
    estr = et("03_estrategia", lambda: a03_estrategista.executar(ctx, radar))
    pauta = estr["escolhida"]
    combo = et("03_combo", lambda: variacao.sortear(pauta["pilar"], ctx.db.enviados()))
    ctx.db.salvar_video(ctx.video_id, empresa=pauta["empresa"], pilar=pauta["pilar"], status="em produção", **combo)
    bruto = et("04_bruto", lambda: a04_pesquisador.executar(ctx, estr))
    dossie = et("04_dossie", lambda: a04_pesquisador.checar(ctx, bruto))
    if len(dossie["fatos"]) < 8:
        raise GateReprovado([f"dossiê com só {len(dossie['fatos'])} fatos confirmados; precisa de 8"])
    if pauta.get("demo"):
        demos.gravar_telas(ctx, pauta["demo"])
    base = {"pauta": pauta, "dossie": dossie, "combo": combo, "engenharia": eng, "telas": ctx.ler("telas") or {}}
    base["roteiro"] = et("05_roteiro", lambda: a05_roteirista.executar(ctx, base))
    falhas = gates.fatos(base["roteiro"], dossie) + gates.linguagem(base["roteiro"], pauta["pilar"] == "E") + gates.historia(base["roteiro"]) + direcao.conferir(base["roteiro"], ctx.cfg["video"]["imagem_real_min"], base["telas"]) + direcao.autoria(base["roteiro"], ctx.cfg["video"].get("imagem_propria_min", 0))
    if falhas:
        raise GateReprovado(falhas)
    base["titulo"] = d["06_titulo"] = a06_titulo_thumb.executar(ctx, base)
    ctx.salvar("06_titulo", base["titulo"])
    if falhas := gates.historia(base["roteiro"], base["titulo"]["escolhido"]):  # antes de gastar com voz e imagem
        raise GateReprovado(falhas)
    ctx.db.salvar_video(ctx.video_id, titulo=base["titulo"]["escolhido"], tese=base["roteiro"]["tese"],
                        texto=" ".join(b["narracao"] for b in base["roteiro"]["blocos"]))
    if env("ANTHROPIC_API_KEY"):  # olhar as fotos antes de usar evita imagem fora do assunto
        fotos.curar(ctx, [t.strip() for x in (*base["roteiro"]["blocos"], *base["roteiro"]["shorts"]) for v in x["visuais"] for t in v.get("broll", "").split("|") if t.strip()])
    base["voz"] = et("07_voz", lambda: a07_voz.executar(ctx, base["roteiro"]))
    base["edicao"] = et("08_edicao", lambda: a08_editor.executar(ctx, base))
    base["shorts"] = et("08_shorts", lambda: a11_reaproveitador.executar(ctx, base))["shorts"]
    base["metadados"] = et("09_metadados", lambda: a09_publicador.metadados(ctx, base))
    d["10_gates"] = _checar(ctx, d)
    falhas = [m for lista in d["10_gates"].values() for m in lista]
    if falhas:
        raise GateReprovado(falhas)
    if ctx.dry_run:
        d["11_publicacao"] = {"simulado": True}
        ctx.db.salvar_video(ctx.video_id, status="pronto (dry-run)")
        return
    pub = et("11_publicacao", lambda: a09_publicador.executar(ctx, base))
    ctx.db.salvar_video(ctx.video_id, status=pub["privacidade"])


def radar_apenas():
    ctx = contexto()
    radar = a01_radar.executar(ctx)
    estr = a03_estrategista.executar(ctx, radar)
    ctx.salvar("01_radar", radar)
    ctx.salvar("03_estrategia", estr)
    return ctx, {"01_radar": radar, "03_estrategia": estr}