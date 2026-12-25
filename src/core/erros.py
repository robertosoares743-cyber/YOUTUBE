class FaltaCredencial(Exception):
    """Credencial ausente: a mensagem diz exatamente o que gerar e onde colocar."""


class TetoCusto(Exception):
    """A chamada passaria do teto mensal configurado."""


class ErroModulo(Exception):
    """Um agente falhou e o ciclo deve parar, sem publicar."""


class GateReprovado(Exception):
    """O vídeo não passou nas checagens e fica em rascunho."""

    def __init__(self, motivos):
        self.motivos = list(motivos)
        super().__init__("; ".join(self.motivos))