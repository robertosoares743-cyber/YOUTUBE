"""Dados oficiais da CVM: cadastro de companhias abertas e balanços anuais (DFP)."""
import csv
import io
import time
import unicodedata
import zipfile
from datetime import date

import requests

from .erros import ErroModulo

BASE = "https://dados.cvm.gov.br/dados/CIA_ABERTA"
CAD = f"{BASE}/CAD/DADOS/cad_cia_aberta.csv"


def _baixar(raiz, url, validade_dias):
    pasta = raiz / "data" / "cvm"
    pasta.mkdir(parents=True, exist_ok=True)
    alvo = pasta / url.rsplit("/", 1)[1]
    if alvo.exists() and time.time() - alvo.stat().st_mtime < validade_dias * 86400:
        return alvo
    r = requests.get(url, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    alvo.write_bytes(r.content)
    return alvo


def cadastro(raiz):
    try:
        arq = _baixar(raiz, CAD, 7)
    except requests.RequestException as e:
        raise ErroModulo(f"CVM: cadastro indisponível ({type(e).__name__})") from e
    if arq is None:
        raise ErroModulo("CVM: cadastro não encontrado no endereço oficial")
    linhas = csv.DictReader(io.StringIO(arq.read_text(encoding="latin-1")), delimiter=";")
    return [{"cnpj": x["CNPJ_CIA"], "nome": x["DENOM_SOCIAL"], "fantasia": x["DENOM_COMERC"], "codigo": x["CD_CVM"]}
            for x in linhas if x["SIT"].strip().upper() == "ATIVO"]


def _simples(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().upper()


def localizar(registro, trecho):
    t = _simples(trecho)
    achados = [r for r in registro if t in _simples(r["nome"]) or t in _simples(r["fantasia"])]
    return min(achados, key=lambda r: len(r["nome"])) if achados else None


def _conta(desc, codigo):
    d = desc.lower()
    if codigo == "3.01":
        return "receita"
    if codigo.count(".") == 1 and "per" in d and ("lucro" in d or "preju" in d) and ("consolidado" in d or "líquido" in d):
        return "lucro"
    return None


def balancos(raiz, cnpj, anos=6):
    """Receita e resultado líquido consolidados por exercício, em reais."""
    serie, fontes = {}, {}
    for ano in range(date.today().year - anos, date.today().year + 1):
        url = f"{BASE}/DOC/DFP/DADOS/dfp_cia_aberta_{ano}.zip"
        try:
            arq = _baixar(raiz, url, 7 if ano >= date.today().year - 1 else 365)
        except requests.RequestException as e:
            raise ErroModulo(f"CVM: balanços de {ano} indisponíveis ({type(e).__name__})") from e
        if arq is None:
            continue
        with zipfile.ZipFile(arq) as z:
            nome = f"dfp_cia_aberta_DRE_con_{ano}.csv"
            if nome not in z.namelist():
                continue
            with z.open(nome) as f:
                for x in csv.DictReader(io.TextIOWrapper(f, "latin-1"), delimiter=";"):
                    if x["CNPJ_CIA"] != cnpj or not x["ORDEM_EXERC"].startswith("Ú"):
                        continue
                    tipo = _conta(x["DS_CONTA"], x["CD_CONTA"])
                    if not tipo:
                        continue
                    fator = 1000 if x["ESCALA_MOEDA"].strip().upper() == "MIL" else 1
                    chave, versao = (x["DT_FIM_EXERC"][:4], tipo), int(x["VERSAO"])
                    if chave not in serie or versao >= serie[chave][1]:
                        serie[chave] = (float(x["VL_CONTA"]) * fator, versao, x["DS_CONTA"])
                        fontes[x["DT_FIM_EXERC"][:4]] = url
    return [{"ano": int(a), "tipo": t, "valor": v[0], "conta": v[2], "url": fontes[a]}
            for (a, t), v in sorted(serie.items())]