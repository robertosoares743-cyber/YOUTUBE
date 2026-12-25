"""Agente 7: narração frase a frase, o que dá o tempo exato das legendas."""
import base64
import hashlib
import os
import re
import shutil
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from ..direcao import falas
from ..core import custos
from ..core.config import env
from ..core.erros import ErroModulo, FaltaCredencial
from ..core.fala import por_extenso

SAPI = r"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice($args[1]); $s.Rate = [int]$args[2]
$f = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(24000, 'Sixteen', 'Mono')
$n = 0
foreach ($l in [IO.File]::ReadAllLines((Join-Path $args[0] 'frases.txt'), [Text.Encoding]::UTF8)) {
  $s.SetOutputToWaveFile((Join-Path $args[0] ('{0:d4}.wav' -f $n)), $f); $s.Speak($l); $n++
}
$s.Dispose()
"""


def frases(texto):
    partes = re.split(r"(?<=[.!?…])\s+(?=[A-ZÀ-Ú0-9\"“])", re.sub(r"\s+", " ", texto).strip())
    saida = []
    for p in partes:
        if saida and re.search(r"\b(S\.A|Sr|Sra|Dr|Dra|vs|[A-Z])\.$", saida[-1]):
            saida[-1] += " " + p
        elif p:
            saida.append(p)
    return saida


def _gravar(arq, som, taxa):
    with wave.open(str(arq), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(taxa)
        w.writeframes(som.tobytes())


def _local(ctx, textos, pasta):
    """Voz Supertonic: roda na própria máquina, sem chave nem custo. O modelo é baixado só na primeira vez."""
    cfg, nucleos = ctx.cfg["voz"], os.cpu_count() or 2
    try:
        from supertonic import TTS
        tts = TTS(model=cfg["local_modelo"], intra_op_num_threads=min(3, nucleos))
        estilo = tts.get_voice_style(cfg["local_voz"])
    except Exception as e:
        raise ErroModulo(f"A voz local não carregou: {type(e).__name__}: {str(e)[:200]}") from e

    def falar(item):
        n, texto = item
        som, _ = tts.synthesize(por_extenso(texto), voice_style=estilo, lang="pt",
                                total_steps=cfg["local_passos"], speed=cfg["local_velocidade"])
        som = np.asarray(som, dtype=np.float32).ravel()
        _gravar(pasta / f"{n:04d}.wav", (np.clip(som, -1, 1) * 32000).astype(np.int16), tts.sample_rate)

    # cada frase fica guardada pelo que ela diz: mudar uma linha do roteiro só regrava essa linha
    guardada = lambda t: pasta / (hashlib.sha1("|".join(map(str, (cfg["local_voz"], cfg["local_passos"], cfg["local_velocidade"], por_extenso(t)))).encode()).hexdigest()[:20] + ".frase")
    novas = [(n, t) for n, t in enumerate(textos) if not guardada(t).exists()]
    with ThreadPoolExecutor(max(1, nucleos // 4)) as ex:
        list(ex.map(falar, novas))
    for n, t in novas:
        shutil.copyfile(pasta / f"{n:04d}.wav", guardada(t))
    for n, t in enumerate(textos):
        shutil.copyfile(guardada(t), pasta / f"{n:04d}.wav")


def _google(ctx, textos, pasta):
    cfg = ctx.cfg["voz"]
    total = sum(map(len, textos))
    usd = total * ctx.cfg["custos"]["tts_google_por_milhao"] / 1e6
    custos.reservar(ctx, usd, "voz")
    for n, t in enumerate(textos):
        r = requests.post("https://texttospeech.googleapis.com/v1/text:synthesize", timeout=60,
                          headers={"X-Goog-Api-Key": env("GOOGLE_TTS_API_KEY")},
                          json={"input": {"text": t}, "voice": {"languageCode": "pt-BR", "name": cfg["google_voz"]},
                                "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 24000}})
        if r.status_code != 200:
            raise ErroModulo(f"Voz Google: erro HTTP {r.status_code}")
        (pasta / f"{n:04d}.wav").write_bytes(base64.b64decode(r.json()["audioContent"]))
    custos.registrar(ctx, "voz_google", usd, f"{total} caracteres")


def _sapi(ctx, textos, pasta):
    if sys.platform != "win32":
        raise FaltaCredencial("a voz do Windows não existe neste sistema; use voz.provedor: local")
    cfg = ctx.cfg["voz"]
    (pasta / "frases.txt").write_text("\n".join(textos), encoding="utf-8")
    (pasta / "voz.ps1").write_text(SAPI, encoding="utf-8-sig")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(pasta / "voz.ps1"),
                        str(pasta), cfg["sapi_voz"], str(cfg["sapi_velocidade"])],
                       capture_output=True, text=True, timeout=900)
    if r.returncode:
        raise ErroModulo(f"Voz local falhou: {r.stderr.strip()[:300]}")


def _ler(arq):
    with wave.open(str(arq)) as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ErroModulo(f"Voz: formato inesperado em {arq.name}")
        return w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)


def narrar(ctx, blocos, nome):
    """blocos: lista de textos. Devolve o áudio e o tempo de cada frase."""
    textos, donos = [], []
    for n, b in enumerate(blocos):
        for f in frases(b):
            textos.append(f)
            donos.append(n)
    pasta = ctx.pasta / f"voz_{nome}"
    pasta.mkdir(exist_ok=True)
    prov = ctx.cfg["voz"]["provedor"]
    if prov == "auto":
        prov = "google" if env("GOOGLE_TTS_API_KEY") else "local"
    if prov == "sapi":
        ctx.aviso("Narração com a voz do Windows, que soa robótica")
    {"google": _google, "local": _local, "sapi": _sapi}[prov](ctx, textos, pasta)
    pausa, partes, t, linhas = ctx.cfg["voz"]["pausa_s"], [], 0.0, []
    for n, texto in enumerate(textos):
        taxa, som = _ler(pasta / f"{n:04d}.wav")
        ativos = np.flatnonzero(np.abs(som) > 200)
        if not len(ativos):
            raise ErroModulo(f"Voz: frase sem som ({texto[:40]})")
        som = som[max(ativos[0] - taxa // 50, 0):ativos[-1] + taxa // 20]
        dur = len(som) / taxa
        linhas.append({"bloco": donos[n], "texto": texto, "ini": round(t, 3), "fim": round(t + dur, 3)})
        extra = pausa * (2.5 if n + 1 < len(textos) and donos[n + 1] != donos[n] else 1)
        partes += [som, np.zeros(int(extra * taxa), np.int16)]
        t += dur + int(extra * taxa) / taxa
    audio = np.concatenate(partes)
    _gravar(ctx.pasta / f"{nome}.wav", audio, taxa)
    return {"provedor": prov, "arquivo": f"{nome}.wav", "duracao": round(len(audio) / taxa, 3), "frases": linhas}


def executar(ctx, roteiro):
    return {"longo": narrar(ctx, falas(roteiro), "narracao"),
            "shorts": [narrar(ctx, [s["gancho"] + " " + s["narracao"]], f"short{n}")
                       for n, s in enumerate(roteiro["shorts"], 1)]}