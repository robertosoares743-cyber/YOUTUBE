import json
import logging
from dataclasses import dataclass, field
from pathlib import Path

from .config import RAIZ


@dataclass
class Contexto:
    cfg: dict
    db: object
    video_id: str
    dry_run: bool = True
    raiz: Path = RAIZ
    avisos: list = field(default_factory=list)
    conta: str | None = None  # outro canal, com login em secrets/<conta>/ e marca em config.yaml

    @property
    def pasta(self):
        p = self.raiz / "output" / self.video_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    def log(self, agente):
        pasta = self.raiz / "logs"
        pasta.mkdir(exist_ok=True)
        lg = logging.getLogger(f"imperio.{agente}")
        if not lg.handlers:
            h = logging.FileHandler(pasta / f"{agente}.log", encoding="utf-8")
            h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
            lg.addHandler(h)
            lg.setLevel(logging.INFO)
            lg.propagate = False
        return lg

    def aviso(self, texto):
        if texto not in self.avisos:
            self.avisos.append(texto)

    def salvar(self, nome, dados):
        (self.pasta / f"{nome}.json").write_text(
            json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")

    def ler(self, nome):
        p = self.pasta / f"{nome}.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None