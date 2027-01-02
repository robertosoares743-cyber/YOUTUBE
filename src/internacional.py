"""Versão em outro idioma de uma peça pronta: legenda revisada, narração dublada e título/descrição traduzidos (INTERNACIONAL.md).

A tradução é escrita por quem revisa (uma frase para cada frase da narração original) em output/ID/<peça>.<idioma>.json:
  {"titulo": ..., "descricao": ..., "texto_capa": ..., "frases": [...]}
Daqui saem <peça>.<idioma>.srt e <peça>.<idioma>.wav, com a mesma duração da peça. O envio usa só a API oficial:
legenda e título/descrição por idioma. A faixa de áudio e a capa por idioma só entram pelo YouTube Studio > Idiomas.
"""
import re
import wave

import numpy as np

from .agents import a07_voz
from .core.erros import ErroModulo

FOLGA = 0.05   # segundos de silêncio antes da frase seguinte
APERTO = 0.72  # o quanto a fala pode acelerar para caber no tempo da original; abaixo disso a frase precisa ser encurtada


def viaja(cfg, pilar_ou_tema):
    """Só tema que viaja ganha outro idioma; assunto só brasileiro fica em português."""
    return str(pilar_ou_tema).lower() in [t.lower() for t in cfg["internacional"]["temas"]]


def _numeros(t):
    t = re.sub(r"(?<![\d.,])(\d{1,3}) (?:mil|thousand)\b", r"\g<1>000", t, flags=re.I)  # "200 mil" e "$200,000" são o mesmo número
    return sorted(re.sub(r"[.,]", "", n).lstrip("0") or "0" for n in re.findall(r"\d[\d.,]*\d|\d", t))


def conferir(cfg, frases, trad, idioma, so_legenda=False):
    """A tradução acompanha a original frase a frase e não muda número nenhum. Voz sem licença registrada não dubla.
    Medida convertida (2 km = a mile) é declarada no campo "equivale" da tradução: {"número da frase": "por quê"}.

    so_legenda: só a faixa de legenda opcional, que vai em todo vídeo (pedido do Matheus, 29/12/2026); dispensa voz, título e descrição."""
    erros, voz = [], cfg["voz"].get(f"piper_voz_{idioma}")
    if idioma not in cfg["internacional"]["idiomas"]:
        erros.append(f"idioma {idioma} fora de internacional.idiomas")
    if not so_legenda and (not voz or voz not in a07_voz.LICENCAS):
        erros.append(f"sem voz com licença registrada para {idioma} (voz.piper_voz_{idioma} e a07_voz.LICENCAS)")
    if len(trad.get("frases", [])) != len(frases):
        return erros + [f"a tradução tem {len(trad.get('frases', []))} frases e a narração original tem {len(frases)}"]
    for n, (f, t) in enumerate(zip(frases, trad["frases"]), 1):
        if _numeros(t) != _numeros(f["texto"]) and not (trad.get("equivale") or {}).get(str(n)):
            erros.append(f"frase {n}: os números da tradução ({', '.join(_numeros(t)) or 'nenhum'}) não batem com os da original ({', '.join(_numeros(f['texto'])) or 'nenhum'})")
    if so_legenda:
        return erros
    if not trad.get("titulo") or len(trad["titulo"]) > 100:
        erros.append("título traduzido ausente ou com mais de 100 caracteres")
    if not trad.get("descricao"):
        erros.append("descrição traduzida ausente")
    return erros


def _tempo(t):
    h, r = divmod(int(round(t * 1000)), 3600000)
    m, r = divmod(r, 60000)
    return f"{h:02d}:{m:02d}:{r // 1000:02d},{r % 1000:03d}"


def legenda(frases, textos):
    return "".join(f"{n}\n{_tempo(f['ini'])} --> {_tempo(f['fim'])}\n{t}\n\n" for n, (f, t) in enumerate(zip(frases, textos), 1))


def _falar(tts, ajuste_de, texto, ritmo):
    som = np.concatenate([c.audio_int16_array for c in tts.synthesize(texto, ajuste_de(ritmo))]).astype(np.int16)
    ativos = np.flatnonzero(np.abs(som) > 200)  # sem o silêncio das pontas, que roubaria o tempo da frase
    return som[max(ativos[0] - 400, 0):ativos[-1] + 1000] if len(ativos) else som


def dublar(ctx, frases, textos, duracao, voz, destino, sintetizar=None):
    """Cada frase traduzida ocupa o tempo da frase original; a faixa sai com a duração exata da peça."""
    if sintetizar is None:
        from piper_tts import PiperVoice, SynthesisConfig
        tts = PiperVoice.load(str(a07_voz.modelo_piper(voz)))
        taxa, sintetizar = tts.config.sample_rate, lambda t, ritmo: _falar(tts, lambda r: SynthesisConfig(length_scale=r), t, ritmo)
    else:
        taxa = 22050
    faixa, apertadas = np.zeros(int(round(duracao * taxa)) + 1, np.int16), []
    for n, (f, t) in enumerate(zip(frases, textos)):
        fim = frases[n + 1]["ini"] if n + 1 < len(frases) else duracao
        vaga = max(fim - f["ini"] - FOLGA, 0.2)
        som = sintetizar(t, 1.0)
        if len(som) / taxa > vaga:
            ritmo = vaga / (len(som) / taxa) * 0.98
            if ritmo < APERTO:
                raise ErroModulo(f"frase {n + 1} em {voz}: a tradução leva {len(som) / taxa:.1f} s e a original só dá {vaga:.1f} s. Encurte: {t}")
            som = sintetizar(t, ritmo)[:int(vaga * taxa)]
            apertadas.append(n + 1)
        ini = int(f["ini"] * taxa)
        faixa[ini:ini + len(som)] = som[:len(faixa) - ini]
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(taxa)
        w.writeframes(faixa.tobytes())
    return {"arquivo": destino.name, "duracao": round(len(faixa) / taxa, 3), "apertadas": apertadas, **a07_voz.ficha(ctx.cfg, "piper", voz)}


def gerar(ctx, peca, voz_pt, idioma="en", sintetizar=None, so_legenda=False):
    """peca: "longo" ou "short3". voz_pt: a narração original dessa peça, como o agente de voz devolveu (frases com tempo)."""
    trad = ctx.ler(f"{peca}.{idioma}")
    if not trad:
        raise ErroModulo(f"falta a tradução revisada em output/{ctx.video_id}/{peca}.{idioma}.json")
    if erros := conferir(ctx.cfg, voz_pt["frases"], trad, idioma, so_legenda):
        raise ErroModulo("tradução reprovada: " + "; ".join(erros))
    (ctx.pasta / f"{peca}.{idioma}.srt").write_text(legenda(voz_pt["frases"], trad["frases"]), encoding="utf-8")
    if so_legenda:
        r = {"peca": peca, "idioma": idioma, "legenda": f"{peca}.{idioma}.srt", "so_legenda": True}
        ctx.salvar(f"{peca}.{idioma}.pronto", r)
        return r
    faixa = dublar(ctx, voz_pt["frases"], trad["frases"], voz_pt["duracao"], ctx.cfg["voz"][f"piper_voz_{idioma}"], ctx.pasta / f"{peca}.{idioma}.wav", sintetizar)
    r = {"peca": peca, "idioma": idioma, "titulo": trad["titulo"], "legenda": f"{peca}.{idioma}.srt", "faixa": faixa,
         "manual": ["faixa de áudio: YouTube Studio > Idiomas > Adicionar idioma > Áudio (o canal precisa dos recursos avançados)",
                    "capa no idioma: YouTube Studio > Idiomas (a API não envia)"]}
    ctx.salvar(f"{peca}.{idioma}.pronto", r)
    return r


def enviar(yt, video_id, trad, srt, idioma="en"):
    """Pela API oficial: legenda revisada e título/descrição no idioma. O vídeo precisa ter idioma padrão (o publicador já põe pt-BR)."""
    from googleapiclient.http import MediaFileUpload
    atuais = (yt.videos().list(part="localizations,snippet", id=video_id).execute().get("items") or [None])[0]
    if not atuais:
        raise ErroModulo(f"o YouTube não encontrou o vídeo {video_id}")
    loc = atuais.get("localizations", {})
    if trad.get("titulo") and trad.get("descricao"):  # sem eles, vai só a faixa de legenda
        if not atuais["snippet"].get("defaultLanguage"):
            raise ErroModulo(f"o vídeo {video_id} não tem idioma padrão: defina pt-BR no YouTube Studio antes de traduzir")
        loc = {**loc, idioma: {"title": trad["titulo"][:100], "description": trad["descricao"][:4900]}}
        yt.videos().update(part="localizations", body={"id": video_id, "localizations": loc}).execute()
    feitas = [c["snippet"]["language"] for c in yt.captions().list(part="snippet", videoId=video_id).execute().get("items", [])
              if c["snippet"].get("trackKind", "").lower() != "asr"]  # a automática do YouTube não conta como nossa
    if idioma not in feitas:
        yt.captions().insert(part="snippet", body={"snippet": {"videoId": video_id, "language": idioma, "name": {"en": "English", "es": "Español", "pt-BR": "Português"}.get(idioma, idioma)}},
                             media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream")).execute()
    return {"video": video_id, "idioma": idioma, "titulo": loc.get(idioma, {}).get("title"), "legenda": True}
