import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from .erros import ErroModulo


def ferramenta(nome):
    achado = shutil.which(nome)
    if achado:
        return achado
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    achados = sorted(base.glob(f"Gyan.FFmpeg*/**/{nome}.exe")) if base.exists() else []
    if not achados:
        raise ErroModulo(f"{nome} não encontrado: instale o FFmpeg (veja o README)")
    return str(achados[-1])


def ffmpeg(args, cwd=None):
    r = subprocess.run([ferramenta("ffmpeg"), "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
                       cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise ErroModulo(f"FFmpeg falhou: {r.stderr.strip()[-600:]}")


def sondar(arq):
    r = subprocess.run([ferramenta("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(arq)],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise ErroModulo(f"Arquivo de vídeo ilegível: {Path(arq).name}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    return {"duracao": float(d["format"]["duration"]), "largura": v and v["width"], "altura": v and v["height"],
            "audio": bool(a)}


def volume_medio(arq):
    r = subprocess.run([ferramenta("ffmpeg"), "-hide_banner", "-i", str(arq), "-vn", "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    linha = next((l for l in r.stderr.splitlines() if "mean_volume" in l), None)
    return float(linha.split("mean_volume:")[1].split()[0]) if linha else -99.0


def congelados(arq, limite):
    """Trechos em que a imagem não muda por mais de `limite` segundos: [(início, duração)]."""
    r = subprocess.run([ferramenta("ffmpeg"), "-hide_banner", "-i", str(arq), "-an", "-vf", f"fps=5,scale=480:-2,freezedetect=n=0.0003:d={limite}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ini = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
    dur = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", r.stderr)]
    return [(i, dur[k] if k < len(dur) else limite) for k, i in enumerate(ini)]
