"""Cena em 3D de verdade, desenhada pelo canal (INTRO_3D.md, 30/12/2026): three.js no Chromium que já grava as páginas, quadro a quadro.

No roteiro: {"tipo": "3d", "broll": "3d:janela_aviao", "acao": "furo", "texto": "Furada?"}: "broll" é o objeto (assets/tres/objetos/*.js), "acao" é o plano
dele, e "titulo" e "texto" são as poucas palavras grandes na tela, como na foto.
Cada quadro soma 16 passadas (sombra macia, foco e borrão de movimento), e as placas de texto entram uma vez só, por cima, nítidas, técnica trazida do motor 3D da sessão do TikTok.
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


def _plano(objeto, plano):
    """O trecho do arquivo que desenha um plano, ou '' se ele não existe."""
    arq = PASTA / "objetos" / f"{objeto}.js"
    planos = arq.read_text(encoding="utf-8").partition("planos: {")[2] if arq.is_file() else ""
    m = re.search(rf"^    {re.escape(plano)}\(t, d\).*?(?=^    (?://|\w+\(t, d\))|\Z)", planos, re.M | re.S)
    return m[0] if m else ""


PLACA = re.compile(r'\b(?:naTela|etiqueta)\((?:"([^"]+)"(?:,\s*"([^"#][^"]*)")?|([^",)]+))(?:,\s*`([^`]+)`)?')


def _placas(objeto, plano):
    """[(texto, fixo?)]. O texto mora no .js, e não no roteiro: sem esta leitura ele ia ao ar sem passar por trava nenhuma (o "fogão de ferro" da chaminé)."""
    return [(m[4], False) if m[4] else ((m[2] or m[1]), True) if m[1] else (m[3].strip("` "), False) for m in PLACA.finditer(_plano(objeto, plano))]


def placas(objeto, plano):
    """Textos fixos das placas do plano, na ordem do código. "?" sozinho não afirma nada."""
    return list(dict.fromkeys(t for t, fixo in _placas(objeto, plano) if fixo and re.search(r"\w", t)))


def placas_montadas(objeto, plano):
    """Placas que só existem com o vídeo rodando (contador, lista, variável): estas são conferidas a olho, no quadro."""
    return list(dict.fromkeys(t for t, fixo in _placas(objeto, plano) if not fixo))


def _servir(rota):
    arq = (PASTA / rota.request.url.removeprefix(SITE).split("?")[0]).resolve()
    if PASTA.resolve() not in arq.parents or not arq.is_file():
        return rota.fulfill(status=404)
    return rota.fulfill(status=200, body=arq.read_bytes(), content_type="text/javascript" if arq.suffix == ".js" else mimetypes.guess_type(arq.name)[0] or "text/plain")


def esbarros(caixas, tam, selo=None, titulo=None):
    """O que as placas tocam. `caixas`: [(segundo, [texto, x0, y0, x1, y1])]. `selo`: altura em que começa o selo da fonte. `titulo`: (segundo em que o título grande entra, até que altura ele vai)."""
    e = {}
    for t, (texto, x0, y0, x1, y1) in caixas:
        if x0 < 0 or x1 > tam[0] or y0 < 0 or y1 > tam[1]:
            e.setdefault(f'a placa "{texto}" sai pela borda', t)
        if selo and y1 > selo - 6:
            e.setdefault(f'a placa "{texto}" encosta no selo da fonte', t)
        if titulo and t >= titulo[0] and y0 < titulo[1]:
            e.setdefault(f'a placa "{texto}" cobre o título', t)
    return [f"{k} aos {t:.1f} s da cena" for k, t in e.items()]


def gravar(objeto, plano, tam, quadros, fps, destino, cores, passo=1, ditas=(), selo=None, titulo=None):
    """Grava `quadros` imagens do plano em `destino` (mp4). `cores`: a paleta do vídeo. `passo` maior que 1 só para a prévia, com metade das passadas.
    `ditas`: [(palavra, segundo da cena)], para a placa entrar quando a voz diz a palavra.
    `selo` e `titulo`: o que entra por cima depois; placa que encosta neles reprova a gravação."""
    from playwright.sync_api import Error, sync_playwright
    pedido = {"objeto": objeto, "plano": plano, "w": tam[0], "h": tam[1], "dur": quadros / fps, "fps": fps, "ditas": list(ditas), **({"passadas": 8} if passo > 1 else {}), **cores}
    with sync_playwright() as p:
        erro = None
        for modo in MODOS:
            nav, ff = p.chromium.launch(args=modo), None
            try:
                pag = nav.new_page(viewport={"width": tam[0], "height": tam[1]})
                pag.route(SITE + "**", _servir)
                pag.goto(SITE + "palco.html")
                pag.wait_for_function("window.pronto", timeout=20000)
                pag.evaluate("p => preparar(p)", pedido)
                cmd = [ferramenta("ffmpeg"), "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(fps), "-i", "-",
                       "-vf", COR, *MARCA_COR, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-threads", "2", str(destino)]
                ff = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
                caixas = []
                for n in range(0, quadros, passo):
                    jpg, placas_ = pag.evaluate("t => [quadro(t), placas()]", n / fps)
                    ff.stdin.write(base64.b64decode(jpg))
                    caixas += [(n / fps, c) for c in placas_]
                ff.stdin.close()
                falha = ff.stderr.read().decode("utf-8", "replace")
                if ff.wait():
                    raise ErroModulo(f"FFmpeg falhou no 3D {objeto}/{plano}: {falha[-300:]}")
                if batidas := esbarros(caixas, tam, selo, titulo):
                    raise ErroModulo(f"3D {objeto}/{plano}: " + "; ".join(batidas))
                return str(destino)
            except Error as e:
                erro = str(e).splitlines()[0]
            finally:
                if ff and ff.poll() is None:  # o desenho caiu no meio: o FFmpeg não fica esperando quadro
                    ff.kill()
                    ff.wait()
                nav.close()
    raise ErroModulo(f"o 3D {objeto}/{plano} não desenhou: {erro}")
