"""Tela dividida do Short financeiro: em cima o vídeo do canal, embaixo o produto do dono do canal, mudo e em movimento.
Formato aprovado pelo Matheus em 30/12/2026. As telas em assets/produto/ são da planilha e da página de venda dele."""
import json
import math
import re
import subprocess
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import skia
from PIL import Image

from . import animacao, gates
from .animacao import fonte, ida, mola, prog, suave, tinta, traco
from .core.erros import ErroModulo
from .core.ff import ferramenta, COR, MARCA_COR

PECAS = Path(__file__).resolve().parents[1] / "assets" / "produto"
W, CIMA, FAIXA, BAIXO = 1080, 900, 120, 900   # metade de cima, faixa da legenda, metade de baixo: 1920 de altura
TOPO = 250                                    # nome, preço, onde está o link e a frase da vez; o que importa fica nos 520 pixels de cima, livres dos botões do Shorts
ROXO, CLARO, TEXTO, CINZA, MARCA = "#6d28d9", "#efeef1", "#14121a", "#5e5c62", "#e08a00"
AMARELO = "#FFC93C"
SUAVE = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
RET = skia.Rect.MakeXYWH
_guardadas = {}


def _img(nome):
    if nome not in _guardadas:
        a = np.asarray(Image.open(PECAS / f"{nome}.png").convert("RGBA")).copy()
        _guardadas[nome] = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
    return _guardadas[nome]


def _por(c, im, x, y, larg, a=1.0, trecho=None):
    s = trecho or skia.Rect.MakeWH(im.width(), im.height())
    c.drawImageRect(im, s, RET(x, y, larg, larg * s.height() / s.width()), SUAVE, skia.Paint(Alphaf=max(0.0, min(1.0, a))))


def _cartao(c, x, y, w, h, a=1.0):
    s = tinta("#3b1d73", .22 * a)
    s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
    c.drawRoundRect(RET(x, y + 8, w, h), 18, 18, s)
    c.drawRoundRect(RET(x, y, w, h), 18, 18, tinta("#ffffff", a))


def _destaque(c, x, y, w, h, p, t):
    if p > 0:
        e = (1 - p) * 40 + 3.5 * math.sin(t * 6.5)
        c.drawRoundRect(RET(x - e, y - e, w + 2 * e, h + 2 * e), 14, 14, traco(MARCA, 8, min(1, p)))


def _zoom(c, t, d, quanto=.035, y=250):
    z = 1 + quanto * prog(t, 0, d)
    c.translate(W / 2, y)
    c.scale(z, z)
    c.translate(-W / 2, -y)


def _avatar(c, x, y, lado, a=1.0):
    c.save()
    c.clipPath(skia.Path.Circle(x + lado / 2, y + lado / 2, lado / 2), True)
    _por(c, _img("canal"), x, y, lado, a)
    c.restore()


def _toque(c, x, y, t, ini):
    if t < ini - .6:
        return
    a, p = suave(prog(t, ini - .6, .5)), prog(t, ini, .45)
    yy, b = y + 160 * (1 - a), 1 - .18 * math.sin(math.pi * prog(t, ini - .05, .25))
    if 0 < p < 1:
        c.drawCircle(x, y, 40 + 110 * p, traco(MARCA, 12 * (1 - p) + 2, 1 - p))
    for r, tint in ((42, tinta("#ffffff", .92 * a)), (42, traco(TEXTO, 6, a)), (17, tinta(MARCA, a))):
        c.drawCircle(x, yy, r * b, tint)


def _linhas(c, im, cab, passo, n, x, y, w, t, ritmo, lilas):
    """Tabela de verdade: cada linha entra da esquerda para a direita, como quem digita."""
    k = w / im.width()
    _por(c, im, x, y, w, 1, skia.Rect.MakeWH(im.width(), cab))
    for i in range(n):
        p, yy = prog(t, ritmo * i, ritmo * 2.2), cab + passo * i
        yd = y + yy * k
        if lilas:
            c.drawRect(RET(x, yd, w, passo * k + 1), tinta("#ece7fa"))
            c.drawRect(RET(x, yd + passo * k - 2, w, 2), tinta("#ffffff"))
        if p <= 0:
            continue
        q = suave(p)
        c.save()
        c.clipRect(RET(x, yd, w * q, passo * k + 1))
        c.drawImageRect(im, RET(0, yy, im.width(), passo), RET(x, yd, w, passo * k + .5), SUAVE, skia.Paint())
        c.restore()
        if p < 1:
            c.drawRect(RET(x, yd, w, passo * k), tinta(MARCA, .28 * (1 - p)))
            c.drawRect(RET(x + w * q - 4, yd + 3, 6, passo * k - 6), tinta(MARCA))


def _dinheiro(c, t, d, _):
    """O gráfico do ano, com as barras de cada mês crescendo."""
    x0, x11, x_fim, topo, base = 199, 1843, 1988, 185, 689  # onde estão as barras em grafico.png
    im = _img("grafico")
    if "vazio" not in _guardadas:  # o mesmo gráfico sem as barras: cada linha repete a cor de um vão entre elas
        a = np.asarray(Image.open(PECAS / "grafico.png").convert("RGBA")).copy()
        a[topo - 40:base, x0 - 4:x_fim] = a[topo - 40:base, x0 - 9:x0 - 8]
        _guardadas["vazio"] = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
    _zoom(c, t, d)
    x, y, w, passo = 34, 26, 1012, (x11 - x0) / 11
    k = w / im.width()
    h = im.height() * k
    _cartao(c, x - 8, y - 8, w + 16, h + 16)
    _por(c, _guardadas["vazio"], x, y, w)
    for i in range(12):
        p = suave(prog(t + .5, .2 * i, 1.1))
        if p > 0:
            e = x0 - 6 + i * passo
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(x + e * k, y + (base - (base - topo) * p) * k, x + (e + passo) * k, y + base * k))
            _por(c, im, x, y, w)
            c.restore()
    _cartao(c, 26, y + h + 40, 1028, 150)
    _por(c, _img("ano"), 46, y + h + 70, 988)


def _anota(c, t, d, _):
    """Trecho do vídeo demonstrativo do kit: duas compras anotadas."""
    q, k = [_img(f"anota{n}") for n in (1, 2, 3)], W / 932
    _zoom(c, t, d, .05, 150)
    c.drawRect(RET(-50, 600, 1200, 400), tinta("#d5cfe4"))
    _por(c, q[0], 0, 20, W)
    for im, linha, ini in ((q[1], 77, .15), (q[2], 113, 1.9)):
        p = prog(t, ini, 1.3)
        if p > 0:
            c.save()
            c.clipRect(RET(0, 20 + linha * k, W * ida(p), 62 * k))
            _por(c, im, 0, 20, W)
            c.restore()
        if 0 < p < 1:
            c.drawRect(RET(W * ida(p) - 4, 20 + (linha + 5) * k, 7, 44 * k), tinta(MARCA, 1 if int(t * 8) % 2 else .5))


def _gastos(c, t, d, _):
    im = _img("gastos")
    c.translate(0, -260 * ida(prog(t, 1.6, d - 1.8)))
    _cartao(c, 17, 18, 1046, im.height() * 1030 / im.width() + 16)
    _linhas(c, im, 91, 60, 24, 25, 26, 1030, t + .35, .13, True)


def _sobrou(c, t, d, _):
    im, w = _img("sobrou"), 900 * mola(prog(t + .15, 0, .5))
    _zoom(c, t, d)
    _cartao(c, 60, 30, 960, 380)
    _por(c, im, W / 2 - w / 2, 215 - w * im.height() / im.width() / 2, w)
    _destaque(c, 84, 54, 912, 332, prog(t, .3, .3), t)
    q = suave(prog(t, .2, .5))
    _cartao(c, 60, 450 + 80 * (1 - q), 960, 220, q)
    _por(c, _img("entrou"), 90, 480 + 80 * (1 - q), 880, q)


def _planejado(c, t, d, _):
    im, w = _img("categorias"), 1030
    k = w / im.width()
    _zoom(c, t, d)
    _cartao(c, 17, 18, 1046, im.height() * k + 16)
    _linhas(c, im, 88, 83.9, 13, 25, 26, w, t + .35, .10, False)
    for linha, ini in ((1, 1.3), (4, 1.8)):  # as duas categorias que passaram do planejado
        _destaque(c, 25 + w * .87, 26 + (88 + 83.9 * linha) * k, w * .128, 83.9 * k, mola(prog(t, ini, .4)), t)
    y = 70 + im.height() * k
    _cartao(c, 17, y - 8, 1046, _img("entradas").height() * k + 16)
    _por(c, _img("entradas"), 25, y, w)


def _kit(c, t, d, _):
    """A página de venda de verdade, com o preço e o que vem no kit."""
    c.drawRect(RET(0, 0, W, BAIXO), tinta("#fafafc"))
    _por(c, _img("preco"), 40, 60 * (1 - suave(prog(t, 0, .5))) - 55 * prog(t, .6, d), 1000)


def _nome(c, t, d, produto):
    _zoom(c, t, d, .05, 150)
    f, s = fonte(60), produto["canal"]
    w = f.measureText(s) + 200
    x = W / 2 - w / 2
    c.drawRoundRect(RET(x - 24, 40, w + 48, 190), 95, 95, tinta(TEXTO))
    _avatar(c, x + 10, 65, 140)
    c.drawString(s, x + 180, 156, f, tinta("#ffffff"))
    _toque(c, x + 180 + f.measureText(s) * .7, 205, t, 1.1)


def _perfil(c, t, d, _):
    """A tela real do perfil, com o link marcado."""
    im, (x0, y0, x1, y1) = _img("perfil"), perfil()["link"]
    w, x = 900, 90
    k, y = w / im.width(), 30 * (1 - suave(prog(t, 0, .4)))
    _zoom(c, prog(t, .4, d) * d, d, .05)
    _cartao(c, x, y, w, im.height() * k)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(RET(x, y, w, im.height() * k), 18, 18), True)
    _por(c, im, x, y, w)
    c.restore()
    _destaque(c, x + x0 * k, y + y0 * k, (x1 - x0) * k, (y1 - y0) * k, mola(prog(t, .7, .4)), t)
    _toque(c, min(x + (x1 + 65) * k, 960), y + (y0 + y1) / 2 * k, t, 1.6)


def _comentario(c, t, d, produto):
    _zoom(c, t, d, .05, 200)
    a, f = suave(prog(t, 0, .4)), lambda n: fonte(n, False)
    y, site = 60 * (1 - a), re.sub(r"^https?://|/$", "", produto["pagina"])
    _cartao(c, 70, y, 940, 330, a)
    _avatar(c, 106, y + 46, 92, a)
    c.drawString(f"Fixado por {produto['canal']}", 222, y + 58, f(32), tinta(CINZA, a))
    c.drawString(produto["canal"], 222, y + 106, fonte(36), tinta(TEXTO, a))
    tam = 52
    while f(tam).measureText(site) > 740:
        tam -= 2
    for i, linha in enumerate(("A planilha deste vídeo:", site)):
        c.drawString(linha, 222, y + 180 + 76 * i, f(tam), tinta(TEXTO, suave(prog(t, .25 + .2 * i, .35)) * a))
    _destaque(c, 202, y + 202, f(tam).measureText(site) + 40, 76, mola(prog(t, .9, .4)), t)


# nome em produto.telas (config.yaml) -> desenho e peso no tempo; as que saem primeiro quando o Short é curto vêm com 0 no fim
CENAS = {"dinheiro": (_dinheiro, 4.0, 1), "anota": (_anota, 3.4, 0), "gastos": (_gastos, 3.8, 1), "sobrou": (_sobrou, 2.4, 1), "planejado": (_planejado, 3.4, 0),
         "kit": (_kit, 3.4, 1), "nome": (_nome, 2.5, 1), "perfil": (_perfil, 4.4, 1), "comentario": (_comentario, 4.2, 1)}


def roteiro_visual(produto, duracao):
    """[(início, duração, cena, frase)] do começo ao fim do Short, sem buraco."""
    usa = [(n, *CENAS[n]) for n in produto["telas"] if duracao >= 24 or CENAS[n][2]]
    soma, t, saida = sum(p for _, _, p, _ in usa), 0.0, []
    for n, _, peso, _ in usa:
        d = duracao * peso / soma
        saida.append((t, d, n, produto["telas"][n]))
        t += d
    return saida


def falas(frases):
    """A legenda da faixa do meio: [(início, fim, [(palavra, está sendo dita)])]."""
    from .agents.a08_editor import legendas  # o editor também usa este módulo
    saida = []
    for bloco in legendas(frases, 30, AMARELO).strip().split("\n\n"):
        _, tempos, texto = bloco.split("\n")
        a, b = (sum(float(x) * m for x, m in zip(q.replace(",", ".").split(":"), (3600, 60, 1))) for q in tempos.split(" --> "))
        saida.append((a, b, [(re.sub("<.*?>", "", x), "<font" in x) for x in re.findall(r"<font[^>]*>[^<]*</font>|\S+", texto)]))
    return saida


class Anuncio:
    """Desenha a parte de baixo do Short: faixa da legenda e, sob ela, o produto."""

    def __init__(self, produto, frases, duracao):
        self.produto, self.legenda, self.cenas = produto, falas(frases), roteiro_visual(produto, duracao)
        self.palco = animacao.Palco((W, BAIXO), "grafite_azul")
        self.tela = skia.Surface(W, FAIXA + BAIXO)

    def _faixa(self, c, t):
        c.drawRect(RET(0, 0, W, FAIXA), tinta("#0b0e14"))
        for y in (0, FAIXA - 4):
            c.drawRect(RET(0, y, W, 4), tinta(animacao.OURO))
        agora = [x for x in self.legenda if x[0] <= t < x[1] + .32]
        if agora:
            palavras, tam = agora[-1][2], 62
            while (w := fonte(tam).measureText(" ".join(p for p, _ in palavras))) > 1010:
                tam -= 2
            x, f = W / 2 - w / 2, fonte(tam)
            for p, dita in palavras:
                c.drawString(p, x, FAIXA / 2 + tam * .36, f, tinta(AMARELO if dita else "#ffffff"))
                x += f.measureText(p + " ")

    def quadro(self, t):
        c, p = self.tela.getCanvas(), self.palco
        c.save()
        self._faixa(c, t)
        c.translate(0, FAIXA)
        c.drawRect(RET(0, 0, W, BAIXO), tinta(CLARO))
        n = max(i for i, x in enumerate(self.cenas) if x[0] <= t + 1e-6)
        ini, d, cena, frase = self.cenas[n]
        a = t - ini
        c.save()
        c.clipRect(RET(0, TOPO, W, BAIXO))
        c.translate(90 * (1 - suave(prog(a, 0, .22))) if n else 0, TOPO)
        CENAS[cena][0](c, a, d, self.produto)
        c.restore()
        c.drawRect(RET(0, 0, W, 146), tinta(ROXO))
        c.drawRect(RET(0, 146, W, TOPO - 146), tinta("#ffffff"))
        c.drawRect(RET(0, TOPO - 3, W, 3), tinta("#d9d4e6"))
        antes, p.c = p.c, c
        p.escrita(self.produto["nome"], W / 2, 66, 56, "#ffffff", 1, True)
        c.save()
        c.translate(W / 2, 108)
        c.scale(*[1 + .02 * math.sin(t * 3.2)] * 2)
        p.escrita(f"{self.produto['preco']}  ·  link no perfil do canal", 0, 14, 42, AMARELO, 1, True)
        c.restore()
        q = suave(prog(a, 0, .35)) if n else 1
        p.escrita(frase, W / 2, 216 + 24 * (1 - q), 54, TEXTO, q, True)
        p.c = antes
        c.restore()
        return self.tela.toarray(colorType=skia.kRGBA_8888_ColorType)


def _parte(pedido):
    produto, frases, duracao, fps, de, ate, saida = pedido
    cmd = [ferramenta("ffmpeg"), "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{FAIXA + BAIXO}", "-r", str(fps), "-i", "-",
           "-vf", COR, *MARCA_COR, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "2", "-pix_fmt", "yuv420p", "-video_track_timescale", "15360", saida]
    ff, a = subprocess.Popen(cmd, stdin=subprocess.PIPE), Anuncio(produto, frases, duracao)
    for n in range(de, ate):
        ff.stdin.write(a.quadro(n / fps).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise ErroModulo(f"FFmpeg falhou no anúncio do Short ({Path(saida).name})")


def gravar(pasta, produto, frases, duracao, fps, quadros, partes=4):
    """Grava a parte de baixo em pedaços e devolve a lista para o FFmpeg juntar."""
    cortes = [round(quadros * n / partes) for n in range(partes + 1)]
    pedidos = [(produto, frases, duracao, fps, a, b, str(pasta / f"anuncio{n}.mp4")) for n, (a, b) in enumerate(zip(cortes, cortes[1:]))]
    with ProcessPoolExecutor(partes) as ex:
        list(ex.map(_parte, pedidos))
    (pasta / "anuncio.txt").write_text("".join(f"file 'anuncio{n}.mp4'\n" for n in range(partes)), encoding="utf-8")
    return pasta / "anuncio.txt"


def perfil():
    return json.loads((PECAS / "perfil.json").read_text(encoding="utf-8"))


def pendencias(r):
    """O anúncio manda a pessoa ao perfil: sem o link lá, conferido na página do canal, nenhum Short com o produto sai."""
    com = [n for n, s in enumerate(r["shorts"], 1) if s.get("divisao")]
    return [f"short {com[0]}: o link do produto ainda não foi conferido no perfil do canal; rode python main.py produto"] if com and not perfil()["conferido"] else []


def cabe(ctx, s):
    """O Short leva o produto? Sim quando o roteiro pede ou, com o link já conferido no perfil, em todo Short financeiro deste canal."""
    if s.get("divisao"):
        return True
    sozinho = {"gancho": "", "cta": "", "blocos": [], "shorts": [{**s, "divisao": "metade"}]}
    return bool(ctx.cfg.get("produto")) and not ctx.conta and bool(perfil()["conferido"]) and not gates.produto(ctx.cfg, sozinho)


def conferir_perfil(ctx):
    """Abre o perfil público do canal como num celular, confere o link e guarda a tela real que aparece no anúncio. O YouTube mostra ali o endereço, não o título."""
    from playwright.sync_api import sync_playwright
    produto = ctx.cfg["produto"]
    site = re.sub(r"^https?://|/$", "", produto["pagina"])
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome", headless=True)
        try:
            pag = nav.new_context(**{**p.devices["Pixel 7"], "locale": "pt-BR", "device_scale_factor": 3}).new_page()
            pag.goto(f"https://m.youtube.com/{produto['canal']}?hl=pt-BR&gl=BR", timeout=45000, wait_until="load")
            pag.wait_for_timeout(9000)
            alvo = pag.evaluate("""([nome, site]) => {
                const e = [...document.querySelectorAll('a')].filter(x => x.textContent.includes(nome) || x.textContent.includes(site))
                    .map(x => x.getBoundingClientRect()).find(r => r.height > 0 && r.height < 60 && r.y < 700);
                return e ? [e.x, e.y, e.right, e.bottom] : null }""", [produto["nome"], site])
            if not alvo:
                raise ErroModulo(f"o link do produto não está no perfil do canal: em Personalização, adicione \"{produto['nome']}\" com {produto['pagina']}")
            arq = PECAS / "perfil.png"
            pag.screenshot(path=str(arq))
        finally:
            nav.close()
    x0, y0, x1, y1 = (3 * v for v in alvo)
    with Image.open(arq) as im:
        tela = im.convert("RGB")
    topo = max(0, round(y0 - 360))  # o link fica acima dos botões do Shorts
    tela.crop((0, topo, tela.width, min(tela.height, topo + 1075))).save(arq, optimize=True)
    dados = {"conferido": date.today().isoformat(), "link": [max(8, round(x0 - 14)), round(y0 - topo - 18), round(x1 + 20), round(y1 - topo + 18)]}
    (PECAS / "perfil.json").write_text(json.dumps(dados, indent=1), encoding="utf-8")
    return dados
