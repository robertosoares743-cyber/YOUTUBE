from datetime import datetime
from zoneinfo import ZoneInfo

import requests

from .config import RAIZ, env
from .db import agora
from .erros import ErroModulo, FaltaCredencial

ESCOPOS = [
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]
TOKEN = RAIZ / "secrets" / "token.json"
BUSCA = 100  # unidades de cota de uma busca; as demais leituras custam 1


def cota_hoje(db):
    """Unidades gastas por este sistema desde a meia-noite da Califórnia, quando a cota do YouTube zera."""
    dia = datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()
    return db.todos("SELECT COALESCE(SUM(unidades),0) t FROM cota WHERE dia=?", (dia,))[0]["t"]


def gastar(ctx, metodo, unidades=1):
    """Registra o gasto antes da chamada e para quando passaria do teto do dia."""
    teto, gasto = ctx.cfg["cota"]["teto_diario"], cota_hoje(ctx.db)
    if gasto + unidades > teto:
        raise ErroModulo(f"cota do YouTube: {gasto} unidades hoje, e mais {unidades} passariam do teto de {teto} (cota.teto_diario). "
                         "Ela zera à meia-noite da Califórnia")
    dia = datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()
    ctx.db.exe("INSERT INTO cota VALUES(?,?,?,?)", (agora(), dia, metodo, unidades))


def ler(ctx, recurso, contar=True, **p):
    """Leitura pública pela chave, com a cota registrada. Devolve os itens. contar=False: quem chamou já registrou o gasto."""
    chave = env("YOUTUBE_API_KEY")
    if not chave:
        raise FaltaCredencial("YOUTUBE_API_KEY ausente: crie no Google Cloud e cole no arquivo .env")
    if contar:
        gastar(ctx, recurso, BUSCA if recurso == "search" else 1)
    try:
        r = requests.get(f"https://www.googleapis.com/youtube/v3/{recurso}", params=p, timeout=20, headers={"X-Goog-Api-Key": chave})
    except requests.RequestException as e:
        raise ErroModulo(f"YouTube sem resposta em {recurso} ({type(e).__name__})") from e
    if r.status_code == 404:
        return []  # canal sem lista de envios
    if not r.ok:
        try:
            motivo = r.json()["error"]["errors"][0]["reason"]
        except (ValueError, KeyError, IndexError):
            motivo = f"HTTP {r.status_code}"
        raise ErroModulo(f"YouTube recusou a leitura de {recurso}: {motivo}")
    return r.json().get("items", [])


def leitura():
    chave = env("YOUTUBE_API_KEY")
    if not chave:
        raise FaltaCredencial("YOUTUBE_API_KEY ausente: crie no Google Cloud e cole no arquivo .env")
    from googleapiclient.discovery import build
    return build("youtube", "v3", developerKey=chave, cache_discovery=False)


def consulta():
    """Leitura pela chave; sem ela, pelo login do canal."""
    return leitura() if env("YOUTUBE_API_KEY") else canal()


def credenciais(interativo=False):
    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    cred = Credentials.from_authorized_user_file(str(TOKEN), ESCOPOS) if TOKEN.exists() else None
    if cred and not cred.valid and cred.refresh_token:
        try:
            cred.refresh(Request())
        except RefreshError:
            cred = None
    if cred and cred.valid:
        TOKEN.write_text(cred.to_json(), encoding="utf-8")
        return cred
    if not interativo:
        raise FaltaCredencial(
            "Login do YouTube ausente ou expirado: rode `python main.py auth` "
            "(app OAuth em modo produção, senão expira em 7 dias)")
    segredo = RAIZ / (env("YOUTUBE_CLIENT_SECRETS") or "secrets/client_secret.json")
    if not segredo.exists():
        raise FaltaCredencial(f"Arquivo OAuth não encontrado em {segredo.relative_to(RAIZ)}")
    from google_auth_oauthlib.flow import InstalledAppFlow
    cred = InstalledAppFlow.from_client_secrets_file(str(segredo), ESCOPOS).run_local_server(port=0)
    TOKEN.parent.mkdir(exist_ok=True)
    TOKEN.write_text(cred.to_json(), encoding="utf-8")
    return cred


def canal():
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=credenciais(), cache_discovery=False)


def analytics():
    from googleapiclient.discovery import build
    return build("youtubeAnalytics", "v2", credentials=credenciais(), cache_discovery=False)