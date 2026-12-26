"""Grava o painel da confeitaria funcionando. Uso: python gravar.py <pasta de destino>

As planilhas saem da semente do teste e o painel é o arquivo que a IA escreveu, sem retoque."""
import html
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
_e = importlib.util.spec_from_file_location("gravar_notas", AQUI.parent / "notas" / "gravar.py")
base = importlib.util.module_from_spec(_e)
_e.loader.exec_module(base)
SETA = """()=>{const s=document.createElement('div');s.id='seta';s.style.cssText='position:fixed;z-index:9;left:0;top:0;width:34px;height:34px;pointer-events:none';
s.innerHTML='<svg viewBox="0 0 24 24" width="34" height="34"><path d="M4 2l15 11-7 1 4 7-3 1.500-4-7-5 5z" fill="#111" stroke="#fff" stroke-width="1.500"/></svg>';document.body.append(s)}"""


def main(destino):
    destino.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        subprocess.run([sys.executable, str(AQUI / "gerar.py"), tmp], check=True, capture_output=True)
        arqs = [str(Path(tmp) / f"{n}.csv") for n in ("vendas", "custos")]
        nav = next(n for c in ("msedge", "chrome", None) if (n := base._abrir(pw, c)))
        g = base.Gravador(nav, destino)
        pedido = html.escape((AQUI / "pedido.txt").read_text(encoding="utf-8").strip())
        g.abrir(corpo=f'<div class="barra">pedido.txt: tudo o que a IA recebeu, além das duas planilhas</div><pre style="font:38px/1.6 \'Segoe UI\',sans-serif;padding:130px 90px">{pedido}</pre>')
        g.foto("pedido.jpg")
        cab, *dados = Path(arqs[0]).read_text(encoding="utf-8").splitlines()
        g.abrir(corpo=f'<div class="barra">vendas.csv: 1.200 vendas fictícias de novembro</div><pre style="font-size:26px">{html.escape(cab)}\n' + "\n".join(map(html.escape, dados[:400])) + "</pre>")
        g.filme("planilha", 7, g.rolar(6000, .2, 6.6))
        cod = (AQUI / "painel.html").read_text(encoding="utf-8")
        g.abrir(corpo=f'<div class="barra">painel.html, escrito pela IA</div><pre>{base.pintar(cod)}</pre>')
        g.filme("codigo", 8, g.rolar(6500, .2, 7.6))
        linhas = "".join(f'<div class="l"><span class="h">{x["hora"]}</span><span class="{"e" if x["deu_errado"] else "o"}">{"ajuste" if x["deu_errado"] else "certo"}</span><span>{html.escape(x["o_que"])}</span></div>'
                         for x in json.loads((AQUI / "diario.json").read_text(encoding="utf-8")))
        g.abrir(corpo=f'<div class="barra">Diário da construção, com a hora do relógio</div><div style="height:62px"></div>{linhas}<div style="height:60px"></div>')
        g.filme("diario", 8, g.rolar(max(0, g.p.evaluate("document.body.scrollHeight - 900")), .8, 6.5))
        g.abrir((AQUI / "painel.html").as_uri())
        g.foto("vazio.jpg")

        def solta(t):
            if t >= 1 and not solta.feito:
                g.p.set_input_files("#arquivos", arqs)
                g.p.wait_for_selector("#frase:not(:empty)")
                solta.feito = True
        solta.feito = False
        g.filme("abrindo", 5, solta)
        g.foto("painel.jpg")
        g.p.evaluate(SETA)
        alvos = [g.p.get_by_text(t, exact=True).first.bounding_box() for t in ("R$ 1.016,60", "R$ 1.311,20", "R$ 275,60")]
        ruim = g.p.locator("text=/279,04/").last.bounding_box()
        pontos = [(1200, 860)] + [(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2) for b in (*alvos, ruim)]
        feitos = set()

        def clica(t):
            n = min(int(t / 1.8), len(pontos) - 2)
            f = min(1, (t - n * 1.8) / .9)
            f = f * f * (3 - 2 * f)
            (a, b), (c, d) = pontos[n], pontos[n + 1]
            g.p.evaluate("([x,y])=>{const s=document.getElementById('seta');s.style.transform=`translate(${x}px,${y}px)`}", [a + (c - a) * f, b + (d - b) * f])
            if f >= 1 and n not in feitos:
                feitos.add(n)
                g.p.mouse.click(c, d)
        g.filme("clicando", 8.5, clica)
        nav.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
