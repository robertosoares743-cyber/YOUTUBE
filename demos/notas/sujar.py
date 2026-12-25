"""Suja um lote como na vida real: nome abreviado, item escrito de outro jeito, dígito trocado, data e valor em outro formato.

Uso: python sujar.py <semente> <pasta_do_lote> <gabarito.json>. Só muda a escrita das notas; o que é erro de cobrança continua o mesmo."""
import csv
import json
import random
import sys
import unicodedata
from pathlib import Path

r = random.Random(int(sys.argv[1]))
pasta, gab = Path(sys.argv[2]), {x["lancamento"]: x for x in json.load(open(sys.argv[3], encoding="utf-8"))}
with open(pasta / "notas.csv", encoding="utf-8", newline="") as f:
    cab, *linhas = csv.reader(f, delimiter=";")
C = {c: i for i, c in enumerate(cab)}
ABREV = {"Suprimentos": ["Suprim.", "SUPRIMENTOS"], "Serviços": ["Serv.", "Servicos"], "Distribuidora": ["Distr.", "Distrib."], "Comercial": ["Com.", "COML"]}
ITEM = {"Papel A4, caixa": "PAPEL A4 CX", "Toner impressora": "Toner p/ impressora", "Bobina de etiqueta": "Bobina etiqueta", "Limpeza mensal": "Serv. limpeza mensal",
        "Manutenção de ar": "Manut. ar condicionado", "Frete regional": "FRETE REG.", "Embalagem P": "Emb. P", "Embalagem G": "Emb. G", "Café, quilo": "CAFE KG",
        "Uniforme": "Uniformes", "Licença de software": "Licenca software", "Energia, gerador": "Energia gerador", "Pallet": "Palete", "Luva, par": "Luvas (par)",
        "Consultoria, hora": "Hora consultoria", "Internet, link": "Link internet"}
sem = lambda t: "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
muda = {"nome": 0, "item": 0, "digito": 0, "formato": 0}
for l in linhas:
    if r.random() < .12:
        nome, ramo = l[C["fornecedor"]].replace(" (fictícia)", "").rsplit(" ", 1)
        l[C["fornecedor"]] = r.choice([f"{sem(nome)} {r.choice(ABREV[ramo])}", f"{nome} {ramo} Ltda", f"{sem(nome)} {ramo}".upper() + " LTDA ME"]) + " (fictícia)"
        muda["nome"] += 1
    if r.random() < .08:
        l[C["item"]] = ITEM[l[C["item"]]]
        muda["item"] += 1
    if r.random() < .10:
        a, m, d = l[C["emissao"]].split("-")
        l[C["emissao"]] = f"{d}/{m}/{a}"
        l[C["valor_total"]] = f"{float(l[C['valor_total']]):,.2f}".translate(str.maketrans(",.", ".,"))
        muda["formato"] += 1
    if gab.get(l[0], {}).get("tipo") == "dobro_numero" and r.random() < .6:  # a segunda via digitada com dois números invertidos e outro pedido
        n = "".join(c for c in l[C["numero_nota"]] if c.isdigit())[:6]
        k = next((i for i in range(len(n) - 1) if n[i] != n[i + 1]), None)
        if k is not None:
            l[C["numero_nota"]] = n[:k] + n[k + 1] + n[k] + n[k + 2:]
            muda["digito"] += 1
with open(pasta / "notas.csv", "w", encoding="utf-8", newline="") as f:
    csv.writer(f, delimiter=";").writerows([cab, *linhas])
print(muda)
