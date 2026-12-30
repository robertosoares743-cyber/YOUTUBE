"""Cena em 3D de verdade, desenhada pelo canal (INTRO_3D.md, 30/12/2026): three.js no Chromium que já grava as páginas, quadro a quadro.

No roteiro: {"tipo": "3d", "broll": "3d:janela_aviao", "acao": "furo", "texto": "Furada?"}: "broll" é o objeto (assets/tres/objetos/*.js), "acao" é o plano
dele, e "titulo" e "texto" são as poucas palavras grandes na tela, como na foto.
Cada quadro soma 8 passadas (sombra macia, foco e borrão de movimento), técnica trazida do motor 3D da sessão do TikTok.
A biblioteca é nossa, e o three.js é MIT (assets/tres/LICENSE-three.txt). Objeto novo entra na pasta e serve a todo vídeo.
"""
import base64
import mimetypes
import re
import subprocess

from .core.config import RAIZ
from .core.erros import ErroModulo
from .core.ff import ferramenta, COR, MARCA_COR

PASTA = RAIZ / "assets" / "tres"
SITE = "http://tres.local/"
# a placa de vídeo desenha em segundos; sem ela, o próprio Chromium desenha pelo processador, mais devagar
MODOS = (["--use-angle=d3d11", "--ignore-gpu-blocklist"], ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])


def objetos():
    """{objeto: [planos]}, lido dos arquivos: a trava confere o roteiro sem abrir o navegador."""
    saida = {}
    for arq in sorted((PASTA / "objetos").glob("*.js")):
        _, _, planos = arq.read_text(encoding="utf-8").partition("planos: {")
        saida[arq.stem] = re.findall(r"^    (\w+)\(t, d\)", planos, re.M)
    return saida


def _servir(rota):
    arq = (PASTA / rota.request.url.removeprefix(SITE).split("?")[0]).resolve()
    if PASTA.resolve() not in arq.parents or not arq.is_file():
        return rota.fulfill(status=404)
    return rota.fulfill(status=200, body=arq.read_bytes(), content_type="text/javascript" if arq.suffix == ".js" else mimetypes.guess_type(arq.name)[0] or "text/plain")


def gravar(objeto, plano, tam, quadros, fps, destino, cores, passo=1):
    """Grava `quadros` imagens do plano em `destino` (mp4). `cores`: a paleta do vídeo. `passo` maior que 1 só para a prévia."""
    from playwright.sync_api import Error, sync_playwright
    pedido = {"objeto": objeto, "plano": plano, "w": tam[0], "h": tam[1], "dur": quadros / fps, "fps": fps, **cores}
    with sync_playwright() as p:
        erro = None
        for modo in MODOS:
            nav = p.chromium.launch(args=modo)
            try:
                pag = nav.new_page(viewport={"width": tam[0], "height": tam[1]})
                pag.route(SITE + "**", _servir)
                pag.goto(SITE + "palco.html")
                pag.wait_for_function("window.pronto", timeout=20000)
                pag.evaluate("p => preparar(p)", pedido)
                cmd = [ferramenta("ffmpeg"), "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(fps), "-i", "-",
                       "-vf", COR, *MARCA_COR, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-threads", "2", str(destino)]
                ff = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
                for n in range(0, quadros, passo):
                    ff.stdin.write(base64.b64decode(pag.evaluate("t => quadro(t)", n / fps)))
                ff.stdin.close()
                falha = ff.stderr.read().decode("utf-8", "replace")
                if ff.wait():
                    raise ErroModulo(f"FFmpeg falhou no 3D {objeto}/{plano}: {falha[-300:]}")
                return str(destino)
            except Error as e:
                erro = str(e).splitlines()[0]
            finally:
                nav.close()
    raise ErroModulo(f"o 3D {objeto}/{plano} não desenhou: {erro}")
