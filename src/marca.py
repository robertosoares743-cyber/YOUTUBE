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


DEGRADES = _degrade("ouro", ["#ffe27a", "#ffb52e", "#f58a07"]) + _degrade("ouro2", ["#ffcf4d", "#ee8a05"])
COROA = (142, 212, 740, 618)  # caixa do desenho: x, y, largura, altura


def coroa():
    """Símbolo do canal: coroa cujas pontas sobem como um gráfico."""
    esq, v1, meio, v2, dir_ = (192, 482), (364, 600), (512, 382), (660, 530), (832, 262)
    base = 716
    g = _poligono([(236, base), esq, v1, meio, v2, dir_, (788, base)], "url(#ouro)")
    g += _poligono([(236, base), esq, v1, (364, base)], "#ffffff", 'fill-opacity="0.16"')
    g += _poligono([v1, meio, (512, base), (364, base)], "#8a3d00", 'fill-opacity="0.12"')
    g += _poligono([meio, v2, (660, base), (512, base)], "#ffffff", 'fill-opacity="0.16"')
    g += _poligono([v2, dir_, (788, base), (660, base)], "#8a3d00", 'fill-opacity="0.16"')
    g += '<rect x="236" y="744" width="552" height="86" rx="22" fill="url(#ouro2)"/>'
    for x, c in ((364, "#ff4d6d"), (512, "#0fae9d"), (660, "#7a4dff")):
        g += _poligono([(x, 758), (x + 29, 787), (x, 816), (x - 29, 787)], c)
    for (x, y), c in ((esq, "#ff4d6d"), (meio, "#0fae9d"), (dir_, "#7a4dff")):
        g += f'<circle cx="{x}" cy="{y}" r="50" fill="url(#ouro)"/><circle cx="{x}" cy="{y}" r="30" fill="{c}"/>'
    return g


def svg(corpo, x, y, larg, alt):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {larg} {alt}" width="{larg}" height="{alt}">'
            f"<defs>{DEGRADES}</defs>{corpo}</svg>")
