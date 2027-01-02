"""Encadeia os 15 agentes. Cada etapa grava seu JSON e pode ser retomada."""
import hashlib
import json
import os
import re
import time
import unicodedata
from datetime import datetime, timedelta

from . import anuncio, cena3d, criacao, desejo, direcao, gates, internacional, intro, padrao, pacote, registro, relatorio, variacao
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
            raise ErroModulo("Já existe um ciclo ou uma postagem em andamento: espere terminar e confira antes de chamar de novo") from None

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


def _resumo_do_arquivo(arq):
    with open(arq, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def receita(ctx, s, voz):
    """De que o Short é feito: fala, cenas, voz, o código do 3D que ele usa e os quadros das páginas. Mudou qualquer um, o mp4 antigo não serve mais."""
    h = hashlib.sha256(json.dumps([s["gancho"], s["narracao"], s["visuais"], voz["frases"]], ensure_ascii=False, sort_keys=True).encode())
    tres = sorted({v["broll"].removeprefix("3d:") for v in s["visuais"] if v["tipo"] == "3d"})
    partes = [*([cena3d.PASTA / "palco.js"] if tres else []), *(cena3d.PASTA / "objetos" / f"{o}.js" for o in tres)]
    partes += [q for v in s["visuais"] if v["tipo"] == "tela" for q in sorted((ctx.pasta / "telas" / v["texto"]).glob("*.jpg"))]
    for arq in partes:
        h.update(arq.read_bytes() if arq.exists() else b"falta")
    return h.hexdigest()


def _capa_escrita(s):
    return {k: s.get(k) or "" for k in ("texto_capa", "destaque_capa")}


def montar_shorts(ctx, entrada):
    """Monta os Shorts e assina cada um: a receita de que saiu, a impressão do mp4 e a da capa, com as palavras dela. É por aqui que todo Short passa; sem a assinatura, a trava não deixa publicar."""
    antes = [receita(ctx, s, v) for s, v in zip(entrada["roteiro"]["shorts"], entrada["voz"]["shorts"])]
    x = a11_reaproveitador.executar(ctx, entrada)
    for s, v, feito, velha in zip(entrada["roteiro"]["shorts"], entrada["voz"]["shorts"], x["shorts"], antes):
        if receita(ctx, s, v) != velha:  # alguém mexeu no 3D ou na página enquanto montava: a assinatura mentiria
            raise ErroModulo(f"{feito['arquivo']}: o 3D ou a página mudou durante a montagem: monte de novo")
        feito.update(receita=velha, sha=_resumo_do_arquivo(ctx.pasta / feito["arquivo"]), **_capa_escrita(s), sha_capa=_resumo_do_arquivo(ctx.pasta / feito["capa"]))
    return x


def montagem(ctx, r, vozes, feitos):
    """O mp4 veio mesmo deste roteiro? Sem isto, voz velha, 3D velho ou o arquivo de outro Short ganhavam o selo."""
    shorts, e = r["shorts"], []
    if not len(shorts) == len(vozes) == len(feitos):
        return [f"o roteiro tem {len(shorts)} Short(s), a voz {len(vozes)} e a montagem {len(feitos)}: monte de novo"]
    for n, (s, v, x) in enumerate(zip(shorts, vozes, feitos), 1):
        arq = ctx.pasta / x["arquivo"]
        if " ".join(f["texto"] for f in v["frases"]).split() != f"{s['gancho']} {s['narracao']}".split():
            e.append(f"short {n}: a voz gravada não é a do roteiro: refaça voz e montagem")
        elif not x.get("receita"):
            e.append(f"short {n}: montado sem assinatura: monte de novo por pipeline.montar_shorts")
        elif x["receita"] != receita(ctx, s, v):
            e.append(f"short {n}: o roteiro, a voz, o 3D ou a página mudou depois da montagem: monte de novo")
        if not arq.exists() or x.get("receita") and x.get("sha") != _resumo_do_arquivo(arq):
            e.append(f"short {n}: {x['arquivo']} não é o arquivo que esta montagem gerou")
        if x.get("titulo") != s["titulo"]:  # é o da montagem que sobe
            e.append(f"short {n}: o título mudou depois da montagem ('{x.get('titulo')}' subiria no lugar de '{s['titulo']}'): monte de novo")
        capa = ctx.pasta / (x.get("capa") or "sem capa")
        if not x.get("sha_capa"):
            e.append(f"short {n}: capa sem assinatura: monte de novo por pipeline.montar_shorts")
        elif any(x.get(k) != t for k, t in _capa_escrita(s).items()):
            e.append(f"short {n}: o texto da capa mudou depois da montagem: monte de novo")
        elif not capa.exists() or x["sha_capa"] != _resumo_do_arquivo(capa):
            e.append(f"short {n}: {x.get('capa')} não é a capa que esta montagem gerou")
    return e


def _audio(ctx, n, s, x, voz, m):
    """O Short pronto tem a voz, no volume certo e do tamanho certo?"""
    arq, e = ctx.pasta / x["arquivo"], []
    if (v := ff.volume_medio(arq)) < -24:
        e.append(f"short {n}: áudio mudo ou baixo ({v:.0f} dB)")
    if abs(m["duracao"] - voz["duracao"]) > .5:
        e.append(f"short {n}: o vídeo tem {m['duracao']:.1f} s e a voz, {voz['duracao']:.1f} s")
    try:
        from . import som
    except ImportError:  # a medida fina do som mora em src/som.py; sem ela, valem as duas acima
        return e
    return e + [f"short {n}: {t}" for t in som.conferir(arq, s["visuais"], x.get("cortes") or [], frases=voz["frases"])]


def _legenda_en(ctx, vozes, longo=None):
    """Legenda em inglês vai em todo vídeo (Matheus, 29/12/2026): sem ela, ou com número trocado, a peça não sai."""
    if not ctx.cfg["internacional"].get("legenda_em_todos"):
        return []
    e = []
    for peca, onde, v in [*((f"short{n}", f"short {n}", v) for n, v in enumerate(vozes, 1)), *([("longo", "longo", longo)] if longo else [])]:
        t, srt = ctx.ler(f"{peca}.en"), ctx.pasta / f"{peca}.en.srt"
        comando = f"(python main.py internacional --retomar {ctx.video_id} --peca {peca} --so-legenda)"
        if not t or not srt.exists():
            e.append(f"{onde}: falta a legenda em inglês {comando}")
        elif erros := internacional.conferir(ctx.cfg, v["frases"], t, "en", so_legenda=True):
            e += [f"{onde}, legenda em inglês: {x}" for x in erros]
        elif srt.read_text(encoding="utf-8") != internacional.legenda(v["frases"], t["frases"]):  # quem sobe é o .srt, não a tradução conferida
            e.append(f"{onde}: {srt.name} não é o da tradução e da voz de agora: gere de novo {comando}")
    return e


def _toda_no_ar(r, subidos):
    """Só a peça inteira no ar escapa das regras novas: com um Short ainda por subir, ele é julgado por todas."""
    return {n for n, _ in enumerate(r["shorts"], 1)} <= {x["n"] for x in subidos if not x.get("pendente")}


def _aberturas(ctx):
    """[(peça, objeto 3D que abre)] das outras peças guardadas em roteiros/, sem as que foram refeitas."""
    saida = []
    for arq in sorted((ctx.raiz / "roteiros").glob("*/05_roteiro.json")):
        if arq.parent.name == ctx.video_id or (arq.parent / "substituido_por.txt").exists():
            continue
        for s in json.loads(arq.read_text(encoding="utf-8")).get("shorts") or []:
            if s.get("visuais") and s["visuais"][0].get("tipo") == "3d":
                saida.append((arq.parent.name, s["visuais"][0]["broll"]))
    return saida


def _travas_do_short(ctx, r, dossie, feitos, vozes, telas, pecas, conta, subidos, meus):
    """As travas que todo Short passa, saia sozinho ou com o vídeo longo. meus: os ids desta peça no YouTube."""
    novas = {  # travas de 01/01/2027
        "montagem": montagem(ctx, r, vozes, feitos),
        "audio": [e for n, (s, x, v) in enumerate(zip(r["shorts"], feitos, vozes), 1) for e in _audio(ctx, n, s, x, v, ff.sondar(ctx.pasta / x["arquivo"]))],
        "paginas": gates.paginas(ctx.pasta, r, telas),
        "grifo": gates.grifo(ctx.pasta, r, dossie, telas),
        "placas": gates.placas(r, dossie, ctx.aviso),
        "absolutos": gates.absolutos(r, dossie),
        "sensivel": gates.sensivel(r, dossie, ctx.aviso) + [f"short {n}: {m}" for n, s in enumerate(r["shorts"], 1)
                                                            if (m := a03_estrategista.barrada(ctx.cfg, s["titulo"], f"{s['titulo']}. {s['gancho']} {s['narracao']}", fala=True))],
        "fonte_primaria": gates.fonte_primaria(r, dossie),
        "repetido": gates.repetido(r, pecas, conta, meus, _aberturas(ctx)),
        "legenda_en": _legenda_en(ctx, vozes),
    }
    if _toda_no_ar(r, subidos):  # peça que já está no ar não é reprovada por regra que nasceu depois dela: fica o aviso
        for nome, lista in novas.items():
            for x in lista:
                ctx.aviso(f"{nome} (peça no ar): {x}")
            novas[nome] = []
    return {**novas, "desejo": desejo.pecas(r), "padrao": [] if ctx.conta else padrao.roteiro(r) + padrao.pronto(r, feitos, vozes)}  # a base aprovada é deste canal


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
    conta, pecas, subidos = nome_da_conta(ctx), registro.pecas(ctx.raiz), ctx.ler("09_shorts") or []
    meus = {x["id"] for x in subidos} | {v["youtube_id"] for v in ctx.db.enviados() if v["id"] in fora}  # a peça não repete a si mesma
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
        "formula": gates.formula([titulo["escolhido"], *(s["titulo"] for s in r["shorts"])], [p["titulo"] for p in pecas if p["id"] not in meus]),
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
    } | _travas_do_short(ctx, r, d["04_dossie"], d["08_shorts"]["shorts"], d["07_voz"]["shorts"], ctx.ler("telas") or {}, pecas, conta, subidos, meus)
    resultado["legenda_en"] += _legenda_en(ctx, [], d["07_voz"]["longo"])
    ctx.salvar("10_gates", resultado)
    return resultado


def shorts_avulsos(ctx):
    """As travas de uma peça só de Short, sem vídeo longo. Tudo passou: a peça ganha o selo e pode ir ao publicador. Devolve (entrada, resultado)."""
    r, dossie, feitos, conta = ctx.ler("05_roteiro"), ctx.ler("04_dossie"), ctx.ler("08_shorts")["shorts"], nome_da_conta(ctx)
    por_id, pecas = {f["id"]: f for f in dossie["fatos"]}, registro.pecas(ctx.raiz)
    fontes = lambda s: list({f["url"]: f for f in (por_id[i] for i in s["fatos"] if i in por_id) if f.get("url")}.values())
    longo = a09_publicador.longo_da_peca(ctx)  # peça que tem vídeo longo: a descrição aponta para ele, e o publicador só envia com ele no ar
    descricoes = [a09_publicador.descricao_short(ctx, {"hashtags": r.get("tags"), **s, **x, "fontes": fontes(s)}, longo.get("titulo") or s["titulo"], longo and f"https://youtu.be/{longo['youtube_id']}") for s, x in zip(r["shorts"], feitos)]
    entrada = {"roteiro": r, "shorts": feitos, "metadados": {"titulo": r["shorts"][0]["titulo"], "tags": [*r.get("tags", []), ctx.cfg["canal"]["nome"]], "descricoes": descricoes}}
    fala = lambda s: f"{s['gancho']} {s['narracao']}"
    telas, minimo, vozes = ctx.ler("telas") or {}, ctx.cfg["shorts"], ctx.ler("07_voz")["shorts"]
    subidos = ctx.ler("09_shorts") or []
    meus, no_ar = {x["id"] for x in subidos}, _toda_no_ar(r, subidos)
    fora = []
    for n, x in enumerate(feitos, 1):
        m = ff.sondar(ctx.pasta / x["arquivo"])
        if m["duracao"] > minimo["duracao_max_s"] or (m["largura"], m["altura"]) != (1080, 1920) or not m["audio"]:
            fora.append(f"short {n} fora do padrão")
    resultado = {
        "fatos": gates.fatos(r, dossie),
        "portugues": gates.portugues([x for s in r["shorts"] for x in (s["titulo"], *re.split(r"(?<=[.!?]) ", fala(s)),
                                                                       *(y for v in s["visuais"] for y in (v["titulo"], v["texto"], v["unidade"], *v["rotulos"], *v["eventos"])))]
                                     + [s[k] for s in r["shorts"] for k in ("comentario", "resumo") if s.get(k)] + gates.textos_3d(r)),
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
        "formula": gates.formula([s["titulo"] for s in r["shorts"]], [p["titulo"] for p in pecas if p["id"] not in meus]),
        "contas": gates.entre_contas(ctx.cfg, conta, [s["titulo"] for s in r["shorts"]], [fala(s) for s in r["shorts"]],
                                     [f"{s.get('texto_capa', '')} {s.get('destaque_capa', '')}".strip() for s in r["shorts"]], pecas, pacote.guardados(ctx.raiz, ctx.video_id)),
        "movimento": gates.movimento(direcao.foto_e_video(r, lambda v: _eh_video(ctx, v)), ctx.cfg["video"]["video_real_min"]),
        "estatico": gates.estatico([(x["arquivo"], ff.congelados(ctx.pasta / x["arquivo"], ctx.cfg["video"]["parado_max_s"])) for x in feitos]),
        "relevancia": direcao.relevancia(r, ctx.cfg["mostrar"]["nomes"], livres.fichas(ctx.raiz), telas),
        "direcao": direcao.conferir(r, telas=telas),
        "intro": intro.texto(r, novo=not no_ar) + intro.imagem(r) + intro.tempos(feitos, vozes) + intro.parado([(x["arquivo"], intro.movimento(ctx.pasta / x["arquivo"])) for x in feitos]),
    } | _travas_do_short(ctx, r, dossie, feitos, vozes, telas, pecas, conta, subidos, meus)
    ctx.salvar("10_gates", resultado)
    sem = [p for p in pecas if p["conta"] == ctx.cfg["canal"]["nome"] and p["formato"] == "Short" and p["publicado"][:10] >= "2026-12-31" and p.get("ficou") is None]
    if len(sem) > 6:  # só aviso: o atraso é do YouTube, e quem espera é o próximo lote, não esta peça
        ctx.aviso(f"leitura: {len(sem)} Shorts do padrão novo sem medida; rode python main.py registro e leia antes de produzir outro lote")
    if not any(resultado.values()):
        a09_publicador.selar(ctx, entrada)
    return entrada, resultado


def _login(ctx):
    return youtube.canal(ctx.conta) if ctx.conta else youtube.canal()


def postar(video_id):
    """Publica uma peça pronta, por ordem do Matheus: confere de novo nas travas e entrega ao publicador, que lê no YouTube o canal, o que já está no ar e o dia.
    Uma por vez: a segunda chamada, com a primeira ainda enviando, não acharia o vídeo no canal e mandaria outro igual.
    Short que saiu de um vídeo longo só vai ao ar depois dele (postar_longo): a descrição aponta para lá."""
    ctx = contexto(False, video_id)
    with Trava(RAIZ / "data" / "ciclo.trava"):
        yt = _login(ctx)
        if any(x.get("pendente") for x in ctx.ler("09_shorts") or []):  # já está no canal, privada: vale o selo de quando subiu
            return ctx, a09_publicador.publicar_pendente(ctx, yt)
        if not _toda_no_ar(ctx.ler("05_roteiro"), ctx.ler("09_shorts") or []):  # antes das travas, que demoram; `avulso` confere de novo
            a09_publicador.exigir_longo_da_peca(ctx, yt)
        entrada, resultado = shorts_avulsos(ctx)
        if falhas := [m for lista in resultado.values() for m in lista]:
            raise GateReprovado(falhas)
        return ctx, a09_publicador.avulso(ctx, yt, entrada)


def postar_longo(video_id):
    """Põe no ar só o vídeo longo que já está privado no canal. Pede a ordem do dia em publicacao.longo_com_ordem; os Shorts dele saem à parte, por postar()."""
    ctx = contexto(False, video_id)
    a09_publicador.ordem_do_longo(ctx)  # antes do login: sem ordem, nem conversa com o YouTube
    with Trava(RAIZ / "data" / "ciclo.trava"):
        return ctx, a09_publicador.publicar_longo(ctx, _login(ctx))


def ciclo(dry_run=True, retomar=None):
    ctx = contexto(dry_run, retomar)
    if not dry_run:
        a09_publicador.ordem_do_longo(ctx)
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
    falhas = gates.fatos(base["roteiro"], dossie) + gates.linguagem(base["roteiro"], pauta["pilar"] == "E") + gates.historia(base["roteiro"]) + gates.revisado(base["roteiro"]) + gates.molde(base["roteiro"], plano) + direcao.conferir(base["roteiro"], ctx.cfg["video"]["imagem_real_min"], base["telas"]) + direcao.autoria(base["roteiro"], ctx.cfg["video"].get("imagem_propria_min", 0)) + direcao.realidade(base["roteiro"], ctx.cfg["video"]["imagem_real_min"], ctx.cfg["mostrar"]["oficial_max"]) + direcao.relevancia(base["roteiro"], ctx.cfg["mostrar"]["nomes"], livres.fichas(ctx.raiz), base["telas"]) + criacao.conferir(base["roteiro"], ctx.cfg["formatos"]) + ([] if ctx.conta else padrao.roteiro(base["roteiro"]))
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
    base["shorts"] = et("08_shorts", lambda: montar_shorts(ctx, base))["shorts"]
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