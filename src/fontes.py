"""Fontes instaladas no sistema, iguais no desenho e nas legendas."""
from pathlib import Path

from .core.erros import ErroModulo

OPCOES = [("Segoe UI", "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"),
          ("Open Sans", "/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf", "/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"),
          ("DejaVu Sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
_achada = next((o for o in OPCOES if all(Path(p).exists() for p in o[1:])), None)
FAMILIA = _achada[0] if _achada else ""


IMPACTO = str(Path(__file__).parent / "letras" / "Anton-Regular.ttf")  # capa, números e chamadas


def arquivo(negrito):
    if negrito == "impacto":
        return IMPACTO
    if not _achada:
        raise ErroModulo("nenhuma fonte encontrada: no Linux, instale o pacote fonts-open-sans")
    return _achada[2 if negrito else 1]
