"""Grava o sistema da demonstração rodando no navegador. Uso: python gravar.py <pasta de destino>

O relógio da página é controlado, então cada quadro sai no instante certo mesmo em máquina lenta. Nada é encenado:
os lotes são gerados pelas sementes do teste e o conferidor é o arquivo que a IA escreveu."""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI, QPS = Path(__file__).parent, 15
INICIO = 1798200000   # hora fixa para a página, em segundos
TELA = {"width": 1600, "height": 900}
ESTILO = """<style>body{margin:0;background:#0f141a;color:#dfe6ee;font:22px/1.55 Consolas,'DejaVu Sans Mono',monospace}
.barra{padding:18px 34px;background:#1b222b;color:#9fb0c3;font-size:20px;position:fixed;top:0;left:0;right:0}
pre{margin:0;padding:84px 34px 60px;white-space:pre-wrap}.n{color:#4c5a6b;display:inline-block;width:62px}
.k{color:#ff9d6c}.s{color:#9ad08b}.c{color:#7d8b9b}.d{color:#7cb7ff}
.l{display:flex;gap:26px;padding:15px 34px;font:24px/1.45 'Segoe UI','Open Sans',sans-serif;border-bottom:1px solid #1e2630}.h{color:#7cb7ff;font-family:Consolas,monospace;flex:none}
.e{color:#ff8f7a;font-weight:600;flex:none;width:190px}.o{color:#6fd1a5;font-weight:600;flex:none;width:190px}</style>"""


def lote(pasta, semente, sujo):
    d = pasta / f"lote{semente}"
    gab = pasta / f"gab{semente}.json"
    for cmd in ([AQUI / "gerar.py", semente, d, gab], [AQUI / "sujar.py", semente, d, gab])[:2 if sujo else 1]:
        subprocess.run([sys.executable, *map(str, cmd)], check=True, capture_output=True)
    return [str(d / f"{n}.csv") for n in ("notas", "pedidos", "contratos")]


def pintar(cod):
    saida = []
    for n, l in enumerate(cod.splitlines(), 1):
        l = html.escape(l, quote=False)
        l = re.sub(r"(&quot;.*?&quot;|\"[^\"]*\"|'[^']*')|(#.*$)|\b(def|class|return|if|else|elif|for|in|not|and|or|import|from|None|True|False|continue|while|lambda)\b",
                   lambda m: f'<span class="{"s" if m[1] else "c" if m[2] else "k"}">{m[0]}</span>', l)
        saida.append(f'<span class="n">{n}</span>{l}')
    return "\n".join(saida)


class Gravador:
    def __init__(self, nav, destino):
        self.nav, self.destino = nav, destino

    def abrir(self, url=None, corpo=None):
        self.p = self.nav.new_page(viewport=TELA, device_scale_factor=1.5)
        self.p.clock.install(time=INICIO)
        if url:
            self.p.goto(url)
        else:
            self.p.set_content(ESTILO + corpo)
        self.p.clock.pause_at(INICIO + 3600)  # daqui em diante o tempo só anda quadro a quadro

    def foto(self, nome):
        self.p.screenshot(path=str(self.destino / nome), type="jpeg", quality=88)

    def filme(self, nome, segundos, passo=None):
        pasta = self.destino / nome
        pasta.mkdir(parents=True, exist_ok=True)
        for q in range(int(segundos * QPS)):
            if passo:
                passo(q / QPS)
            self.p.clock.run_for(round(1000 / QPS))
            self.foto(f"{nome}/{q:04d}.jpg")

    def rolar(self, total, ini=0.0, dur=6.0):
        """Rolagem suave até `total` pixels."""
        def passo(t):
            x = min(1, max(0, (t - ini) / dur))
            self.p.evaluate("y => window.scrollTo(0, y)", total * x * x * (3 - 2 * x))
        return passo


def carregar(g, versao, arquivos):
    g.abrir((AQUI / versao).resolve().as_uri())
    g.p.set_input_files("#arquivos", arquivos)
    g.p.wait_for_selector("#conferir:enabled")  # a página proíbe eval
    g.p.clock.run_for(400)


def main(destino):
    destino.mkdir(parents=True, exist_ok=True)
    diario = json.loads((AQUI / "diario.json").read_text(encoding="utf-8"))
    corte = next(i for i, x in enumerate(diario) if x["o_que"].startswith("A pessoa rodou"))  # segundo pedido
    linhas = lambda itens: '<div style="height:62px"></div>' + "".join(
        f'<div class="l"><span class="h">{x["hora"]}</span><span class="{"e" if x["deu_errado"] else "o"}">{"deu errado" if x["deu_errado"] else "certo"}</span><span>{html.escape(x["o_que"])}</span></div>' for x in itens) + '<div style="height:80px"></div>'
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        tmp = Path(tmp)
        limpo, sujo, novo = lote(tmp, 2026, False), lote(tmp, 3055, True), lote(tmp, 4410, True)
        nav = next(n for c in ("msedge", "chrome", None) if (n := _abrir(pw, c)))
        g = Gravador(nav, destino)
        g.abrir((AQUI / "conferidor.html").resolve().as_uri())
        g.foto("vazio.jpg")
        for nome, versao, arqs in (("limpo", "conferidor-v1.html", limpo), ("sujo", "conferidor-v1.html", sujo), ("consertado", "conferidor.html", novo)):
            carregar(g, versao, arqs)
            g.foto(f"{nome}-pronto.jpg")
            g.p.click("#conferir")
            g.filme(f"{nome}-rodando", 8)
            g.p.clock.run_for(3000)
            g.p.wait_for_selector(".linha")
            g.foto(f"{nome}-resultado.jpg")
            g.filme(f"{nome}-tabela", 7, g.rolar(900, .6, 5.5))
            g.p.evaluate("window.scrollTo(0, 0)")
            g.p.click(".linha")
            g.p.clock.run_for(600)
            g.p.evaluate("document.querySelector('.linha').scrollIntoView({block: 'start'}); window.scrollBy(0, -90)")
            g.p.clock.run_for(300)
            g.foto(f"{nome}-prova.jpg")
            if g.p.query_selector("#olhar"):
                g.p.evaluate("document.querySelector('#olhar').scrollIntoView({block: 'start'}); window.scrollBy(0, -40)")
                g.p.clock.run_for(300)
                g.foto(f"{nome}-olhar.jpg")
        cod = (AQUI / "conferidor.py").read_text(encoding="utf-8")
        g.abrir(corpo=f'<div class="barra">conferidor.py, escrito pela IA</div><pre>{pintar(cod)}</pre>')
        g.filme("codigo", 12, g.rolar(5200, .3, 11.5))
        for nome, itens in (("diario1", diario[:corte]), ("diario2", diario[corte:])):
            g.abrir(corpo=f'<div class="barra">Diário da construção, com a hora do relógio</div>{linhas(itens)}')
            alt = g.p.evaluate("document.body.scrollHeight - 900")
            g.filme(nome, 9, g.rolar(max(0, alt), .8, 7.5))
        cab, *dados = Path(limpo[0]).read_text(encoding="utf-8").splitlines()
        g.abrir(corpo=f'<div class="barra">notas.csv: mil notas fictícias, como a IA recebeu</div><pre>{html.escape(cab)}\n' + "\n".join(map(html.escape, dados[:400])) + "</pre>")
        g.filme("planilha", 8, g.rolar(6000, .2, 7.6))
        nav.close()


def _abrir(pw, canal):
    try:
        return pw.chromium.launch(channel=canal, headless=True) if canal else pw.chromium.launch(headless=True)
    except Exception:
        return None


if __name__ == "__main__":
    main(Path(sys.argv[1]))
