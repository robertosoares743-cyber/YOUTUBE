"""Leitura de números em português, usada para ligar cada número do roteiro a uma fonte."""
import re

MULT = {"mil": 1e3, "milhão": 1e6, "milhões": 1e6, "bilhão": 1e9, "bilhões": 1e9,
        "trilhão": 1e12, "trilhões": 1e12}
PADRAO = re.compile(
    r"(R\$|US\$)?\s*(?<![\w,.])(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)"
    r"(?:(\s+e\s+meio)?\s*(mil|milhão|milhões|bilhão|bilhões|trilhão|trilhões)\b(\s+e\s+meio\b)?)?\s*(%|por cento)?",
    re.IGNORECASE)
# contagem pequena seguida disto é dado, não jeito de falar: "7 anos" e "3 mortos" precisam de fonte, "3 motivos" não
UNIDADE = re.compile(r"\s*(?:anos?|dias?|horas?|minutos?|metros?|quil[ôo]metros?|km|kg|quilos?|toneladas?|graus|pessoas?|mortos?|corpos?|v[íi]timas?|vezes)\b", re.I)
_ATE12 = {p: n for n, p in enumerate("zero um dois três quatro cinco seis sete oito nove dez onze doze".split())} | {"uma": 1, "duas": 2}
_GRANDES = {p: n for n, p in enumerate("treze quatorze quinze dezesseis dezessete dezoito dezenove".split(), 13)} | {"catorze": 14, "cem": 100, "cento": 100} | {
    p: 10 * n for n, p in enumerate("vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split(), 2)} | {
    p + f: 100 * n for n, p in enumerate("duzent trezent quatrocent quinhent seiscent setecent oitocent novecent".split(), 2) for f in ("os", "as")}
_NOME = "|".join(sorted([*_ATE12, *_GRANDES, *MULT], key=len, reverse=True))
_DEPOIS = "|".join(f"(?<={m})" for m in MULT)  # "e meio" depois da escala: "um milhão e meio"
_MULT, _SEM = "|".join(MULT), "|".join(sorted([*_ATE12, *_GRANDES], key=len, reverse=True))  # e antes dela: "três e meio bilhões"
EXTENSO = re.compile(rf"(?<![\w-])(?:(?<!\d e )meio\s+(?:{_MULT})|(?:{_SEM})(?:\s+(?:e\s+)?(?:{_SEM}))*\s+e\s+meio\s+(?:{_MULT})|(?:{_NOME})(?:\s+(?:e\s+)?(?:{_NOME}))*(?:(?:{_DEPOIS})\s+e\s+meio)?)(?![\w-])", re.I)
_PCT = re.compile(rf"((?:\d|(?<![\w-])(?:{_NOME}|meio))\s+)por cento\b", re.I)  # "sessenta por cento": o "cento" é da porcentagem, não é 100
# proporção: a faixa de porcentagem que a sustenta, ou None quando só vale o que o fato declara em "expressoes" ou escreve
PROPORCAO = re.compile(r"\b(?:metade|dobro|triplo|um ter[çc]o)\b|(?<![\w/,.])\d+/\d+(?![\w/])|(?<![\w,.])\d+x\b", re.I)
_FAIXA = {"metade": (45, 55), "um terço": (30, 36), "um terco": (30, 36)}


def extrair(texto):
    saida = []
    for m in PADRAO.finditer(texto):
        moeda, bruto, antes, mult, depois, pct = m.groups()
        meio = antes or depois
        casas = len(bruto.split(",")[1]) if "," in bruto else 0
        fator = MULT.get((mult or "").lower(), 1)
        saida.append({"texto": m.group(0).strip(),
                      "valor": float(bruto.replace(".", "").replace(",", ".")) * fator + (fator / 2 if meio else 0),
                      "precisao": 0.5 * 10 ** -(casas or bool(meio)) * fator,  # "1 milhão e meio" é tão exato quanto "1,5 milhão"
                      "marcado": bool(moeda or mult or pct),
                      "medida": bool(UNIDADE.match(texto, m.end()))})
    return saida


def _valor(expressao):
    """"duzentos e trinta mil" -> 230000; "um milhão e meio" -> 1500000. Basta para comparar com o valor do fato."""
    total = parte = escala = 0
    for p in re.findall(r"\w+", expressao.lower()):
        if p in MULT:
            total, parte, escala = total + (parte or 1) * MULT[p], 0, MULT[p]
        elif p == "meio":
            total, parte = (total + escala / 2, parte) if escala else (total, parte + .5)
        else:
            parte += _ATE12.get(p, 0) or _GRANDES.get(p, 0)
    return total + parte


def _extensos(texto):
    """Os números por extenso do texto, sem o "cento" de "por cento". Em "por cento e vinte reais" ele é mesmo 120."""
    return [m for m in EXTENSO.finditer(texto) if not (m[0].lower() == "cento" and re.search(r"\bpor\s+$", texto[:m.start()], re.I))]


def por_palavra(texto):
    """Números que `extrair` não enxerga: por extenso de treze para cima, "mil" sem algarismo antes, metade, dobro, um terço, 1/3 e 3x."""
    saida, texto = [], _PCT.sub(r"\1%", texto)
    for m in _extensos(texto):
        ps = re.findall(r"\w+", m[0].lower())
        if re.search(r"\d\s*$", texto[:m.start()]) and ps[0] in MULT or ps[0].endswith("ões") or not any(p in MULT or p in _GRANDES for p in ps):
            continue  # "34 mil" já foi lido com o algarismo; "três" e "oito" são contagem pequena, e "milhões" sozinho não é número
        saida.append({"texto": m[0], "valor": _valor(m[0]), "precisao": 0, "faixa": None})
    return saida + [{"texto": m[0], "valor": None, "precisao": 0, "faixa": _FAIXA.get(m[0].lower())} for m in PROPORCAO.finditer(texto)]


def escritos(texto):
    """Todo número do texto, inclusive o pequeno por extenso ("quatro paraquedas"): serve de referência, não de cobrança."""
    return [n["valor"] for n in extrair(texto)] + [_valor(m[0]) for m in _extensos(_PCT.sub(r"\1%", texto))]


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
    """Contagens pequenas sem unidade ("3 motivos") não precisam de fonte; com medida ("7 anos"), precisam."""
    return not numero["marcado"] and not numero.get("medida") and numero["valor"] <= 12 and numero["valor"] == int(numero["valor"])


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