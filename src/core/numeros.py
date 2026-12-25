"""Leitura de números em português, usada para ligar cada número do roteiro a uma fonte."""
import re

MULT = {"mil": 1e3, "milhão": 1e6, "milhões": 1e6, "bilhão": 1e9, "bilhões": 1e9,
        "trilhão": 1e12, "trilhões": 1e12}
PADRAO = re.compile(
    r"(R\$|US\$)?\s*(?<![\w,.])(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)"
    r"(?:\s*(mil|milhão|milhões|bilhão|bilhões|trilhão|trilhões)\b)?\s*(%|por cento)?",
    re.IGNORECASE)


def extrair(texto):
    saida = []
    for m in PADRAO.finditer(texto):
        moeda, bruto, mult, pct = m.groups()
        casas = len(bruto.split(",")[1]) if "," in bruto else 0
        fator = MULT.get((mult or "").lower(), 1)
        saida.append({"texto": m.group(0).strip(),
                      "valor": float(bruto.replace(".", "").replace(",", ".")) * fator,
                      "precisao": 0.5 * 10 ** -casas * fator,
                      "marcado": bool(moeda or mult or pct)})
    return saida


def em_portugues(texto):
    """Números escritos à inglesa ("$1,234.5 million") na forma que `extrair` lê; o resto do texto não importa."""
    t = re.sub(r"(?<!R)(?<!US)\$\s?", "US$ ", texto)
    t = re.sub(r"\d[\d.,]*\d|\d", lambda m: m[0].translate(str.maketrans(",.", ".,")), t)
    for en, pt in (("thousand", "mil"), ("million", "milhões"), ("billion", "bilhões"), ("trillion", "trilhões"), ("percent", "%")):
        t = re.sub(rf"\b{en}\b", pt, t, flags=re.I)
    return t


def casa(numero, referencias):
    """Aceita arredondamento só até a precisão com que o número foi escrito."""
    return any(abs(numero["valor"] - r["valor"]) <= max(numero["precisao"], 1e-9) * 1.001
               for r in referencias)


def dispensado(numero):
    """Contagens pequenas sem unidade ("3 motivos") não precisam de fonte."""
    return not numero["marcado"] and numero["valor"] <= 12 and numero["valor"] == int(numero["valor"])


def reais(v):
    sinal = "-" if v < 0 else ""
    v = abs(v)
    for fator, nome in ((1e9, "bilhões"), (1e6, "milhões"), (1e3, "mil")):
        if v >= fator:
            n = v / fator
            if round(n, 1) < 2 and nome != "mil":
                nome = nome.replace("ões", "ão")
            return f"{sinal}R$ {n:.1f} {nome}".replace(".", ",")
    return f"{sinal}R$ {v:.0f}"