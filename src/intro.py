"""A abertura do Short, conferida por máquina (INTRO_3D.md do Muse e medição do canal, 30/12/2026).

O que os números do canal mostraram em 10 Shorts: só 28% a 51% de quem viu o Short aparecer ficou nele, e de quem ficou, até dois terços saíram entre
4,7 e 8 segundos, na hora em que a segunda frase trocava o mistério por contexto ("a conta é de um projeto de fãs"). Dos 11 Shorts de 30/12, 9 abriam com
página de texto na tela. Por isso: o assunto em movimento no primeiro quadro, uma pergunta ou um absurdo até 3 s, a virada até 6 s, e o contexto só depois.
"""
import re
import subprocess

import numpy as np

from .core.ff import ferramenta
from .direcao import _pecas, completar, palavras
from .gates import parecidos

PRIMEIRA_PALAVRA, PROMESSA, VIRADA, PLANO = .5, 3.2, 6.5, 3.2   # segundos
GANCHO_MAX = 14   # palavras
MUDOU = 1.2       # diferença média (0 a 255) entre dois quadros do começo: abaixo disso a tela está parada
ABRE = re.compile(r"\?|\bningu[ée]m\b|\bnunca\b|\bat[ée] hoje\b|\bsegredo|\bmist[ée]rio|\bproibid|\bimposs[íi]vel|\bescond|\bsumi|\bdesaparec|\bsem resposta|\bde prop[óo]sito|\binvis[íi]vel|\bmat(?:a|ou|ar|aria)\b|"
                  r"\berrad[oa]|\bmentira\b|\bn[ãa]o existe|\be se\b|\bquase\b|\bsozinh[oa]\b", re.I)
GENERICA = re.compile(r"\bvoc[êe] sab(?:e|ia)\b|\bj[áa] (?:parou pra|parou para|se perguntou)|\bsabia que\b|\bcuriosidade\b", re.I)
CONTEXTO = re.compile(r"\bsegundo (?:o|a|os|as|um|uma|dados|pesquisa|estudo)\b|\bde acordo com\b|\bconforme\b|\b(?:a conta|o dado|o n[úu]mero|a estimativa|o c[áa]lculo) (?:[ée]|vem|foi)\b|\bprojeto de\b|\bpublicou\b|\bdivulgou\b|"
                      r"\b(?:lei|decreto|portaria|medida provis[óo]ria)\b|^(?:em|no|na|desde|durante)\b[^,.?!]{0,25}\b(?:1[5-9]|20)\d\d\b", re.I)
VIRA = re.compile(r"\b(?:mas|s[óo] que|por[ée]m|na verdade|o contr[áa]rio|em vez disso|s[óo] existe porque)\b|(?:^|[.!?]\s+)n[ãa]o (?:[ée]|s[ãa]o|foi|foram|era|eram|tem|havia)\b|"
                  r"(?:^|[.!?]\s+)(?:errado|tire|sem|quem)\b|\bningu[ée]m\b|\bperde(?:m|u)?\b", re.I)  # mais de um jeito de virar: seis "Não é" seguidos soam como fórmula


def _frases(t):
    return [f for f in re.split(r"(?<=[.!?…])\s+", t.strip()) if f]


def numero_absurdo(t):
    """Número que espanta: três ou mais algarismos que não são ano, ou milhão para cima."""
    return any(len(re.sub(r"\D", "", n)) >= 3 and not re.fullmatch(r"(?:1[5-9]|20)\d\d", n) for n in re.findall(r"\d[\d.,]*", t)) or bool(
        re.search(r"\d+ ?(?:mil|milh|bilh|trilh|quatrilh|quintilh)", t, re.I))


def curiosidade(s):
    """O campo `curiosidade` do Short: {acha, descobre, responde_em, segunda}. Ele prova a curiosidade que a lista de palavras de ABRE não reconhece.
    Devolve (completa?, erros). Sem o campo, vale só a lista."""
    c = s.get("curiosidade")
    if not c:
        return False, []
    if faltam := [k for k in ("acha", "descobre", "responde_em", "segunda") if not str(c.get(k) or "").strip()]:
        return False, [f"curiosidade sem {', '.join(faltam)}: diga o que a pessoa acha, o que descobre, onde a fala responde e o que ainda segura depois disso"]
    fala, e = " ".join(palavras(s["narracao"])), []
    onde = lambda k: f" {fala} ".find(f" {' '.join(palavras(c[k]))} ")
    if parecidos(c["acha"], c["descobre"]) > .5:
        e.append("curiosidade: 'acha' e 'descobre' dizem a mesma coisa: então não há descoberta")
    if onde("responde_em") < 0:
        e.append("curiosidade: 'responde_em' precisa ser um trecho literal da fala, depois do gancho")
    if onde("segunda") < len(fala) / 2:
        e.append("curiosidade: 'segunda' precisa ser um trecho literal da segunda metade da fala, com algo novo para quem já ouviu a resposta")
    return not e, e


def texto(r, novo=True):
    """O que dá para conferir no roteiro, antes de gastar com voz e imagem. `novo` cobra também a terceira frase: peça já no ar não é julgada por regra que veio depois."""
    e = []
    for n, s in enumerate(r["shorts"], 1):
        g, corpo = s["gancho"].strip(), _frases(s["narracao"])
        if len(g.split()) > GANCHO_MAX:
            e.append(f"short {n}: gancho com {len(g.split())} palavras; o limite é {GANCHO_MAX}, para a promessa caber em 3 segundos")
        if len(_frases(g)) > 1:
            e.append(f"short {n}: o gancho é uma frase só")
        completa, faltas = curiosidade(s)
        e += [f"short {n}: {x}" for x in faltas]
        if not (completa or ABRE.search(g) or numero_absurdo(g)):
            e.append(f"short {n}: o gancho não abre nada ('{g[:50]}'): faça uma pergunta, mostre um segredo ou um número absurdo")
        if GENERICA.search(g):
            e.append(f"short {n}: 'você sabia' e parentes não seguram ninguém: vá direto à coisa")
        for onde, f in zip(("gancho", "segunda frase", "terceira frase")[:3 if novo else 2], (g, *corpo)):
            if m := CONTEXTO.search(f):
                e.append(f"short {n}: contexto na {onde} ('{m[0]}'): fonte, data e quem calculou vêm depois da virada")
        if not VIRA.search(" ".join(corpo[:2])):
            e.append(f"short {n}: falta a virada nas duas primeiras frases depois do gancho: um 'mas', um 'não é defeito', algo que contraria o esperado")
    return e


def imagem(r):
    """A primeira cena de cada peça: o assunto na tela, e poucas palavras grandes para quem assiste sem som."""
    e = []
    for onde, x in _pecas(r):
        cenas = [completar(v) for v in x[0][0]]
        if cenas and cenas[0]["tipo"] not in ("3d", "foto"):
            e.append(f"{onde[2:]}: abre com '{cenas[0]['tipo']}': o primeiro quadro é o assunto em movimento (vídeo real, 3D ou foto do próprio assunto), nunca página de texto, número ou ícone")
        if onde != "o vídeo" and cenas and not 1 <= len(f"{cenas[0]['titulo']} {cenas[0]['texto']}".split()) <= 6:
            e.append(f"{onde[2:]}: a primeira cena leva de 1 a 6 palavras grandes na tela, para quem assiste sem som")
    return e


def tempos(shorts, vozes):
    """O que só se sabe com a voz e os cortes prontos. shorts: saída do a11 (com "cortes"); vozes: saída do a07."""
    e = []
    for n, (s, v) in enumerate(zip(shorts, vozes), 1):
        fs, cortes = v["frases"], s.get("cortes") or []
        if fs[0]["ini"] > PRIMEIRA_PALAVRA:
            e.append(f"short {n}: a voz começa em {fs[0]['ini']:.1f} s; o limite é {PRIMEIRA_PALAVRA} s")
        if fs[0]["fim"] > PROMESSA:
            e.append(f"short {n}: a promessa termina em {fs[0]['fim']:.1f} s; o limite é {PROMESSA} s: encurte o gancho")
        vira = next((f["fim"] for f in fs[1:] if VIRA.search(f["texto"])), None)
        if vira is None or vira > VIRADA + 1.5:
            e.append(f"short {n}: a virada só termina em {vira or 0:.1f} s; ela precisa cair até perto dos {VIRADA:.0f} s")
        if len(cortes) > 1 and cortes[1] > PLANO + .4:
            e.append(f"short {n}: o primeiro corte só vem em {cortes[1]:.1f} s; troque a imagem até {PLANO} s")
    return e


def movimento(arquivo, ate=1.0, fps=5):
    """Diferença média entre quadros seguidos do primeiro segundo do vídeo pronto. É a prova de que o quadro 1 já se mexe."""
    w, h = 90, 160
    p = subprocess.run([ferramenta("ffmpeg"), "-v", "error", "-t", str(ate), "-i", str(arquivo), "-vf", f"fps={fps},scale={w}:{h},format=gray,crop={w}:{h // 2}:0:0", "-f", "rawvideo", "-"], capture_output=True)
    q = np.frombuffer(p.stdout, np.uint8)
    q = q[:len(q) // (w * h // 2) * (w * h // 2)].reshape(-1, h // 2, w).astype(np.int16)
    return round(float(min(np.abs(np.diff(q, axis=0)).mean(axis=(1, 2)))), 2) if len(q) > 1 else 0.0


def parado(medidas):
    """medidas: [(arquivo, movimento do primeiro segundo)]. A metade de cima é medida sozinha: legenda e propaganda não contam como movimento."""
    return [f"{arq}: o primeiro segundo quase não se mexe ({m}): comece com a câmera já andando" for arq, m in medidas if m < MUDOU]
