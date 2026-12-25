"""Janela para guardar as chaves no .env sem mostrá-las na tela."""
from .config import RAIZ

CHAVES = {"YOUTUBE_API_KEY": "YouTube (chave de leitura)", "ANTHROPIC_API_KEY": "Claude (começa com sk-ant-)",
          "GOOGLE_TTS_API_KEY": "Voz do Google (opcional)", "PEXELS_API_KEY": "Pexels (opcional)"}


def valida(nome, v):
    return len(v) >= 20 and not any(c.isspace() for c in v) and (nome != "ANTHROPIC_API_KEY" or v.startswith("sk-ant-"))


def gravar(arq, novas):
    """Troca só as linhas das chaves informadas e preserva o resto do arquivo."""
    modelo = arq if arq.exists() else arq.with_name(".env.example")
    linhas, faltam = modelo.read_text(encoding="utf-8-sig").splitlines(), dict(novas)
    for n, l in enumerate(linhas):
        nome = l.split("=", 1)[0].strip()
        if nome in faltam:
            linhas[n] = f"{nome}={faltam.pop(nome)}"
    linhas += [f"{k}={v}" for k, v in faltam.items()]
    arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def preenchidas(arq):
    if not arq.exists():
        return set()
    pares = [l.split("=", 1) for l in arq.read_text(encoding="utf-8-sig").splitlines() if "=" in l]
    return {n.strip() for n, v in pares if v.strip()}


def janela(arq=RAIZ / ".env"):
    import tkinter as tk
    from tkinter import ttk
    raiz = tk.Tk()
    raiz.title("Império em Jogo: chaves")
    raiz.resizable(False, False)
    q = ttk.Frame(raiz, padding=20)
    q.grid()
    ttk.Label(q, text="Cole as chaves e clique em Guardar", font=("Segoe UI", 14, "bold")).grid(columnspan=3, sticky="w")
    ttk.Label(q, text="Elas ficam só no arquivo .env deste computador. Deixe em branco o que ainda não tiver.",
              font=("Segoe UI", 10)).grid(columnspan=3, sticky="w", pady=(2, 14))
    campos, prontas = {}, preenchidas(arq)
    for n, (nome, rotulo) in enumerate(CHAVES.items(), 2):
        ttk.Label(q, text=rotulo, font=("Segoe UI", 10)).grid(row=n, column=0, sticky="w", pady=6)
        campo = ttk.Entry(q, width=52, show="•", font=("Segoe UI", 10))
        campo.grid(row=n, column=1, padx=10)
        estado = ttk.Label(q, text="já guardada" if nome in prontas else "falta", width=20, font=("Segoe UI", 10))
        estado.grid(row=n, column=2, sticky="w")
        campos[nome] = (campo, estado)

    def guardar(*_):
        for nome, (campo, estado) in campos.items():
            v = campo.get().strip().strip("\"'")
            if not v:
                continue
            if valida(nome, v):
                gravar(arq, {nome: v})
                campo.delete(0, "end")
                estado.config(text="guardada", foreground="#1a7f37")
            else:
                estado.config(text="chave inválida", foreground="#c62828")

    botoes = ttk.Frame(q)
    botoes.grid(row=9, column=1, columnspan=2, sticky="e", pady=(16, 0))
    ttk.Button(botoes, text="Guardar", command=guardar).grid(row=0, column=0, padx=6)
    ttk.Button(botoes, text="Fechar", command=raiz.destroy).grid(row=0, column=1)
    raiz.bind("<Return>", guardar)
    raiz.attributes("-topmost", True)
    raiz.after(300, lambda: (raiz.lift(), campos["YOUTUBE_API_KEY"][0].focus_force()))
    return raiz, campos, guardar