"""Motor de animação: cada cena é desenhada quadro a quadro, com ilustrações, gráficos que se movem e logos."""
import json
import math
import random
import re
import subprocess
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
import skia
from PIL import Image, ImageFilter, ImageOps

from . import marca
from .core.erros import ErroModulo
from .core.ff import ferramenta, COR, MARCA_COR, SELO_COR
from .variacao import PALETAS
from .fontes import arquivo

TINTA, TINTA2, BOM, RUIM = "#f4f6f8", "#b9c2cc", "#35c27a", "#ff5a5f"
SERIES = ["#338ced", "#e76624", "#00a888"]
LADOS = [(r"claude|anthropic", "#e8734a"), (r"chatgpt|openai|\bgpt", "#12a884"), (r"copilot|microsoft", "#338ced"), (r"\bpix\b", "#17b8a6"), (r"cart(ão|ões)|crédito", "#e0568f"),
         (r"fednow", "#338ced"), (r"\bgta (vi|6)\b", "#ff5fa8"), (r"\bgta (v|5)\b", "#35c0e8"), (r"vingadores", "#8f6bff"),
         (r"\blojas\b", "#ff7a4d"), (r"take-two", "#ffc93c")]  # numa comparação, cada lado tem sempre a mesma cor
ICONES = json.loads((Path(__file__).parent / "icones.json").read_text(encoding="utf-8"))
BRASIL = json.loads((Path(__file__).parent / "brasil.json").read_text(encoding="utf-8"))  # malha do IBGE
PROPRIOS = ("moeda-real", "carne", "geladeira", "fogao", "loja", "aplicativo", "maquininha", "turbina-eolica", "torre-energia", "plataforma-petroleo")
CATALOGO = sorted([*ICONES, *PROPRIOS])
ACOES = ["destaque", "fluxo", "ciclo", "comparacao", "balanca", "sobe", "cai", "caminha", "entra", "sai",
         "cresce", "encolhe", "quebra", "aperta", "lista", "desenha", "une", "troca"]
TRACOS = {  # desenho a traço, em caixa de 100 x 100: a linha aparece na velocidade da voz (NUNCA_ESTATICO.md, família 1)
    "pessoa": "M50 12 a17 17 0 1 0 .1 0 Z M16 92 C16 62 32 54 50 54 C68 54 84 62 84 92",
    "conversa": "M12 14 H88 V68 H46 L26 88 V68 H12 Z M28 34 H72 M28 49 H58",
    "servidor": "M18 10 H82 V34 H18 Z M18 38 H82 V62 H18 Z M18 66 H82 V90 H18 Z M28 22 H40 M28 50 H40 M28 78 H40 M70 22 h2 M70 50 h2 M70 78 h2",
    "chip": "M26 26 H74 V74 H26 Z M40 40 H60 V60 H40 Z M36 26 V10 M50 26 V10 M64 26 V10 M36 74 V90 M50 74 V90 M64 74 V90 M26 36 H10 M26 50 H10 M26 64 H10 M74 36 H90 M74 50 H90 M74 64 H90",
    "dinheiro": "M6 26 H94 V74 H6 Z M50 36 a14 14 0 1 0 .1 0 Z M16 36 h6 M78 64 h6",
    "energia": "M56 6 L22 56 H48 L42 94 L78 42 H52 Z",
    "predio": "M20 92 V12 H62 V92 M62 40 H84 V92 M8 92 H94 M32 26 H50 M32 42 H50 M32 58 H50 M32 74 H50",
    "anuncio": "M12 40 V60 L30 62 L78 84 V16 L30 38 Z M30 62 L38 90 H50 L44 68",
    "cartao": "M8 22 H92 V78 H8 Z M8 38 H92 M20 60 H46",
    "alvo": "M50 10 a40 40 0 1 0 .1 0 Z M50 28 a22 22 0 1 0 .1 0 Z M50 44 a6 6 0 1 0 .1 0 Z",
    "grafico": "M12 10 V90 H92 M24 74 L42 54 L56 62 L84 24 M68 24 H84 V40"}
VIRADOS = {"man-walking", "delivery-truck", "automobile", "articulated-lorry", "bus", "person-running"}  # olham para a esquerda
AMOSTRA = skia.SamplingOptions(skia.FilterMode.kLinear)
MEDIDAS = (64, 96, 144, 216, 324, 480, 640)


def prog(t, ini, dur):
    return min(1.0, max(0.0, (t - ini) / max(dur, 1e-6)))


def suave(p):
    return 1 - (1 - p) ** 3


def ida(p):
    return p * p * (3 - 2 * p)


def mola(p):
    return 0.0 if p <= 0 else 1 + 2.4 * (p - 1) ** 3 + 1.4 * (p - 1) ** 2


def cor(h, a=1.0):
    h = h.lstrip("#")
    return skia.Color4f(int(h[:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, max(0.0, min(1.0, a)))


def mescla(a, b, q):
    x, y = (tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) for h in (a, b))
    return "#%02x%02x%02x" % tuple(round(m + (n - m) * q) for m, n in zip(x, y))


def tinta(h, a=1.0, **k):
    return skia.Paint(Color4f=cor(h, a), AntiAlias=True, **k)


def traco(h, larg, a=1.0, **k):
    return tinta(h, a, Style=skia.Paint.kStroke_Style, StrokeWidth=larg, StrokeCap=skia.Paint.kRound_Cap,
                 StrokeJoin=skia.Paint.kRound_Join, **k)


@lru_cache(None)
def _face(negrito):
    return skia.Typeface.MakeFromFile(arquivo(negrito))


@lru_cache(512)
def fonte(tam, negrito=True):
    f = skia.Font(_face(negrito), tam)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


POUSO = .45  # segundo em que a coroa pousa na abertura


AMARELO = "#ffd21f"
VEU = {"foto": 0, "tela": .80, "numero": .60, "cena": .74, "documento": .55, "abertura": 0}  # quanto escurecer a foto atrás de cada tipo
QPS_TELA = 15  # quadros por segundo das gravações de tela


def tem_grifo(arq):
    """A gravação da página tem trecho grifado? A imagem e o som da caneta (a08_editor) seguem a mesma resposta."""
    ficha = arq / "ficha.json"
    return ficha.is_file() and bool(json.loads(ficha.read_text(encoding="utf-8")).get("trecho"))


@lru_cache(None)
def _gravacao(arq):
    """Uma imagem parada ou a pasta com os quadros de uma gravação."""
    p = Path(arq)
    quadros = sorted(map(str, p.glob("*.jpg"))) if p.is_dir() else [arq] if p.exists() else []
    if not quadros:
        raise ErroModulo(f"falta a gravação de tela {p.name}")
    return quadros


@lru_cache(3)
def _tela(arq):
    with Image.open(arq) as im:
        return im.convert("RGB")


@lru_cache(2)
def _desfocada(arq, w, h):
    im = _tela(arq)
    larg = im.height * w / h
    pequena = im.resize((w // 12, h // 12), Image.BOX, box=(0, 0, larg, im.height)).filter(ImageFilter.GaussianBlur(3))
    cheia = Image.blend(pequena, Image.new("RGB", pequena.size, "#12305c"), .45).resize((w, h), Image.BICUBIC)
    return np.asarray(cheia)


@lru_cache(2)
def _atras(arq, w, h):
    """Imagem que fica atrás da página no Short: pequena, desfocada e escura, para a cena anterior continuar à vista sem disputar a leitura."""
    with Image.open(arq) as im:
        im = ImageOps.fit(im.convert("RGB"), (w // 8, h // 8), Image.BOX).filter(ImageFilter.GaussianBlur(3))
    return Image.blend(im, Image.new("RGB", im.size, "#070a10"), .55)


def _degrade(a, b, h=512):
    return skia.GradientShader.MakeLinear([(0, 0), (0, h)], [skia.Color(*(int(x.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))) for x in (a, b)])


def _caixa(c, x, y, w, h, r, a, b):
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, skia.Paint(Shader=_degrade(a, b), AntiAlias=True))


def _proprio(nome, c):
    """Ilustrações que faltam no catálogo, desenhadas aqui em 512x512."""
    if nome == "moeda-real":
        c.drawCircle(256, 256, 236, skia.Paint(Shader=_degrade("#ffd95a", "#f08a1d"), AntiAlias=True))
        c.drawCircle(256, 256, 190, traco("#c96a12", 14))
        f = fonte(190)
        c.drawString("R$", 256 - f.measureText("R$") / 2, 322, f, tinta("#9a4a08"))
    elif nome == "carne":
        for n, (a, b) in enumerate((("#8fa6c4", "#6f86a6"), ("#b9c9de", "#93a8c4"), ("#ffffff", "#dfe7f1"))):
            _caixa(c, 52 + n * 22, 96 + n * 26, 372, 250, 18, a, b)
        _caixa(c, 96, 148, 84, 250, 18, "#ff6b6b", "#d93a4a")
        for k in range(4):
            c.drawRoundRect(skia.Rect.MakeXYWH(208, 188 + k * 44, 210 if k % 2 else 236, 18), 9, 9, tinta("#8b9bb0"))
        for k in range(9):
            c.drawCircle(188, 166 + k * 27, 5, tinta("#a9b8ca"))
    elif nome == "geladeira":
        _caixa(c, 120, 30, 272, 440, 34, "#f3f7fb", "#b7c5d6")
        c.drawRect(skia.Rect.MakeXYWH(120, 190, 272, 10), tinta("#8fa0b5"))
        for y, h in ((96, 66), (230, 110)):
            c.drawRoundRect(skia.Rect.MakeXYWH(152, y, 18, h), 9, 9, tinta("#6d7f96"))
        c.drawRoundRect(skia.Rect.MakeXYWH(282, 84, 74, 44), 8, 8, tinta("#4fb4f5"))
        for x in (150, 322):
            c.drawRoundRect(skia.Rect.MakeXYWH(x, 466, 40, 18), 6, 6, tinta("#55637a"))
    elif nome == "fogao":
        _caixa(c, 90, 120, 332, 360, 26, "#eef3f8", "#aebdd0")
        c.drawRoundRect(skia.Rect.MakeXYWH(90, 104, 332, 34), 12, 12, tinta("#3c4759"))
        for x in (160, 256, 352):
            c.drawCircle(x, 176, 20, tinta("#e2504f"))
        c.drawRoundRect(skia.Rect.MakeXYWH(130, 226, 252, 200), 20, 20, tinta("#2b3444"))
        c.drawRoundRect(skia.Rect.MakeXYWH(154, 254, 204, 144), 14, 14, skia.Paint(Shader=_degrade("#ffb347", "#e2504f"), AntiAlias=True))
        for x in (140, 290):
            c.drawRoundRect(skia.Rect.MakeXYWH(x, 82, 84, 22), 10, 10, tinta("#566379"))
    elif nome == "aplicativo":
        _caixa(c, 136, 20, 240, 472, 40, "#3a4658", "#1d2532")
        _caixa(c, 152, 52, 208, 404, 18, "#ffffff", "#dbe5f0")
        for k, h in enumerate(("#ff6b6b", "#ffb347", "#35c27a", "#4fb4f5", "#9b7bff", "#ff8ac2")):
            _caixa(c, 172 + k % 2 * 92, 82 + k // 2 * 92, 76, 76, 20, mescla(h, "#ffffff", .2), h)
        _caixa(c, 172, 372, 168, 52, 26, "#4fa3ff", "#1f6fe0")
    elif nome == "maquininha":
        _caixa(c, 196, 10, 120, 120, 8, "#ffffff", "#dfe7f1")
        for k in range(3):
            c.drawRect(skia.Rect.MakeXYWH(214, 28 + 22 * k, 84 - 20 * (k % 2), 8), tinta("#9aa9bb"))
        _caixa(c, 126, 96, 260, 396, 40, "#ffd24d", "#f0a31d")
        _caixa(c, 156, 130, 200, 110, 14, "#27344a", "#141c2a")
        for k in range(12):
            _caixa(c, 160 + k % 3 * 68, 264 + k // 3 * 52, 54, 38, 10, *(("#ffffff", "#dbe3ec") if k < 9 else (("#ff6b6b", "#d93a4a"), ("#ffe28a", "#f2c23b"), ("#4ad48c", "#1fa564"))[k - 9]))
    elif nome == "turbina-eolica":
        base = skia.Path(); base.addPoly([skia.Point(*q) for q in ((244, 196), (268, 196), (286, 494), (226, 494))], True)
        c.drawPath(base, skia.Paint(Shader=_degrade("#ffffff", "#a9b9cb"), AntiAlias=True))
        for k in range(3):
            c.save(); c.translate(256, 190); c.rotate(k * 120 + 14)
            pa = skia.Path(); pa.moveTo(-10, 0); pa.quadTo(-34, -70, -4, -186); pa.quadTo(16, -80, 12, 0); pa.close()
            c.drawPath(pa, tinta("#eef4fa")); c.drawPath(pa, traco("#9fb1c5", 5)); c.restore()
        c.drawCircle(256, 190, 24, tinta("#4fa3ff"))
    elif nome == "torre-energia":
        for x0, x1 in ((236, 150), (276, 362)):
            c.drawLine(x0, 60, x1, 490, traco("#c4d0de", 16))
        for k in range(5):
            a, b = k / 5, (k + 1) / 5
            e = lambda q: 236 - 86 * q
            d_ = lambda q: 276 + 86 * q
            c.drawLine(e(a), 60 + 430 * a, d_(b), 60 + 430 * b, traco("#93a5ba", 9)); c.drawLine(d_(a), 60 + 430 * a, e(b), 60 + 430 * b, traco("#93a5ba", 9))
        for y, w in ((128, 190), (216, 150)):
            c.drawLine(256 - w, y, 256 + w, y, traco("#c4d0de", 14))
            for x in (256 - w, 256 + w):
                c.drawLine(x, y, x, y + 34, traco("#4fa3ff", 12)); c.drawCircle(x, y + 42, 11, tinta("#ffd24d"))
    elif nome == "plataforma-petroleo":
        for x in (120, 226, 332):
            c.drawRect(skia.Rect.MakeXYWH(x, 300, 34, 150), tinta("#8a9aae"))
        _caixa(c, 70, 250, 350, 66, 10, "#ffb347", "#e27a1d")
        _caixa(c, 96, 178, 120, 74, 8, "#eef3f8", "#b9c7d8")
        for a, b in (((270, 250), (312, 40)), ((354, 250), (312, 40)), ((284, 182), (354, 250)), ((340, 182), (270, 250)), ((296, 112), (340, 182)), ((328, 112), (284, 182))):
            c.drawLine(*a, *b, traco("#d9e2ec", 11))
        c.drawCircle(420, 170, 26, tinta("#ff7a2f")); c.drawLine(420, 190, 400, 250, traco("#8a9aae", 10))
        _caixa(c, 20, 424, 472, 66, 30, "#3fb1f7", "#1a6fd1")
    else:  # loja
        _caixa(c, 66, 190, 380, 290, 14, "#e9eff6", "#b4c3d5")
        c.drawRoundRect(skia.Rect.MakeXYWH(96, 296, 176, 122), 10, 10, skia.Paint(Shader=_degrade("#8fe0ff", "#2a9df0"), AntiAlias=True))
        c.drawRoundRect(skia.Rect.MakeXYWH(306, 296, 108, 184), 10, 10, tinta("#7a4b34"))
        c.drawCircle(328, 392, 8, tinta("#ffd35a"))
        _caixa(c, 116, 70, 280, 74, 16, "#2f7de1", "#1f5db4")
        for k in range(3):
            c.drawCircle(196 + 60 * k, 107, 14, tinta("#ffffff"))
        for k in range(6):
            x = 40 + k * 72
            c.save(); c.clipRect(skia.Rect.MakeXYWH(x, 150, 72, 200))
            c.drawRoundRect(skia.Rect.MakeXYWH(x, 110, 72, 140), 34, 34, tinta("#ff5a5f" if k % 2 == 0 else "#ffffff"))
            c.restore()


@lru_cache(None)
def imagem_icone(nome):
    nome = {"potable-water": "droplet"}.get(nome, nome)  # o desenho original sai como um quadrado liso
    lado, folga = 512, 64
    s = skia.Surface(lado + folga * 2, lado + folga * 2)
    c = s.getCanvas()
    c.clear(0)
    c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.DropShadow(0, 16, 18, 18, skia.Color(0, 0, 0, 120))))
    c.translate(folga, folga)
    if nome in PROPRIOS:
        _proprio(nome, c)
    else:
        i = ICONES.get(nome) or ICONES["package"]
        w, h = i.get("w", 32), i.get("h", 32)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
               f'viewBox="0 0 {w} {h}">{i["body"]}</svg>')
        dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(svg.encode(), copyData=True))
        c.scale(lado / w, lado / h)
        dom.setContainerSize(skia.Size(w, h))
        dom.render(c)
    c.restore()
    return s.makeImageSnapshot()


@lru_cache(None)
def icone_medida(nome, lado):
    """Cópia já reduzida: ampliar pouco é bem mais rápido do que reduzir muito a cada quadro."""
    return imagem_icone(nome).resize(lado, lado, skia.SamplingOptions(skia.CubicResampler.Mitchell()))


@lru_cache(64)
def _imagem(arq, larg):
    im = skia.Image.open(arq)
    return im.resize(larg, max(1, round(im.height() * larg / im.width())), skia.SamplingOptions(skia.CubicResampler.Mitchell()))


FOLGA = 1.15  # a foto é guardada um pouco maior que a tela, para a câmera andar sem perder nitidez


@lru_cache(4)
def _cobrir(arq, w, h, veu=0, centro=.5, encher=0):
    """Foto recortada para cobrir a tela; o corte vertical privilegia o terço de cima, onde ficam rostos e fachadas.
    `encher` amplia a foto deitada até essa fração da altura, em volta do assunto: só na cena que pede."""
    with Image.open(arq) as im:
        im = im.convert("RGB")
        k = max(w * FOLGA / im.width, h * FOLGA / im.height)
        if k > 2.6 and h > w * 1.3 and im.width > im.height:  # foto deitada e pequena na tela em pé: inteira e nítida no meio, com ela mesma desfocada atrás
            fundo = im.resize((round(im.width * k), round(im.height * k)), Image.BILINEAR)
            x = (fundo.width - round(w * FOLGA)) // 2
            fundo = fundo.crop((x, 0, x + round(w * FOLGA), round(h * FOLGA))).filter(ImageFilter.GaussianBlur(38))
            fundo = Image.blend(fundo, Image.new("RGB", fundo.size, "#070a10"), .45)
            kf = max(fundo.width / im.width, encher * fundo.height / im.height)
            foto = im.resize((round(im.width * kf), round(im.height * kf)), Image.LANCZOS)
            x = min(max(round(centro * foto.width - fundo.width / 2), 0), foto.width - fundo.width)
            foto = foto.crop((x, 0, x + fundo.width, foto.height))
            fundo.paste(foto, (0, round((fundo.height - foto.height) * .42)))
            return Image.blend(fundo, Image.new("RGB", fundo.size, "#070a10"), veu) if veu else fundo
        k = max(k, min(1.25 * k, w * FOLGA / (2 * max(min(centro, 1 - centro), .01) * im.width)))  # aproxima um pouco para o assunto caber no meio
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        sobra = im.width - round(w * FOLGA)
        x, y = min(max(round(centro * im.width - w * FOLGA / 2), 0), sobra), round((im.height - h * FOLGA) * .40)
        im = im.crop((x, y, x + round(w * FOLGA), y + round(h * FOLGA)))
        return Image.blend(im, Image.new("RGB", im.size, "#070a10"), veu) if veu else im


def _logo_medido(arq, w, h):
    im = skia.Image.open(arq)
    k = min(w / im.width(), h / im.height())
    return _imagem(arq, max(1, round(im.width() * k)))


@lru_cache(None)
def _marca(nome, tinta_="", vao=16):
    """Símbolo de uma marca (a chave dela em marca.MARCAS) ou palavra, já como imagem nítida e reutilizável."""
    if nome in marca.MARCAS:
        x, y, larg, alt = marca.MARCAS[nome]["caixa"]
        corpo, k = marca.MARCAS[nome]["simbolo"](), 1.4
    else:
        corpo, larg = marca.palavra(nome, tinta_, vao)
        x, y, alt, k = 0, -40, 142, 2.6
    s = skia.Surface(round(larg * k), round(alt * k))
    c = s.getCanvas()
    c.clear(0)
    c.scale(k, k)
    dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(marca.svg(corpo, x, y, larg, alt).encode(), copyData=True))
    dom.setContainerSize(skia.Size(larg, alt))
    dom.render(c)
    return s.makeImageSnapshot()


CINZA = skia.ColorFilters.Matrix([.25, .45, .1, 0, 0, .25, .45, .1, 0, 0, .25, .45, .1, 0, 0, 0, 0, 0, 1, 0])


OURO = "#e9b949"
SOBRIO = skia.ColorFilters.Matrix([.36, .52, .12, 0, .06, .30, .44, .10, 0, .04, .16, .22, .05, 0, .02, 0, 0, 0, 1, 0])  # emoji colorido vira peça dourada, no tom do canal


def cor_do_lado(nome, padrao):
    achadas = {h for er, h in LADOS if re.search(er, nome, re.I)}
    return achadas.pop() if len(achadas) == 1 else padrao


def cores_das_barras(v, padrao):
    """A cor de cada barra: pelo rótulo; se nenhum rótulo é um lado (anos, por exemplo), pelo título."""
    cores = [cor_do_lado(r, None) for r in v["rotulos"]]
    return [h or padrao for h in cores] if any(cores) else [cor_do_lado(v["titulo"], padrao)] * len(cores)


def ler_numero(t):
    """'Mais de 70%' -> ('Mais de ', 70.0, 0 casas, '%')."""
    m = re.search(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?", t)
    if not m:
        return None
    casas = len(m[0].partition(",")[2])
    return t[:m.start()], float(m[0].replace(".", "").replace(",", ".")), casas, t[m.end():]


def casas_de(x, todos=()):
    """Casas decimais para escrever `x`: as que ele tem (até 2); os vizinhos inteiros de um gráfico acompanham com uma."""
    q = lambda y: len(f"{abs(y):.2f}".rstrip("0").partition(".")[2])
    return max(q(x), 1 if any(q(y) for y in todos) else 0)


def casas_do_valor(v, x, todos):
    """Preço em reais se escreve com os centavos: R$ 449,90, e não 449,9. Milhões e bilhões seguem curtos."""
    n = casas_de(x, todos)
    return 2 if n and re.match(r"R\$(?!\s*(mil|bi|tri))", v["unidade"]) else n


def escrever(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


PESSOAS = {"man", "woman", "person", "bust-in-silhouette", "busts-in-silhouette", "man-office-worker", "woman-office-worker"}


def minuscula(t):
    """Rótulo no meio da frase começa minúsculo, menos sigla e nome próprio colado em maiúsculas."""
    return t[:1].lower() + t[1:] if t[1:2].islower() else t


@lru_cache(None)
def _traco_svg(d):
    """Só o que TRACOS usa: M H V L C Z, h curto e o círculo inteiro "a r r 0 1 0 .1 0"."""
    p, x, y = skia.Path(), 0.0, 0.0
    for letra, resto in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        n = [float(k) for k in re.findall(r"-?\d*\.?\d+", resto)]
        if letra == "M":
            p.moveTo(*n[:2])
            x, y, n = n[0], n[1], n[2:]
            letra = "L"
        if letra == "a":  # começa no alto do círculo
            p.addArc(skia.Rect.MakeXYWH(x - n[0], y, 2 * n[0], 2 * n[0]), -90, 359.9)
        elif letra == "C":
            for k in range(0, len(n), 6):
                p.cubicTo(*n[k:k + 6])
            x, y = n[-2:]
        elif letra in "HhV":
            x, y = (x, n[0]) if letra == "V" else (n[0] + (x if letra == "h" else 0), y)
            p.lineTo(x, y)
        elif letra == "L":
            for k in range(0, len(n), 2):
                x, y = n[k:k + 2]
                p.lineTo(x, y)
        elif letra == "Z" and not p.isEmpty() and "a" not in d.split("Z")[0][-30:]:
            p.close()
    return p


ADIANTE = .4  # segundos de animação já feitos quando a cena aparece


class Palco:
    def __init__(self, tam, paleta, logos=None, foto=None, pasta="."):
        self.w, self.h = tam
        self.foto, self.pasta, self.veu, self.centro = foto, Path(pasta), 0.0, .5
        self.fundo_img, self.encher = None, 0
        self.u, self.alto = min(tam) / 1080, tam[1] > tam[0]
        self.fundo, self.destaque = PALETAS[paleta]["fundo"], PALETAS[paleta]["destaque"]
        self.logos, self.agora, self.clima = logos or {}, 0.0, self.destaque
        self.quadro = np.zeros((self.h, self.w, 4), np.uint8)
        self.tela = skia.Surface(self.quadro, colorType=skia.kRGBA_8888_ColorType)
        self.c = self.tela.getCanvas()
        self.cx, self.cy = self.w / 2, self.h * (.43 if self.alto else .47)
        self._halos = {}
        self._malha = np.mgrid[0:self.h // 12, 0:self.w // 12].astype(np.float32) * 12

    horas = ()  # quando a voz diz cada item da cena

    def _halo(self, r):
        r = max(16, round(r / 16) * 16)
        if r not in self._halos:
            s = skia.Surface(2 * r, 2 * r)
            s.getCanvas().drawRect(skia.Rect.MakeWH(2 * r, 2 * r), skia.Paint(Shader=skia.GradientShader.MakeRadial((r, r), r, [cor(self.destaque, .55).toColor(), cor(self.destaque, 0).toColor()])))
            self._halos[r] = s.makeImageSnapshot()
        return self._halos[r], r

    # ---- peças ----
    def luz(self, x, y, r, a=1.0):
        if a > 0 and r > 1:
            im, r = self._halo(r)
            self.c.drawImage(im, round(x - r), round(y - r), skia.SamplingOptions(), skia.Paint(Alphaf=min(1, a)))

    def fotografia(self, t, d, veu):
        """Foto real cobrindo a tela, com movimento lento de câmera e véu escuro para o texto ler bem."""
        w, h, im = self.w, self.h, _cobrir(self.foto, self.w, self.h, veu, self.centro, self.encher)
        q = ida(prog(t, 0, d)) if d else 0
        if self.alto and d:  # no Short a foto já arranca andando
            q = 1 - (1 - prog(t, 0, d)) ** 1.8
        sentido = 1 if im.width % 2 else -1
        k = (1.02, .13) if self.alto else (1.04, .09)
        k = k[0] + k[1] * (q if sentido > 0 else 1 - q)
        larg, alt, e = im.width * k / FOLGA, im.height * k / FOLGA, FOLGA / k
        x, y = (w - larg) / 2 + sentido * (q - .5) * min(40 * self.u, (larg - w) * .9), (h - alt) / 2
        # o Pillow faz isto cinco vezes mais rápido que o skia, com o véu já misturado na foto
        self.quadro[..., :3] = np.asarray(im.transform((w, h), Image.AFFINE, (e, 0, -x * e, 0, e, -y * e), Image.BILINEAR))
        self.quadro[..., 3] = 255
        self.tela.notifyContentWillChange(skia.Surface.kDiscard_ContentChangeMode)

    def cenario(self, T):
        c, w, h, u = self.c, self.w, self.h, self.u
        base, luz = (np.array([int(x[i:i + 2], 16) for i in (1, 3, 5)], np.float32) for x in (self.fundo, self.clima))
        yy, xx, forca = self._malha[0], self._malha[1], 0
        for fx, fy, r, q in ((.2 + .06 * math.sin(T * .23), .2 + .05 * math.cos(T * .19), .80, .40), (.86 + .05 * math.cos(T * .17), .8 + .06 * math.sin(T * .21), .72, .30)):
            forca = forca + q * np.clip(1 - np.hypot(xx - fx * w, yy - fy * h) / (r * h), 0, 1)
        pequeno = (base + (luz - base) * forca[..., None]).astype(np.uint8)
        self.quadro[..., :3] = np.asarray(Image.fromarray(pequeno).resize((w, h), Image.BILINEAR))
        self.quadro[..., 3] = 255
        self.tela.notifyContentWillChange(skia.Surface.kDiscard_ContentChangeMode)
        passo, p = 120 * u, traco("#ffffff", 1.2 * u, .045)
        desl = T * 9 * u % passo
        for k in range(int(w / passo) + 2):
            c.drawLine(k * passo - desl, 0, k * passo - desl, h, p)
        for k in range(int(h / passo) + 2):
            c.drawLine(0, k * passo - desl, w, k * passo - desl, p)
        rnd = random.Random(7)
        for _ in range(26):
            x, y, v, r = rnd.random(), rnd.random(), rnd.uniform(.006, .02), rnd.uniform(2, 6)
            c.drawCircle(x * w, ((y - T * v) % 1) * h, r * u, tinta(self.destaque, .28))

    def escrita(self, s, x, y, tam, h=TINTA, a=1.0, negrito=True, lado="c"):
        f = fonte(round(tam), negrito)
        larg = f.measureText(s)
        self.c.drawString(s, x - (larg / 2 if lado == "c" else larg if lado == "d" else 0), y, f, tinta(h, a))
        return larg

    def paragrafo(self, s, x, topo, larg, tam, linhas=2, h=TINTA, a=1.0, negrito=True, lado="c"):
        """Quebra e encolhe até caber; devolve a altura usada."""
        if not s:
            return 0
        while True:
            f, saida, atual = fonte(round(tam), negrito), [], ""
            for p in s.split():
                teste = f"{atual} {p}".strip()
                if f.measureText(teste) <= larg or not atual:
                    atual = teste
                else:
                    saida.append(atual)
                    atual = p
            saida.append(atual)
            if (len(saida) <= linhas and max(map(f.measureText, saida)) <= larg) or tam <= 22 * self.u:
                break
            tam *= .93
        for n, l in enumerate(saida):
            self.escrita(l, x, topo + tam * (.95 + 1.18 * n), tam, h, a, negrito, lado)
        return tam * 1.18 * len(saida)

    def icone(self, nome, x, y, tam, a=1.0, giro=0.0, ex=1.0, ey=1.0, cinza=0.0):
        if tam <= 1 or a <= 0:
            return
        r, c = tam / 2 * 640 / 512, self.c
        im = icone_medida(nome, next((m for m in MEDIDAS if m >= r * 1.7), 640))
        c.save()
        c.translate(x, y); c.rotate(giro); c.scale(-ex if nome in VIRADOS else ex, ey)
        q = skia.Rect.MakeLTRB(-r, -r, r, r)
        c.drawImageRect(im, q, AMOSTRA, skia.Paint(Alphaf=min(1, a), ColorFilter=SOBRIO))
        if cinza > 0:
            c.drawImageRect(im, q, AMOSTRA, skia.Paint(Alphaf=min(1, a * cinza), ColorFilter=CINZA))
        c.restore()

    def painel(self, x, y, w, h, a=1.0, h1="#ffffff", forca=.07, borda=None):
        q = skia.Rect.MakeXYWH(x, y, w, h)
        r = 30 * self.u
        self.c.drawRoundRect(q, r, r, tinta(h1, forca * a))
        self.c.drawRoundRect(q, r, r, traco(borda or "#ffffff", 2.5 * self.u, (.9 if borda else .16) * a))

    def seta(self, x0, y0, x1, y1, p, t, h=None, carga=None):
        """Linha que se desenha e por onde a carga viaja."""
        if p <= 0:
            return
        h, u, c = h or self.destaque, self.u, self.c
        fx, fy, ang = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, math.atan2(y1 - y0, x1 - x0)
        c.drawLine(x0, y0, fx, fy, traco(h, 9 * u, .9))
        k = 26 * u
        ponta = skia.Path()
        ponta.moveTo(fx + math.cos(ang) * k, fy + math.sin(ang) * k)
        for s in (2.45, -2.45):
            ponta.lineTo(fx + math.cos(ang + s) * k, fy + math.sin(ang + s) * k)
        ponta.close()
        c.drawPath(ponta, tinta(h))
        if p >= 1 and carga:
            for n in range(2):
                q = (t * .55 + n / 2) % 1
                self.icone(carga, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - 34 * u * math.sin(math.pi * q), 58 * u, math.sin(math.pi * q) ** .5)

    def titulo(self, v, t, y=.105):
        p = suave(prog(t, .05, .45))
        y = self.h * (.13 if self.alto else y)
        if v["tipo"] == "mapa" or v.get("acao") in ("cresce", "entra", "sai"):
            fim = y + 200 * self.u
            sombra = skia.GradientShader.MakeLinear([(0, 0), (0, fim)], [cor(self.fundo, .95).toColor(), cor(self.fundo, .82).toColor(), cor(self.fundo, 0).toColor()], [0, .6, 1])
            self.c.drawRect(skia.Rect.MakeWH(self.w, fim), skia.Paint(Shader=sombra))
        return y + self.paragrafo(v["titulo"], self.cx, y + 26 * self.u * (1 - p), self.w * .86, (70 if self.alto else 66) * self.u, 2, TINTA, p)

    def etapas(self, n, d, ini=.35):
        """Instantes de entrada, espalhados pela cena."""
        passo = min(1.5, max(.28, (d - 1.4) * .62 / max(n, 1)))
        q = [ini + k * passo for k in range(n)]
        ditas = [self.horas[k] if k < len(self.horas) else None for k in range(n)]
        for k in range(n):  # item que a voz nomeia entra na palavra; os outros ficam entre os vizinhos dele
            if ditas[k] is not None:
                q[k] = min(max(ditas[k], .1), max(d - 1.2, .1), 1.2 if k == 0 else d)  # o primeiro não deixa a tela vazia
            elif k and any(x is not None for x in ditas[:k]):
                q[k] = min(max(q[k], q[k - 1] + .6), max(d - .9, .1))
        for k in range(n - 2, -1, -1):
            q[k] = min(q[k], q[k + 1])
        return q

    def lugares(self, n, vao=None):
        if self.alto:
            topo, base = self.h * .27, self.h * .66
            return [(self.cx, topo + (base - topo) * (k + .5) / n) for k in range(n)], min(300 * self.u, (base - topo) / n * .62)
        larg = self.w * (vao or (.60 if n <= 2 else .78))
        return [(self.cx - larg / 2 + larg * (k + .5) / n, self.cy) for k in range(n)], min(330, 860 / n) * self.u

    # ---- cenas ----
    def cena(self, v, t, d):
        getattr(self, "_" + (v.get("acao") or "destaque"), self._destaque)(v, t, d, v.get("icones") or ["light-bulb"], v["rotulos"])
        self.titulo(v, t)

    def _legenda(self, rot, k, x, y, larg, a):
        if k < len(rot):
            self.paragrafo(rot[k], x, y, larg, 40 * self.u, 2, TINTA, a)

    def _destaque(self, v, t, d, ic, rot):
        u, x, y, e = self.u, self.cx, self.cy + 24 * self.u, mola(prog(t, .1, .7))
        lado = (430 if not self.alto else 520) * u
        self.luz(x, y, lado * (1.0 + .05 * math.sin(t * 2)), .9 * min(1, e))
        for k in range(3):
            q = (t * .32 + k / 3) % 1
            self.c.drawCircle(x, y, lado * (.5 + .55 * q), traco(self.destaque, 4 * u, .5 * (1 - q) * min(1, e)))
        for k, nome in enumerate(ic[1:5]):
            ang = t * .35 + k * 2 * math.pi / max(1, len(ic[1:5])) + math.pi * .15
            q = mola(prog(t, .6 + .25 * k, .6))
            self.icone(nome, x + math.cos(ang) * lado * (1.18 if not self.alto else .78), y + math.sin(ang) * lado * (.42 if not self.alto else .80), 165 * u * q, 1, 6 * math.sin(t * 2 + k))
        self.icone(ic[0], x, y + 10 * u * math.sin(t * 1.9), lado * e, 1, 3 * math.sin(t * 1.3))

    def _fluxo(self, v, t, d, ic, rot, carga="moeda-real"):
        pos, lado = self.lugares(len(ic))
        q = self.etapas(len(ic), d)
        if self.alto:
            vao = self.h * (.46 if rot else .39) / len(ic)
            pos = [(self.cx, self.h * (.225 if rot else .27) + vao * (k + .5)) for k in range(len(ic))]
            pos, lado = ([(self.cx, y - vao * .18) for _, y in pos], min(240 * self.u, vao * .44)) if rot else (pos, min(280 * self.u, vao * .68))
        for k in range(len(ic) - 1):
            (x0, y0), (x1, y1) = pos[k], pos[k + 1]
            g = lado * .66
            p = suave(prog(t, q[k + 1] - .25, .45))
            if self.alto:
                self.seta(x0, y0 + (vao * .52 if rot else g * .80), x1, y1 - g * .95, p, t, None, None if rot else carga)
            else:
                self.seta(x0 + g, y0, x1 - g, y1, p, t, None, carga)
        for k, (x, y) in enumerate(pos):
            e = mola(prog(t, q[k], .55))
            self.icone(ic[k], x, y + 8 * self.u * math.sin(t * 2 + k), lado * e)
            if self.alto and k < len(rot):
                self.paragrafo(rot[k], self.cx, y + lado * .56, self.w * .86, min(54 * self.u, vao * .17), 1, TINTA, prog(t, q[k] + .2, .3))
            elif not self.alto:
                self._legenda(rot, k, x, y + lado * .60, lado * 1.35, prog(t, q[k] + .2, .3))

    def _ciclo(self, v, t, d, ic, rot):
        n, u = len(ic), self.u
        rx, ry, y0 = (400 if not self.alto else 300) * u, (215 if not self.alto else 380) * u, self.cy + 40 * u
        c, giro = self.c, t * .5
        oval = skia.Rect.MakeLTRB(self.cx - rx, y0 - ry, self.cx + rx, y0 + ry)
        c.drawArc(oval, -90, 360 * suave(prog(t, .2, 1.1)), False, traco(self.destaque, 10 * u, .55))
        for k in range(5):
            a = giro + k * 2 * math.pi / 5
            self.icone("moeda-real", self.cx + rx * math.cos(a), y0 + ry * math.sin(a), 56 * u, prog(t, 1, .4))
        for k, q in enumerate(self.etapas(n, d)):
            a = -math.pi / 2 + k * 2 * math.pi / n if n != 2 else (math.pi if k == 0 else 0)
            x, y = self.cx + rx * math.cos(a), y0 + ry * math.sin(a)
            e = mola(prog(t, q, .55))
            self.luz(x, y, 190 * u, .8 * min(1, e))
            self.icone(ic[k], x, y, 230 * u * e)
            self._legenda(rot, k, x, y + 128 * u, 330 * u, prog(t, q + .2, .3))

    def _comparacao(self, v, t, d, ic, rot):
        u, ev, q = self.u, v.get("eventos") or [], self.etapas(2, d, .15)
        for k in range(2):
            p = suave(prog(t, q[k], .6))
            if self.alto:
                w, h = self.w * .82, self.h * .205
                x, y = self.cx - w / 2 + (1 - p) * (-1) ** (k + 1) * self.w * .5, self.h * (.255 + .225 * k)
                ix, iy, lado = x + w / 2, y + h * .34, 210 * u
                tx, ty, lt = x + w / 2, y + h * .64, w * .88
            else:
                w, h = self.w * .36, self.h * .52
                x, y = self.cx + (-w - 60 * u if k == 0 else 60 * u) + (1 - p) * (-1) ** (k + 1) * self.w * .3, self.h * .245
                ix, iy, lado = x + w / 2, y + h * .37, 270 * u
                tx, ty, lt = x + w / 2, y + h * .70, w * .88
            self.painel(x, y, w, h, p, borda=SERIES[k])
            if k < len(ic):
                self.icone(ic[k], ix, iy + 8 * u * math.sin(t * 2 + k * 2), lado * mola(prog(t, q[k] + .25, .6)))
            if k < len(rot):
                a = self.paragrafo(rot[k], tx, ty, lt, 48 * u, 2 if not self.alto else 1, TINTA, p)
                if k < len(ev):
                    self.paragrafo(ev[k], tx, ty + a + 4 * u, lt, 34 * u, 2, TINTA2, p, False)
        e = mola(prog(t, q[1] + .4, .5))
        yc = self.h * (.4675 if self.alto else .505)
        self.c.drawCircle(self.cx, yc, 46 * u * e, tinta(self.destaque))
        self.escrita("×", self.cx, yc + 22 * u * e, max(1, 64 * u * e))

    def _balanca(self, v, t, d, ic, rot):
        c, u, ang = self.c, self.u, 11 * mola(prog(t, 1.0, 1.1)) + 1.4 * math.sin(t * 1.6)
        x, y, braco, p = self.cx, self.h * (.36 if self.alto else .335), (430 if not self.alto else 330) * u, suave(prog(t, .1, .5))
        c.drawLine(x, y, x, y + 430 * u * p, traco("#8fa0b5", 22 * u))
        c.drawLine(x - 130 * u * p, y + 430 * u, x + 130 * u * p, y + 430 * u, traco("#8fa0b5", 26 * u))
        r = math.radians(ang)
        pts = [(x - braco * math.cos(r) * p, y - braco * math.sin(r) * p), (x + braco * math.cos(r) * p, y + braco * math.sin(r) * p)]
        c.drawLine(*pts[0], *pts[1], traco(self.destaque, 18 * u))
        c.drawCircle(x, y, 24 * u, tinta(TINTA))
        for k, (px, py) in enumerate(pts):
            for s in (-1, 1):
                c.drawLine(px, py, px + s * 105 * u, py + 220 * u, traco("#8fa0b5", 5 * u, p))
            c.drawLine(px - 125 * u, py + 220 * u, px + 125 * u, py + 220 * u, traco("#dfe6ee", 14 * u, p))
            if k < len(ic):
                self.icone(ic[k], px, py + 128 * u, 175 * u * mola(prog(t, .45 + .3 * k, .5)))
            self._legenda(rot, k, px, py + 240 * u, 360 * u, prog(t, .7 + .3 * k, .3))

    def _ladeira(self, v, t, d, ic, rot, sobe):
        c, u, h = self.c, self.u, BOM if sobe else RUIM
        larg, alt = self.w * (.70 if not self.alto else .80), self.h * (.40 if not self.alto else .30)
        x0, y0 = self.cx - larg / 2, self.h * (.26 if not self.alto else .30)
        forma = [(0, .06), (.16, .22), (.30, .14), (.46, .46), (.60, .38), (.78, .72), (1, 1)]
        pts = [(x0 + larg * a, y0 + alt * ((1 - b) if sobe else b)) for a, b in forma]
        p = ida(prog(t, .2, min(2.2, d * .55))) * (len(pts) - 1)
        k, q = min(int(p), len(pts) - 2), p - min(int(p), len(pts) - 2)
        fim = (pts[k][0] + (pts[k + 1][0] - pts[k][0]) * q, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * q)
        linha = skia.Path()
        linha.moveTo(*pts[0])
        for a in pts[1:k + 1]:
            linha.lineTo(*a)
        linha.lineTo(*fim)
        area = skia.Path(linha)
        base = y0 + alt + 60 * u
        area.lineTo(fim[0], base); area.lineTo(pts[0][0], base); area.close()
        c.drawPath(area, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, base)], [cor(h, .38).toColor(), cor(h, 0).toColor()])))
        c.drawPath(linha, traco(h, 16 * u))
        self.luz(*fim, 190 * u, .8)
        tremor = 7 * math.sin(t * 26) * (0 if sobe else prog(t, .2, .3) * (1 - prog(t, d * .55, .5)))
        self.icone(ic[0], fim[0] - 10 * u, fim[1] - 96 * u + 6 * u * math.sin(t * 2), 230 * u * mola(prog(t, .05, .5)), 1, (-6 if sobe else 9) + tremor)
        for n, nome in enumerate(ic[1:3]):
            e = mola(prog(t, 1.2 + .4 * n, .6))
            self.icone(nome, x0 + larg * (.12 + .18 * n if not sobe else .62 + .2 * n), y0 + alt * .84 + 8 * u * math.sin(t * 2 + n), 175 * u * e)
        self._legenda(rot, 0, self.cx, y0 + alt + 66 * u, self.w * .7, prog(t, .8, .4))

    def _sobe(self, v, t, d, ic, rot):
        self._ladeira(v, t, d, ic, rot, True)

    def _cai(self, v, t, d, ic, rot):
        self._ladeira(v, t, d, ic, rot, False)

    def _caminha(self, v, t, d, ic, rot):
        c, u = self.c, self.u
        chao = self.h * (.70 if not self.alto else .62)
        c.drawLine(0, chao, self.w, chao, traco("#8fa0b5", 8 * u, .7))
        for k in range(int(self.w / (150 * u)) + 3):
            x = (k * 150 * u - t * 260 * u) % (self.w + 300 * u) - 150 * u
            c.drawLine(x, chao + 30 * u, x + 70 * u, chao + 30 * u, traco("#8fa0b5", 6 * u, .35))
        fundo, passo = ic[1:] or ["house-with-garden"], 470 * u
        n = int(self.w / passo) + 3
        for k in range(n):
            x = (k * passo - t * 170 * u) % (n * passo) - passo
            self.icone(fundo[k % len(fundo)], x, chao - 150 * u, 300 * u * mola(prog(t, .05 * k, .5)), .95)
        self.icone(ic[0], self.cx - 60 * u, chao - 128 * u - abs(math.sin(t * 7)) * 16 * u, 290 * u * mola(prog(t, .1, .5)), 1, 3 * math.sin(t * 7))
        self._legenda(rot, 0, self.cx, chao + 46 * u, self.w * .7, prog(t, .7, .4))

    def _particulas(self, v, t, d, ic, rot, entra):
        u, x, y = self.u, self.cx, self.cy + 30 * self.u
        e, rnd = mola(prog(t, .05, .6)), random.Random(11)
        self.luz(x, y, 420 * u, .8 * min(1, e))
        itens = ic[1:] or ["moeda-real"]
        frente = []
        for k in range(16):
            a, vel, ini = rnd.uniform(0, 2 * math.pi), rnd.uniform(.38, .62), rnd.random()
            q = (t * vel + ini) % 1
            if t * vel + ini < 1 and ini < .6:
                continue
            raio = (1 - ida(q)) if entra else ida(q)
            px = x + math.cos(a) * raio * self.w * (.46 if not self.alto else .5)
            py = y + math.sin(a) * raio * self.h * (.36 if not self.alto else .26)
            frente.append((itens[k % len(itens)], px, py, (105 - 40 * (1 - raio)) * u, math.sin(math.pi * q) ** .5, 40 * math.sin(t + k)))
        for f in frente:
            self.icone(*f)
        pulso = 1 + .035 * math.sin(t * 6)
        self.icone(ic[0], x, y, 390 * u * e * pulso * (1 if entra else 1 - .22 * ida(prog(t, .6, d - .8))), 1, 0 if entra else 2.5 * math.sin(t * 9), cinza=0 if entra else .75 * prog(t, d * .35, d * .5))
        self._legenda(rot, 0, x, y + 235 * u, self.w * .7, prog(t, .7, .4))

    def _entra(self, v, t, d, ic, rot):
        self._particulas(v, t, d, ic, rot, True)

    def _sai(self, v, t, d, ic, rot):
        self._particulas(v, t, d, ic, rot, False)

    def _encolhe(self, v, t, d, ic, rot):
        u, x, y = self.u, self.cx, self.cy + 40 * self.u
        p, lado = ida(prog(t, .9, min(2.4, d * .5))), 430 * u
        r = lado * .60
        self.c.drawCircle(x, y, r, traco(TINTA2, 5 * u, .7 * prog(t, .5, .4), PathEffect=skia.DashPathEffect.Make([22 * u, 18 * u], t * 30 * u)))
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            q = r * (1.42 - .30 * p - .05 * math.sin(t * 4))
            ux, uy = math.cos(a), math.sin(a)
            self.seta(x + ux * (q + 80 * u), y + uy * (q + 80 * u), x + ux * q, y + uy * q, prog(t, .7, .3), t, RUIM)
        self.icone(ic[0], x, y, lado * mola(prog(t, .05, .6)) * (1 - .55 * p), 1, 2 * math.sin(t * 2), cinza=.5 * p)
        self._legenda(rot, 0, x, y + r + 44 * u, self.w * .7, prog(t, .8, .4))

    def _quebra(self, v, t, d, ic, rot):
        u, x, y, c = self.u, self.cx, self.cy + 30 * self.u, self.c
        lado, racha = 440 * u, min(1.5, d * .4)
        p = suave(prog(t, racha, .7))
        treme = 10 * u * math.sin(t * 55) * prog(t, racha - .7, .6) * (1 - prog(t, racha, .1))
        self.luz(x, y, 430 * u, .8)
        for s in (-1, 1):
            c.save()
            c.translate(s * 74 * u * p + treme, 46 * u * p * p)
            c.rotate(s * 11 * p, x, y + lado / 2)
            corte = skia.Path()
            zig = [(0, -.7), (.05, -.3), (-.05, -.1), (.06, .12), (-.04, .3), (.03, .7)]
            corte.moveTo(x + s * lado, y - lado); corte.lineTo(x, y - lado)
            for a, b in zig:
                corte.lineTo(x + a * lado, y + b * lado)
            corte.lineTo(x, y + lado); corte.lineTo(x + s * lado, y + lado); corte.close()
            if p > 0:
                c.clipPath(corte, doAntiAlias=True)
            if p > 0 or s == 1:
                self.icone(ic[0], x, y, lado * mola(prog(t, .05, .5)), 1, 0, cinza=.8 * p)
            c.restore()
        for n, nome in enumerate(ic[1:3]):
            self.icone(nome, x + (-1) ** n * 520 * u * (1 if not self.alto else .72), y + 130 * u * (0 if not self.alto else 2.2), 190 * u * mola(prog(t, racha + .4 + .3 * n, .5)), 1, 5 * math.sin(t * 2))
        self._legenda(rot, 0, x, y + 262 * u, self.w * .7, prog(t, .8, .4))

    def _aperta(self, v, t, d, ic, rot):
        u, y = self.u, self.cy + 20 * self.u
        p = ida(prog(t, .7, min(1.8, d * .4)))
        vai = .5 + .5 * math.sin(t * 2.6)
        larg = 1 - .34 * p - .05 * vai * p
        dist = ((760 if not self.alto else 430) - (380 if not self.alto else 135) * p - 14 * vai * p) * u
        self.luz(self.cx, y, 380 * u, .8)
        self.icone(ic[0], self.cx, y, (380 if not self.alto else 330) * u * mola(prog(t, .05, .5)), 1, 0, larg, 1 + .12 * p)
        for k, s in enumerate((-1, 1)):
            nome = ic[1 + k] if len(ic) > 1 + k else ic[-1]
            x = self.cx + s * dist
            self.icone(nome, x, y - (0 if not self.alto else 330 * u * -s), 250 * u * mola(prog(t, .25 + .15 * k, .5)))
            if not self.alto:
                self.seta(x - s * 150 * u - s * 6 * u, y, x - s * 178 * u, y, prog(t, .8, .3), t, RUIM)
            self._legenda(rot, k, x, y + (150 * u if not self.alto else 330 * u * s + 135 * u), 430 * u, prog(t, .6 + .2 * k, .3))

    def _lista(self, v, t, d, ic, rot):
        u, n = self.u, max(len(rot), 1)
        topo, alt = self.h * (.265 if not self.alto else .26), self.h * (.50 if not self.alto else .42) / n
        larg = self.w * (.62 if not self.alto else .86)
        for k, q in enumerate(self.etapas(n, d)):
            p = suave(prog(t, q, .5))
            x, y = self.cx - larg / 2 + (1 - p) * -120 * u, topo + alt * k
            self.painel(x, y + alt * .07, larg, alt * .86, p)
            lado = min(alt * .74, 170 * u)
            tam, cabe = min(50 * u, alt * .42), larg - lado * 1.8
            texto = min(cabe, fonte(round(tam)).measureText(rot[k])) if k < len(rot) else 0
            x += (larg - (lado + (30 * u + texto if texto else 0))) / 2  # ícone e texto juntos, no meio da faixa
            self.icone(ic[k % len(ic)], x + lado / 2, y + alt / 2, lado * mola(prog(t, q + .1, .5)), 1, 4 * math.sin(t * 2 + k))
            if texto:
                self.paragrafo(rot[k], x + lado + 30 * u + texto / 2, y + alt / 2 - tam * .62, cabe, tam, 1, TINTA, p)

    def _desenha(self, v, t, d, ic, rot):
        """Esquema a traço: cada peça se desenha quando a voz chega nela, e a seta leva à próxima. "icones" usa os nomes de TRACOS."""
        u, n = self.u, len(ic)
        if self.alto:
            vao = self.h * .46 / n
            pos, lado = [(self.cx, self.h * .225 + vao * (k + .30)) for k in range(n)], min(250 * u, vao * .52)
        else:
            pos, lado = [(self.w * (k + .5) / n * .86 + self.w * .07, self.h * .42) for k in range(n)], min(290 * u, self.w * .46 / n)
        for k, q in enumerate(self.etapas(n, d)):
            (x, y), p, ultimo = pos[k], ida(prog(t, q, .9)), k == n - 1
            tom = OURO if ultimo else TINTA
            if p > 0:
                b = 1 + .03 * math.sin(t * 2.2 + k)
                self.c.save()
                self.c.translate(x - lado * b / 2, y - lado * b / 2); self.c.scale(lado * b / 100, lado * b / 100)
                pincel = traco(tom, 3.4, 1)
                pincel.setStrokeCap(skia.Paint.kRound_Cap); pincel.setStrokeJoin(skia.Paint.kRound_Join)
                if p < 1:
                    pincel.setPathEffect(skia.TrimPathEffect.Make(0, p))
                self.c.drawPath(_traco_svg(TRACOS[ic[k]]), pincel)
                self.c.restore()
                if k < len(rot):
                    if self.alto:
                        self.paragrafo(rot[k], self.cx, y + lado * .56, self.w * .86, min(58 * u, vao * .19), 1, tom, prog(t, q + .3, .4))
                    else:
                        self.paragrafo(rot[k], x, y + lado * .66, self.w * .84 / n, 48 * u, 2, tom, prog(t, q + .3, .4))
            if not ultimo and (s := ida(prog(t, q + .7, .5))) > 0:
                (x1, y1), g = pos[k + 1], lado * .68
                a, z = ((x, y + vao * .55), (x, y1 - lado * .60)) if self.alto else ((x + g, y), (x1 - g, y))
                fim = (a[0] + (z[0] - a[0]) * s, a[1] + (z[1] - a[1]) * s)
                risco = traco(OURO, 7 * u, .9)
                risco.setStrokeCap(skia.Paint.kRound_Cap)
                self.c.drawLine(*a, *fim, risco)
                for dx, dy in (((-20, -16), (20, -16)) if self.alto else ((-16, -20), (-16, 20))):
                    self.c.drawLine(*fim, fim[0] + dx * u * s, fim[1] + dy * u * s, risco)
                if s == 1:  # um pulso corre pela seta e mostra o sentido
                    r = (t * .8 + k * .3) % 1
                    self.c.drawCircle(a[0] + (z[0] - a[0]) * r, a[1] + (z[1] - a[1]) * r, 11 * u, tinta(TINTA, math.sin(math.pi * r)))

    _une = _troca = _destaque

    def placa(self, nome, x, y, w, h, a=1.0, ex=1.0, cinza=0.0):
        """Logo sobre placa branca; sem logo livre, escreve o nome."""
        c, u = self.c, self.u
        c.save()
        c.translate(x, y); c.scale(max(.001, ex), 1)
        ang = .30 * math.sin(self.agora * .9 + len(nome))  # gira de leve em perspectiva
        c.concat(skia.Matrix.MakeAll(math.cos(ang), 0, 0, 0, 1, 0, math.sin(ang) / (2400 * u), 0, 1))
        q, r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 34 * u
        c.drawRoundRect(q.makeOffset(0, 14 * u), r, r, skia.Paint(Color4f=skia.Color4f(0, 0, 0, .45 * a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22 * u)))
        c.drawRoundRect(q, r, r, tinta("#ffffff", a))
        if self.logos.get(nome):
            im = _logo_medido(self.logos[nome], w * .80, h * .62)
            c.drawImage(im, -im.width() / 2, -im.height() / 2, AMOSTRA, skia.Paint(Alphaf=a))
        else:
            self.paragrafo(nome, 0, -h * .22, w * .86, h * .34, 1, "#1b2431", a)
        if cinza:
            c.drawRoundRect(q, r, r, tinta("#59626e", .55 * cinza * a))
        c.restore()

    def logo(self, v, t, d):
        u, marcas, acao = self.u, v["rotulos"] or ["?"], v.get("acao")
        y, w, h = self.cy + 20 * u, (760 if not self.alto else 800) * u, 300 * u
        if acao == "une" and len(marcas) > 1:
            p = ida(prog(t, .7, 1.0))
            w2, h2 = (560 if not self.alto else 640) * u, 230 * u
            for k, s in enumerate((-1, 1)):
                e = suave(prog(t, .05 + .15 * k, .5))
                if self.alto:
                    self.placa(marcas[k], self.cx, y + s * ((330 - 185 * p) * u), w2, h2, e)
                else:
                    self.placa(marcas[k], self.cx + s * ((620 - 320 * p) * u + (1 - e) * 300 * u), y, w2, h2, e)
            q = prog(t, 1.6, .7)
            if q > 0:
                self.c.drawCircle(self.cx, y, (120 + 620 * suave(q)) * u, traco(self.destaque, 14 * u, 1 - q))
                self.icone("handshake", self.cx, y + (225 if not self.alto else 365) * u, 170 * u * mola(q))  # abaixo, sem cobrir as marcas
        elif acao == "troca" and len(marcas) > 1:
            p = prog(t, min(1.3, d * .35), .7)
            self.luz(self.cx, y, 620 * u, .9)
            antes = p < .5
            self.placa(marcas[0 if antes else 1], self.cx, y, w, h, min(1, prog(t, .05, .4) * 1.0), abs(1 - 2 * ida(p)))
        elif len(marcas) > 1 and acao != "cai":  # as duas lado a lado; a segunda entra logo depois da primeira
            w2, h2 = (700 if not self.alto else 760) * u, 270 * u
            self.luz(self.cx, y, 700 * u, .8)
            for k, s in enumerate((-1, 1)):
                e, bal = suave(prog(t, .05 + k * min(1.2, d * .2), .5)), 6 * u * math.sin(t * 1.7 + k * 2)
                if self.alto:
                    self.placa(marcas[k], self.cx, y + s * 170 * u + bal, w2, h2, e)
                else:
                    self.placa(marcas[k], self.cx + s * (390 * u + (1 - e) * 200 * u), y + bal, w2, h2, e)
        else:
            e = mola(prog(t, .05, .65))
            self.luz(self.cx, y, 640 * u * (1 + .04 * math.sin(t * 2)), .9)
            self.c.save()
            self.c.translate(self.cx, y); self.c.scale(max(.01, e), max(.01, e)); self.c.translate(-self.cx, -y)
            cai = ida(prog(t, .9, 1.1)) if acao == "cai" else 0
            self.c.rotate(-7 * cai, self.cx - w / 2, y - h / 2)
            self.placa(marcas[0], self.cx, y + 6 * u * math.sin(t * 1.7) + 26 * u * cai, w, h, cinza=cai)
            q = prog(t % 3.2, .9, .8)
            if 0 < q < 1 and not cai:  # reflexo que passa pela placa
                self.c.clipRect(skia.Rect.MakeXYWH(self.cx - w / 2, y - h / 2, w, h))
                x = self.cx - w * .7 + w * 1.4 * q
                b = skia.Path()
                b.moveTo(x, y - h); b.lineTo(x + 80 * u, y - h); b.lineTo(x - 60 * u, y + h); b.lineTo(x - 140 * u, y + h); b.close()
                self.c.drawPath(b, tinta(self.destaque, .16))
            self.c.restore()
            for n, nome in enumerate((v.get("icones") or [])[:2]):
                k = mola(prog(t, .8 + .3 * n, .6))
                dx, dy = ((-1) ** n * w * .66, 60 * u) if not self.alto else ((-1) ** n * w * .28, 330 * u)
                self.icone(nome, self.cx + dx, y + dy + 8 * u * math.sin(t * 2 + n), 200 * u * k)
        self.titulo(v, t)

    def chamada(self, s, x, y, tam, h="#ffffff", a=1.0, lado="e", larg=None):
        """Texto de impacto com sombra; encolhe até caber na largura."""
        s = re.sub(r"(?<=\d)H(?=\d)", "h", s.upper())  # 17h26
        while larg and tam > 30 * self.u and fonte(round(tam), "impacto").measureText(s) > larg:
            tam *= .95
        f = fonte(round(tam), "impacto")
        x -= {"e": 0, "c": .5, "d": 1}[lado] * f.measureText(s)
        sombra = tinta("#000000", .75 * a)
        sombra.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, tam * .10))
        self.c.drawString(s, x, y + tam * .05, f, sombra)
        if self.alto:  # contorno: a palavra não some em cima de objeto da mesma cor
            self.c.drawString(s, x, y, f, traco("#0a0d13", tam * .11, a))
        self.c.drawString(s, x, y, f, tinta(h, a))
        return tam

    def foto_(self, v, t, d):
        """Foto ou vídeo real; "titulo" vira uma chamada curta embaixo e "texto", o destaque dela."""
        u, w, h = self.u, self.w, self.h
        if not (v["titulo"] or v["texto"]):
            return
        if v.get("no_alto"):  # 3D: o objeto fica no meio e as palavras em cima dele, já no primeiro quadro, sem escurecer a cena
            base = base_do_titulo((w, h))
            p = suave(prog(t, d - .45, .35)) if v.get("emenda") else 1  # na última cena, o título do gancho volta aos poucos e emenda com o começo
            self.c.drawRect(skia.Rect.MakeLTRB(-w, -h, 2 * w, base + 170 * u), skia.Paint(Shader=skia.GradientShader.MakeLinear(
                [(0, base - 60 * u), (0, base + 170 * u)], [cor("#05070b", .38 * p).toColor(), cor("#05070b", 0).toColor()])))
            if v["texto"]:
                self.chamada(v["texto"], self.cx, base, (150 if not self.alto else 190) * u, AMARELO, p, "c", w * .86)
            if v["titulo"]:
                self.paragrafo(v["titulo"], self.cx, base + 74 * u, w * .86, 50 * u, 1, TINTA, p, True, "c")
            return
        p = suave(prog(t, .25, .45))
        base = h * (.86 if not self.alto else .66)
        sombra = skia.GradientShader.MakeLinear([(0, base - 330 * u), (0, base + 60 * u)], [cor("#05070b", 0).toColor(), cor("#05070b", .82).toColor()])
        self.c.drawRect(skia.Rect.MakeLTRB(-w, base - 330 * u, 2 * w, 2 * h), skia.Paint(Shader=sombra))
        x, lado, larg = self.cx, "c", w * .86
        y = base + 26 * u * (1 - p)
        if v["titulo"]:
            self.paragrafo(v["titulo"], x, y - 58 * u, larg, 50 * u, 1 if not self.alto else 2, TINTA, p, True, lado)
            y -= 78 * u
        if v["texto"]:
            self.chamada(v["texto"], x, y, (150 if not self.alto else 170) * u, AMARELO, p, lado, larg)

    def tela_(self, v, t, d):
        """Gravação de tela numa janela; "foco" [x0, y0, x1, y1] aproxima uma parte e "unidade" diz de onde ela veio."""
        u, w, h = self.u, self.w, self.h
        arq = self.pasta / "telas" / v["texto"]
        quadros = _gravacao(str(arq))
        grifo = self.alto and tem_grifo(arq)  # só a gravação com grifo para no meio; rolagem e vídeo de tela passam no tempo deles
        tg = t if t < 1 or not grifo else 1 + (t - 1) * 1.3 / max(.6, d - 1.7)  # no Short, o grifo anda com a fala e termina pouco antes dela
        n = min(len(quadros) - 1, tg * QPS_TELA)
        im = _tela(quadros[int(n)])
        if grifo and tg > 1.2 and n % 1:  # a página já parou: misturar os vizinhos deixa o grifo correr liso
            im = Image.blend(im, _tela(quadros[int(n) + 1]), n % 1)
        prop, barra = im.height / im.width, (46 if not self.alto else 60) * u
        larg = min(w * (.90 if not self.alto else .94), (h * (.80 if not self.alto else .55) - barra) / prop)  # a legenda falada fica livre
        cresce = larg * (.04 * ida(prog(t, d * .5, .6)) + .006 * prog(t, 0, d)) if self.alto else 0
        larg += cresce  # a janela inteira cresce de leve; aproximar o texto cortaria letra nas beiradas
        alt = larg * prop
        em_pe = self.alto and v.get("foco")
        if em_pe:  # no Short, a janela fica quase quadrada e mostra só o trecho, bem maior
            fx0, fy0, fx1, fy1 = v["foco"]
            alt = larg * min(1.05, im.height / ((fx1 - fx0) * im.width))
        x, y = self.cx - larg / 2, (h * .045 if v["titulo"] else h * .07) if not self.alto else h * .17
        if em_pe:  # para antes da legenda falada
            alt = min(alt, h * (.685 if v["titulo"] else .71) - y - barra)
        e = suave(prog(t, 0, .4))
        y += 40 * u * (1 - e) - cresce * prop / 2 + (h * .025 if self.alto and v["titulo"] else 0)
        if self.alto and not self.foto and self.fundo_img and Path(self.fundo_img).is_file():
            f = _atras(self.fundo_img, w, h)
            z = .04 * prog(t, 0, d)
            self.quadro[..., :3] = np.asarray(f.resize((w, h), Image.BICUBIC, box=(f.width * z, f.height * z, f.width * (1 - z), f.height * (1 - z))))
            self.tela.notifyContentWillChange(skia.Surface.kDiscard_ContentChangeMode)
        elif self.alto and not self.foto:  # em pé sobra tela: o fundo vira a própria gravação, desfocada
            self.quadro[..., :3] = _desfocada(str(quadros[-1]), w, h)
            self.tela.notifyContentWillChange(skia.Surface.kDiscard_ContentChangeMode)
        som = tinta("#000000", .55 * e)
        som.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26 * u))
        self.c.drawRoundRect(skia.Rect.MakeXYWH(x, y + 14 * u, larg, alt + barra), 16 * u, 16 * u, som)
        self.c.save()
        self.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, larg, alt + barra), 16 * u, 16 * u), True)
        self.c.drawRect(skia.Rect.MakeXYWH(x, y, larg, barra), tinta("#20252e"))
        for k, h_ in enumerate(("#ff5f57", "#febc2e", "#28c840")):
            self.c.drawCircle(x + (30 + 30 * k) * u, y + barra / 2, 8 * u, tinta(h_))
        self.escrita(v["unidade"], self.cx, y + barra * .68, (22 if not self.alto else 32) * u, TINTA2 if not self.alto else TINTA, .9, self.alto, "c")
        fx0, fy0, fx1, fy1 = v.get("foco") or (0, 0, 1, 1)
        z = ida(prog(t, .8, 1.0)) if v.get("foco") else 0
        esc = (1 + (min(1 / (fx1 - fx0), 1 / (fy1 - fy0), 2.6) - 1) * z) * (1 + .010 * t * (not self.alto))  # nunca fica parada; no Short quem anda é a janela
        mx, my = .5 + ((fx0 + fx1) / 2 - .5) * z, .5 + ((fy0 + fy1) / 2 - .5) * z
        mx, my = min(max(mx, .5 / esc), 1 - .5 / esc), min(max(my, .5 / esc), 1 - .5 / esc)
        self.c.restore()
        x0, y0, lp, ap = round(x), round(y + barra), round(larg), round(alt)  # o Pillow reduz a gravação sem serrilhar o texto
        corte = ((mx - .5 / esc) * im.width, (my - .5 / esc) * im.height, (mx + .5 / esc) * im.width, (my + .5 / esc) * im.height)
        if em_pe:
            lc = (fx1 - fx0) * im.width * (1.06 - .06 * suave(prog(t, 0, d)))
            lc = min(lc, im.width, im.height * larg / alt)
            ac = lc * alt / larg
            xc = min(max(0, (fx0 + fx1) / 2 * im.width - lc / 2), im.width - lc)
            yc = min(max(0, (fy0 + fy1) / 2 * im.height - ac / 2), im.height - ac)
            corte = (xc, yc, xc + lc, yc + ac)
        corte = (max(0, corte[0]), max(0, corte[1]), min(im.width, corte[2]), min(im.height, corte[3]))
        self.quadro[y0:y0 + ap, x0:x0 + lp, :3] = np.asarray(im.resize((lp, ap), Image.BILINEAR, box=corte))[:self.h - y0]
        self.tela.notifyContentWillChange(skia.Surface.kDiscard_ContentChangeMode)
        if v["titulo"] and not self.alto:
            self.paragrafo(v["titulo"], self.cx, y + alt + barra + 18 * u, w * .86, 50 * u, 1, TINTA, suave(prog(t, .4, .4)))
        elif v["titulo"]:  # acima da janela, grande: uma linha, ou duas quando a frase é comprida; a legenda falada fica logo abaixo dela
            uma = fonte(round(84 * u)).measureText(v["titulo"]) <= w * 1.06
            tam, topo = (84 if uma else 70) * u, h * .195 - (130 if uma else 204) * u
            self.paragrafo(v["titulo"], self.cx, topo, w * .90, tam, 1 if uma else 2, TINTA, suave(prog(t, .15, .35)))

    def documento(self, v, t, d):
        """Folha com um texto curto; o que está entre *asteriscos* é marcado enquanto a voz lê."""
        u, w, h = self.u, self.w, self.h
        larg, tam = (w * .62, 50 * u) if not self.alto else (w * .88, 54 * u)
        f, dentro, linhas, x = fonte(round(tam), False), larg - 130 * u, [[]], 0
        marcado = False
        for palavra in v["texto"].split():
            liga, desliga = palavra.startswith("*"), palavra.rstrip(".,;:!?").endswith("*")
            marcado = marcado or liga
            p = palavra.replace("*", "")
            m = f.measureText(p + " ")
            if x + m > dentro and linhas[-1]:
                linhas.append([])
                x = 0
            linhas[-1].append((p, x, m, marcado))
            x += m
            marcado = marcado and not desliga
        passo = tam * 1.45
        alt = 150 * u + passo * len(linhas) + 40 * u
        e = suave(prog(t, 0, .45))
        x0, y0 = self.cx - larg / 2, h * (.48 if not self.alto else .45) - alt / 2 + 60 * u * (1 - e)
        som = tinta("#000000", .6 * e)
        som.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24 * u))
        folha = skia.Rect.MakeXYWH(x0, y0, larg, alt)
        self.c.drawRoundRect(folha.makeOffset(0, 12 * u), 10 * u, 10 * u, som)
        self.c.drawRoundRect(folha, 10 * u, 10 * u, tinta("#f5f3ec", e))
        self.escrita(v["titulo"], self.cx, y0 + 78 * u, 34 * u, "#5b6472", e)
        self.c.drawRect(skia.Rect.MakeXYWH(x0 + 65 * u, y0 + 104 * u, dentro, 3 * u), tinta("#d5d1c4", e))
        marcas = sum(m for l in linhas for _, _, m, k in l if k) or 1
        andou = prog(t, .7, max(1.2, d * .45)) * marcas
        for n, l in enumerate(linhas):
            y, meio = y0 + 104 * u + passo * (n + 1), (dentro - sum(m for _, _, m, _ in l)) / 2
            for p, x, m, k in l:
                if k:
                    parte = min(m, max(0, andou))
                    andou -= m
                    if parte > 0:
                        self.c.drawRect(skia.Rect.MakeXYWH(x0 + 61 * u + meio + x, y - tam * .84, parte, tam * 1.16), tinta(AMARELO, .85 * e))
                self.c.drawString(p, x0 + 65 * u + meio + x, y, f, tinta("#16181d", e))

    def abertura(self, v, t, d):
        """Entrada curta e sóbria: coroa, nome do canal e o título do episódio com a régua dourada."""
        u, w, h, p = self.u, self.w, self.h, suave(prog(t, 0, .45))
        self.c.drawRect(skia.Rect.MakeLTRB(-w, -h, 2 * w, 2 * h), tinta("#0b0e14"))
        self.luz(self.cx, h * .5, 900 * u, .35 * p)
        nome = " ".join(re.sub(r"\s+", " ", x[0]) for x in (marca.atual()["nome"], marca.atual()["sub"])).upper()
        larg = fonte(round(40 * u)).measureText(nome) + 76 * u
        self.coroa(self.cx - larg / 2, h * .30 - 36 * u, 54 * u, OURO)
        self.escrita(nome, self.cx - larg / 2 + 76 * u, h * .30, 40 * u, OURO, p, True, "e")
        self.paragrafo(v["titulo"], self.cx, h * .37 + 30 * u * (1 - p), w * .80, 104 * u, 2, TINTA, p)
        q = suave(prog(t, .2, .8))
        self.c.drawRoundRect(skia.Rect.MakeLTRB(self.cx - 420 * u * q, h * .70, self.cx + 420 * u * q, h * .70 + 8 * u), 4 * u, 4 * u, tinta(OURO))

    def numero(self, v, t, d):
        u, acao, n = self.u, v.get("acao"), ler_numero(v["texto"])
        h = BOM if acao == "sobe" else RUIM if acao == "cai" else self.destaque
        p = suave(prog(t, 0, min(.9, d * .4)))
        ano = n and 1900 <= n[1] <= 2100 and re.search(r"\d{4}", v["texto"])
        valor = v["texto"] if not n or p >= 1 else n[0] + (str(round(n[1] - 40 * (1 - p))) if ano else escrever(n[1] * (.55 + .45 * p), n[2])) + n[3]
        if self.real:  # sobre foto ou vídeo real: só o número gigante e a legenda
            y = self.h * (.56 if not self.alto else .44)
            tam = self.chamada(valor, self.cx, y, (300 if not self.alto else 260) * u * (1 + .04 * math.sin(math.pi * prog(t, min(1.6, d * .45), .35))),
                               h if acao in ("sobe", "cai") else AMARELO, 1, "c", self.w * .88)
            self.paragrafo(v["titulo"], self.cx, y + 34 * u, self.w * .78, 60 * u, 2, TINTA, prog(t, .4, .35))
            return
        ic = (v.get("icones") or ["moeda-real"])
        if n and n[3].strip().startswith("%") and not acao:  # parte de um todo; variação usa sobe ou cai
            r, x, y = (205 if not self.alto else 285) * u, self.cx, self.h * (.38 if not self.alto else .42)
            q = skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r)
            self.luz(x, y, r * 1.7, .6)
            self.c.drawCircle(x, y, r, traco("#ffffff", 58 * u, .10))
            self.c.drawArc(q, -90, 3.6 * min(n[1], 100) * p, False, tinta(h, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=58 * u))
            self.paragrafo(valor, x, y - 62 * u, r * 1.55, 112 * u, 1, TINTA, 1)
            self.paragrafo(v["titulo"], x, y + r + (54 if not self.alto else 76) * u, self.w * .84, 56 * u, 2 if not self.alto else 3, TINTA, prog(t, .5, .4))
            return
        # sóbrio: o número chega andando, a régua dourada acompanha e a legenda diz o que ele é
        y, larg = self.h * (.48 if not self.alto else .46), self.w * (.84 if not self.alto else .90)
        tam = self.chamada(valor, self.cx, y + 14 * u * (1 - p), (250 if not self.alto else 210) * u, h if acao in ("sobe", "cai") else TINTA, prog(t, 0, .2), "c", larg)
        meia = min(larg, 760 * u) / 2 * p
        self.c.drawRoundRect(skia.Rect.MakeLTRB(self.cx - meia, y + tam * .22, self.cx + meia, y + tam * .22 + 8 * u), 4 * u, 4 * u, tinta(OURO))
        self.paragrafo(v["titulo"], self.cx, y + tam * .22 + 44 * u, self.w * .78, 64 * u, 2, TINTA, prog(t, .25, .35))

    def pessoa(self, x, y, lado, h, a=1.0):
        r = lado * .19
        self.c.drawCircle(x, y - lado * .22, r, tinta(h, a))
        self.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - lado * .30, y + lado * .02, lado * .60, lado * .42), lado * .24, lado * .24), tinta(h, a))

    def coroa(self, x, y, l, h):
        """A coroa do logo, com o play vazado, em uma cor só."""
        x0, y0, larg, _ = marca.COROA
        p = skia.Path()
        for q in (marca.COROA_PONTOS, marca.PLAY):
            p.addPoly([skia.Point(x + (a - x0) * l / larg, y + (b - y0) * l / larg) for a, b in q], True)
        p.setFillType(skia.PathFillType.kEvenOdd)
        self.c.drawPath(p, tinta(h))

    def selo(self, origem, t, palavra="PROVA", aberto=False):
        """Elemento fixo do canal (VISUAL.md): o selo dourado que diz de onde vem o que está na tela.
        "Foto: autor" vira FOTO; `aberto` mantém o selo que já estava na cena anterior, sem abrir de novo."""
        u, p = self.u, 1 if aberto else suave(prog(t, .1, .35))
        palavra, linhas, tam, placa, passo, alt, y = medida_do_selo((self.w, self.h), origem, palavra)
        g = fonte(round(tam), False)
        total = placa + 40 * u + max(g.measureText(l) for l in linhas)
        x = self.cx - total * p / 2  # abre do meio para os lados
        self.c.save()
        self.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, total * p, alt), 10 * u, 10 * u), True)
        self.c.drawRect(skia.Rect.MakeXYWH(x, y, total, alt), tinta("#070a10", .86))
        self.c.drawRect(skia.Rect.MakeXYWH(x, y, placa, alt), tinta(OURO))
        self.coroa(x + 18 * u, y + alt / 2 - 14 * u, 36 * u, "#14161b")
        self.escrita(palavra, x + 66 * u, y + alt / 2 + tam * .36, tam, "#14161b", 1, True, "e")
        for k, l in enumerate(linhas):
            self.escrita(l, x + placa + 20 * u, y + (alt - passo * len(linhas)) / 2 + passo * k + tam * .95, tam, TINTA, 1, False, "e")
        self.c.restore()

    def grade(self, v, t, d):
        """Pictograma: parte acesa ou apagada sobre um total."""
        parte, total = v["series"][0]["valores"][:2]
        u, col = self.u, 13 if not self.alto else 8
        maximo = col * (6 if not self.alto else 10)
        cada = next(c for c in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 5000, 10000, 10**5, 10**6, 10**7, 10**8, 10**9) if total / c <= maximo)
        n, m = round(total / cada), round(parte / cada)
        col = n if n <= col else 5 if n <= 10 else col  # poucos ícones ficam grandes, em vez de sumirem num canto
        lin = math.ceil(n / col)
        larg, alt = self.w * (.60 if not self.alto else .84), self.h * (.32 if not self.alto else .25)
        x0, y0 = self.cx - larg / 2, self.h * (.215 if not self.alto else .235)
        ph = min(alt / lin, larg / col * 1.05)
        pw = min(larg / col, ph * 1.25)
        x0 = self.cx - pw * col / 2
        cai = v.get("acao") == "cai"
        nome = (v.get("icones") or ["office-building"])[0]
        alvo = set(random.Random(5).sample(range(n), m)) if cai else set(range(m))
        ini = min(1.6, d * .3)
        for i in range(n):
            q = mola(prog(t, .1 + .9 * i / n, .35))
            ap = ida(prog(t, ini + .9 * (sum(ord(x) for x in str(i)) % 17) / 17, .6)) if i in alvo else 0
            fora = not cai and i not in alvo
            px, py, lado = x0 + (i % col + .5) * pw, y0 + (i // col + .5) * ph + (30 * u * ap if cai else 0), min(pw, ph) * .92 * q
            if nome in PESSOAS:
                self.pessoa(px, py, lado, OURO if i in alvo and t > ini else TINTA2, .28 if fora and t > ini else .9)
            else:
                self.icone(nome, px, py, lado, (1 - .72 * ap) if cai else (.25 if fora and t > ini else 1), 16 * ap if cai else 0, cinza=ap if cai else (1 if fora and t > ini else 0))
        p = suave(prog(t, ini, 1.3))
        tx, ty, lt, gr = self.cx, self.h * (.55 if not self.alto else .50), self.w * .84, 120 if not self.alto else 170
        self.paragrafo(escrever(parte * p), tx, ty, lt, gr * u, 1, RUIM if cai else self.destaque)
        a = self.paragrafo(v["rotulos"][0], tx, ty + gr * 1.2 * u, lt, 50 * u, 1, TINTA, prog(t, ini, .4))
        self.paragrafo(f"de {escrever(total)} {minuscula(v['rotulos'][1])}", tx, ty + (gr * 1.2 + 4) * u + a, lt, 40 * u, 1, TINTA2, prog(t, ini + .2, .4), False)
        if cada > 1:
            self.escrita(f"cada ícone = {escrever(cada)}{'' if v['unidade'].startswith('%') else ' '}{v['unidade']}", self.cx, self.h * (.205 if not self.alto else .218), 30 * u, TINTA2, prog(t, .8, .4), False)
        self.titulo(v, t)

    def _quadro_grafico(self, v, t):
        fim = self.titulo(v, t)
        if v["unidade"]:
            self.paragrafo(v["unidade"], self.cx, fim + 4 * self.u, self.w * .8, 34 * self.u, 1, TINTA2, prog(t, .3, .4), False)
        if len(v["series"]) > 1:
            tam, larg = 32 * self.u, sum(fonte(round(32 * self.u)).measureText(s["nome"]) + 80 * self.u for s in v["series"])
            x = self.cx - larg / 2
            for k, s in enumerate(v["series"]):
                self.c.drawCircle(x + 14 * self.u, fim + 78 * self.u, 12 * self.u, tinta(cor_do_lado(s["nome"], SERIES[k])))
                x += 36 * self.u + self.escrita(s["nome"], x + 36 * self.u, fim + 90 * self.u, tam, TINTA, 1, True, "e") + 44 * self.u
        return (self.w * (.10 if not self.alto else .09), self.h * (.33 if not self.alto else .30),
                self.w * (.90 if not self.alto else .91), self.h * (.70 if not self.alto else .62))

    def _suf(self, v):
        return "%" if v["unidade"].strip().startswith("%") else ""

    def barras_h(self, v, t, d):
        dinheiro = re.fullmatch(r"(R\$|US\$) (mil)", v["unidade"].strip())  # "R$ 7 mil" já na barra; milhão e bilhão ficam à parte por causa do plural
        x0, y0, x1, y1 = self._quadro_grafico({**v, "unidade": ""} if dinheiro else v, t)
        u, s = self.u, v["series"][0]["valores"]
        n, mx = len(s), max(map(abs, s)) or 1
        alt = (y1 - y0) / n
        ic, cores = v.get("icones") or [], cores_das_barras(v, self.destaque)
        corrida = v.get("acao") == "corrida"  # todas largam juntas, no mesmo passo; quem tem menos para antes
        passo = mx * prog(t, .5, max(1.5, d * .6)) ** 1.5
        for i, (r, x, q) in enumerate(zip(v["rotulos"], s, [.3] * n if corrida else self.etapas(n, d, .4))):
            p, y = min(1, passo / max(abs(x), 1e-9)) if corrida else suave(prog(t, q, 1.0)), y0 + alt * i
            w, tam = (x1 - x0) * .92 * abs(x) / mx * p, min(46 * u, alt * .30)
            topo, esp, xb = y + alt * .42, alt * .44, self.cx - w / 2  # a barra cresce do meio para os lados
            nome, a = fonte(round(tam)).measureText(r), prog(t, q - .2, .3)
            lado = tam * 1.25 if ic else 0
            self.icone(ic[i % len(ic)] if ic else "", self.cx - (nome + 14 * u) / 2, topo - tam * .80, lado * min(1, a * 1.2))
            self.paragrafo(r, self.cx + (lado + 14 * u) / 2 * bool(ic), topo - tam * 1.42, x1 - x0, tam, 1, TINTA, a)
            h = cores[i]
            if w > 1:
                self.c.drawRoundRect(skia.Rect.MakeXYWH(xb, topo, w, esp), min(16 * u, w / 2), 16 * u, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(xb, 0), (xb + w, 0)], [cor(mescla(h, "#000000", .30)).toColor(), cor(mescla(h, "#000000", .08)).toColor()])))
            valor = escrever(x * p, casas_do_valor(v, x, s))
            self.chamada(f"{dinheiro[1]} {valor} {dinheiro[2]}" if dinheiro else valor + self._suf(v), self.cx, topo + esp * .5 + min(58 * u, esp * .8) * .37, min(58 * u, esp * .8), TINTA, prog(t, q, .3), "c")

    def linha(self, v, t, d):
        x0, y0, x1, y1 = self._quadro_grafico(v, t)
        u, vals = self.u, [x for s in v["series"] for x in s["valores"]]
        mx, mn = max(0, *vals), min(0, *vals)
        n, Y = len(v["rotulos"]), lambda x: y1 - (y1 - y0) * (x - mn) / ((mx - mn) or 1) * .94
        X = lambda i: x0 + 50 * u + (x1 - x0 - 100 * u) * i / max(1, n - 1)
        for k in range(4):
            y = y1 - (y1 - y0) * k / 3
            self.c.drawLine(x0, y, x1, y, traco("#ffffff", 2 * u, .10 if k else .4))
        p = ida(prog(t, .4, min(3.4, d * .62))) * (n - 1)
        for i, r in enumerate(v["rotulos"]):
            self.escrita(r, X(i), y1 + 56 * u, 40 * u, TINTA if p >= i - .02 else TINTA2, prog(t, .3, .4))
        for k, s in enumerate(v["series"]):
            h, pts = cor_do_lado(s["nome"], SERIES[k]) if len(v["series"]) > 1 else self.destaque, [(X(i), Y(x)) for i, x in enumerate(s["valores"])]
            j = min(int(p), max(0, n - 2))
            q = p - j
            a, b = pts[j], pts[min(j + 1, n - 1)]
            fim = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
            cam = skia.Path()
            cam.moveTo(*pts[0])
            for z in pts[1:j + 1]:
                cam.lineTo(*z)
            cam.lineTo(*fim)
            if len(v["series"]) == 1:
                area = skia.Path(cam)
                area.lineTo(fim[0], Y(mn)); area.lineTo(pts[0][0], Y(mn)); area.close()
                self.c.drawPath(area, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [cor(h, .45).toColor(), cor(h, .02).toColor()])))
            self.c.drawPath(cam, traco(h, 13 * u))
            for i, (px, py) in enumerate(pts):
                e = mola(prog(p, i - .3, .3)) if i else mola(prog(t, .3, .4))
                if e > 0:
                    self.c.drawCircle(px, py, 15 * u * e, tinta(TINTA))
                    self.c.drawCircle(px, py, 9 * u * e, tinta(h))
                    if len(v["series"]) == 1:
                        self.escrita(escrever(s["valores"][i], casas_do_valor(v, s["valores"][i], vals)) + self._suf(v), px, py - 34 * u, max(1, 44 * u * e))
            self.luz(*fim, 120 * u * (1 + .15 * math.sin(t * 7)), .9)
            self.c.drawCircle(*fim, 20 * u, tinta("#ffffff"))

    def linha_tempo(self, v, t, d):
        self.titulo(v, t)
        u, n, ic = self.u, len(v["rotulos"]), v.get("icones") or ["calendar"]
        q = self.etapas(n, d, .4)
        p = sum(ida(prog(t, q[k] - .1, max(.3, q[k] - q[k - 1]) if k else .3)) for k in range(1, n)) if n > 1 else 1
        if self.alto:
            topo, passo = self.h * .25, self.h * .43 / n
            for k in range(n):
                e, y = mola(prog(t, q[k], .5)), topo + passo * k
                lado, f1, f2 = min(150 * u, passo * .42), min(56 * u, passo * .20), min(40 * u, passo * .15)
                self.luz(self.cx, y + lado * .55, lado * .9, .7 * min(1, e))
                self.icone(ic[k % len(ic)], self.cx, y + lado * .55, lado * e)
                self.paragrafo(v["rotulos"][k], self.cx, y + lado * 1.12, self.w * .86, f1, 1, self.destaque, min(1, e))
                self.paragrafo(v["eventos"][k], self.cx, y + lado * 1.12 + f1 * 1.2, self.w * .86, f2, 1, TINTA, min(1, e), False)
            return
        y, larg = self.h * .43, self.w * .84
        x0, passo = self.cx - larg / 2, larg / n
        self.c.drawLine(x0 + passo / 2, y, x0 + passo * (n - .5), y, traco("#ffffff", 8 * u, .18))
        self.c.drawLine(x0 + passo / 2, y, x0 + passo * (p + .5), y, traco(self.destaque, 14 * u))
        for k in range(n):
            e, x = mola(prog(t, q[k], .5)), x0 + passo * (k + .5)
            atual = e > 0 and (k == n - 1 or t < q[k + 1])
            self.luz(x, y, (190 if atual else 130) * u, .85 * min(1, e))
            self.icone(ic[k % len(ic)], x, y + (6 * u * math.sin(t * 3) if atual else 0), min(210 * u, passo * .62) * e * (1.12 if atual else 1))
            self.paragrafo(v["rotulos"][k], x, y + 128 * u, passo * .94, 60 * u, 1, self.destaque if atual else TINTA, min(1, e))
            self.paragrafo(v["eventos"][k], x, y + 206 * u, passo * .88, 40 * u, 3, TINTA, min(1, e), False)

    # ---- 3D ----
    def camera(self, giro, queda, dist, foco=(0, 0, 0), escala=1.0, centro=None):
        """Projeção em perspectiva: devolve ponto na tela e escala local."""
        cg, sg, cq, sq = math.cos(giro), math.sin(giro), math.cos(queda), math.sin(queda)
        f, (mx, my) = escala * self.w * .1 * 16, centro or (self.cx, self.cy)

        def ver(x, y, z):
            x, y, z = x - foco[0], y - foco[1], z - foco[2]
            x, z = x * cg - z * sg, x * sg + z * cg
            y, z = y * cq + z * sq, z * cq - y * sq
            s = f / max(.1, z + dist)
            return mx + x * s, my - y * s, s
        ver.olho = (foco[0] - dist * cq * sg, foco[1] + dist * sq, foco[2] - dist * cq * cg)
        return ver

    def _face3(self, pts, h, a=1.0, h2=None):
        cam = skia.Path()
        cam.moveTo(pts[0][0], pts[0][1])
        for q in pts[1:]:
            cam.lineTo(q[0], q[1])
        cam.close()
        if h2:
            ys = [q[1] for q in pts]
            self.c.drawPath(cam, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, min(ys)), (0, max(ys) + 1)], [cor(h, a).toColor(), cor(h2, a).toColor()])))
        else:
            self.c.drawPath(cam, tinta(h, a))

    def bloco(self, ver, x0, x1, y0, y1, z0, z1, h):
        o = ver.olho
        faces = [(o[1] > y1, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], mescla(h, "#ffffff", .38), None),
                 (o[1] < y0, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mescla(h, "#000000", .45), None),
                 (o[0] < x0, [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], mescla(h, "#000000", .30), mescla(h, "#000000", .50)),
                 (o[0] > x1, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], mescla(h, "#000000", .30), mescla(h, "#000000", .50)),
                 (o[2] < z0, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], mescla(h, "#ffffff", .10), mescla(h, "#000000", .16))]
        for visivel, pts, a, b in faces:
            if visivel:
                self._face3([ver(*q) for q in pts], a, 1, b)

    def piso(self, ver, lx, lz, a=1.0, n=10):
        self._face3([ver(*q) for q in ((-lx, 0, -lz), (lx, 0, -lz), (lx, 0, lz), (-lx, 0, lz))], "#ffffff", .055 * a)
        for k in range(n + 1):
            for p, q in (((-lx + 2 * lx * k / n, 0, -lz), (-lx + 2 * lx * k / n, 0, lz)), ((-lx, 0, -lz + 2 * lz * k / n), (lx, 0, -lz + 2 * lz * k / n))):
                (xa, ya, _), (xb, yb, _) = ver(*p), ver(*q)
                self.c.drawLine(xa, ya, xb, yb, traco(self.destaque, 2 * self.u, .30 * a))

    def pilha(self, ver, x, altura, raio=.46):
        """Pilha de moedas com a altura pedida."""
        esp, n = .17, max(1, math.ceil(altura / .17))
        for k in range(n):
            y0 = k * esp
            topo = min(altura, y0 + esp * .86)
            desvio = .035 * math.sin(k * 2.3)
            (xa, ya, s), (_, yb, _) = ver(x + desvio, y0, 0), ver(x + desvio, topo, 0)
            rx, ry = raio * s, raio * s * .27
            corpo = skia.Path()
            corpo.addRect(skia.Rect.MakeLTRB(xa - rx, yb, xa + rx, ya))
            corpo.addOval(skia.Rect.MakeLTRB(xa - rx, ya - ry, xa + rx, ya + ry))
            self.c.drawPath(corpo, tinta("#c9741a" if k % 2 else "#d88422"))
            self.c.drawOval(skia.Rect.MakeLTRB(xa - rx, yb - ry, xa + rx, yb + ry), tinta("#ffcf55"))
            if k == n - 1:
                self.c.drawOval(skia.Rect.MakeLTRB(xa - rx * .74, yb - ry * .74, xa + rx * .74, yb + ry * .74), traco("#e29a2b", 4 * self.u))

    def barras(self, v, t, d):
        fim = self._quadro_grafico(v, t)[1]
        u, vals = self.u, [x for s in v["series"] for x in s["valores"]]
        mx, mn = max(0, *vals), min(0, *vals)
        n, ns = len(v["rotulos"]), len(v["series"])
        H, L = (3.1, 9.6) if not self.alto else (6.2, 9.2)
        k, vao = H / ((mx - mn) or 1), min(L / n, 2.6)
        bw = vao * .66 / ns
        g = ida(prog(t, 0, d))
        lx = vao * n / 2 + .35
        area = (self.w * .07, fim + (30 if ns == 1 else 60) * u, self.w * .93, self.h * (.66 if not self.alto else .62))  # sobra lugar para rótulo de duas linhas acima do selo da fonte
        giro, queda, foco = -.42 + .30 * g, .27 - .05 * g, (0, (mx + mn) * k / 2, 0)
        cantos = [(x, y, z) for x in (-lx, lx) for y in (mn * k, mx * k) for z in (-.8, .8)]
        solto = self.camera(giro, queda, 17.5, foco, 1.0, (0, 0))
        xs, ys = zip(*(solto(*q)[:2] for q in cantos))
        aj = min((area[2] - area[0]) / (max(xs) - min(xs)), (area[3] - area[1]) / (max(ys) - min(ys))) * (.94 + .06 * g)
        ver = self.camera(giro, queda, 17.5, foco, aj, ((area[0] + area[2]) / 2 - (max(xs) + min(xs)) / 2 * aj, (area[1] + area[3]) / 2 - (max(ys) + min(ys)) / 2 * aj))
        quando, negativos, cores = self.etapas(n, d, .35), mn < 0, cores_das_barras(v, self.destaque)
        alt = lambda x, i: x * k * suave(prog(t, quando[i], 1.0))
        peca = []
        for i in range(n):
            for j, s in enumerate(v["series"]):
                x = (i - (n - 1) / 2) * vao + (j - (ns - 1) / 2) * bw
                peca.append((x, i, j, s["valores"][i]))
        peca.sort(key=lambda q: -math.hypot(q[0] - ver.olho[0], ver.olho[2]))
        for fase in (0, 1):
            if fase:
                self.piso(ver, lx, 1.15, prog(t, 0, .4), max(4, n * 2))
            for x, i, j, val in peca:
                a = alt(val, i)
                if (val >= 0) != bool(fase) or abs(a) < .004:
                    continue
                h = cor_do_lado(v["series"][j]["nome"], SERIES[j]) if ns > 1 else (RUIM if val < 0 else (BOM if negativos else cores[i]))
                if v.get("acao") == "entra" and val > 0:
                    self.pilha(ver, x, a, min(.62, bw * .55))
                else:
                    self.bloco(ver, x - bw * .46, x + bw * .46, min(0, a), max(0, a), -bw * .46 if ns == 1 else -.4, bw * .46 if ns == 1 else .4, h)
        tam = min(56 * u, 330 * u / max(n * ns, 1) ** .62 * (1 if not self.alto else .8))
        for x, i, j, val in peca:
            p = prog(t, quando[i], .3)
            if p <= 0:
                continue
            a = alt(val, i)
            px, py, _ = ver(x, a, -.1)
            texto = ("-" if val < 0 else "") + escrever(abs(val) * suave(prog(t, quando[i], 1.0)), casas_do_valor(v, val, vals)) + self._suf(v)
            self.escrita(texto, px, py - 26 * u if val >= 0 else py + tam + 8 * u, tam, TINTA, p)
        for i, r in enumerate(v["rotulos"]):
            px, py, s = ver((i - (n - 1) / 2) * vao, 0, -1.3)
            if negativos:
                py = ver((i - (n - 1) / 2) * vao, mn * k, 0)[1] + tam + 28 * u
            self.paragrafo(r, px, py + 4 * u, vao * s * .96, 42 * u, 2, TINTA2, prog(t, .3, .4))

    def _cresce(self, v, t, d, ic, rot):
        """A rede se espalha pelo chão em perspectiva enquanto a câmera recua."""
        g, u = ida(prog(t, 0, d)), self.u
        col, lin = (9, 5) if not self.alto else (5, 7)
        ver = self.camera(-.26 + .50 * g, .46 - .06 * g, 12 + 11 * suave(prog(t, 0, d * .8)), (0, 0, 0), .92 if not self.alto else 1.0, (self.cx, self.h * (.52 if not self.alto else .47)))
        self.piso(ver, col * .78, lin * .80, 1, 12)
        pts = []
        for i in range(col * lin):
            x, z = (i % col - (col - 1) / 2) * 1.5, (i // col - (lin - 1) / 2) * 1.5
            pts.append((math.hypot(x, z), x, z, i))
        n = len(pts)
        ordem = {p[3]: k for k, p in enumerate(sorted(pts))}
        for _, x, z, i in sorted(pts, key=lambda p: -math.hypot(p[1] - ver.olho[0], p[2] - ver.olho[2])):
            q = mola(prog(t, .1 + min(3.2, d * .6) * (ordem[i] / n) ** .7, .45))
            if q <= 0:
                continue
            px, py, s = ver(x, 0, z)
            lado = 1.30 * s * q
            self.c.drawOval(skia.Rect.MakeLTRB(px - lado * .5, py - lado * .10, px + lado * .5, py + lado * .10), tinta("#000000", .38))
            self.icone(ic[ordem[i] % len(ic)], px, py - lado * .44, lado)
        self._legenda(rot, 0, self.cx, self.h * (.755 if not self.alto else .665), self.w * .8, prog(t, 1, .4))

    def mapa(self, v, t, d):
        """Brasil em relevo: estados citados sobem e recebem um marcador."""
        ufs = [r for r in v["rotulos"] if r in BRASIL] or ["SP"]
        meio = lambda uf: tuple(sum(q[i] for q in BRASIL[uf][0]) / len(BRASIL[uf][0]) for i in (0, 1))
        alvo = [sum(meio(x)[i] for x in ufs) / len(ufs) for i in (0, 1)]
        larg = max(max(abs(meio(x)[i] - alvo[i]) for x in ufs) for i in (0, 1))
        g, u = ida(prog(t, .25, min(2.6, d * .6))), self.u
        k = .235
        foco = ((-54 + (alvo[0] + 54) * g * .85) * k, 0, (-14.5 + (alvo[1] + 14.5) * g * .85) * k)
        ver = self.camera(-.10 + .22 * prog(t, 0, d), 1.12 - .30 * g, 25 - (13 if larg < 4 else 6 if larg < 10 else 3) * g, foco, .95 if not self.alto else 1.35, (self.cx, self.h * (.55 if not self.alto else .45)))
        ap = prog(t, 0, .5)
        linha = lambda uf, y: [[ver(lo * k, y, la * k)[:2] for lo, la in anel] for anel in BRASIL[uf]]
        for uf in BRASIL:
            for anel in linha(uf, -.16):
                self._face3(anel, "#05080c", .55 * ap)
        for uf in BRASIL:
            for anel in linha(uf, 0):
                self._face3(anel, mescla(self.fundo, "#ffffff", .17), ap)
                cam = skia.Path(); cam.addPoly([skia.Point(*q) for q in anel], True)
                self.c.drawPath(cam, traco(mescla(self.fundo, "#ffffff", .38), 2 * u, ap))
        quando = self.etapas(len(ufs), d, .9)
        ordem = sorted(range(len(ufs)), key=lambda i: -meio(ufs[i])[1])
        for i in ordem:
            sobe = .55 * mola(prog(t, quando[i], .6))
            if sobe <= 0:
                continue
            for y in range(9):
                for anel in linha(ufs[i], sobe * y / 8):
                    self._face3(anel, self.destaque if y == 8 else mescla(self.destaque, "#000000", .45), 1)
        ic, ev = v.get("icones") or ["round-pushpin"], v.get("eventos") or []
        for i in ordem:
            e = prog(t, quando[i] + .3, .45)
            if e <= 0:
                continue
            lo, la = meio(ufs[i])
            x, y, s = ver(lo * k, .55, la * k)
            lado = 190 * u
            self.icone(ic[i % len(ic)], x, y - lado * .42 - (1 - suave(e)) * 260 * u, lado, e)
            if i < len(ev) and ev[i]:
                f = fonte(round(44 * u))
                w = f.measureText(ev[i]) + 48 * u
                xx = min(max(x, w / 2 + 20 * u), self.w - w / 2 - 20 * u)
                self.c.drawRoundRect(skia.Rect.MakeXYWH(xx - w / 2, y + 26 * u, w, 68 * u), 18 * u, 18 * u, tinta("#0b1016", .86 * e))
                self.escrita(ev[i], xx, y + 75 * u, 44 * u, TINTA, e)
        self.titulo(v, t)

    def capitulo(self, texto, t, primeira):
        if not texto or self.alto:
            return
        u, p = self.u, suave(prog(t, 0, .5)) if primeira else 1
        larg = fonte(round(28 * u)).measureText(texto) + 62 * u
        x = self.cx - larg / 2
        self.c.drawRoundRect(skia.Rect.MakeXYWH(x, (36 - 30 * (1 - p)) * u, larg, 50 * u), 25 * u, 25 * u,
                             tinta("#070a10", .62 * p) if self.real else tinta("#ffffff", .09 * p))
        self.c.drawCircle(x + 26 * u, (61 - 30 * (1 - p)) * u, 7 * u, tinta(self.destaque, p))
        self.escrita(texto, x + 44 * u, (71 - 30 * (1 - p)) * u, 28 * u, TINTA2, p, True, "e")

    def desenhar(self, v, t, d, T, origem="", capitulo="", primeira=False, limpo=False, palavra="", aberto=False):
        if v["tipo"] == "3d":  # o objeto já vem gravado como vídeo; aqui só entram as palavras grandes, como na foto
            v = {**v, "tipo": "foto", "no_alto": True}
        c, self.agora, self.real, self.horas = self.c, T, bool(limpo or self.foto), v.get("horas") or []
        if v["tipo"] not in ("foto", "tela", "abertura"):  # a cena já entra desenhada: nenhum corte abre em tela vazia
            t, d, self.horas = t + ADIANTE, d + ADIANTE, [h if h is None else h + ADIANTE for h in self.horas]
        self.clima = {"cai": RUIM, "sai": RUIM, "quebra": RUIM, "encolhe": RUIM, "aperta": RUIM, "sobe": BOM, "cresce": BOM}.get(v.get("acao"), self.destaque)
        if limpo:
            c.clear(0)
            if VEU.get(v["tipo"], .62):
                c.drawRect(skia.Rect.MakeWH(self.w, self.h), tinta("#070a10", VEU.get(v["tipo"], .62)))
        elif self.foto:
            self.fotografia(t, d, VEU.get(v["tipo"], .72))
        else:
            self.cenario(T)
        sai = ida(prog(t, d - .22, .22)) if v["tipo"] not in ("foto", "tela") else 0  # imagem real corta seco
        z = 1 if v["tipo"] in ("foto", "tela") else (1.08 if not self.alto else 1) * (1 + .03 * prog(t, 0, d)) * (1 - .05 * sai)
        if sai > 0:
            c.saveLayer(None, skia.Paint(Alphaf=1 - sai))
        c.save()
        eixo = self.h * .40 if not self.alto else self.cy
        c.translate(self.cx, eixo); c.scale(z, z); c.translate(-self.cx, -eixo)
        getattr(self, {"foto": "foto_", "tela": "tela_"}.get(v["tipo"], v["tipo"]))(v, t, d)
        c.restore()
        if sai > 0:
            c.restore()
        some = self.alto and (primeira or v.get("emenda") and t > d - .3)  # no Short a abertura fica limpa, e o fim emenda com ela
        if origem and not some and not (v["tipo"] == "tela" and v["unidade"]):  # a barra da janela já diz de que site é
            self.selo(origem, t, palavra or "PROVA", self.alto and aberto)  # desenho 3D não é prova
        if v["tipo"] in ("foto", "numero", "documento"):  # nas outras, o alto do meio é do título ou da janela
            self.capitulo(capitulo, t, primeira)
        return self.quadro


def gravar(pedido):
    """Desenha uma cena inteira e entrega os quadros direto ao FFmpeg. Roda em processo separado."""
    p = pedido
    palco = Palco(p["tam"], p["paleta"], p["logos"], p.get("foto"), Path(p["pasta"]).parent)
    foco = p["visual"].get("foco") if p["visual"]["tipo"] == "foto" else None
    palco.centro = (foco[0] + foco[2]) / 2 if foco else .5  # em pé, o corte acompanha o assunto
    palco.encher, palco.fundo_img = p["visual"].get("encher") or 0, p.get("fundo_img")
    w, h = p["tam"]
    fps, q, ini = p["fps"], p["quadros"], p["ini"]
    leg = f"format=yuv420p,{SELO_COR}[v]"
    if p["estilo"]:
        leg = f"setpts=PTS+{ini:.6f}/TB,subtitles=leg.srt:force_style='{p['estilo']}',setpts=PTS-{ini:.6f}/TB," + leg
    crus = ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"]
    if p.get("video"):
        ent = ["-stream_loop", "-1", "-ss", str(p.get("desde", 0)), "-i", p["video"], *crus]
        fx = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:'clip({palco.centro:.3f}*in_w-{w}/2,0,in_w-{w})':(in_h-{h})/2,{COR},format=yuv420p,fps={fps},eq=saturation=1.05[b];[1:v]{COR},format=yuva420p[p];[b][p]overlay=alpha=premultiplied,{leg}")
    else:
        ent, fx = crus, f"[0:v]{COR},{leg}"
    cmd = [ferramenta("ffmpeg"), "-hide_banner", "-loglevel", "error", "-y", *ent, "-filter_complex", fx, "-map", "[v]", "-frames:v", str(q),
           "-r", str(fps), "-c:v", "libx264", *(("-preset", "faster", "-crf", "17") if h > w else ("-preset", "veryfast", "-crf", "20")), "-threads", "2", *MARCA_COR, "-video_track_timescale", "15360", p["saida"]]
    ff = subprocess.Popen(cmd, cwd=p["pasta"], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for n in range(q):
            ff.stdin.write(palco.desenhar(p["visual"], n / fps, q / fps, ini + n / fps, p["origem"], p["capitulo"], p["primeira"], bool(p.get("video")), p.get("palavra") or "", bool(p.get("aberto"))).data)
        ff.stdin.close()
    except (BrokenPipeError, OSError):
        pass
    erro = ff.stderr.read().decode("utf-8", "replace")
    if ff.wait():
        raise ErroModulo(f"FFmpeg falhou na cena {p['saida']}: {erro.strip()[-400:]}")
    return p["saida"]


def medida_do_selo(tam, origem, palavra="PROVA"):
    """(palavra, linhas, letra, largura da plaquinha, passo, altura, topo) do selo da fonte. `Palco.selo` desenha por esta conta, e a trava do 3D mede por ela."""
    u, alto, conta = min(tam) / 1080, tam[1] > tam[0], origem.startswith("Conta do canal")
    texto = re.sub(r"^Conta do canal:?\s*", "", origem) if conta and ";" not in origem else origem
    if origem.startswith("Foto: "):
        palavra, texto = "FOTO", origem[6:]
    palavra, letra = "CONTA" if conta else palavra, (30 if not alto else 34) * u
    g = fonte(round(letra), False)
    placa = fonte(round(letra)).measureText(palavra) + 86 * u
    larg = tam[0] * (.88 if not alto else .90) - placa - 40 * u
    linhas = [""]
    for w in texto.split():
        if linhas[-1] and g.measureText(f"{linhas[-1]} {w}") > larg and len(linhas) < 2:
            linhas.append("")
        linhas[-1] = f"{linhas[-1]} {w}".strip()
    while linhas[-1] and g.measureText(linhas[-1]) > larg:
        linhas[-1] = linhas[-1].rsplit(" ", 1)[0].rstrip(",;") + "…" if " " in linhas[-1] else ""
    passo = letra * 1.25
    alt = max(58 * u, passo * len(linhas) + 18 * u)
    return palavra, linhas, letra, placa, passo, alt, tam[1] * (.895 if not alto else .71) - alt  # acima da legenda falada


def topo_do_selo(tam, origem="", palavra="PROVA"):
    """Altura em que começa o selo da fonte: com duas linhas ele começa mais alto. Sem a origem, vale a de uma linha."""
    return medida_do_selo(tam, origem, palavra)[-1]


def base_do_titulo(tam):
    """Linha em que se apoiam as palavras grandes por cima do 3D."""
    return tam[1] * (.24 if tam[1] <= tam[0] else .19)


def fim_do_titulo(tam, v):
    """Até que altura vão as palavras grandes do 3D: "texto" para logo abaixo da linha de base, e "titulo" é a linha menor embaixo dele."""
    return base_do_titulo(tam) + (135 * min(tam) / 1080 if v["titulo"] else tam[1] * .01)


def capa(destino, paleta, texto, destaque, foto=None, icone="", selo="", centro=.5):
    """Thumbnail 1280x720 com uma ideia só, tudo no meio: a foto do assunto inteira em cima e até 4 palavras gigantes embaixo, sem cobrir a foto.
    `centro` (0 a 1) diz que parte da foto fica no meio. O logo não entra: o YouTube já o mostra ao lado."""
    p, itens = Palco((1280, 720), paleta), [(t, h, k) for t, h, k in ((destaque, AMARELO, 215), (texto, "#ffffff", 96)) if t.strip()]
    c = p.c
    c.clear(cor("#0a0d13"))
    tams = []
    for t, _, k in itens:
        while fonte(round(k), "impacto").measureText(t.upper()) > 1200:
            k *= .96
        tams.append(k)
    corte = round(720 - 34 - sum(k * 1.02 for k in tams)) if itens else 720  # onde a foto acaba e o texto começa
    if foto:
        with Image.open(foto) as im:
            im = ImageOps.fit(im.convert("RGB"), (1280, corte), Image.LANCZOS, centering=(centro, .45))
        p.quadro[:corte, :, :3] = np.asarray(im)
        p.tela.notifyContentWillChange(skia.Surface.kDiscard_ContentChangeMode)
        c.drawRect(skia.Rect.MakeXYWH(0, corte - 60, 1280, 60), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, corte - 60), (0, corte)], [cor("#0a0d13", 0).toColor(), cor("#0a0d13", 1).toColor()])))
    else:
        p.luz(640, corte / 2, corte * .8, 1)
        p.icone(icone or "money-bag", 640, corte / 2, corte * .8)
    y = corte
    for (t, h, _), k in zip(itens, tams):
        y += k * 1.02
        p.chamada(t, 640, y - k * .06, k, h, 1, "c")
    Image.fromarray(p.quadro[..., :3]).save(destino, optimize=True)


def _vao_do_acento(cima, baixo, tam):
    """Distância mínima entre as linhas da capa para o acento da maiúscula de baixo ("QUÊ") não entrar na linha de cima; 0 quando não há acento em cima da letra."""
    if not any(unicodedata.combining(x) == 230 for x in unicodedata.normalize("NFD", baixo.upper())):
        return 0
    f, g, sobe, desce = fonte(round(tam), "impacto"), fonte(230, "impacto"), skia.Rect(), skia.Rect()
    f.measureText(baixo.upper(), bounds=sobe)
    g.measureText(cima.upper(), bounds=desce)
    return desce.bottom() - sobe.top() + (tam + 230) * .055 + 24  # os dois contornos e uma folga


def capa_vertical(destino, paleta, texto, destaque, foto):
    """Capa 1080x1920 do Short: a imagem real da abertura e até 4 palavras. O texto fica no miolo 4:5, que é o que a página inicial mostra."""
    p = Palco((1080, 1920), paleta)
    with Image.open(foto) as im:  # o quadro da cena já vem no tamanho certo: ampliar de novo cortaria a tela mostrada
        p.quadro[..., :3] = np.asarray(ImageOps.fit(im.convert("RGB"), (1080, 1920), Image.LANCZOS))
    p.quadro[..., 3] = 255
    p.tela.notifyContentWillChange(skia.Surface.kDiscard_ContentChangeMode)
    itens = [(s, h) for s, h in ((texto, "#ffffff"), (destaque, AMARELO)) if s.strip()]
    if itens:
        p.c.drawRect(skia.Rect.MakeWH(1080, 1920), skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, 800), skia.Point(0, 1420)], [cor("#04060a", a).toColor() for a in (0, .88)])))
    y = 1560
    for n, (s, h) in reversed(list(enumerate(itens))):  # de baixo para cima
        k = p.chamada(s, 540, y, 230, h, 1, "c", 920)
        y -= max(k * 1.18, _vao_do_acento(itens[n - 1][0], s, k) if n else 0)
    Image.fromarray(p.quadro[..., :3]).save(destino, quality=90)  # o YouTube recusa capa pesada; em JPG fica longe do limite
