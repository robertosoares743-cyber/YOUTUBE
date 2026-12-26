"""Agente 6: título e capa na técnica dos canais grandes, com foto livre e texto próprio."""
from .. import animacao, gates
from ..core import fotos, llm
from ..core.erros import ErroModulo, GateReprovado
from . import a16_busca

GATILHOS = ["curiosidade", "numero", "contraste", "conflito"]
COMBINACAO = llm.obj(letra={"type": "string", "enum": ["A", "B", "C", "D"]}, titulo=llm.TXT, texto_thumbnail=llm.TXT, destaque_thumbnail=llm.TXT,
                     foto_thumbnail=llm.TXT, gatilho={"type": "string", "enum": GATILHOS}, hipotese=llm.TXT)
ESQUEMA = llm.obj(combinacoes=llm.lista(COMBINACAO), escolhida={"type": "string", "enum": ["A", "B", "C", "D"]}, motivo=llm.TXT,
                  abertura_descricao=llm.TXT, hashtags=llm.lista(llm.TXT), tags=llm.lista(llm.TXT))
SISTEMA = """Você escreve título, capa e descrição de vídeos do YouTube em português brasileiro sobre IA, jogos, tecnologia e empresas.
Curiosidade honesta: o vídeo precisa entregar o que o título promete.
- Título, capa e descrição tratam do assunto único do vídeo e despertam a pergunta que ele responde. O título cita o assunto pelo nome.
  Não use caso lateral nem número solto. Quem não é da área precisa entender e querer saber.
- Título: de 30 a 60 letras, de 5 a 10 palavras, com sujeito concreto (a empresa, a IA usada, o objeto) e uma tensão: um número,
  uma pergunta ou um resultado inesperado. Nada de "tudo vai mudar", "você não vai acreditar" ou caixa alta no título inteiro.
- "texto_thumbnail" tem de 1 a 4 palavras, completa o título sem repeti-lo e se lê num celular.
- "destaque_thumbnail" é um número curto que aparece no roteiro (ex.: "R$ 20 bi"), ou vazio. As duas partes somam até 5 palavras.
- "foto_thumbnail" diz em inglês o objeto único da capa, em 1 a 3 palavras concretas, com alternativas separadas por "|".
- "combinacoes": 4 pares de título e capa que disputam o mesmo vídeo, com letras de A a D. Cada par aposta em um "gatilho" (curiosidade,
  numero, contraste ou conflito), usando ao menos 3 gatilhos diferentes e fotos diferentes. "hipotese" diz em uma frase quem clicaria e por quê, de um jeito
  que o CTR possa confirmar ou negar. Número no título ou na capa é um número do roteiro. "escolhida" é a letra mais forte e "motivo", o porquê.
- "abertura_descricao": 2 a 4 frases curtas que contam a história e param antes da resposta. A primeira tem até 120 letras e
  funciona sozinha, porque é o que aparece antes de "mostrar mais". Fale com quem assiste; sem "neste vídeo você vai aprender".
- "hashtags": 3, sem #. "tags": de 8 a 12 buscas que uma pessoa digitaria e que o roteiro responde, a principal primeiro.
- A busca principal aparece com naturalidade no título escolhido e nas primeiras 120 letras da descrição, sem empilhar palavras."""


def completar(pronto):
    """Copia a combinação escolhida para os campos que a edição e a publicação leem."""
    c = next(x for x in pronto["combinacoes"] if x["letra"] == pronto["escolhida"])
    return {**pronto, "titulos": [x["titulo"] for x in pronto["combinacoes"]], "escolhido": c["titulo"],
            **{k: c[k] for k in ("texto_thumbnail", "destaque_thumbnail", "foto_thumbnail")}}


def registrar(ctx, pronto):
    """Guarda as combinações e a aposta de cada uma, para comparar com o CTR."""
    ctx.db.exe("DELETE FROM combinacoes WHERE video_id=? AND publicada=0", (ctx.video_id,))
    for c in pronto["combinacoes"]:
        ctx.db.exe("INSERT OR IGNORE INTO combinacoes(video_id,letra,titulo,texto,destaque,foto,gatilho,hipotese,escolhida) VALUES(?,?,?,?,?,?,?,?,?)",
                   (ctx.video_id, c["letra"], c["titulo"], c["texto_thumbnail"], c["destaque_thumbnail"], c["foto_thumbnail"], c["gatilho"], c["hipotese"],
                    c["letra"] == pronto["escolhida"]))


def publicada(ctx, titulo):
    """Marca a combinação que foi ao ar."""
    ctx.db.exe("UPDATE combinacoes SET publicada=(titulo=?) WHERE video_id=?", (titulo, ctx.video_id))


def _capa(ctx, entrada, c, destino, usadas=()):
    foto = next((f for t in c["foto_thumbnail"].split("|") if (f := fotos.buscar(ctx, t.strip(), usadas))), None)
    if not foto:
        return None
    animacao.capa(destino, entrada["combo"]["paleta"], c["texto_thumbnail"], c["destaque_thumbnail"], foto["arquivo"], layout=len(ctx.db.enviados()) % 2)
    return foto


def _escrever(ctx, entrada):
    r = entrada["roteiro"]
    base = (f"Assunto: {entrada['pauta']['empresa']}\nAssunto único: {r['historia']['assunto']}\nTermos: {', '.join(r['historia']['termos'])}\nPergunta: {r['historia']['pergunta']}\nTese: {r['tese']}\nGancho: {r['gancho']}\n"
            f"Padrões estatísticos do nicho: {entrada['engenharia']}\n"
            f"O que o CTR do canal já mostrou: {'; '.join(a for a in ctx.db.aprendizados(30) if a.startswith('CTR')) or 'ainda nada'}\nBuscas do YouTube que já trouxeram público ao canal: {a16_busca.historico(ctx.db)}\nEscreva as 4 combinações e escolha 1.")
    motivos, boa = [], None
    for tentativa in range(2):
        p = llm.gerar_json(ctx, SISTEMA, base + ("\n\nA versão anterior foi reprovada. Corrija:\n- " + "\n- ".join(motivos) if motivos else ""), ESQUEMA, rotulo="a06_titulo")
        motivos = gates.combinacoes(p, r, entrada["dossie"])
        if not motivos:
            motivos = a16_busca.analisar(ctx.db, completar(p), r)["ajustes"]
            if not motivos or tentativa:
                return p
            boa = p
    if boa:  # aprovada nas travas; só a busca pedia ajuste, e a segunda versão saiu pior
        return boa
    raise GateReprovado(motivos)


def executar(ctx, entrada):
    pronto = ctx.ler("06_titulo") or _escrever(ctx, entrada)
    if pronto.get("combinacoes"):
        if falhas := gates.combinacoes(pronto, entrada["roteiro"], entrada["dossie"]):
            raise GateReprovado(falhas)
        pronto = completar(pronto)
        registrar(ctx, pronto)
    else:
        ctx.aviso("Título e capa sem combinações: não haverá hipótese para comparar com o CTR")
    pronto["tags"] = a16_busca.executar(ctx, pronto, entrada["roteiro"])["tags"] or pronto.get("tags", [])
    if not (ctx.pasta / "thumbnail.png").exists():
        foto = _capa(ctx, entrada, pronto, ctx.pasta / "thumbnail.png")
        if not foto:
            raise ErroModulo(f"nenhuma foto livre para a capa: '{pronto['foto_thumbnail']}'")
        pronto["credito_capa"] = {k: v for k, v in foto.items() if k != "arquivo"}
    for c in pronto.get("combinacoes", []):  # as outras capas ficam prontas para uma troca
        arq = ctx.pasta / f"thumbnail_{c['letra']}.png"
        if c["letra"] == pronto["escolhida"]:
            arq.write_bytes((ctx.pasta / "thumbnail.png").read_bytes())
        elif not arq.exists():
            foto = _capa(ctx, entrada, c, arq)
            if not foto:
                ctx.aviso(f"Capa {c['letra']} sem foto livre: '{c['foto_thumbnail']}'")
                continue
            c["credito"] = {k: v for k, v in foto.items() if k != "arquivo"}
    return pronto
