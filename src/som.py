"""O som do Short, todo sintetizado aqui: trilha, efeitos de cena e a conferência do arquivo pronto (auditoria de 01/01/2027).

Por que existe: os Shorts saíam com a mesma trilha, tão grave que sumia no alto-falante do celular, com um sopro só para tudo, com a virada muda e com frases
até 6 LU mais altas que outras. O vídeo longo continua com a trilha e os efeitos do a08_editor.
Nada aqui foi decidido de ouvido: os volumes vêm de medição (ebur128, astats e energia por faixa).

Medida usada em conferir():
- volume e pico do arquivo: filtro ebur128 do FFmpeg, integrado entre -15,2 e -13 LUFS e pico até -1 dB;
- voz audível: em cada cena, a mediana dos trechos de 0,4 s na faixa da fala (300 a 3.400 Hz) fica a até 7 dB da mediana das cenas e acima de -32 dB;
- efeito na virada (2º corte) e no fim (último corte): entre 0,03 s antes e 0,09 s depois do corte, hora em que a voz está calada, o chiado de 1 a 5 kHz
  (média em dB do espectro, que nota de música quase não mexe) fica a até 20 dB do da fala. Nos 6 Shorts de 01/01/2027 deu de -1 a +3 dB com o efeito e de
  -47 a -89 dB sem ele. Fala colada no corte também conta como som: passe `frases`, e a janela foge dela (se não sobra pausa, não há o que medir);
- com `frases` (07_voz.json), a diferença entre a frase mais alta e a mais baixa vai até 2,5 LU, sem contar frase de menos de 0,8 s ("Para quê?").
"""
import hashlib
import json
import re
import subprocess
import wave

import numpy as np

from .core.ff import ferramenta
from .intro import VIRA

NIVEL = -20    # LUFS de cada frase da voz antes da mixagem
ANTIGA = -15.5  # o que dava, em média, a voz sem nivelar: o vídeo longo volta a ela na mixagem, e a proporção entre voz e música dele não muda
# nota MIDI da raiz, batidas por minuto e acordes de cada formato
CAMAS = {"misterio": (50, 76, [(0, 3, 7, 10), (-4, 0, 3, 7), (-7, -4, 0, 3), (-5, -1, 2, 5)]),
         "segredo": (57, 104, [(0, 4, 7, 11), (-3, 0, 4, 7), (5, 9, 12, 16), (-5, -1, 2, 7)]),
         "prova": (52, 92, [(0, 3, 7, 14), (3, 7, 10, 14), (-2, 2, 5, 10), (-4, 0, 3, 7)])}


def nivel(x, taxa):
    """Volume percebido de um trecho, perto do LUFS: corta o grave e realça o agudo, como o ouvido."""
    X, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / taxa) + 1e-6
    p = (np.abs(X) ** 2 * (f ** 2 / (f ** 2 + 38 ** 2)) ** 2 * 10 ** (.4 / (1 + (1500 / f) ** 4))).sum() * 2 / len(x) ** 2
    return -.691 + 10 * np.log10(p + 1e-12)


def nivelar(som, taxa, alvo=NIVEL):
    """Põe a frase no volume do canal. O Piper normaliza pelo pico, e uma sílaba forte deixava a frase inteira baixa. O timbre não muda."""
    x = som.astype(np.float32) / 32768
    ganho = min(10 ** ((alvo - nivel(x, taxa)) / 20), .98 / max(np.abs(x).max(), 1e-6))  # voz baixa de outro motor sobe só até onde não estoura
    return (x * ganho * 32767).astype(np.int16)


def eh_virada(k, texto):
    """A 2ª frase é sempre a virada do Short (PADRAO_SHORTS.md); depois dela, só as que contrariam ou provam."""
    return k == 1 or k > 1 and bool(VIRA.match(texto) or texto.startswith("A prova"))


def viradas(frases, espaco=6):
    """Instantes em que a trilha cala e volta mais forte. Nunca duas vezes em menos de `espaco` segundos."""
    s = []
    for k, f in enumerate(frases):
        if eh_virada(k, f["texto"]) and (not s or f["ini"] - s[-1] >= espaco):
            s.append(f["ini"])
    return s


def volume_da_trilha(frases, base=.224):
    """Expressão do FFmpeg: -13 dB, silêncio curto antes de cada virada e 5 dB a mais nela, que somem em 3 s."""
    v = viradas(frases)
    cala = "(1-min(1," + "+".join(["0", *(f"between(t,{t - .30:.2f},{t - .02:.2f})" for t in v)]) + "))"
    sobe = "(1+" + "+".join(["0", *(f"0.78*between(t,{t:.2f},{t + 3:.2f})*(1-(t-{t:.2f})/3)" for t in v)]) + ")"
    return f"{base}*{sobe}*{cala}"


def mistura(frases, ganho=0.0):
    """Filtro do FFmpeg do Short: [f] é a voz, 2 é a trilha e 3 são os efeitos; saem [voz], [m] e [e], para somar. A voz abaixa a trilha sozinha."""
    return (f"[f]volume={ganho:.2f}dB,asplit[voz][k];"
            f"[2:a]aresample=48000,equalizer=f=2500:t=q:w=1.2:g=-4,asetnsamples=480,volume='{volume_da_trilha(frases)}':eval=frame[t];"
            "[t][k]sidechaincompress=threshold=0.03:ratio=3:attack=15:release=280[m];[3:a]aresample=48000,volume=-6dB[e];")


def _salvar(destino, som, sr):
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(som, -1, 1) * 32000).astype(np.int16).tobytes())


def semente(texto):
    return int(hashlib.sha1(texto.encode()).hexdigest()[:8], 16)


def assinatura(formato, s):
    """[formato, raiz, bpm]: duas peças com a mesma assinatura soam iguais."""
    formato = formato if formato in CAMAS else "prova"
    raiz, bpm, _ = CAMAS[formato]
    return [formato, raiz + int(np.random.default_rng(s).integers(-2, 3)), bpm]


def anteriores(pasta, quantas=3):
    """Assinaturas dos últimos Shorts feitos antes desta peça, lidas das pastas vizinhas."""
    achadas = []
    for arq in sorted(p for p in pasta.parent.glob("*/08_shorts.json") if p.parent.name < pasta.name):
        try:
            achadas += [x.get("trilha") for x in json.loads(arq.read_text(encoding="utf-8")).get("shorts", [])]
        except (OSError, ValueError, AttributeError):  # pasta de outra coisa ou pela metade
            continue
    return [a for a in achadas[-quantas:] if a]


def trilha(destino, formato, dur, s, evitar=(), sr=48000):
    """Cama e notas soltas de 250 a 1.500 Hz, que o alto-falante do celular toca. Dura o tempo exato da voz e emenda o fim com o começo. Devolve a assinatura."""
    while (marca := assinatura(formato, s)) in [list(a) for a in evitar] and s < 2 ** 33:
        s += 1
    r, (nome, raiz, bpm) = np.random.default_rng(s), marca
    r.integers(-2, 3)  # o mesmo sorteio da assinatura
    acordes, comp = CAMAS[nome][2], 240 / bpm
    k = int(min(.5, dur / 4) * sr)
    n = int(dur * sr) + k
    som, hz = np.zeros(n), lambda m: 440 * 2 ** ((m - 69) / 12)
    for c in range(int(n / sr / comp) + 2):
        i, z = max(0, int((c * comp - .25) * sr)), min(n, int((c * comp + comp + .25) * sr))
        if i >= z:
            break
        t, a = np.arange(i, z) / sr, acordes[c % 4]
        w = (1. if c == 0 else np.clip((t - c * comp + .25) / .5, 0, 1)) * np.clip((c * comp + comp + .25 - t) / .5, 0, 1)  # os acordes se cruzam: sem buraco a cada compasso
        for m in a:
            f = hz(raiz + 12 + m)
            som[i:z] += .10 * w * (np.sin(2 * np.pi * f * t) + .5 * np.sin(4.012 * np.pi * f * t) + .25 * np.sin(6 * np.pi * f * t))
        for b in range(8):
            j = int((c * comp + b * comp / 8) * sr)
            if j >= n or r.random() < .25:
                continue
            y, f = np.arange(min(int(.5 * sr), n - j)) / sr, hz(raiz + 24 + int(r.choice(a)))
            som[j:j + len(y)] += .28 * (np.sin(2 * np.pi * f * y) + .4 * np.sin(4 * np.pi * f * y)) * np.exp(-y * 9) * np.minimum(y / .004, 1)
    cruza = np.linspace(0, 1, k)
    som[:k] = som[:k] * cruza + som[-k:] * (1 - cruza)  # a sobra do fim entra no começo: o Short recomeça sem tranco
    som = som[:-k]
    _salvar(destino, som / np.sqrt(np.mean(som ** 2)) * .1, sr)
    return marca


def onda(nome, s=0, dur=1.0, sr=48000):
    """Um efeito. `s`: semente do ruído, o número da cena. `dur`: o que resta da cena, para o som de ambiente e para a caneta, que a acompanham."""
    r, t = np.random.default_rng(s), lambda q: np.arange(int(q * sr)) / sr

    def ruido(x, centro, larg):
        """Ruído em sino ao redor de `centro`, com `larg` em oitavas."""
        fr = np.fft.rfftfreq(len(x), 1 / sr) + 1e-6
        y = np.fft.irfft(np.fft.rfft(r.normal(size=len(x))) * np.exp(-(np.log2(fr / centro) / larg) ** 2), len(x))
        return y / np.abs(y).max()
    ponta = lambda x, entra, sai: np.clip(x / entra, 0, 1) * np.clip((x[-1] - x) / sai, 0, 1)
    if nome == "corte":  # o topo cai 0,30 s depois do começo: em cima do corte, na pausa da voz
        x = t(.5)
        return .30 * ruido(x, 1400, 1.0) * np.exp(-((x - .30) / .08) ** 2)
    if nome == "impacto":  # o corpo em 170 Hz e o estalo são o que o celular toca
        x = t(.8)
        return (.26 * np.sin(2 * np.pi * (55 * x + 5 * (1 - np.exp(-x * 14)))) * np.exp(-x * 5.5) + .16 * np.sin(2 * np.pi * (170 * x + 6 * (1 - np.exp(-x * 30)))) * np.exp(-x * 16)
                + .30 * ruido(x, 900, 1.1) * np.exp(-x * 20)) * np.minimum(x / .002, 1)
    if nome == "madeira":  # estalos de tábua
        x = t(1.1)
        som = np.zeros(len(x))
        for _ in range(9):
            i = int(r.uniform(0, .85) * sr)
            y = x[:len(x) - i]
            som[i:] += r.uniform(.5, 1) * (.20 * ruido(y, 900, 1.2) * np.exp(-38 * y) + .10 * np.sin(2 * np.pi * r.uniform(180, 420) * y) * np.exp(-30 * y)) * np.minimum(y / .001, 1)
        return som
    if nome == "jato":
        x = t(dur)
        return .12 * ruido(x, 500, 1.6) * ponta(x, .05, .25)
    if nome == "mar":
        x = t(dur)
        return .13 * ruido(x, 700, 1.5) * (.45 + .55 * np.sin(np.pi * (x + .9) / 2.6) ** 2) * ponta(x, .05, .4)
    if nome == "vapor":
        x = t(min(dur, 1.8))
        return .14 * ruido(x, 4500, .8) * ponta(x, .12, .9)
    if nome == "gota":
        x = t(.18)
        return .28 * np.sin(2 * np.pi * (650 * x + 3600 * x * x)) * np.exp(-32 * x) * np.minimum(x / .002, 1)
    if nome == "papel":
        x = t(.25)
        return .22 * ruido(x, 3200, .9) * np.sin(np.pi * x / .25) ** 2
    if nome == "caneta":  # o marca-texto correndo na página: acaba com o grifo, 0,7 s antes do fim da cena (animacao.tela_)
        x = t(max(.55, dur - .7))
        return .16 * ruido(x, 2600, .7) * (.6 + .4 * np.sin(2 * np.pi * 11 * x)) * ponta(x, .03, .06)
    if nome == "trinca":  # vidro rachando: estalos secos e agudos que correm
        x = t(.7)
        soma = np.zeros(len(x))
        for k in range(7):
            i = int((k * .06 + r.uniform(0, .04)) * sr)
            y = x[:len(x) - i]
            soma[i:] += (.9 - .09 * k) * (.45 * ruido(y, 4200, .8) * np.exp(-70 * y) + .09 * np.sin(2 * np.pi * r.uniform(2300, 3600) * y) * np.exp(-28 * y)) * np.minimum(y / .001, 1)
        return soma
    raise ValueError(f"efeito desconhecido: {nome}")


CORTE = ("corte", -.30)
GRIFO = 1.05   # segundo da página em que o marca-texto começa a andar (core/gravador.py)
# O que soa em cada plano do 3D. `d`: duração da cena. `h(palavra, reserva)`: o segundo em que a voz diz a palavra, o mesmo `dita` do palco.js, para som e gesto
# caírem juntos: palavra e reserva são as do objeto em assets/tres/objetos. Plano fora da tabela fica com o som do corte.
SONS = {
    ("chamine", "movel"): lambda d, h: [("madeira", (m := h("movel", d * .36) - .25)), ("impacto", max(m + .35, h("tampava", d * .62)))],
    ("chamine", "demole"): lambda d, h: [("impacto", (m := max(.3, h("demoli", d * .36)))), ("madeira", m + .1)],
    ("para_brisa", "solta"): lambda d, h: [("impacto", max(max(.25, h("sem", d * .25)) + .55, h("vidro", d * .58)))],
    ("para_brisa", "encaixa"): lambda d, h: [("impacto", max(.6, h("colado", d * .5)))],
    ("para_brisa", "calor"): lambda d, h: [("trinca", h("sera", d * .56))],
    ("caravela", "areia"): lambda d, h: [("mar", 0)],
    ("caravela", "aviso"): lambda d, h: [("mar", 0)],
    ("caravela", "volta"): lambda d, h: [("mar", 0)],
    ("caravela", "partes"): lambda d, h: [("gota", h(p, d * r)) for p, r in (("boia", .26), ("caca", .44), ("digere", .62), ("reproduz", .84))],
    ("caravela", "capsula"): lambda d, h: [("corte", h("disparam", d * .64) - .15)],
    ("pneu_fios", "brota"): lambda d, h: [("impacto", h("cada", d * .5) + .18)],
    ("pneu_fios", "molde"): lambda d, h: [("impacto", min(h("quente", d * .66) + .1, d * .8))],
    ("pneu_fios", "vapor"): lambda d, h: [("vapor", h("vapor", d * .08))],
    ("pneu_fios", "furinho"): lambda d, h: [("vapor", h("ar", .05))],
    ("pneu_fios", "abre"): lambda d, h: [("vapor", max(0, min(h("abre", d * .18), d * .25) - .2))],
    ("mao_ruga", "ruga"): lambda d, h: [("gota", .25), ("gota", 1.0)],
    ("mao_ruga", "igual"): lambda d, h: [("gota", .2), ("gota", .6)],
    ("salto_727", "salto"): lambda d, h: [("jato", 0), ("corte", max(.16, h("pulou", d * .08)) - .30)],
    ("salto_727", "costurado"): lambda d, h: [("papel", (c := min(h("costurado", d * .72), d - .45))), ("papel", c + .2)],
    ("salto_727", "pedido"): lambda d, h: [("papel", (a := h("pedido", d * .6)) + .2 + k * (max(a + .5, h("dolares", d * .82)) - a) / 4) for k in range(4)],
    ("salto_727", "escada"): lambda d, h: [("jato", 0), ("impacto", (a := h("abriu", d * .36)) + .4), ("corte", max(a + .7, min(h("pulou", d * .78), d - .35)) - .30)],
    ("salto_727", "areia"): lambda d, h: [("papel", .44 + .748 * k) for k in range(4)],  # cada pazada do menino
    ("salto_727", "volta"): lambda d, h: [("jato", 0)],
}


def quando_dita(ditas):
    """O `dita` do palco.js: basta o começo da palavra, e o gesto sai 0,1 s antes dela."""
    return lambda palavra, reserva: next((max(0, t - .1) for p, t in ditas if p.startswith(palavra)), reserva)


def da_cena(v, d, ditas=()):
    """[(efeito, segundo dentro da cena)] e se a cena tem som próprio."""
    chave = (v["broll"].partition(":")[2], v["acao"])
    if v["tipo"] == "3d" and chave in SONS:
        return [(nome, t) for nome, t in SONS[chave](d, quando_dita(ditas)) if t < d - .05], True
    if v["tipo"] in ("tela", "foto"):
        return [("caneta", GRIFO) if v["tipo"] == "tela" else ("papel", 0)], True
    return [CORTE], False


def sonorizar(destino, cenas, fps, duracao, sr=48000, folga=1.8):
    """Faixa de efeitos do Short. A virada e a última cena sempre têm o som do corte; o corte comum espera `folga` segundos do último. Devolve [(nome, segundo)]."""
    faixa, feitos = np.zeros(int((duracao + 2) * sr)), []
    for n, c in enumerate(cenas):
        ini, d = c["ini"] / fps, c["quadros"] / fps
        lista, proprio = da_cena(c["visual"], d, c.get("ditas", ()))
        marco = n in (1, len(cenas) - 1) and n > 0
        if marco and CORTE not in lista:
            lista = [CORTE, *lista]
        if not (marco or proprio) and feitos and ini - feitos[-1][1] < folga:
            continue
        for nome, t in lista:
            som, quando = onda(nome, n, 1.7 if nome == "caneta" and not c.get("grifo", True) else d - t, sr), ini + t  # sem trecho grifado, a página corre no tempo dela: 1 s de caneta
            if quando < 0:  # no quadro 1 não há como adiantar: começa perto do topo e sai da frente da primeira palavra
                som, quando = som[int(min(.25, -quando) * sr):], 0.0
            i = int(quando * sr)
            faixa[i:i + len(som)] += som[:len(faixa) - i]
            feitos.append((nome, round(max(0, ini + t + (.30 if nome == "corte" else 0)), 2)))  # o sopro conta pelo topo dele, que é onde se ouve
    _salvar(destino, faixa, sr)
    return feitos


def _ler(arq, sr=48000):
    p = subprocess.run([ferramenta("ffmpeg"), "-v", "error", "-i", str(arq), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(p.stdout, np.float32)


def volume(arq):
    """(LUFS integrado, pico real em dB) pelo ebur128 do FFmpeg."""
    r = subprocess.run([ferramenta("ffmpeg"), "-hide_banner", "-i", str(arq), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    r = r[r.rfind("Summary:"):]
    return tuple(float(m[1]) if (m := re.search(k + r":\s+(-?[\d.]+)", r)) else -99.0 for k in ("I", "Peak"))


def _faixa(x, sr, de, ate):
    """O som só entre duas frequências, em energia por amostra."""
    X, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / sr)
    return np.fft.irfft(X * ((f >= de) & (f <= ate)), len(x)) ** 2


def _chiado(x, sr):
    """Média em dB do espectro de 1 a 5 kHz: ruído e fala enchem a faixa toda; nota de música, só uns pontos dela."""
    if len(x) < .02 * sr:
        return -120.0
    X, f = np.abs(np.fft.rfft(x * np.hanning(len(x)), 16384)) ** 2 / len(x), np.fft.rfftfreq(16384, 1 / sr)
    return float(np.mean(10 * np.log10(X[(f > 1000) & (f < 5000)] + 1e-12)))


_db = lambda e: 10 * np.log10(e + 1e-12)


def conferir(caminho, cenas, cortes, frases=None):
    """Erros de som do Short pronto (mp4 ou wav); lista vazia quando está tudo certo. A medida está no alto deste arquivo.

    cenas: as cenas da peça (só a quantidade importa: os "visuais" do roteiro servem); cortes: o "cortes" de 08_shorts.json, o segundo em que cada cena começa;
    frases: o "frases" da voz em 07_voz.json, opcional, que acrescenta a conferência frase a frase. Só para Short: no vídeo longo a regra de efeitos é outra."""
    sr, e, x = 48000, [], _ler(caminho)
    if len(x) < sr:
        return ["som: o arquivo não tem áudio"]
    if len(cortes) != len(cenas):
        e.append(f"som: {len(cortes)} cortes para {len(cenas)} cenas: o vídeo não é deste roteiro")
    lufs, pico = volume(caminho)
    if not -15.2 <= lufs <= -13:
        e.append(f"som: volume em {lufs} LUFS; o certo é de -15,2 a -13")
    if pico > -1:
        e.append(f"som: pico em {pico} dB; o limite é -1")
    fala, bloco = _faixa(x, sr, 300, 3400), int(.4 * sr)
    alto = []
    for a, z in zip(cortes, [*cortes[1:], len(x) / sr]):
        q = fala[int(a * sr):int(z * sr)]
        alto.append(_db(float(np.median([q[i:i + bloco].mean() for i in range(0, max(1, len(q) - bloco + 1), bloco // 4)])) if len(q) else 0))  # a mediana não se engana com um efeito alto
    meio = float(np.median(alto)) if alto else -99
    for n, v in enumerate(alto, 1):
        if v < max(-32, meio - 7):
            e.append(f"som: a voz quase não se ouve na cena {n} ({v:.0f} dB; nas outras, {meio:.0f})")
    janela = int(.12 * sr)
    voz = float(np.percentile([_chiado(x[i:i + janela], sr) for i in range(0, len(x) - janela, janela)], 75))
    for nome, k in (("a virada", 1), ("o fim", len(cortes) - 1)):
        if 0 < k < len(cortes):
            a, z = cortes[k] - .03, cortes[k] + .09
            for f in frases or ():
                if f["ini"] - .02 < z and f["fim"] > a:  # foge da fala dos dois lados do corte
                    a, z = (f["fim"] + .01, z) if f["ini"] < cortes[k] else (a, f["ini"] - .02)
            if z - a > .021 and _chiado(x[int(a * sr):int(z * sr)], sr) < voz - 20:  # sem pausa no corte, a fala já é o som dali
                e.append(f"som: {nome} está sem efeito no corte de {cortes[k]:.1f} s")
    if frases:
        cabem = [f for f in frases if f["fim"] * sr <= len(x) + .1 * sr]  # 0,1 s de folga para o arredondamento do fim
        if len(cabem) < len(frases):
            e.append("som: o arquivo acaba antes da última frase")
        ns = [nivel(x[int(f["ini"] * sr):int(f["fim"] * sr)], sr) for f in cabem if f["fim"] - f["ini"] >= .8]
        if ns and max(ns) - min(ns) > 2.5:
            e.append(f"som: {max(ns) - min(ns):.1f} LU entre a frase mais alta e a mais baixa; o limite é 2,5")
    return e
