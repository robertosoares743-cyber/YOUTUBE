from .config import RAIZ, env
from .erros import FaltaCredencial

ESCOPOS = [
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]
TOKEN = RAIZ / "secrets" / "token.json"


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