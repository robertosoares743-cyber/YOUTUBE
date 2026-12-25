"""Demonstrações reais do pilar "IA na prática": cada pasta em demos/ traz sistema, medição e gravação de tela."""
import json
import subprocess
import sys

import yaml

from .config import RAIZ
from .erros import ErroModulo

PASTA = RAIZ / "demos"


def ler(nome):
    """demo.yaml: titulo, setor, pedido, telas {arquivo: o que mostra} e fatos medidos."""
    d = yaml.safe_load((PASTA / nome / "demo.yaml").read_text(encoding="utf-8"))
    return {**d, "nome": nome}


def livres(db):
    """Demonstrações que ainda não viraram vídeo; a "empresa" do vídeo é o título da demonstração."""
    usadas = {v["empresa"] for v in db.enviados()}
    todas = [ler(p.parent.name) for p in sorted(PASTA.glob("*/demo.yaml"))]
    return [d for d in todas if d["titulo"] not in usadas]


def fatos(d):
    return [{"valores": [], "fonte": "Teste do canal, com dados fictícios", "url": "", "tipo": "medido", "acusacao": False,
             "verificado": True, "metodo": "medido contra gabarito", **f} for f in d["fatos"]]


def medidos():
    """Textos dos fatos medidos no repositório: só eles dispensam página que os comprove."""
    return {f["texto"] for p in PASTA.glob("*/demo.yaml") for f in ler(p.parent.name)["fatos"]}


def gravar_telas(ctx, nome):
    """Roda o sistema da demonstração num navegador e guarda a gravação junto do vídeo."""
    destino = ctx.pasta / "telas"
    if destino.exists() and any(destino.iterdir()):
        return
    r = subprocess.run([sys.executable, str(PASTA / nome / "gravar.py"), str(destino)], capture_output=True, text=True, timeout=1200)
    if r.returncode:
        raise ErroModulo(f"a gravação da demonstração {nome} falhou: {r.stderr.strip()[-300:]}")
    ctx.salvar("telas", json.loads(json.dumps(ler(nome)["telas"])))
