"""Cartões, gráficos e thumbnail, todos desenhados aqui."""
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
from matplotlib.figure import Figure
from PIL import Image, ImageDraw, ImageFont

from .variacao import PALETAS, SERIES

TINTA, TINTA2, GRADE = "#efefef", "#b4b4b4", "#3a3f45"
FONTES = [("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"),
          ("/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf", "/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf")]


def _arq(negrito):
    achada = next((par[negrito] for par in FONTES if all(Path(p).exists() for p in par)), None)
    return achada or font_manager.findfont(
        font_manager.FontProperties(family="DejaVu Sans", weight="bold" if negrito else "normal"))


def fonte(tam, negrito=False):
    return ImageFont.truetype(_arq(negrito), tam)


for _n in (False, True):
    font_manager.fontManager.addfont(_arq(_n))
FAMILIA = font_manager.FontProperties(fname=_arq(False)).get_name()
matplotlib.rcParams["font.family"] = FAMILIA


def _quebrar(d, texto, f, largura):
    linhas, atual = [], ""
    for p in texto.split():
        teste = f"{atual} {p}".strip()
        if d.textlength(teste, font=f) <= largura or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    return linhas + ([atual] if atual else [])


def _caber(d, texto, largura, altura, tam, negrito, minimo=28):
    while True:
        f = fonte(tam, negrito)
        linhas = _quebrar(d, texto, f, largura)
        h = int(tam * 1.22)
        if tam <= minimo or (len(linhas) * h <= altura and all(d.textlength(x, font=f) <= largura for x in linhas)):
            return f, linhas, h
        tam -= 4


def _base(tam, paleta):
    im = Image.new("RGB", tam, PALETAS[paleta]["fundo"])
    return im, ImageDraw.Draw(im), PALETAS[paleta]["destaque"]


def _rodape(d, tam, texto):
    """Fonte dos dados acima da faixa reservada às legendas."""
    if texto:
        w, h = tam
        alto = h > w  # no vertical a legenda é maior: a fonte sobe e cresce
        d.text((int(w * .07), int(h * (.765 if alto else .815))), textwrap.shorten(f"Fonte: {texto}", 50 if alto else 95),
               font=fonte(int(min(tam) * (.034 if alto else .024))), fill=TINTA2)


def _mistura(a, b, q):
    pa, pb = (Image.new("RGB", (1, 1), c).getpixel((0, 0)) for c in (a, b))
    return tuple(round(x + (y - x) * q) for x, y in zip(pa, pb))


def _motivo(d, tam, paleta, semente):
    """Fundo discreto: anéis que mudam de canto a cada cartão."""
    w, h = tam
    n = sum(map(ord, semente))
    cx, cy = (w if n % 2 else int(w * .82)), (0 if n % 3 == 0 else int(h * .75))
    for i in range(6, 0, -1):
        r = int(min(tam) * .13 * i)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=_mistura(PALETAS[paleta]["fundo"], PALETAS[paleta]["destaque"], .30 - .035 * i), width=max(4, int(min(tam) * .009)))


def _pilha(destino, tam, paleta, partes, origem, semente):
    """Empilha textos centralizados na altura útil, acima das legendas."""
    im, d, cor = _base(tam, paleta)
    _motivo(d, tam, paleta, semente)
    w, h = tam
    x, larg, vao, k = int(w * .07), int(w * .84), int(h * .035), min(tam)
    prontos = [(*_caber(d, texto, larg, h * alt, int(k * t), neg), c) for texto, alt, t, neg, c in partes if texto]
    total = sum(len(l) * lh for _, l, lh, _ in prontos) + vao * len(prontos) + 10
    y = int(h * .13) + max(0, int((h * (.62 if h > w else .66) - total) / 2))
    d.rectangle([x, y, x + int(k * .13), y + 10], fill=cor)
    y += 10 + vao
    for f, linhas, lh, c in prontos:
        for l in linhas:
            d.text((x, y), l, font=f, fill=c)
            y += lh
        y += vao
    _rodape(d, tam, origem)
    im.save(destino)


def cartao(destino, tam, paleta, titulo, texto, origem=""):
    _pilha(destino, tam, paleta, [(titulo, .34, .115, True, TINTA), (texto, .30, .064, False, "#cfcfcf")], origem, titulo)


def numero(destino, tam, paleta, titulo, valor, origem=""):
    _pilha(destino, tam, paleta, [(valor, .34, .25, True, TINTA), (titulo, .28, .064, False, "#cfcfcf")], origem, titulo)


def _rotulo(v, unidade, casas=0):
    t = f"{v:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return t + ("%" if unidade.strip().startswith("%") else "")


def grafico(destino, tam, paleta, v, origem="", completo=True):
    """completo=False desenha só a moldura, para a animação de entrada."""
    w, h = tam
    fundo, cor1 = PALETAS[paleta]["fundo"], PALETAS[paleta]["destaque"]
    alto = h > w
    k = min(tam) / 1080 * (1.55 if alto else 1.4)
    fig = Figure(figsize=(w / 100, h / 100), dpi=100, facecolor=fundo)
    ax = fig.add_axes([.12 if alto else .09, .30 if alto else .27, .82 if alto else .84, .40 if alto else .43])
    ax.set_facecolor(fundo)
    fig.text(.07, .93 if not alto else .86, "\n".join(textwrap.wrap(v["titulo"], 24 if alto else 44)[:3 if alto else 2]),
             color=TINTA, fontsize=34 * k, fontweight="bold", va="top")
    sub = v["unidade"]
    if sub:
        fig.text(.07, .775 if not alto else .725, sub, color=TINTA2, fontsize=20 * k, va="top")
    if origem:
        fig.text(.07, .165 if not alto else .235, textwrap.shorten(f"Fonte: {origem}", 48 if alto else 95), color=TINTA2, fontsize=17 * k, va="bottom")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(colors=TINTA2, labelsize=20 * k, length=0, pad=8)
    series, rot, tipo = v["series"], v["rotulos"], v["tipo"]
    cores = [cor1] if len(series) == 1 else SERIES[:len(series)]
    vis = 1.0 if completo else 0.0
    casas = int(any(x != int(x) for s in series for x in s["valores"]))
    if tipo == "linha_tempo":
        ax.set_axis_off()
        n = len(rot)
        if alto:
            ax.set_xlim(0, 1); ax.set_ylim(n - .5, -.5)
            ax.plot([.04, .04], [0, n - 1], color=GRADE, lw=4 * k)
            for i, (r, e) in enumerate(zip(rot, v["eventos"])):
                ax.plot(.04, i, "o", ms=18 * k, color=cor1, alpha=vis)
                ax.text(.11, i, r + "\n" + "\n".join(textwrap.wrap(e, 26)[:3]), color=TINTA, fontsize=20 * k, va="center", alpha=vis)
        else:
            ax.set_xlim(-.5, n - .5); ax.set_ylim(0, 1)
            ax.plot([0, n - 1], [.62, .62], color=GRADE, lw=4 * k)
            for i, (r, e) in enumerate(zip(rot, v["eventos"])):
                ax.plot(i, .62, "o", ms=18 * k, color=cor1, alpha=vis)
                ax.text(i, .72, r, color=TINTA, fontsize=24 * k, fontweight="bold", ha="center", alpha=vis)
                ax.text(i, .52, "\n".join(textwrap.wrap(e, max(12, 62 // n))[:5]), color=TINTA2, fontsize=18 * k,
                        ha="center", va="top", alpha=vis)
    else:
        todos = [x for s in series for x in s["valores"]]
        folga = (max(todos + [0]) - min(todos + [0])) * .14 or 1
        lim = (min(todos + [0]) - (folga if min(todos) < 0 else 0), max(todos + [0]) + folga)
        pos, m = range(len(rot)), len(series)
        if tipo == "linha":
            ax.set_xlim(-.25, len(rot) - .75 + (.0 if m == 1 else .6)); ax.set_ylim(*lim)
            for s, c in zip(series, cores):
                ax.plot(pos, s["valores"], color=c, lw=5 * k, marker="o", ms=12 * k, mec=fundo, mew=2 * k, alpha=vis, zorder=3)
                marcar = range(len(rot)) if m == 1 and len(rot) <= 7 else [len(rot) - 1]
                for i in marcar:
                    ax.annotate(_rotulo(s["valores"][i], v["unidade"], casas), (i, s["valores"][i]), xytext=(0, 14 * k),
                                textcoords="offset points", ha="center", color=TINTA, fontsize=20 * k, alpha=vis)
            ax.set_xticks(list(pos), rot)
        else:
            larg = .5 / m
            for j, (s, c) in enumerate(zip(series, cores)):
                off = [i + (j - (m - 1) / 2) * (larg + .02) for i in pos]
                desenha = ax.barh if tipo == "barras_h" else ax.bar
                desenha(off, s["valores"], larg, color=c, alpha=vis, zorder=3)
                for o, x in zip(off, s["valores"]):
                    d = 8 * k * (1 if x >= 0 else -1)
                    if tipo == "barras_h":
                        ax.annotate(_rotulo(x, v["unidade"], casas), (x, o), xytext=(d, 0), textcoords="offset points",
                                    va="center", ha="left" if x >= 0 else "right", color=TINTA, fontsize=20 * k, alpha=vis)
                    else:
                        ax.annotate(_rotulo(x, v["unidade"], casas), (o, x), xytext=(0, d), textcoords="offset points",
                                    ha="center", va="bottom" if x >= 0 else "top", color=TINTA, fontsize=20 * k, alpha=vis)
            if tipo == "barras_h":
                ax.set_yticks(list(pos), rot); ax.set_xlim(*lim); ax.invert_yaxis(); ax.set_xticks([])
                ax.axvline(0, color=GRADE, lw=2 * k)
                ax.set_position([.27 if not alto else .34, ax.get_position().y0, .62 if not alto else .55, ax.get_position().height])
            else:
                ax.set_xticks(list(pos), rot); ax.set_ylim(*lim)
        if tipo != "barras_h":
            ax.set_yticks([])
            ax.axhline(0 if lim[0] <= 0 else lim[0], color=GRADE, lw=2 * k, zorder=1)
        if m > 1:
            from matplotlib.patches import Patch
            fig.legend(handles=[Patch(color=c, label=s["nome"]) for s, c in zip(series, cores)], loc="upper right",
                       bbox_to_anchor=(.94, .79), ncol=m, frameon=False, labelcolor=TINTA, fontsize=20 * k)
    fig.savefig(destino, facecolor=fundo)


def desenhar(destino, tam, paleta, v, origem="", completo=True):
    if v["tipo"] == "cartao":
        cartao(destino, tam, paleta, v["titulo"], v["texto"], origem)
    elif v["tipo"] == "numero":
        numero(destino, tam, paleta, v["titulo"], v["texto"], origem)
    else:
        grafico(destino, tam, paleta, v, origem, completo)


def thumbnail(destino, paleta, texto, destaque, serie, layout=0):
    im, d, cor = _base((1280, 720), paleta)
    if len(serie) > 2:
        mn, mx = min(serie), max(serie)
        pts = [(int(40 + i * 1200 / (len(serie) - 1)), int(640 - (x - mn) / ((mx - mn) or 1) * 420)) for i, x in enumerate(serie)]
        escuro = tuple(int(a * .45) for a in Image.new("RGB", (1, 1), cor).getpixel((0, 0)))
        d.polygon([(pts[0][0], 720)] + pts + [(pts[-1][0], 720)], fill=escuro)
        d.line(pts, fill=cor, width=14, joint="curve")
    f, linhas, lh = _caber(d, texto.upper(), 1130, 330 if destaque else 500, 170, True)
    blocos = [("texto", f, linhas, lh, "#ffffff")]
    if destaque:
        fd, ld, hd = _caber(d, destaque, 1130, 220, 200, True)
        blocos.insert(0 if layout else 1, ("destaque", fd, ld, hd, cor))
    y = 50
    for _, ft, ls, h_, c in blocos:
        for l in ls:
            d.text((60, y), l, font=ft, fill=c, stroke_width=9, stroke_fill="#0b0b0b"); y += h_
        y += 18
    im.save(destino, optimize=True)