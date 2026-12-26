"""Gera as planilhas fictícias da confeitaria. Uso: python gerar.py <pasta> [semente]

O problema plantado: o bolo de pote é o campeão de vendas, mas no aplicativo a taxa come a margem e cada um sai no prejuízo."""
import csv
import random
import sys
from pathlib import Path

# produto: (preço, custo, peso nas vendas)
PRODUTOS = {"Bolo de pote": (12.0, 9.4, 40), "Brigadeiro": (4.5, 1.6, 22), "Fatia de torta": (16.0, 7.2, 14), "Coxinha": (8.0, 3.1, 12),
            "Café": (6.0, 1.2, 8), "Bolo inteiro": (95.0, 48.0, 2), "Pão de mel": (9.0, 3.8, 6)}
CANAIS = {"Balcão": (0.0, 46), "WhatsApp": (0.0, 20), "Aplicativo": (0.27, 34)}   # taxa, peso


def gerar(pasta, semente=11, linhas=1200):
    r, pasta = random.Random(semente), Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    vendas = []
    for _ in range(linhas):
        dia, h = r.randint(1, 30), r.choices(range(8, 20), [3, 4, 5, 6, 7, 6, 6, 8, 9, 8, 5, 3])[0]
        p = r.choices(list(PRODUTOS), [x[2] for x in PRODUTOS.values()])[0]
        # no aplicativo sai ainda mais bolo de pote
        canais = [46, 14, 58] if p == "Bolo de pote" else [x[1] for x in CANAIS.values()]
        c = "Balcão" if p == "Café" else r.choices(list(CANAIS), canais)[0]
        q = 1 if p == "Bolo inteiro" else r.choices([1, 2, 3, 4, 6], [50, 25, 12, 8, 5])[0]
        vendas.append((dia, h, r.randint(0, 59), p, c, q, PRODUTOS[p][0]))
    vendas.sort()
    with open(pasta / "vendas.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["data", "hora", "produto", "canal", "quantidade", "preco"])
        w.writerows([f"{d:02}/11/2026", f"{h:02}:{m:02}", p, c, q, f"{x:.2f}".replace(".", ",")] for d, h, m, p, c, q, x in vendas)
    with open(pasta / "custos.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["item", "tipo", "valor"])
        w.writerows([p, "custo por unidade", f"{x[1]:.2f}".replace(".", ",")] for p, x in PRODUTOS.items())
        w.writerows([c, "taxa sobre a venda", f"{t * 100:.0f}%"] for c, (t, _) in CANAIS.items())
    return vendas


def gabarito(vendas):
    lucro = {}
    for _, _, _, p, c, q, x in vendas:
        a = lucro.setdefault((p, c), [0, 0.0, 0.0])
        a[0] += q
        a[1] += q * x
        a[2] += q * (x * (1 - CANAIS[c][0]) - PRODUTOS[p][1])
    return lucro


if __name__ == "__main__":
    v = gerar(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 11)
    g = gabarito(v)
    for k, (q, r_, l) in sorted(g.items(), key=lambda x: x[1][2]):
        print(f"{k[0]:16} {k[1]:11} {q:5} un  R$ {r_:9.2f}  lucro R$ {l:9.2f}")
    print("total", len(v), "vendas", round(sum(a[1] for a in g.values()), 2), "lucro", round(sum(a[2] for a in g.values()), 2))
