"""Agente 9: metadados e envio pela API oficial. Só declara publicado o que a API confirmar."""
import hashlib
import html
import json
import re
import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

from .. import gates, registro
from ..core import youtube
from ..core.db import agora
from ..core.erros import ErroModulo
from .a03_estrategista import PILARES, calendario


AVISO_IA = "Voz gerada por computador. Pesquisa, roteiro, edição e animações feitos com ajuda do Claude, da Anthropic."
ILUSTRACOES = "Ilustrações: Fluent Emoji, Microsoft (MIT), e desenhos próprios. Grifos, resumos e traduções na tela: do canal"  # aviso de bastidor fica aqui, nunca na imagem
MARCAS = "Marcas e logos pertencem aos seus donos e aparecem só para identificar as empresas. Sem vínculo com elas."


def _marca(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def _pessoa(nome):
    """"Bram Naus bramnaus" vira "Bram Naus"; endereço de perfil vira só o nome de usuário."""
    nome = re.sub(r"^https?://\S*?/(?:users/)?([^/\s]+?)(?:-\d+)?/?$", r"\1", nome.split("(")[0].strip())
    partes = nome.split()
    return " ".join(partes[:-1]) if len(partes) > 1 and re.fullmatch(r"[a-z0-9_.]+", partes[-1]) else nome


def _agrupados(itens):
    """Fotos do Commons por licença e autor; o número abre a página da obra, com título e original."""
    grupos = {}
    for c in itens:
        autor = re.split(r" from | - ", html.unescape(c["autor"]))[0].strip(" ,")
        autor = re.sub(r"^No machine-readable author provided\.\s*(.+?) assumed\b.*", r"\1", autor)
        grupos.setdefault(c["licenca"], {}).setdefault(autor, []).append(c["url"].rpartition("=")[2])
    linhas = ["Fotos do Wikimedia Commons, ajustadas para a tela. Para ver a obra, ponha o número no fim de https://commons.wikimedia.org/?curid="]
    for lic, autores in sorted(grupos.items()):
        partes = re.fullmatch(r"CC BY (\d\.\d)(?: (\w\w))?", lic, re.I)
        link = f" (https://creativecommons.org/licenses/by/{partes[1]}/{partes[2] + '/' if partes[2] else ''})" if partes else ""
        linhas.append(f"{lic}{link}: " + "; ".join(f"{a} {', '.join(n)}" for a, n in autores.items()))
    return linhas


def creditos(itens, curto=False):
    """Uma linha por obra que exige autoria; as de domínio público saem juntas, com os nomes de quem fez."""
    unicos = {c["url"]: c for c in itens if c["licenca"] != "própria"}.values()  # "desenhos próprios" já está na linha das ilustrações
    livre = [c for c in unicos if re.match(r"(cc0|public domain|pd\b|pexels)", c["licenca"], re.I)]
    junta = [c for c in unicos if curto and c not in livre and c["url"].startswith("https://commons.wikimedia.org/?curid=")]
    linhas = (_agrupados(junta) if junta else []) + [f"{c['obra']}: {c['autor']} ({c['licenca']}) {c['url']}" for c in unicos if c not in livre and c not in junta]
    nomes = sorted({_pessoa(c["autor"]) for c in livre if c["obra"].startswith(("Foto", "Vídeo"))}, key=str.lower)
    outros = [f"{c['obra']}: {c['autor']} ({c['licenca']})" for c in livre if not c["obra"].startswith(("Foto", "Vídeo"))]
    if curto:  # domínio público dispensa a lista de nomes
        outros = [f"{c['obra']} ({c['licenca']})" for c in livre if not c["obra"].startswith(("Foto", "Vídeo"))]
        outros += ["Demais fotos e vídeos: CC0, domínio público ou Pexels"] if nomes else []
    elif nomes:
        junto = ", ".join(nomes)
        if len(junto) > 700:
            junto = junto[:700].rsplit(",", 1)[0] + " e outros"
        outros.append(f"Fotos e vídeos de uso livre (CC0, domínio público ou Pexels): {junto}")
    return linhas + outros


def _fontes(fatos):
    """Uma linha por fonte. As contas do canal sobre uma fonte já listada vão juntas, sem repetir o endereço."""
    linhas = list(dict.fromkeys((f["fonte"], f["url"]) for f in fatos))
    listadas = {u for n, u in linhas if u and not n.startswith("Conta do canal: ")}
    contas = [n.partition(": ")[2] for n, u in linhas if n.startswith("Conta do canal: ") and u in listadas]
    saida = [f"{n}: {u}" if u else n for n, u in linhas if not (n.startswith("Conta do canal: ") and u in listadas)]
    return saida + (["Contas do canal, com os números dessas fontes: " + "; ".join(contas)] if contas else [])


def metadados(ctx, entrada):
    r, p, canal, tit = entrada["roteiro"], entrada["pauta"], ctx.cfg["canal"], entrada["titulo"]
    usados = {i for b in r["blocos"] for i in b["fatos"]} | {i for b in r["blocos"] for v in b["visuais"] for i in v.get("fatos", [])}
    fontes = _fontes([f for f in entrada["dossie"]["fatos"] if f["id"] in usados])
    caps = [f"{_marca(c['t'])} {c['titulo']}" for c in entrada["edicao"]["capitulos"]]
    tudo = ([tit["credito_capa"]] if tit.get("credito_capa") else []) + entrada["edicao"]["creditos"]  # cada Short leva os seus
    tag = lambda t: "#" + re.sub(r"\W", "", "".join(x[:1].upper() + x[1:] for x in t.split()))
    marcas = [tag(h) for h in tit.get("hashtags") or [p["empresa"], p["setor"], "negócios"]][:3]
    corpo = [r["cta"], "", tit.get("abertura_descricao") or r["tese"], ""]  # convite na primeira linha (CTA_INSCRICAO.md)
    if p["pilar"] == "E":
        corpo += ["IA na prática: sistema construído e testado de verdade, com empresas e valores fictícios.", ""]
    corpo += ["Capítulos", *caps, "", "Fontes"]
    fim = ["", canal["aviso"], AVISO_IA, MARCAS, "", " ".join(marcas)]
    texto = lambda n, curto: "\n".join(corpo + fontes[:n] + ["", "Créditos", *creditos(tudo, curto), ILUSTRACOES] + fim)
    n = len(fontes)
    curto = len(texto(n, False).encode("utf-8")) > 4900  # as fontes vêm antes: primeiro encurta os créditos, só depois tira fonte
    while len(texto(n, curto).encode("utf-8")) > 4980 and n:
        n -= 1
    falado = " ".join(b["narracao"] for b in r["blocos"]).lower()
    citados = [x for x in p["rivais"] if x.lower() in falado]  # tag só do que o vídeo trata
    tags, soma = [], 0
    for t in dict.fromkeys(x[:1].upper() + x[1:] for x in [p.get("pilar_nome") or PILARES[p["pilar"]], *([] if p["pilar"] == "E" else [p["empresa"], p["setor"]]), *citados, *tit.get("tags", []), *([] if p["setor"] in ("jogos", "games") else ["empresas"]), canal["nome"]]):
        if soma + len(t) + 2 <= 470:
            tags.append(t)
            soma += len(t) + 2
    return {"titulo": tit["escolhido"][:100], "descricao": re.sub(r"[<>]", "", texto(n, curto)), "tags": tags, "fontes_omitidas": len(fontes) - n,
            "sem_anuncio": gates.sem_anuncio(ctx.cfg, tudo)}


def descricao_short(ctx, s, titulo, link):
    """Os créditos do próprio Short vão nele, não só no vídeo longo."""
    produto = [ctx.cfg["produto"]["descricao"], ""] if not ctx.conta and gates.tem_produto(ctx.cfg, s) else []
    longo = [f"Vídeo completo: {link}", ""] if link else []  # Short avulso não tem vídeo completo para apontar
    fontes = ["Fontes:", *(f"- {f['fonte']}: {f['url']}" for f in s["fontes"]), ""] if s.get("fontes") else []
    return "\n".join([s.get("gancho") or titulo, "", *produto, *longo, *fontes, *creditos(s.get("creditos", [])), ILUSTRACOES,
                      ctx.cfg["canal"]["aviso"], AVISO_IA, MARCAS])[:4900]


def privacidade(ctx, enviados):
    pub = ctx.cfg["publicacao"]
    if not pub["auto_publish"]:
        return {"privacyStatus": "private"}, None
    if enviados < pub["nao_listados_iniciais"]:
        return {"privacyStatus": "unlisted"}, None
    if not pub.get("agendamento"):  # sem hora marcada, sobe privado e espera a ordem de postar
        return {"privacyStatus": "private"}, None
    ocupadas = {v["publicado"] for v in ctx.db.enviados()}
    vaga = next(v for v in calendario(ctx.cfg, 20) if v not in ocupadas)
    return {"privacyStatus": "private", "publishAt": vaga}, vaga


def cadencia(ctx, ja_no_dia, dia, tipo="longos"):
    """Cadência aprovada: 1 longo e 3 Shorts por dia. Acima disso, só com ordem nova do dono registrada em publicacao.lote_extra."""
    pub = ctx.cfg["publicacao"]
    extra = pub.get("lote_extra") or {}
    teto = pub.get(f"{tipo}_por_dia", 3) + (extra.get(tipo, 0) if str(extra.get("dia")) == dia else 0)
    if tipo == "shorts" and ja_no_dia >= (entregues := pub.get("shorts_entregues", 9)):  # nem com lote autorizado (PEDIDOS_E_ERROS.md, E28 e E34)
        raise ErroModulo(f"cadência: já há {ja_no_dia} Shorts no ar em {dia}, e do {entregues + 1}º em diante o YouTube não entregou nenhum. Fica pendente de postagem")
    if ja_no_dia >= teto:
        nome = "vídeo(s) longo(s)" if tipo == "longos" else "Short(s) avulso(s)"
        raise ErroModulo(f"cadência: {ja_no_dia} {nome} já publicados em {dia} e o aprovado é {teto} por dia. "
                         f"Lote acima disso só com ordem nova do Matheus registrada em publicacao.lote_extra (dia, {tipo}, ordem)")


def _conteudo(ctx, entrada):
    """Impressão digital de tudo o que vai ao ar: vídeos, capa, título e descrição."""
    h = hashlib.sha256(json.dumps([entrada["metadados"], [s["titulo"] for s in entrada["shorts"]]], ensure_ascii=False, sort_keys=True).encode())
    for nome in ("longo.mp4", "thumbnail.png", *(s["arquivo"] for s in entrada["shorts"])):
        if (arq := ctx.pasta / nome).exists():
            with open(arq, "rb") as f:
                h.update(hashlib.file_digest(f, "sha256").digest())
    return h.hexdigest()


def selar(ctx, entrada):
    """Chamado só depois de todas as travas passarem."""
    ctx.salvar("10_selo", {"conteudo": _conteudo(ctx, entrada), "quando": agora()})


def exigir_selo(ctx, entrada):
    """Nada sobe sem passar pelas travas, nem quando a publicação é chamada direto por um script da sessão, nem se a peça mudou depois de aprovada."""
    falhas, selo = [m for l in (ctx.ler("10_gates") or {}).values() for m in l], ctx.ler("10_selo")
    if falhas or not selo:
        raise ErroModulo(f"publicação recusada: {falhas[0] if falhas else 'a peça não passou pelas travas'}. Rode python main.py run --retomar {ctx.video_id}")
    if selo["conteudo"] != _conteudo(ctx, entrada):
        raise ErroModulo("publicação recusada: a peça mudou depois de aprovada nas travas; confira de novo antes de publicar")


def leitura(ctx, ref=None):
    """Nenhum lote novo sem ler o anterior: vídeo no ar há mais de 72 horas precisa ter métrica no banco."""
    if not ctx.cfg["publicacao"].get("exigir_leitura"):
        return
    ref, sem = ref or datetime.now(timezone.utc), []
    arq = ctx.raiz / "REGISTRO_PECAS.json"  # é nele que os Shorts são medidos: o banco só guarda o vídeo longo
    lido = datetime.strptime(json.loads(arq.read_text(encoding="utf-8"))["gerado"], "%d/%m/%Y, %Hh%M").replace(tzinfo=registro.SP) if arq.exists() else None
    if not lido or ref - lido > timedelta(hours=48):
        raise ErroModulo("leitura: o registro das peças no ar tem mais de 48 horas: rode python main.py registro e leia a tabela antes de publicar outro")
    for v in ctx.db.enviados():
        horas = (ref - datetime.fromisoformat(v["publicado"])).total_seconds() / 3600 if v["publicado"] else 0
        if 72 <= horas <= 336 and not ctx.db.todos("SELECT 1 FROM metricas WHERE video_id=?", (v["id"],)):
            sem.append(v["titulo"])
    if sem:
        raise ErroModulo(f"leitura: {len(sem)} vídeo(s) sem métrica registrada ({sem[0]}): rode python main.py analisar e leia o resultado antes de publicar outro")


def verificar(yt, vid, esperar=None):
    """A verificação do próprio YouTube: vídeo recusado ou com processamento falho volta a privado e o ciclo para."""
    pronto = (esperar or _processado)(yt, vid)
    st = (yt.videos().list(part="status", id=vid).execute().get("items") or [{}])[0].get("status", {})
    recusa = st.get("rejectionReason") or ("falha no processamento" if st.get("uploadStatus") in ("failed", "rejected") else None)
    if recusa:
        yt.videos().update(part="status", body={"id": vid, "status": {"privacyStatus": "private"}}).execute()
        raise ErroModulo(f"o YouTube recusou o vídeo {vid} ({recusa}): ele ficou privado e nada mais foi publicado")
    return {"processado": bool(pronto), "situacao": st.get("uploadStatus", "desconhecida")}


def pagina_publica(vid, titulo):
    """Conferência na página pública depois de publicar: o que o público vê bate com o que foi enviado?"""
    try:
        r = requests.get("https://www.youtube.com/oembed", params={"url": f"https://www.youtube.com/watch?v={vid}", "format": "json"}, timeout=20)
    except requests.RequestException as e:
        return f"página pública sem resposta ({type(e).__name__})"
    if r.status_code in (401, 403):
        return None  # privado ou agendado: ainda não há página pública para conferir
    if not r.ok:
        return f"página pública respondeu {r.status_code}"
    return None if r.json().get("title") == titulo else f"título na página pública difere do enviado: {r.json().get('title')}"


def _enviar(yt, arquivo, titulo, descricao, tags, status, categoria="27"):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    pedido = yt.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": titulo, "description": descricao, "tags": tags, "categoryId": categoria,
                          "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"}, "status": status},
        media_body=MediaFileUpload(str(arquivo), chunksize=16 * 1024 * 1024, resumable=True))
    try:
        r, quedas = None, 0
        while r is None:
            try:
                _, r = pedido.next_chunk(num_retries=4)
            except OSError as e:  # a rede caiu: o mesmo pedido continua de onde parou; um pedido novo deixaria um vídeo vazio no canal
                quedas += 1
                if quedas > 6:
                    raise ErroModulo(f"a internet caiu no envio de {arquivo.name}: confira no Studio se ficou um vídeo incompleto antes de enviar de novo") from e
                time.sleep(10)
    except HttpError as e:
        if "uploadLimitExceeded" in str(e):
            raise ErroModulo(f"o canal chegou ao limite de envios do YouTube neste período; {arquivo.name} e os seguintes ficaram "
                             "de fora. Rode de novo mais tarde: o envio continua daqui, sem repetir o que já subiu") from e
        raise ErroModulo(f"YouTube recusou o envio de {arquivo.name}: {e.reason}") from e
    return r["id"]


def _processado(yt, sid, limite=600, pausa=10):
    """Espera o YouTube terminar de processar o vídeo; antes disso, ele troca a capa vertical por um quadro qualquer."""
    fim = time.monotonic() + limite
    while True:
        itens = yt.videos().list(part="processingDetails", id=sid).execute().get("items", [])
        if itens and itens[0].get("processingDetails", {}).get("processingStatus") == "succeeded":
            return True
        if time.monotonic() >= fim:
            return False
        time.sleep(pausa)


def _capa_do_short(ctx, yt, s, feito):
    """Envia a capa vertical do Short e devolve a pendência, ou None. Ao retomar, não repete a que já entrou."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    if feito.get("capa"):
        return None
    arq = ctx.pasta / s["capa"] if s.get("capa") else None
    motivo = "arquivo da capa não encontrado"
    if arq and arq.exists():
        try:
            if _processado(yt, feito["id"]):
                yt.thumbnails().set(videoId=feito["id"], media_body=MediaFileUpload(str(arq), mimetype="image/jpeg")).execute()
                feito["capa"] = True
                return None
            motivo = "o YouTube ainda não terminou de processar o vídeo"
        except HttpError as e:
            motivo = e.reason
    ctx.aviso(f"Publicador: capa do short {feito['n']} não foi aplicada ({motivo})")
    return f"capa do short {feito['n']}: {motivo}"


def _comentar(ctx, yt, vid, texto):
    """Escreve o comentário do canal no vídeo, se ele ainda não está lá, e devolve o id dele. Outro comentário do canal já serve, menos no Short do
    produto: nele o que vale é o que leva o endereço da planilha."""
    p, canal = ctx.cfg.get("produto") or {}, None
    site = re.sub(r"^https?://|/$", "", p.get("pagina", ""))
    marca = site if site and site in texto else ""
    for c in yt.commentThreads().list(part="snippet", videoId=vid, maxResults=100, textFormat="plainText").execute().get("items", []):
        x = c["snippet"]["topLevelComment"]["snippet"]
        canal = canal or yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
        if (x.get("authorChannelId") or {}).get("value") == canal and marca in (x.get("textOriginal") or x["textDisplay"]):
            return c["id"]
    return yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": vid, "topLevelComment": {
        "snippet": {"textOriginal": texto}}}}).execute()["id"]


def _no_youtube(s):
    return f"{s['titulo'][:90]} #Shorts"


def comentarios_escritos(ctx):
    """{título no YouTube: comentário} dos roteiros guardados. É por ele que o Short agendado ganha o próprio comentário quando entra no ar."""
    textos = {}
    for arq in [*ctx.raiz.glob("roteiros/*/05_roteiro.json"), *ctx.raiz.glob("output/*/05_roteiro.json")]:
        for s in json.loads(arq.read_text(encoding="utf-8")).get("shorts") or []:
            if s.get("comentario"):
                textos[_no_youtube(s)] = s["comentario"]
    return textos


def _ultimos(yt):
    lista = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in yt.playlistItems().list(part="contentDetails", playlistId=lista, maxResults=50).execute().get("items", [])]
    return yt.videos().list(part="snippet,status", id=",".join(ids)).execute().get("items", []) if ids else []


def comentar_no_ar(ctx, yt, videos=None):
    """Todo Short postado ganha comentário do canal (Matheus, 30/12/2026). Agendado, ele recusa comentário enquanto está privado: esta passada acha os que
    já entraram no ar. Devolve [(título, link do comentário)] dos que ganharam agora ou já tinham, para fixar na tela do YouTube."""
    from googleapiclient.errors import HttpError
    if ctx.conta:
        return []
    p, textos, feitos = ctx.cfg.get("produto") or {}, comentarios_escritos(ctx), []
    recente = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
    for v in _ultimos(yt) if videos is None else videos:
        if v["status"]["privacyStatus"] != "public":
            continue
        titulo = v["snippet"]["title"]
        texto = p["comentario"] if p and p["nome"] in v["snippet"]["description"] else textos.get(titulo)
        if not texto:
            if "#Shorts" in titulo and v["snippet"].get("publishedAt", "") > recente:
                ctx.aviso(f"Short no ar sem comentário escrito no roteiro: '{titulo}'")
            continue
        try:
            feitos.append((titulo, f"https://www.youtube.com/watch?v={v['id']}&lc={_comentar(ctx, yt, v['id'], texto)}"))
        except HttpError as e:
            ctx.aviso(f"Comentário não entrou em '{titulo}' ({e.reason})")
    return feitos


def acompanhar(ctx, yt, ate, pausa=60):
    """Fica de plantão até `ate` (com fuso): assim que um Short agendado entra no ar, comenta. Devolve o mesmo que comentar_no_ar."""
    feitos = {}
    while True:
        videos = _ultimos(yt)
        novos = [v for v in videos if v["snippet"]["title"] not in feitos]
        for titulo, link in comentar_no_ar(ctx, yt, novos):
            feitos[titulo] = link
            print(f"{titulo}: {link}", flush=True)
        horas = sorted(datetime.fromisoformat(v["status"]["publishAt"].replace("Z", "+00:00")) for v in videos
                       if v["status"]["privacyStatus"] == "private" and v["status"].get("publishAt"))
        if not horas or horas[0] > ate:
            return list(feitos.items())
        time.sleep(max(pausa, (horas[0] - datetime.now(timezone.utc)).total_seconds() + pausa))


def _comentario_do_canal(ctx, yt, n, s, feito):
    """Comenta no Short recém-postado e devolve o que falta. A API do YouTube não fixa comentário: isso é feito na tela."""
    from googleapiclient.errors import HttpError
    if ctx.conta:  # o produto e os textos são do dono deste canal, não das outras contas
        return None
    texto = ctx.cfg["produto"]["comentario"] if gates.tem_produto(ctx.cfg, s) else s.get("comentario")
    if not texto:
        return None
    if not feito.get("comentario"):
        try:
            feito["comentario"] = _comentar(ctx, yt, feito["id"], texto)
        except HttpError as e:  # vídeo agendado ou ainda privado não recebe comentário: comentar_no_ar cuida dele quando entrar no ar
            ctx.aviso(f"Publicador: o comentário não entrou no short {n} ({e.reason})")
            return f"comentário do short {n}: {e.reason}"
    return None if feito.get("fixado") else f"fixar o comentário do short {n}: https://www.youtube.com/watch?v={feito['id']}&lc={feito['comentario']}"


def _playlist(yt, nome):
    req = yt.playlists().list(part="snippet", mine=True, maxResults=50)
    while req:
        r = req.execute()
        for i in r.get("items", []):
            if i["snippet"]["title"] == nome:
                return i["id"]
        req = yt.playlists().list_next(req, r)
    return yt.playlists().insert(part="snippet,status", body={
        "snippet": {"title": nome}, "status": {"privacyStatus": "public"}}).execute()["id"]


def avulso(ctx, yt, entrada, no_dia, quando=None):
    """Publica Short sem vídeo longo (ordem do Matheus, 30/12/2026). Exige o mesmo selo das travas; `quando` (com fuso) agenda em vez de publicar.
    `no_dia` são os Shorts que o canal já tem no dia da postagem, contados no próprio YouTube."""
    if quando and not ctx.cfg["publicacao"].get("agendamento"):
        raise ErroModulo("agendamento desligado pelo Matheus em 30/12/2026: a peça fica pendente de postagem até ele mandar postar")
    exigir_selo(ctx, entrada)
    shorts, pendente, meta = ctx.ler("09_shorts") or [], [], entrada["metadados"]
    for n, s in enumerate(entrada["shorts"], 1):
        feito = next((x for x in shorts if x["n"] == n), None)
        if not feito:
            leitura(ctx)
            dia = (quando or datetime.now(ZoneInfo(ctx.cfg["canal"]["fuso"]))).date().isoformat()
            cadencia(ctx, no_dia + n - 1, dia, "shorts")
            st = {"privacyStatus": "private", "publishAt": quando.astimezone(timezone.utc).isoformat()} if quando else {"privacyStatus": "public"}
            sid = _enviar(yt, ctx.pasta / s["arquivo"], _no_youtube(s), meta["descricoes"][n - 1], meta["tags"],
                          {**st, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": ctx.cfg["publicacao"]["marcar_sintetico"]})
            feito = {"n": n, "id": sid, "link": f"https://youtu.be/{sid}", "agendado": quando.isoformat() if quando else None}
            shorts.append(feito)
            ctx.salvar("09_shorts", shorts)
        falado = {**(entrada["roteiro"]["shorts"][n - 1]), **s}
        pendente += [x for x in (_capa_do_short(ctx, yt, s, feito), _comentario_do_canal(ctx, yt, n, falado, feito)) if x]
        ctx.salvar("09_shorts", shorts)
        feito["verificacao"] = verificar(yt, feito["id"])
    return {"shorts": shorts, "pendente": pendente}


def publicar_pendente(ctx, yt, no_dia):
    """Põe no ar, por ordem do Matheus, o Short que já está no canal como privado e sem hora ("pendente" no 09_shorts). O comentário sai na mesma hora.
    A peça vale pelo selo que ganhou quando subiu; o vídeo no canal não muda."""
    falhas = [m for l in (ctx.ler("10_gates") or {}).values() for m in l]
    if falhas or not ctx.ler("10_selo"):
        raise ErroModulo(f"publicação recusada: {falhas[0] if falhas else 'a peça não passou pelas travas'}")
    if (nova := ctx.raiz / "roteiros" / ctx.video_id / "substituido_por.txt").exists():
        raise ErroModulo(f"publicação recusada: esta versão foi refeita e quem vai ao ar é {nova.read_text(encoding='utf-8').strip()}")
    shorts, falado, falta = ctx.ler("09_shorts") or [], ctx.ler("05_roteiro")["shorts"], []
    dia = datetime.now(ZoneInfo(ctx.cfg["canal"]["fuso"])).date().isoformat()
    for k, feito in enumerate(x for x in shorts if x.get("pendente")):
        cadencia(ctx, no_dia + k, dia, "shorts")
        st = yt.videos().list(part="status", id=feito["id"]).execute()["items"][0]["status"]
        yt.videos().update(part="status", body={"id": feito["id"], "status": {
            **{c: st[c] for c in ("license", "embeddable", "publicStatsViewable") if c in st}, "privacyStatus": "public",
            "selfDeclaredMadeForKids": False, "containsSyntheticMedia": ctx.cfg["publicacao"]["marcar_sintetico"]}}).execute()
        feito.pop("pendente")
        ctx.salvar("09_shorts", shorts)
        if x := _comentario_do_canal(ctx, yt, feito["n"], falado[feito["n"] - 1], feito):
            falta.append(x)
        ctx.salvar("09_shorts", shorts)
    return {"shorts": shorts, "pendente": falta}


def executar(ctx, entrada):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    exigir_selo(ctx, entrada)
    meta, pauta = entrada["metadados"], entrada["pauta"]
    categoria = pauta.get("categoria", "27")  # 27 é Educação; 20, Jogos
    linha = ctx.db.todos("SELECT youtube_id FROM videos WHERE id=?", (ctx.video_id,))
    vid = linha[0]["youtube_id"] if linha else None
    anteriores = len([v for v in ctx.db.enviados() if v["id"] != ctx.video_id])
    status, vaga = privacidade(ctx, anteriores)
    fixo = {"selfDeclaredMadeForKids": False, "containsSyntheticMedia": ctx.cfg["publicacao"]["marcar_sintetico"]}
    yt = youtube.canal(ctx.conta) if ctx.conta else youtube.canal()  # vídeo de um canal nunca sai pelo login de outro
    if not vid:
        dia = datetime.now(ZoneInfo(ctx.cfg["canal"]["fuso"])).date().isoformat()
        leitura(ctx)
        cadencia(ctx, registro.hoje(registro.pecas(ctx.raiz), ctx.cfg["contas"][ctx.conta]["nome"] if ctx.conta else ctx.cfg["canal"]["nome"], "longo", dia), dia)
        vid = _enviar(yt, ctx.pasta / "longo.mp4", meta["titulo"], meta["descricao"], meta["tags"], {**status, **fixo}, categoria)
        ctx.db.salvar_video(ctx.video_id, titulo=meta["titulo"], youtube_id=vid, publicado=vaga or agora(), status="enviado")
    pendente = []
    passos = {
        "thumbnail": lambda: yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(ctx.pasta / "thumbnail.png"))).execute(),
        "legendas": lambda: yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "pt-BR", "name": "Português"}},
                                                 media_body=MediaFileUpload(str(ctx.pasta / "longo.srt"), mimetype="application/octet-stream")).execute(),
        "playlist": lambda: yt.playlistItems().insert(part="snippet", body={"snippet": {
            "playlistId": _playlist(yt, pauta.get("pilar_nome") or PILARES[pauta["pilar"]]),
            "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute(),
    }
    feitos = ctx.ler("09_passos") or []  # ao retomar, não repete legenda nem item de playlist
    for nome, passo in passos.items():
        if nome in feitos:
            continue
        try:
            passo()
            feitos.append(nome)
            ctx.salvar("09_passos", feitos)
        except HttpError as e:
            pendente.append(f"{nome}: {e.reason}")
            ctx.aviso(f"Publicador: {nome} não foi aplicado ({e.reason})")
    verificacao = verificar(yt, vid)  # antes dos Shorts: vídeo recusado para o ciclo aqui
    if not verificacao["processado"]:
        pendente.append("verificação: o YouTube ainda não terminou de processar o vídeo longo")
    shorts, falado = ctx.ler("09_shorts") or [], (entrada.get("roteiro") or {}).get("shorts") or []
    completo = lambda n, s: {**(falado[n - 1] if n <= len(falado) else {}), **s}
    for n, s in enumerate(entrada["shorts"], 1):
        feito = next((x for x in shorts if x["n"] == n), None)
        if not feito:
            st = dict(status)
            if vaga:
                horas = ctx.cfg["publicacao"]["horas_shorts"]
                h, m = map(int, horas[(n - 1) % len(horas)].split(":"))
                st["publishAt"] = (datetime.fromisoformat(vaga) + timedelta(days=1)).replace(hour=h, minute=m).astimezone(timezone.utc).isoformat()
            sid = _enviar(yt, ctx.pasta / s["arquivo"], _no_youtube(s),
                          descricao_short(ctx, completo(n, s), meta["titulo"], f"https://youtu.be/{vid}"), meta["tags"], {**st, **fixo}, categoria)
            feito = {"n": n, "id": sid, "link": f"https://youtu.be/{sid}"}
            shorts.append(feito)
            ctx.salvar("09_shorts", shorts)
    for n, s in enumerate(entrada["shorts"], 1):  # só depois de todos os envios: enquanto isso, os primeiros já processam
        if falta := _capa_do_short(ctx, yt, s, next(x for x in shorts if x["n"] == n)):
            pendente.append(falta)
        if falta := _comentario_do_canal(ctx, yt, n, completo(n, s), next(x for x in shorts if x["n"] == n)):
            pendente.append(falta)
        ctx.salvar("09_shorts", shorts)
    itens = yt.videos().list(part="status", id=vid).execute().get("items", [])
    if not itens:
        raise ErroModulo(f"Envio não confirmado: o YouTube não encontrou o vídeo {vid}")
    st = itens[0]["status"]
    return {"simulado": False, "youtube_id": vid, "link": f"https://youtu.be/{vid}", "privacidade": st["privacyStatus"],
            "processamento": st["uploadStatus"], "agendado_para": vaga, "shorts": shorts,
            "verificacao": verificacao, "pendente": pendente + ([p] if (p := pagina_publica(vid, meta["titulo"])) else [])}