import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.core.config import carregar
from src.core.contexto import Contexto
from src.core.db import Banco

FATOS = [
    {"id": "F1", "texto": "Em 2023, a receita foi de R$ 36,8 bilhões.", "valores": [36.8e9, 2023], "fonte": "CVM", "url": "https://x/1", "acusacao": False},
    {"id": "F2", "texto": "Em 2024, a receita foi de R$ 38,0 bilhões.", "valores": [38.0e9, 2024], "fonte": "CVM", "url": "https://x/2", "acusacao": False},
]
VIS = {"tipo": "barras", "titulo": "Receita", "texto": "", "unidade": "R$ bilhões", "rotulos": ["2023", "2024"],
       "series": [{"nome": "Receita", "valores": [36.8, 38.0]}], "eventos": [], "fatos": ["F1", "F2"], "broll": "", "acao": "", "icones": [], "trecho": ""}


@pytest.fixture
def ctx(tmp_path):
    return Contexto(cfg=carregar(), db=Banco(":memory:"), video_id="t", raiz=tmp_path)


@pytest.fixture
def dossie():
    return {"fatos": copy.deepcopy(FATOS)}


@pytest.fixture
def roteiro():
    bloco = lambda n: {"parte": {1: "comeco", 3: "fim"}.get(n, "meio"), "titulo": f"Parte {n}", "mini_gancho": "E aí veio a conta.",
                       "narracao": "Em 2024 a receita chegou a R$ 38 bilhões. E aí veio a conta.",
                       "fatos": ["F2"], "visuais": [copy.deepcopy(VIS)]}
    short = {"titulo": "A conta", "gancho": "Olhe este número.", "narracao": "A receita foi de R$ 38 bilhões em 2024.", "comentario": "Você esperava esse número?",
             "fatos": ["F2"], "visuais": [copy.deepcopy(VIS)]}
    return {"historia": {"assunto": "A receita que cresceu", "termos": ["receita"], "pergunta": "A receita bastou?", "resposta": "Não."},
            "tese": "Crescer não bastou.", "gancho": "R$ 38 bilhões não bastaram.", "cta": "Qual empresa vem agora?",
            "blocos": [bloco(1), bloco(2), bloco(3)], "shorts": [copy.deepcopy(short) for _ in range(3)]}