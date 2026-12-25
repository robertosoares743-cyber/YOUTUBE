"""Cria um lote FICTÍCIO de notas de fornecedores com erros escondidos e o gabarito deles.

Uso: python gerar.py <semente> <pasta>. O gabarito vai para um arquivo separado; quem constrói o conferidor não o recebe."""
import csv
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

ITENS = [("Papel A4, caixa", 189.9), ("Toner impressora", 412.0), ("Bobina de etiqueta", 38.5), ("Limpeza mensal", 5400.0), ("Manutenção de ar", 780.0),
         ("Frete regional", 640.0), ("Embalagem P", 1.35), ("Embalagem G", 3.9), ("Café, quilo", 46.0), ("Uniforme", 88.0), ("Licença de software", 129.0),
         ("Energia, gerador", 2150.0), ("Pallet", 54.0), ("Luva, par", 6.8), ("Consultoria, hora", 240.0), ("Internet, link", 1890.0)]
NOMES = ["Aurora", "Boreal", "Cedro", "Delta", "Estrela", "Farol", "Girassol", "Horizonte", "Ipê", "Jasmim", "Lagoa", "Mirante", "Norte", "Oliva", "Pampa",
         "Quartzo", "Rio Claro", "Serra", "Trevo", "Umbu", "Vento", "Xingu"]
RAMOS = ["Suprimentos", "Serviços", "Distribuidora", "Comercial"]


def gerar(semente, total=1000):
    r = random.Random(semente)
    forn = [f"{n} {r.choice(RAMOS)} (fictícia)" for n in NOMES]
    contratos, pedidos, notas, gab = [], [], [], []
    preco = {}
    for i, f in enumerate(forn):
        for item, base in r.sample(ITENS, 3):
            p = round(base * r.uniform(.9, 1.15), 2)
            contratos.append([f, item, "2026-01-01", p])
            preco[f, item] = [(date(2026, 1, 1), p)]
            if r.random() < .35:  # reajuste combinado: preço sobe, mas está certo
                d = date(2026, r.randint(4, 9), 1)
                contratos.append([f, item, d.isoformat(), round(p * 1.08, 2)])
                preco[f, item].append((d, round(p * 1.08, 2)))
    vigente = lambda f, i, d: [p for q, p in preco[f, i] if q <= d][-1]
    n_nota = {f: r.randint(100, 9000) for f in forn}

    def nota(ped, f, item, q, d, p=None, frete=0.0, numero=None, total_=None):
        p = p or vigente(f, item, d)
        if numero is None:
            n_nota[f] += r.randint(1, 4)
            numero = str(n_nota[f])
        t = round(q * p + frete, 2) if total_ is None else total_
        notas.append([None, numero, f, ped, item, d.isoformat(), q, p, frete, t])
        return notas[-1]

    ped, marcas = 0, []
    erros = ["dobro_numero"] * 11 + ["dobro_pedido"] * 6 + ["preco"] * 10 + ["soma"] * 8 + ["quantidade"] * 6
    r.shuffle(erros)
    alvo = total - 17  # as cobranças em dobro acrescentam 17 notas
    quando = sorted(r.sample(range(40, 700), len(erros)))
    while len(notas) < alvo + sum(m[1].startswith("dobro") for m in marcas):
        ped += 1
        f, item = r.choice(list(preco))
        d = date(2026, 1, 5) + timedelta(days=r.randint(0, 320))
        q = r.choice([1, 1, 2, 3, 5, 10, 12, 20, 40]) if dict(ITENS)[item] < 1000 else 1
        cod = f"PC-{ped:05d}"
        pedidos.append([cod, f, item, q])
        frete = round(r.uniform(25, 180), 2) if r.random() < .18 else 0.0
        if quando and ped >= quando[0]:
            quando.pop(0)
            e, p = erros.pop(), vigente(f, item, d)
            if e == "dobro_numero":  # a mesma nota lançada de novo, com o número escrito de outro jeito
                a = nota(cod, f, item, q, d, frete=frete)
                x = nota(cod, f, item, q, d + timedelta(days=r.randint(0, 25)), p=a[7], frete=frete,
                         numero=r.choice([f"NF-{a[1]}", a[1].zfill(9), f"{a[1]}-1", f"{a[1]}/2026"]))
                marcas.append((x, e, x[9]))
            elif e == "dobro_pedido":  # o mesmo pedido cobrado inteiro outra vez, com outra nota
                nota(cod, f, item, q, d, frete=frete)
                x = nota(cod, f, item, q, d + timedelta(days=r.randint(8, 45)))
                marcas.append((x, e, x[9]))
            elif e == "preco":
                a = round(p * r.uniform(1.04, 1.22), 2)
                x = nota(cod, f, item, q, d, p=a, frete=frete)
                marcas.append((x, e, round((a - p) * q, 2)))
            elif e == "soma":
                certo = round(q * p + frete, 2)
                x = nota(cod, f, item, q, d, frete=frete, total_=round(certo * r.uniform(1.03, 1.15), 2))
                marcas.append((x, e, round(x[9] - certo, 2)))
            else:
                extra = max(1, round(q * r.uniform(.1, .4)))
                x = nota(cod, f, item, q + extra, d, frete=frete)
                marcas.append((x, e, round(extra * p, 2)))
        elif q >= 10 and r.random() < .30:  # entrega parcelada: mesmo pedido, duas notas, está certo
            m = r.randint(1, q - 1)
            nota(cod, f, item, m, d, frete=frete)
            nota(cod, f, item, q - m, d + timedelta(days=r.randint(3, 20)))
        else:
            nota(cod, f, item, q, d, frete=frete)
    ordem = sorted(range(len(notas)), key=lambda k: (notas[k][5], k))
    for n, k in enumerate(ordem, 1):
        notas[k][0] = f"L{n:04d}"
    gab = [{"lancamento": x[0], "tipo": e, "valor": v} for x, e, v in marcas]
    return contratos, pedidos, [notas[k] for k in ordem], gab


def gravar(pasta, nome, cab, linhas):
    with open(pasta / nome, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter=";").writerows([cab, *linhas])


if __name__ == "__main__":
    c, p, n, g = gerar(int(sys.argv[1]))
    pasta = Path(sys.argv[2])
    pasta.mkdir(parents=True, exist_ok=True)
    gravar(pasta, "contratos.csv", ["fornecedor", "item", "vale_desde", "preco_unitario"], c)
    gravar(pasta, "pedidos.csv", ["pedido", "fornecedor", "item", "quantidade"], p)
    gravar(pasta, "notas.csv", ["lancamento", "numero_nota", "fornecedor", "pedido", "item", "emissao", "quantidade", "preco_unitario", "frete", "valor_total"], n)
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(n), "notas", len(p), "pedidos", f"R$ {sum(x[9] for x in n):,.2f}", len(g), "erros", f"R$ {sum(x['valor'] for x in g):,.2f}")
