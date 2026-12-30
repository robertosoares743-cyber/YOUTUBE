"""Marca de cada canal: símbolos e letras desenhados aqui, sem fonte nem arte de terceiros."""
import os

_tr = lambda d: f'<path d="{d}" fill="none" stroke="COR" stroke-width="20" stroke-linejoin="round"/>'
_ch = lambda d: f'<path d="{d}" fill="COR"/>'
_P = "M10 100 V10 H43 A24 24 0 0 1 43 58 H10"
_E = "M66 10 H10 V90 H66 M10 50 H59"
LETRAS = {"I": (20, _tr("M10 0 V100")), "M": (102, _tr("M10 100 V10 L51 64 L92 10 V100")), "P": (77, _tr(_P)),
     "E": (66, _tr(_E)), "É": (66, _tr(_E) + _ch("M27 -13 L40 -36 H64 L45 -13 Z")), "R": (80, _tr(_P) + _ch("M30 60 H54 L80 100 H55 Z")),
     "O": (98, _tr("M49 10 A39 40 0 1 1 48.9 10 Z")), "J": (62, _tr("M52 0 V64 A21 26 0 0 1 10 64")),
     "G": (98, _tr("M79 25 A39 40 0 1 0 88 52 H54")), "L": (64, _tr("M10 0 V90 H64")),
     "X": (84, _ch("M0 0 H25 L42 31 L59 0 H84 L55 49 L84 100 H59 L42 68 L25 100 H0 L29 49 Z")),
     "A": (96, _ch("M0 100 L36 0 H60 L96 100 H73 L66 79 H30 L23 100 Z M37 60 H59 L48 27 Z")),
     "C": (90, _tr("M80 25 A39 40 0 1 0 80 75")),
     "S": (76, _tr("M66 27 C63 15 52 10 39 10 C23 10 12 18 12 30 C12 43 24 47 39 50 C54 53 66 58 66 71 C66 83 54 90 39 90 C25 90 14 85 10 73")), " ": (30, "")}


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
            _degrade("coroa", ["#f6d27a", "#cf9a2b"]))
# Logo aprovado pelo Matheus em 30/12/2026 ("Logo A, coroa"): coroa dourada com o play vazado, no meio de um quadro de 800
COROA_PONTOS = ((170, 269), (290, 379), (400, 179), (510, 379), (630, 269), (585, 569), (215, 569))
PLAY = ((362, 399), (362, 529), (476, 464))
COROA = (170, 179, 460, 442)  # caixa do desenho: x, y, largura, altura
NOITE = "#0b0e14"


def coroa():
    """Símbolo do canal: a coroa do império com o play vazado no meio."""
    d = "".join("M" + " L".join(f"{x} {y}" for x, y in q) + " Z " for q in (COROA_PONTOS, PLAY))
    return (f'<path d="{d}" fill="url(#coroa)" fill-rule="evenodd"/>'
            '<rect x="215" y="591" width="370" height="30" rx="8" fill="#cf9a2b"/>')


def avatar():
    """Foto do canal: o símbolo no meio do fundo escuro, com folga para o corte redondo do YouTube."""
    return svg(f'<rect width="800" height="800" fill="{NOITE}"/>' + coroa(), 0, 0, 800, 800)


_LAMPADA = ("...###...", ".#######.", ".#######.", "#########", "#########", "#########", ".#######.",
            ".#######.", "..#####..", "..ooooo..", "..ddddd..", "..ooooo..", "...ddd...")
_LUZ = ("#fffbe0", "#fff2a8", "#ffe45a", "#ffd21f", "#ffbe14", "#ffa814", "#ff8f1a", "#ff7a1a")


def lampada():
    """Símbolo do Pixel Aceso: uma lâmpada feita de pixels, mais clara no meio."""
    q, g = 56, ""
    for i, linha in enumerate(_LAMPADA):
        for j, tipo in enumerate(linha):
            if tipo != ".":
                tom = {"o": "#d9dcec", "d": "#8c90ab"}.get(tipo) or _LUZ[min(7, int(((i - 3) ** 2 + (j - 3) ** 2) ** .5 * 1.25))]
                g += f'<rect x="{148 + j * q}" y="{36 + i * q}" width="{q - 6}" height="{q - 6}" rx="9" fill="{tom}"/>'
    return g


MARCAS = {
    "imperio": {"simbolo": coroa, "caixa": COROA, "nome": ("IMPÉRIO", "#ffffff", 16), "sub": ("EM JOGO", "#ffb52e", 58),
                "fundo": ("#12062e", "#5a1f9c", "#12062e"), "longe": "#2a1160",
                "predios": ((("#2f6bff", .79), ("#12b8a6", .73), ("#ff4d6d", .67)), (("#7a4dff", .75), ("#2f6bff", .68), ("#ffb52e", .61)))},
    "pixel": {"simbolo": lampada, "caixa": (142, 30, 510, 734), "nome": ("PIXEL", "#ffffff", 16), "sub": ("ACESO", "#ffb81a", 30),
              "fundo": ("#120f1c", "#7a3410", "#120f1c"), "longe": "#3a2130",
              "predios": ((("#ff7a1a", .79), ("#f53d3d", .73), ("#ffc21a", .67)), (("#f53d3d", .75), ("#ff7a1a", .68), ("#ffe36a", .61)))}}


def atual():
    """A marca do canal em produção. Vem do ambiente para chegar também aos processos que desenham as cenas."""
    return MARCAS[os.environ.get("CANAL_MARCA") or "imperio"]


def svg(corpo, x, y, larg, alt):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {larg} {alt}" width="{larg}" height="{alt}">'
            f"<defs>{DEGRADES}</defs>{corpo}</svg>")
