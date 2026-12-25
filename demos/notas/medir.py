"""Compara o que o conferidor achou com o gabarito. Uso: python medir.py <saida.json> <gabarito.json>"""
import json
import sys

achou = {x["lancamento"]: x for x in json.load(open(sys.argv[1], encoding="utf-8"))}
certo = {x["lancamento"]: x for x in json.load(open(sys.argv[2], encoding="utf-8"))}
ok = achou.keys() & certo.keys()
print(json.dumps({"erros_no_lote": len(certo), "encontrados": len(ok), "perdidos": {k: certo[k]["tipo"] for k in certo.keys() - ok},
                  "alarmes_falsos": {k: achou[k]["motivo"][:140] for k in achou.keys() - ok}, "valor_real": round(sum(x["valor"] for x in certo.values()), 2),
                  "valor_achado_certo": round(sum(achou[k]["valor"] for k in ok), 2), "valor_exato": sum(abs(achou[k]["valor"] - certo[k]["valor"]) < .02 for k in ok)}, ensure_ascii=False, indent=1))
