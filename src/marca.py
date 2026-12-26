"""Marca do canal: símbolo e letras desenhados aqui, sem fonte nem arte de terceiros."""

_tr = lambda d: f'<path d="{d}" fill="none" stroke="COR" stroke-width="20" stroke-linejoin="round"/>'
_ch = lambda d: f'<path d="{d}" fill="COR"/>'
_P = "M10 100 V10 H43 A24 24 0 0 1 43 58 H10"
_E = "M66 10 H10 V90 H66 M10 50 H59"
LETRAS = {"I": (20, _tr("M10 0 V100")), "M": (102, _tr("M10 100 V10 L51 64 L92 10 V100")), "P": (77, _tr(_P)),
     "E": (66, _tr(_E)), "É": (66, _tr(_E) + _ch("M27 -13 L40 -36 H64 L45 -13 Z")), "R": (80, _tr(_P) + _ch("M30 60 H54 L80 100 H55 Z")),
     "O": (98, _tr("M49 10 A39 40 0 1 1 48.9 10 Z")), "J": (62, _tr("M52 0 V64 A21 26 0 0 1 10 64")),
     "G": (98, _tr("M79 25 A39 40 0 1 0 88 52 H54")), " ": (30, "")}


def palavra(s, tinta, vao=16):
    """Palavra em letras próprias, altura 100. Devolve o desenho e a largura."""
    dx, partes = 0, ""
    for ch in s:
        larg, g = LETRAS[ch]
        partes += f'<g transform="translate({dx} 0)">{g.replace("COR", tinta)}</g>'
        dx += larg + vao
    return partes, dx - vao


def _degrade(nome, cores):
    paradas = "".join(f'<stop offset="{n / (len(cores) - 1):.3f}" stop-color="{c}"/>' for n, c in enumerate(cores))
    return f'<linearGradient id="{nome}" x1="0" y1="0" x2="0" y2="1">{paradas}</linearGradient>'


def _poligono(pts, tinta, extra=""):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{tinta}" {extra}/>'


DEGRADES = (_degrade("ouro", ["#ffe27a", "#ffb52e", "#f58a07"]) + _degrade("ouro2", ["#ffcf4d", "#ee8a05"]) +
            '<linearGradient id="neon" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff3d8b"/>'
            '<stop offset="0.55" stop-color="#9a3bff"/><stop offset="1" stop-color="#23c8ff"/></linearGradient>')
COROA = (66, 66, 668, 652)  # caixa do desenho: x, y, largura, altura


def coroa():
    """Símbolo do canal: a coroa do império sobre um controle de videogame, com um circuito no meio."""
    g = _poligono([(232, 366), (192, 190), (306, 268), (400, 124), (494, 268), (608, 190), (568, 366)], "url(#ouro)")
    g += _poligono([(400, 366), (400, 124), (494, 268), (608, 190), (568, 366)], "#8a3d00", 'fill-opacity="0.16"')
    for x, y, r, c in ((192, 180, 32, "#ff3d8b"), (400, 112, 37, "#23c8ff"), (608, 180, 32, "#9a3bff")):
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff"/><circle cx="{x}" cy="{y}" r="{r - 9}" fill="{c}"/>'
    g += ('<path d="M250 388 H550 C640 388 690 446 712 556 C730 646 700 700 648 700 C600 700 572 640 540 606 H260 '
          'C228 640 200 700 152 700 C100 700 70 646 88 556 C110 446 160 388 250 388 Z" fill="url(#neon)" stroke="#ffffff" stroke-width="13" stroke-linejoin="round"/>')
    g += '<path d="M222 446 H270 V482 H306 V530 H270 V566 H222 V530 H186 V482 H222 Z" fill="#ffffff"/>'
    for x, y, c in ((552, 456, "#ffd23f"), (552, 556, "#ffffff"), (502, 506, "#ffffff"), (602, 506, "#ffffff")):
        g += f'<circle cx="{x}" cy="{y}" r="24" fill="{c}"/>'
    g += '<path d="M362 456 V500 L400 534 L438 500 V456" fill="none" stroke="#ffffff" stroke-width="10" stroke-linejoin="round"/>'
    for x, y, r, c in ((362, 452, 13, "#ffffff"), (438, 452, 13, "#ffffff"), (400, 546, 16, "#ffd23f")):
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
    return g


def svg(corpo, x, y, larg, alt):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {larg} {alt}" width="{larg}" height="{alt}">'
            f"<defs>{DEGRADES}</defs>{corpo}</svg>")
