import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[2]


def carregar(caminho=None):
    load_dotenv(RAIZ / ".env")
    with open(caminho or RAIZ / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def env(nome):
    return (os.environ.get(nome) or "").strip() or None


def empresas():
    with open(RAIZ / "empresas.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)["empresas"]