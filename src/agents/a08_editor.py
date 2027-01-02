"""Agente 8: transforma roteiro, voz e dados em vídeo."""
import math
import os
import re
import unicodedata
import wave
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
import requests

from .. import animacao, anuncio, cena3d, cenas_proprias, direcao, fontes as letras, som
from ..core import fotos, livres, logos, oficial
from ..core.config import env
from ..core.erros import ErroModulo
from ..core.fala import por_extenso
from ..core.ff import ffmpeg
from ..variacao import PALETAS

ACORDES = {"calmo": [(220, 261.6, 329.6), (174.6, 220, 261.6), (196, 246.9, 293.7), (164.8, 207.7, 246.9)],
           "medio": [(146.8, 174.6, 220), (174.6, 220, 261.6), (130.8, 164.8, 196), (196, 233.1, 293.7)],
           "rapido": [(164.8, 196, 246.9), (196, 246.9, 293.7), (146.8, 185, 220), (220, 261.6, 329.6)]}

LONGE = 15  # cenas com foto entre uma aparição e outra da mesma imagem


def trilha(destino, ritmo, sr=24000):
    """Fundo musical sintetizado aqui: sem direitos de terceiros."""
    dur = {"calmo": 8, "medio": 6, "rapido": 4}[ritmo]
    t = np.arange(dur * sr) / sr
    env_ = np.minimum(np.minimum(t / 1.2, (dur - t) / 1.2), 1)
    partes = [env_ * sum(np.sin(2 * np.pi * f * t + i) + .35 * np.sin(4 * np.pi * f * t) for i, f in enumerate((a[0] / 2, *a)))
              for a in ACORDES[ritmo]]
    tudo = np.concatenate(partes)
    tudo = (tudo / np.abs(tudo).max() * 20000).astype(np.int16)
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(tudo.tobytes())


def tempo(s):
    ms = round(s * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def _peso(palavra):
    """Quanto a palavra demora na boca: "56%" se fala "cinquenta e seis por cento", e vírgula pede pausa."""
    return len(por_extenso(palavra)) + 1 + 3 * (palavra[-1] in ",;:")


FRACA = set("e o a os as um uma de do da dos das na no nas nos em que é por pelo pela se ele ela eles são sem ter não esse essa este esta com cada tem têm nem para pra mesmo contra mas seu sua seus só mais quem este".split())


def quebrar(texto, limite):
    """Divide a frase em linhas parecidas: nenhuma palavra sobra sozinha, e o número não se separa do que ele conta."""
    p = texto.split()
    n = len(p)
    m = [(0, 0)] + [(math.inf, 0)] * n
    for j in range(1, n + 1):
        ult = p[j - 1].lower()
        for i in range(j):
            t = " ".join(p[i:j])
            if len(t) > limite and j - i > 1:
                continue
            c = 10 + 6 * ((limite - len(t)) / limite) ** 2 + 12 * (j - i == 1 and n > 1)
            if j < n:
                c += 11 * (ult in FRACA) + 10 * (ult[-1].isdigit() or ult in ("mil", "milhão", "milhões", "bilhão", "bilhões")) - 3 * (ult[-1] in ",:;")
            if m[i][0] + c < m[j][0]:
                m[j] = (m[i][0] + c, i)
    linhas, j = [], n
    while j:
        i = m[j][1]
        linhas.append(p[i:j])
        j = i
    return linhas[::-1]


def legendas(frases, limite, destaque=""):
    """Quebra frases longas e divide o tempo pelo que se fala em cada pedaço. Com `destaque`, a palavra falada ganha essa cor."""
    itens = []
    for f in frases:
        pedacos = quebrar(f["texto"], limite) if limite <= 30 else [[]]  # só na tela em pé; a linha larga do vídeo longo enche até o limite
        for p in f["texto"].split() if limite > 30 else ():
            if pedacos[-1] and len(" ".join(pedacos[-1])) + 1 + len(p) > limite:
                pedacos.append([])
            pedacos[-1].append(p)
        t, passo = f["ini"], (f["fim"] - f["ini"]) / (sum(_peso(p) for q in pedacos for p in q) or 1)
        for q in pedacos:
            inicio = t
            for n, p in enumerate(q):
                fim = t + passo * _peso(p)
                if destaque:
                    itens.append((t, fim, " ".join(f'<font color="{destaque}">{x}</font>' if m == n else x for m, x in enumerate(q))))
                t = fim
            if not destaque:
                itens.append((inicio, t, " ".join(q)))
    return "\n".join(f"{n}\n{tempo(a)} --> {tempo(b)}\n{p}\n" for n, (a, b, p) in enumerate(itens, 1))


def creditar(nomes):
    """Junta "CVM, DFP 2020; CVM, DFP 2021" em "CVM, DFP 2020 e 2021" ou em um intervalo."""
    nomes = list(dict.fromkeys(nomes))
    anos = sorted(int(n[-4:]) for n in nomes if n.startswith("CVM, DFP "))
    outros = [n for n in nomes if not n.startswith("CVM, DFP ")]
    if anos:
        seguidos = len(anos) > 2 and anos[-1] - anos[0] == len(anos) - 1
        outros.insert(0, "CVM, DFP " + (f"{anos[0]} a {anos[-1]}" if seguidos else ", ".join(map(str, anos))))
    return "; ".join(outros)


def _termos(texto):
    """Raízes simples e números, para comparar fala e visual."""
    t = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return {p[:5] for p in re.findall(r"\d+(?:[.,]\d+)*|[a-z]{4,}", t)}


def _descricao(v):
    nums = [f"{abs(x):.1f}".removesuffix(".0").replace(".", ",") for s in v.get("series", []) for x in s["valores"]]
    return " ".join([v.get("titulo", ""), v.get("texto", ""), *v.get("rotulos", []), *v.get("eventos", []), *nums])


def casar(textos, visuais):
    """Divide as frases entre os visuais, na ordem, pondo cada um onde se fala dele."""
    falas, alvos = [_termos(t) for t in textos], [_termos(_descricao(v)) for v in visuais]
    raro = Counter(t for a in alvos for t in a)
    n, k = len(textos), len(visuais)
    media = n / k
    pontos = [[sum(1 / raro[t] for t in f & a) for f in falas] for a in alvos]
    melhor, volta = [[-math.inf] * (n + 1) for _ in range(k + 1)], [[0] * (n + 1) for _ in range(k + 1)]
    melhor[0][0] = 0.0
    for j in range(1, k + 1):
        for z in range(j, n - (k - j) + 1):
            for a in range(j - 1, z):
                p = pontos[j - 1]
                v = melhor[j - 1][a] + sum(p[a:z]) + .5 * p[a] - .25 * ((z - a - media) / media) ** 2
                if v > melhor[j][z]:
                    melhor[j][z], volta[j][z] = v, a
    cortes = [n]
    for j in range(k, 0, -1):
        cortes.append(volta[j][cortes[-1]])
    return cortes[::-1]


def entradas(frases, visuais):
    """Momento em que cada visual entra: quando a voz chega às palavras do "trecho"."""
    fala, quando = [p for p, _ in _relogio(frases)], [t for _, t in _relogio(frases)]
    pos = direcao.localizar(fala, [v.get("trecho", "") for v in visuais])
    return [None if p is None else max(frases[0]["ini"], quando[p] - .12) for p in pos]


def horas_dos_itens(v, ini, fim, relogio):
    """Segundo da cena em que a voz diz cada item; None quando ela não o diz. O item aparece na palavra que o nomeia."""
    dentro, horas, daqui = [(p, t - ini) for p, t in relogio if ini - .2 <= t < fim], [], 0
    itens = v.get("eventos") if v.get("tipo") in ("mapa", "linha_tempo") and v.get("eventos") else v.get("rotulos", [])
    for item in itens:
        alvo = {p if p.isdigit() else p[:5] for p in direcao.palavras(item) if p.isdigit() or len(p) > 3}
        k = next((k for k in range(daqui, len(dentro)) if (dentro[k][0] if dentro[k][0].isdigit() else dentro[k][0][:5]) in alvo), None)
        horas.append(None if k is None else round(max(0, dentro[k][1] - .15), 2))
        daqui = daqui if k is None else k + 1
    return horas


def _relogio(frases):
    """Cada palavra da narração com o instante em que é dita, pelo mesmo peso da legenda: número e vírgula demoram mais do que as letras deles."""
    saida = []
    for f in frases:
        ps, t = f["texto"].split(), f["ini"]
        passo = (f["fim"] - f["ini"]) / (sum(map(_peso, ps)) or 1)
        for p in ps:
            q = direcao.palavras(p)
            total, lido = sum(len(x) + 1 for x in q) or 1, 0
            for x in q:
                saida.append((x, t + passo * _peso(p) * lido / total))
                lido += len(x) + 1
            t += passo * _peso(p)
    return saida


def planejar(blocos, voz, fps):
    """Uma cena por visual, na hora exata em que se fala dele."""
    cenas, frases, relogio = [], voz["frases"], _relogio(voz["frases"])
    comeco = {}
    for f in frases:
        comeco.setdefault(f["bloco"], f["ini"])
    comeco[0] = 0.0
    for n, b in enumerate(blocos):
        minhas, vis = [f for f in frases if f["bloco"] == n], b["visuais"]
        if not minhas or not vis:
            continue
        ini, fim = comeco[n], comeco.get(n + 1, voz["duracao"])
        t = entradas(minhas, vis)
        if all(x is None for x in t):  # roteiro sem marcação: divide pelas frases
            vis = vis[:len(minhas)]
            t = [minhas[a]["ini"] for a in casar([f["texto"] for f in minhas], vis)[:-1]]
        t = [ini, *t[1:], fim]
        for k in range(1, len(t) - 1):
            if t[k] is None:
                prox = next(m for m in range(k + 1, len(t)) if t[m] is not None)
                t[k] = t[k - 1] + (t[prox] - t[k - 1]) / (prox - k + 1)
        for v, a, z in zip(vis, t, t[1:]):
            q0, q1 = round(a * fps), round(z * fps)
            if q1 > q0:
                cenas.append({"visual": {**v, "horas": horas_dos_itens(v, a, z, relogio)}, "bloco": n, "ini": q0, "quadros": q1 - q0})
    return cenas


def _efeito(nome, sr):
    """Efeitos sintetizados aqui: sem direitos de terceiros."""
    t = lambda s: np.arange(int(s * sr)) / sr
    rnd = np.random.default_rng(4)
    if nome == "vento":
        x = t(.7)
        esp = np.fft.rfft(rnd.normal(size=len(x)))
        fr = np.fft.rfftfreq(len(x), 1 / sr)
        ar = np.fft.irfft(esp * np.exp(-((np.log2(fr + 1) - 9.6) / .9) ** 2), len(x))
        return .10 * ar / np.abs(ar).max() * np.sin(np.pi * x / .7) ** 2
    if nome == "batida":
        return .64 * som.onda("impacto", sr=sr)  # só grave não saía no celular; o pico continua o de antes
    if nome == "moedas":
        x, soma = t(.9), np.zeros(int(.9 * sr))
        for k in range(5):
            i = int(k * .1 * sr)
            y = x[:len(x) - i]
            f = 2600 + 450 * (k * 7 % 5)
            soma[i:] += (np.sin(2 * np.pi * f * y) + .5 * np.sin(2 * np.pi * f * 1.48 * y)) * np.exp(-y * 22)
        return .045 * soma
    if nome == "clique":  # o número que fecha
        x = t(.12)
        return .16 * (np.sin(2 * np.pi * 1900 * x) + .6 * np.sin(2 * np.pi * 760 * x)) * np.exp(-x * 55)
    x = t(.9)  # sino
    return .07 * (np.sin(2 * np.pi * 880 * x) + .5 * np.sin(2 * np.pi * 1320 * x)) * np.exp(-x * 6)


def _som_da_cena(v, d):
    """Som só onde algo acontece na tela: impacto, dinheiro, viagem de câmera."""
    tipo, acao = v["tipo"], v["acao"]
    if tipo == "3d":
        return ("batida", .55) if acao == "reserva" else ("vento", .02)
    if acao == "quebra":
        return "batida", min(1.5, d * .4)
    if acao == "troca":
        return "vento", min(1.3, d * .35)
    if acao == "une":
        return "batida", 1.6
    if acao == "entra":
        return "moedas", .4
    if tipo == "numero":
        return ("batida" if acao == "cai" else "clique"), min(.9, d * .4)
    if tipo in ("mapa", "logo") or acao in ("cresce", "cai", "sobe"):
        return ("batida" if tipo == "logo" else "vento"), .1
    return None


def sons(destino, cenas, fps, duracao, sr=48000, folga=3.5):
    """Faixa de efeitos do vídeo longo (a do Short é som.sonorizar); nunca dois com menos de `folga` segundos entre si."""
    faixa, ultimo, usados = np.zeros(int((duracao + 2) * sr)), -folga, 0
    def soar(nome, quando):
        onda = _efeito(nome, sr)
        i = int(quando * sr)
        faixa[i:i + len(onda)] += onda[:len(faixa) - i]

    for c in cenas:
        if c["visual"]["tipo"] == "abertura":  # a vinheta tem os próprios sons
            for nome, quando in (("vento", .05), ("batida", animacao.POUSO)):
                soar(nome, c["ini"] / fps + quando)
            ultimo, usados = c["ini"] / fps + animacao.POUSO, usados + 2
            continue
        efeito = _som_da_cena(c["visual"], c["quadros"] / fps)
        if not efeito:
            continue
        quando = c["ini"] / fps + efeito[1]
        if quando - ultimo < folga or quando >= duracao:
            continue
        soar(efeito[0], quando)
        ultimo, usados = quando, usados + 1
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(faixa, -1, 1) * 32000).astype(np.int16).tobytes())
    return usados


def broll(ctx, termo, vertical, destino):
    """Vídeo do Pexels (licença gratuita), com crédito registrado."""
    chave = env("PEXELS_API_KEY")
    if not chave or not termo:
        return None
    try:
        r = requests.get("https://api.pexels.com/videos/search", timeout=30, headers={"Authorization": chave},
                         params={"query": termo, "per_page": 5, "orientation": "portrait" if vertical else "landscape"})
        r.raise_for_status()
        for v in r.json().get("videos", []):
            arqs = [a for a in v["video_files"] if a.get("height") and min(a["height"], a["width"]) >= 1080]
            if arqs:
                a = min(arqs, key=lambda x: x["width"] * x["height"])
                destino.write_bytes(requests.get(a["link"], timeout=120).content)
                return {"arquivo": destino.name, "obra": "Vídeo", "autor": v["user"]["name"], "url": v["url"], "licenca": "Pexels"}
    except requests.RequestException as e:
        ctx.log("a08_editor").warning("pexels: %s", type(e).__name__)
    return None


def adiar(voz, s, desde=0.0):
    """Empurra `s` segundos a narração que vem depois de `desde`, para caber a abertura."""
    m = lambda f: s if f["ini"] >= desde - .01 else 0
    return {**voz, "duracao": voz["duracao"] + s, "frases": [{**f, "ini": f["ini"] + m(f), "fim": f["fim"] + m(f)} for f in voz["frases"]]}


def hora_da_abertura(cenas, frases, fps, alvo):
    """A vinheta entra depois do gancho, onde uma frase e uma cena começam juntas, perto de `alvo` segundos."""
    cortes = [c["ini"] / fps for c in cenas]
    boas = [f["ini"] for f in frases if alvo * .5 <= f["ini"] <= alvo * 2.4 and min(abs(f["ini"] - x) for x in cortes) < .4]
    if not boas:
        return 0.0
    t = min(boas, key=lambda x: abs(x - alvo))
    return min(cortes, key=lambda x: abs(x - t))


def imagem_real(ctx, v, vertical, pasta, n, usadas):
    """Vídeo (com chave do Pexels) ou foto de licença livre para a cena; "broll" aceita opções separadas por "|"."""
    termos = [t.strip() for t in v["broll"].split("|") if t.strip()]
    if termos and termos[0].startswith("oficial:"):
        return oficial.buscar(ctx, termos[0].partition(":")[2])
    if termos and termos[0].startswith("livre:"):
        return livres.buscar(ctx, termos[0].partition(":")[2])
    nossas = [t.partition(":")[2] for t in termos if t.startswith("animação:")]
    termos = [t for t in termos if not t.startswith("animação:")]
    if v["tipo"] == "foto":
        for nome in nossas:
            if f"canal:{nome}" not in usadas[-LONGE:] and (arq := cenas_proprias.arquivo(nome, vertical)):
                return {"arquivo": arq, "obra": "Animação", "autor": "arte do próprio canal", "licenca": "própria", "url": f"canal:{nome}"}
    if v["tipo"] in ("foto", "numero"):
        for t in termos:
            filme = broll(ctx, t, vertical, pasta / f"b{n:03d}.mp4")
            if filme and filme["url"] not in usadas:
                return filme
    # foto em pé perde nitidez na tela deitada; nenhuma foto volta na mesma peça (auditoria de 29/12/2026)
    for vistas, deitada in dict.fromkeys(((tuple(usadas), not vertical), (tuple(usadas), False))):
        for t in termos:
            foto = fotos.buscar(ctx, t, vistas, deitada)
            if foto:
                return foto
    if v["broll"].strip() and v["tipo"] == "foto":
        raise ErroModulo(f"nenhuma foto livre para '{v['broll']}': troque o termo da cena '{v['trecho'][:30]}'")
    return None


# em que ponto do plano 3D o assunto aparece melhor atrás das letras da capa; o visual pode trazer o dele em "capa_em"
CAPA_EM = {("3d:chamine", "boca"): .43, ("3d:para_brisa", "pontos"): .38, ("3d:pneu_fios", "fios"): .50, ("3d:salto_727", "salto"): .37}


def fundo_da_capa(pedido):
    """Quadro limpo da primeira cena, sem legenda nem chamada, para virar a capa do Short."""
    v = pedido["visual"]
    v = {**v, "titulo": "", "texto": ""} if v["tipo"] in ("foto", "3d") else v  # na tela e no documento, "texto" é o que aparece
    q = min(pedido["quadros"], 3 * pedido["fps"])
    # no 3D, perto do fim do plano: o detalhe já está grande e acima das letras da capa; no começo a cena ainda está entrando e no fim ela já se apaga
    meio = min(q - 1, round(q * (v.get("capa_em") or CAPA_EM.get((v["broll"], v["acao"]), .9)))) if v["tipo"] == "3d" else q * 3 // 5
    animacao.gravar({**pedido, "visual": v, "estilo": "", "origem": "", "quadros": q, "saida": "capa.mp4"})
    ffmpeg(["-i", "capa.mp4", "-vf", f"select=eq(n\\,{meio})", "-frames:v", "1", "capa.png"], cwd=pedido["pasta"])
    return "capa.png"


def _viradas(cenas, fps, espaco=20):
    """Instantes dos números que decidem: a música cala antes e sobe com eles. Nunca duas vezes em menos de `espaco` segundos."""
    saida = []
    for c in cenas:
        t = c["ini"] / fps
        if c["visual"]["tipo"] == "numero" and t > 1 and (not saida or t - saida[-1] >= espaco):
            saida.append(t)
    return saida


def silencio(cenas, fps):
    return "(1-min(1," + "+".join(["0", *(f"between(t,{t - .7:.2f},{t:.2f})" for t in _viradas(cenas, fps))]) + "))"


def tensao(cenas, fps):
    return "+".join(["0", *(f"0.07*between(t,{t:.2f},{t + 6:.2f})*(1-(t-{t:.2f})/6)" for t in _viradas(cenas, fps))])


def _selo(v, real, origens):
    """(origem, palavra) do selo. Foto diz quem fotografou, e não a fonte da fala; 3D e animação são desenho nosso, e por isso a fonte não vira "prova"."""
    fontes = [origens[i] for i in v["fatos"] if i in origens]
    if v["tipo"] == "foto" and real:
        fontes = fontes + [f"{real['autor']}, imagem oficial"] if "editora" in real else [real["autor"]] if real["licenca"] != "própria" else fontes
    origem = creditar(fontes)
    return origem, "CONTA" if origem.startswith("Conta do canal") else {"foto": "FONTE" if real and real["licenca"] == "própria" else "FOTO", "3d": "FONTE"}.get(v["tipo"], "PROVA")


def montar(ctx, nome, blocos, voz, combo, dossie, tam, abertura="", produto=False, formato="prova", evitar=()):
    """Com `produto`, o Short sai dividido: as cenas na metade de cima e o anúncio mudo na de baixo, com a legenda na faixa entre os dois.
    `formato` escolhe a trilha do Short, e `evitar` traz as assinaturas das trilhas que já tocaram há pouco."""
    pasta = ctx.pasta / f"cenas_{nome}"
    pasta.mkdir(exist_ok=True)
    fps, vertical = ctx.cfg["video"]["fps"], tam[1] > tam[0]
    origens = {f["id"]: f["fonte"] for f in dossie["fatos"]}
    blocos = [{**b, "visuais": [direcao.completar(v) for v in b["visuais"]]} for b in blocos]
    cenas, creditos, marcas = planejar(blocos, voz, fps), [], {}
    espera = round(ctx.cfg["video"]["abertura_s"] * fps) / fps if abertura else 0
    entra = hora_da_abertura(cenas, voz["frases"], fps, ctx.cfg["video"]["abertura_apos_s"]) if espera else 0.0
    if espera:
        q, corte = round(espera * fps), round(entra * fps)
        voz = adiar(voz, espera, entra - .4)
        cenas = ([c for c in cenas if c["ini"] < corte] + [{"visual": {**direcao.VAZIO, "tipo": "abertura", "titulo": abertura}, "bloco": -1, "ini": corte, "quadros": q}]
                 + [{**c, "ini": c["ini"] + q} for c in cenas if c["ini"] >= corte])
    for m in dict.fromkeys(m for c in cenas if c["visual"]["tipo"] == "logo" for m in c["visual"]["rotulos"]):
        achada = logos.buscar(ctx, m)
        if achada:
            marcas[m] = achada.pop("arquivo")
            creditos.append(achada)
    if any(c["visual"]["tipo"] == "mapa" for c in cenas):
        creditos.append({"obra": "Mapa", "autor": "IBGE, malha municipal", "licenca": "uso livre com citação", "url": "https://servicodados.ibge.gov.br/api/docs/malhas"})

    (ctx.pasta / f"{nome}.srt").write_text(legendas(voz["frases"], 26 if vertical else 72), encoding="utf-8")
    (pasta / "leg.srt").write_text(legendas(voz["frases"], 26 if vertical else 72, "#FFC93C" if vertical else ""), encoding="utf-8")
    estilo = ""
    quadro = (anuncio.W, anuncio.CIMA) if produto else tam
    if (vertical or ctx.cfg["video"]["legenda_no_longo"]) and not produto:
        estilo = (f"FontName={letras.FAMILIA}," + ("Alignment=2,Bold=1,FontSize=13,MarginV=66" if vertical else "Alignment=2,Bold=1,FontSize=13,MarginV=9") +
                  ",PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=0")
    relogio = _relogio(voz["frases"])
    for c in cenas:  # a placa, o gesto e o som do 3D entram quando a voz diz a palavra
        a, z = c["ini"] / fps, (c["ini"] + c["quadros"]) / fps
        c["ditas"] = [(p, round(x - a, 2)) for p, x in relogio if a - .2 <= x < z]
    pedidos, visto, usadas, paleta = [], set(), [], PALETAS[combo["paleta"]]
    tres = {n: pasta / f"t{n:03d}.mp4" for n, c in enumerate(cenas) if direcao.tres(c["visual"])}
    def grava(n):
        c, v = cenas[n], cenas[n]["visual"]
        em_pe, abre = vertical and not produto, n == 0
        # o que entra por cima do 3D em todo formato: o selo da fonte (fora a abertura do Short em pé, que é limpa) e o título grande, que na última cena só volta no fim
        origem, palavra = _selo(v, None, origens)
        selo = animacao.topo_do_selo(quadro, origem, palavra) if origem and not (em_pe and abre) else None
        titulo = ((c["quadros"] / fps - .45) if v.get("emenda") else 0, animacao.fim_do_titulo(quadro, v)) if v["texto"] or v["titulo"] else None
        cena3d.gravar(v["broll"].partition(":")[2], v["acao"], quadro, c["quadros"], fps, tres[n], paleta, ditas=c["ditas"], selo=selo, titulo=titulo)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(grava, tres))
    for n, c in enumerate(cenas):
        v = c["visual"]
        real = ({"arquivo": str(tres[n]), "obra": "Animação em 3D", "autor": "arte do próprio canal", "licenca": "própria", "url": f"canal:{v['broll']}"} if n in tres
                else imagem_real(ctx, v, vertical and not produto, pasta, n, usadas))
        if real:
            usadas.append(real.get("imagem") or real["url"])
            creditos.append({k: x for k, x in real.items() if k not in ("arquivo", "desde", "imagem", "legenda")})
        filme = real and real["arquivo"].endswith(".mp4") and real["arquivo"]
        origem, palavra = _selo(v, real, origens)
        antes = pedidos[-1] if pedidos else None  # mesmo selo da cena anterior: ele fica aberto, sem se escrever de novo a cada corte
        mostrou = antes and not (vertical and antes["primeira"]) and antes["visual"]["tipo"] != "tela"
        atras = next((m for m in range(n - 1, -1, -1) if m in tres), None) if vertical and not produto and v["tipo"] == "tela" and not real else None
        if atras is not None:  # o assunto continua atrás da página: o último quadro do 3D que veio antes, desfocado
            ffmpeg(["-sseof", "-0.2", "-i", str(tres[atras]), "-vf", "gblur=sigma=14", "-update", "1", f"fundo_{n:03d}.jpg"], cwd=pasta)
        pedidos.append({"visual": v, "tam": quadro, "paleta": combo["paleta"], "logos": marcas, "fps": fps, "quadros": c["quadros"],
                        "ini": c["ini"] / fps, "origem": origem, "palavra": palavra, "aberto": bool(mostrou and origem and (antes["origem"], antes["palavra"]) == (origem, palavra)),
                        "fundo_img": str(pasta / f"fundo_{n:03d}.jpg") if atras is not None else None, "desde": real.get("desde", 0) if real else 0,
                        "capitulo": blocos[c["bloco"]].get("titulo", "") if c["bloco"] >= 0 else "", "primeira": c["bloco"] not in visto,
                        "estilo": estilo, "pasta": str(pasta), "saida": f"c{n:04d}.mp4", "video": filme or None, "foto": real["arquivo"] if real and not filme else None})
        visto.add(c["bloco"])
    if not vertical:  # o analista cruza estas cenas com a curva de retenção
        ctx.salvar("05_cenas", {"duracao": voz["duracao"], "cenas": [[round(c["ini"] / fps, 1), c["visual"]["tipo"], c["visual"]["acao"]] for c in cenas]})
    nucleos = os.cpu_count() or 2
    with ProcessPoolExecutor(min(6, nucleos if nucleos <= 4 else nucleos // 2)) as ex:
        list(ex.map(animacao.gravar, sorted(pedidos, key=lambda p: -p["quadros"])))
    (pasta / "lista.txt").write_text("".join(f"file 'c{n:04d}.mp4'\n" for n in range(len(cenas))), encoding="utf-8")
    imagem, de_baixo = ["-map", "0:v"], []
    if produto:
        anuncio.gravar(pasta, ctx.cfg["produto"], voz["frases"], voz["duracao"], fps, sum(c["quadros"] for c in cenas))
        imagem, de_baixo = ["-map", "[v]"], ["-f", "concat", "-safe", "0", "-i", f"cenas_{nome}/anuncio.txt"]
    ganho = (som.NIVEL if vertical else som.ANTIGA) - voz.get("nivel", som.ANTIGA)  # voz gravada antes do nivelamento vinha mais alta
    if vertical:
        marca = som.trilha(pasta / "trilha.wav", formato, voz["duracao"], som.semente(f"{ctx.video_id}{nome}"), evitar)
        for c in cenas:
            c["grifo"] = c["visual"]["tipo"] == "tela" and animacao.tem_grifo(ctx.pasta / "telas" / c["visual"]["texto"])
        feitos = som.sonorizar(pasta / "efeitos.wav", cenas, fps, voz["duracao"])
        mistura = som.mistura(voz["frases"], ganho)
    else:
        trilha(pasta / "trilha.wav", combo["ritmo"])
        marca, feitos = None, sons(pasta / "efeitos.wav", cenas, fps, voz["duracao"])
        mistura = (f"[f]volume={ganho:.2f}dB[voz];[2:a]aresample=48000,volume='(0.07+{tensao(cenas, fps)})*{silencio(cenas, fps)}+0.20*clip((t-{entra:.3f})/0.3,0,1)*clip(({entra + espera:.3f}-t)/0.8,0,1)':eval=frame[m];"  # música cheia na abertura; some antes do número e volta com ele
                   "[3:a]aresample=48000[e];")
    ffmpeg(["-f", "concat", "-safe", "0", "-i", f"cenas_{nome}/lista.txt", "-i", voz["arquivo"],
            *([] if vertical else ["-stream_loop", "-1"]), "-i", f"cenas_{nome}/trilha.wav", "-i", f"cenas_{nome}/efeitos.wav", *de_baixo, "-filter_complex",
            ("[0:v][4:v]vstack=inputs=2,format=yuv420p[v];" if produto else "") +
            f"[1:a]aresample=48000,aformat=channel_layouts=mono,asplit[f1][f2];[f1]atrim=0:{max(entra, .001):.3f},apad=pad_dur={espera}[fa];"
            f"[f2]atrim={entra:.3f},asetpts=PTS-STARTPTS[fb];[fa][fb]concat=n=2:v=0:a=1[f];"
            + mistura +
            "[voz][m][e]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
            *imagem, "-map", "[a]", *(["-c:v", "libx264", "-preset", "medium", "-crf", "19"] if produto else ["-c:v", "copy"]),
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", voz["duracao"], f"{nome}.mp4"], cwd=ctx.pasta)
    fundo = {"fundo_capa": f"cenas_{nome}/{fundo_da_capa({**pedidos[0], "tam": tam})}"} if vertical else {}
    return {**fundo, "arquivo": f"{nome}.mp4", "srt": f"{nome}.srt", "cenas": len(cenas), "cortes": [round(c["ini"] / fps, 2) for c in cenas], "efeitos": len(feitos) if vertical else feitos,
            **({"sons": feitos, "trilha": marca} if vertical else {}),
            "abertura": [entra, espera], "maior_cena_s": round(max(c["quadros"] for c in cenas) / fps, 1),
            "creditos": [c for n, c in enumerate(creditos) if c not in creditos[:n]]}


def executar(ctx, entrada):
    r, voz, v = entrada["roteiro"], entrada["voz"]["longo"], ctx.cfg["video"]
    saida = montar(ctx, "longo", r["blocos"], voz, entrada["combo"], entrada["dossie"], (v["largura"], v["altura"]), entrada["titulo"]["escolhido"])
    inicio, (entra, espera) = {}, saida["abertura"]
    for f in adiar(voz, espera, entra - .4)["frases"]:
        inicio.setdefault(f["bloco"], f["ini"])
    saida["capitulos"] = [{"t": 0 if n == 0 else inicio[n], "titulo": b["titulo"]} for n, b in enumerate(r["blocos"])]
    return saida
