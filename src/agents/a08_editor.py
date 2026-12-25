"""Agente 8: transforma roteiro, voz e dados em vídeo."""
import math
import re
import unicodedata
import wave
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from .. import visual
from ..core.config import env
from ..core.ff import ffmpeg
from ..variacao import PALETAS, RITMOS

ACORDES = {"calmo": [(220, 261.6, 329.6), (174.6, 220, 261.6), (196, 246.9, 293.7), (164.8, 207.7, 246.9)],
           "medio": [(146.8, 174.6, 220), (174.6, 220, 261.6), (130.8, 164.8, 196), (196, 233.1, 293.7)],
           "rapido": [(164.8, 196, 246.9), (196, 246.9, 293.7), (146.8, 185, 220), (220, 261.6, 329.6)]}


def trilha(destino, ritmo, sr=24000):
    """Fundo musical sintetizado aqui: sem direitos de terceiros."""
    dur = {"calmo": 8, "medio": 6, "rapido": 4}[ritmo]
    t = np.arange(dur * sr) / sr
    env_ = np.minimum(np.minimum(t / 1.2, (dur - t) / 1.2), 1)
    partes = [env_ * sum(np.sin(2 * np.pi * f * t + i) + .35 * np.sin(4 * np.pi * f * t) for i, f in enumerate((a[0] / 2, *a)))
              for a in ACORDES[ritmo]]
    som = np.concatenate(partes)
    som = (som / np.abs(som).max() * 20000).astype(np.int16)
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(som.tobytes())


def tempo(s):
    ms = round(s * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def legendas(frases, limite):
    """Quebra frases longas e divide o tempo pelo tamanho de cada pedaço."""
    itens = []
    for f in frases:
        pedacos, atual = [], ""
        for p in f["texto"].split():
            if atual and len(atual) + 1 + len(p) > limite:
                pedacos.append(atual)
                atual = p
            else:
                atual = f"{atual} {p}".strip()
        pedacos.append(atual)
        total, t = sum(map(len, pedacos)), f["ini"]
        for p in pedacos:
            fim = t + (f["fim"] - f["ini"]) * len(p) / total
            itens.append((t, fim, p))
            t = fim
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


def planejar(blocos, voz, maximo, fps):
    """Distribui os visuais de cada bloco pelas frases e corta cenas longas demais."""
    cenas, frases = [], voz["frases"]
    marcos = [f["ini"] for f in frases] + [voz["duracao"]]
    marcos[0] = 0.0
    for n, b in enumerate(blocos):
        idx = [i for i, f in enumerate(frases) if f["bloco"] == n]
        vis = b["visuais"][:len(idx)]
        cortes = casar([frases[i]["texto"] for i in idx], vis) if vis else []
        for j, v in enumerate(vis):
            a, z = idx[cortes[j]], idx[cortes[j + 1] - 1] + 1
            ini, fim = marcos[a], marcos[z]
            partes = max(1, math.ceil((fim - ini) / maximo))
            for p in range(partes):
                q0 = round((ini + (fim - ini) * p / partes) * fps)
                q1 = round((ini + (fim - ini) * (p + 1) / partes) * fps)
                cenas.append({"visual": v, "parte": p, "quadros": q1 - q0})
    return [c for c in cenas if c["quadros"] > 0]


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
                return {"arquivo": destino.name, "autor": v["user"]["name"], "url": v["url"], "licenca": "Pexels"}
    except requests.RequestException as e:
        ctx.log("a08_editor").warning("pexels: %s", type(e).__name__)
    return None


def montar(ctx, nome, blocos, voz, combo, dossie, tam):
    pasta = ctx.pasta / f"cenas_{nome}"
    pasta.mkdir(exist_ok=True)
    fps, (w, h), vertical = ctx.cfg["video"]["fps"], tam, tam[1] > tam[0]
    fundo = PALETAS[combo["paleta"]]["fundo"].replace("#", "0x")
    fontes = {f["id"]: f["fonte"] for f in dossie["fatos"]}
    cenas = planejar(blocos, voz, RITMOS[combo["ritmo"]], fps)
    imagens, creditos = {}, []
    for c in cenas:
        v = c["visual"]
        if id(v) in imagens:
            continue
        n = len(imagens)
        origem = creditar(fontes[i] for i in v["fatos"] if i in fontes)
        cheio, vazio = pasta / f"v{n:03d}.png", pasta / f"v{n:03d}b.png"
        visual.desenhar(cheio, tam, combo["paleta"], v, origem)
        dados = v["tipo"] not in ("cartao", "numero")
        if dados:
            visual.desenhar(vazio, tam, combo["paleta"], v, origem, completo=False)
        cred = None if dados else broll(ctx, v["broll"], vertical, pasta / f"b{n:03d}.mp4")
        if cred:
            creditos.append(cred)
        imagens[id(v)] = (cheio.name, vazio.name if dados else None, cred and cred["arquivo"])

    (ctx.pasta / f"{nome}.srt").write_text(legendas(voz["frases"], 26 if vertical else 72), encoding="utf-8")
    (pasta / "leg.srt").write_bytes((ctx.pasta / f"{nome}.srt").read_bytes())
    estilo = f"FontName={visual.FAMILIA}," + ("Bold=1,FontSize=13,MarginV=34" if vertical else "FontSize=14,MarginV=16")
    antes = 0
    for c in cenas:
        c["ini"], antes = antes / fps, antes + c["quadros"]

    def cena(par):
        n, c = par
        fecho = (f"format=yuv420p,setpts=PTS+{c['ini']:.6f}/TB,subtitles=leg.srt:force_style='{estilo},PrimaryColour=&H00FFFFFF,"
                 f"OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=0',setpts=PTS-{c['ini']:.6f}/TB[v]")
        cheio, vazio, fundo_video = imagens[id(c["visual"])]
        q, d = c["quadros"], c["quadros"] / fps + .5
        img = lambda a: ["-loop", "1", "-framerate", fps, "-t", f"{d:.3f}", "-i", a]
        if vazio and c["parte"] == 0:
            ent = img(vazio) + img(cheio)
            fx = f"[0:v][1:v]xfade=transition={'wipedown' if vertical else 'wiperight'}:duration={min(1.2, d / 3):.2f}:offset=0.2,{fecho}"
        elif fundo_video and c["parte"] % 2 == 0:
            ent = ["-stream_loop", "-1", "-i", fundo_video] + img(cheio)
            fx = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},eq=brightness=-0.25[b];"
                  f"[1:v]format=rgba,colorkey={fundo}:0.03:0.02[t];[b][t]overlay,{fecho}")
        else:
            ent = ["-framerate", fps, "-i", cheio]
            sentido = f"n/{q}" if (n % 2 == 0) else f"(1-n/{q})"
            fx = (f"[0:v]scale={int(w * 1.05) // 2 * 2}:-2,loop=loop=-1:size=1:start=0,crop={w}:{h}:x='(iw-ow)*{sentido}':y='(ih-oh)/2',"
                  f"fade=t=in:d=0.25:color={fundo},{fecho}")
        ffmpeg([*ent, "-filter_complex", fx, "-map", "[v]", "-frames:v", q, "-r", fps, "-c:v", "libx264",
                "-preset", "veryfast", "-crf", "20", "-video_track_timescale", "15360", f"c{n:04d}.mp4"], cwd=pasta)

    with ThreadPoolExecutor(3) as ex:
        list(ex.map(cena, enumerate(cenas)))
    (pasta / "lista.txt").write_text("".join(f"file 'c{n:04d}.mp4'\n" for n in range(len(cenas))), encoding="utf-8")
    trilha(pasta / "trilha.wav", combo["ritmo"])
    ffmpeg(["-f", "concat", "-safe", "0", "-i", f"cenas_{nome}/lista.txt", "-i", voz["arquivo"],
            "-stream_loop", "-1", "-i", f"cenas_{nome}/trilha.wav", "-filter_complex",
            "[2:a]volume=0.07[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", voz["duracao"], f"{nome}.mp4"], cwd=ctx.pasta)
    return {"arquivo": f"{nome}.mp4", "srt": f"{nome}.srt", "cenas": len(cenas), "creditos": creditos}


def executar(ctx, entrada):
    r, voz, v = entrada["roteiro"], entrada["voz"]["longo"], ctx.cfg["video"]
    capa = {"tipo": "cartao", "titulo": r["gancho"], "texto": "", "unidade": "", "rotulos": [], "series": [], "eventos": [], "fatos": [], "broll": ""}
    blocos = [{**b, "visuais": ([capa] if n == 0 else []) + b["visuais"]} for n, b in enumerate(r["blocos"])]
    saida = montar(ctx, "longo", blocos, voz, entrada["combo"], entrada["dossie"], (v["largura"], v["altura"]))
    inicio = {}
    for f in voz["frases"]:
        inicio.setdefault(f["bloco"], f["ini"])
    saida["capitulos"] = [{"t": 0 if n == 0 else inicio[n], "titulo": b["titulo"]} for n, b in enumerate(r["blocos"])]
    return saida