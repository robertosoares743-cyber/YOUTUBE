"""Agente 5: roteiro com tese própria, preso aos fatos do dossiê."""
from .. import cenas_proprias, direcao, gates
from ..animacao import ACOES, BRASIL, CATALOGO
from ..core import llm
from ..core.erros import GateReprovado
from .a14_anatomia import instrucoes
from ..ganchos import GANCHOS
from ..variacao import RITMOS

VISUAL = llm.obj(
    trecho=llm.TXT, tipo={"type": "string", "enum": direcao.TIPOS}, acao={"type": "string", "enum": ["", *ACOES, "corrida"]},
    titulo=llm.TXT, texto=llm.TXT, icones=llm.lista(llm.TXT), unidade=llm.TXT, rotulos=llm.lista(llm.TXT),
    series=llm.lista(llm.obj(nome=llm.TXT, valores=llm.lista(llm.NUM))),
    eventos=llm.lista(llm.TXT), fatos=llm.lista(llm.TXT), broll=llm.TXT, foco=llm.lista(llm.NUM))
BLOCO = llm.obj(parte={"type": "string", "enum": ["comeco", "meio", "fim"]}, titulo=llm.TXT, mini_gancho=llm.TXT, narracao=llm.TXT,
                fatos=llm.lista(llm.TXT), visuais=llm.lista(VISUAL))
SHORT = llm.obj(titulo=llm.TXT, gancho=llm.TXT, narracao=llm.TXT, fatos=llm.lista(llm.TXT), visuais=llm.lista(VISUAL))
HISTORIA = llm.obj(assunto=llm.TXT, termos=llm.lista(llm.TXT), pergunta=llm.TXT, resposta=llm.TXT)
LOOP = llm.obj(pergunta=llm.TXT, abre_bloco={"type": "integer"}, fecha_bloco={"type": "integer"})
REVISAO = llm.obj(desvios=llm.lista(llm.TXT))
REVISOR = """Você é um espectador brasileiro impaciente e revisa o roteiro de um vídeo. O vídeo tem um assunto e uma pergunta.
Liste em "desvios", com o bloco e o motivo, só problemas reais:
- trecho que conta outra história ou caso que não ajuda a responder à pergunta;
- começo que não apresenta a notícia nem faz a pergunta em até 30 segundos;
- resposta completa entregue antes do último bloco, ou último bloco que não responde;
- título de bloco ou Short sobre outro assunto;
- assunto que não afeta nem desperta curiosidade em quem não trabalha na área.
Se o vídeo se sustenta do começo ao fim, devolva a lista vazia."""
ESQUEMA = llm.obj(historia=HISTORIA, tese=llm.TXT, gancho=llm.TXT, blocos=llm.lista(BLOCO), loops=llm.lista(LOOP), cta=llm.TXT, shorts=llm.lista(SHORT))

SISTEMA = f"""Você escreve vídeos em português brasileiro sobre o que está em alta em inteligência artificial, jogos, tecnologia e empresas,
para adultos de 18 a 44 anos. O canal mostra o que a IA já faz de verdade, os segredos e as novidades dos jogos e como as
empresas funcionam por dentro. Tom de narrador curioso e preciso: nunca guru, nunca especialista financeiro, nunca "a IA vai mudar tudo".

Por pilar:
- IA na prática: um sistema construído e testado por nós. Ordem: o problema de uma empresa comum, o pedido feito à IA, a
  construção, o erro que apareceu, a medição contra o gabarito, os limites e quem pode usar. Diga em uma frase que os
  dados são fictícios. O foco é o que o sistema resolve para a empresa, não os passos de quem o construiu.
- Por dentro do sistema: parta do que o cliente vê e revele o sistema por trás: o que ele faz, quanto custa ou rende, o que
  deu errado. Separe o que a empresa declara do que terceiros mediram.
- Jogos em alta: um segredo, uma missão, uma novidade ou uma mudança do jogo. Diga cedo o que o jogador vai ver ou conseguir e
  onde fica; mostre o caminho em ordem, cada ponto marcado no mapa ou descrito pelo lugar; avise de spoiler antes dele. Separe o
  que o estúdio confirmou, o que jogadores já mostraram e o que é boato. Não invente comando, código, lugar nem recompensa.
  Não descreva cena do jogo como se ela estivesse na tela: as imagens são fotos reais, mapas e desenhos próprios.
  Em GTA e outros jogos da Rockstar, segredo, easter egg e missão podem entrar, sempre com explicação própria: nada de vazamento, trapaça, mod ou final da história.
- Ascensão e queda, Como ganha dinheiro, A decisão, Guerra de empresas: conte o negócio e reserve um bloco para o papel da
  tecnologia, quando houver fato que o sustente.
Ao comparar IAs de empresas diferentes, use só números de terceiros. Explique cada termo técnico na primeira vez, com um exemplo.

Um vídeo, um assunto. Antes de escrever, preencha "historia":
- "assunto": a notícia, o projeto ou a tecnologia do vídeo, em uma frase. "termos": de 1 a 4 nomes pelos quais ele é chamado.
- "pergunta": a única pergunta do vídeo, que alguém de fora da área faria numa conversa. "resposta": a resposta, em uma frase.
- Começo ("parte": comeco, 1 bloco): a notícia, por que ela mexe com a vida de quem assiste, e a pergunta.
- Meio ("parte": meio, 2 ou mais blocos): cada bloco dá um passo para a resposta e nasce do anterior. Caso, empresa ou número que
  não ajuda a responder fica de fora, mesmo que seja interessante.
- Fim ("parte": fim, 1 bloco): responde à pergunta com clareza, volta à cena do começo e diz o que acontece agora.
- O assunto é citado pelo nome em todos os blocos e em cada Short. Os Shorts são três momentos desta mesma história.

Só o assunto. A narração nunca conta como a informação foi achada, quem consultou o quê, que teste o canal fez nem como o
vídeo foi produzido: isso fica na descrição. Dúvida sobre um fato cabe em poucas palavras ("ainda sem confirmação").
Ao menos quatro em cada cinco frases do meio respondem à pergunta com causa, caso, número ou consequência. Quando a pergunta
é "por que", cada bloco do meio traz um motivo diferente, com exemplo de empresa e o limite dele. Quando o assunto é um
lugar ou um jogo, cada item diz onde fica e aparece marcado no mapa.

Regras de conteúdo:
- Defenda uma tese própria, em uma frase, sustentada só pelos fatos fornecidos.
- Todo número falado ou desenhado vem de um fato, citado pelo id em "fatos".
- Escreva números em algarismos, no arredondamento do fato (R$ 3,2 bilhões).
- Ao comparar reais de anos diferentes, diga que os valores não descontam a inflação ou use o IPCA do dossiê.
- Opinião e interpretação aparecem como tal; não crie contexto que os fatos não sustentem.
- Empresa em recuperação judicial não faliu: use o termo exato.
- Acusação só com a situação processual exata. Nada de recomendação de compra ou venda.
- Texto original: não reproduza frases das fontes. Resumir uma notícia não basta: explique a causa, compare e diga o que muda
  para quem assiste.
- O vídeo precisa poder ter anúncio: nada de palavrão, violência descrita em detalhe, instrução para invadir conta, trapacear em
  jogo ou piratear, nem conselho de saúde, jurídico ou de investimento. Golpe e falha de segurança entram pelo lado da proteção.
- O CTA nunca oferece algo em troca de comentário ou inscrição.

Regras de formato:
- "gancho" cabe em 5 segundos de fala. Cada bloco termina com um mini-gancho para o próximo.
- Frases de até 25 palavras, ritmo de fala. "mini_gancho" repete a última frase da narração.
- Campo que não se aplica fica vazio.

- O gancho e o primeiro bloco contam a promessa em até 30 segundos; a vinheta do canal entra logo depois, sozinha.

Direção visual. A base do vídeo é imagem REAL: foto, vídeo filmado e tela de sistema funcionando. Gráficos, mapas e logos explicam.
Ícone é apoio: no máximo {round(direcao.MAX_ICONES * 100)}% do vídeo. Ao menos 60% da narração corre sobre imagem real.
A voz explica; a tela mostra. Texto na tela é rótulo, nunca frase.
- Cada item de "visuais" é uma cena animada. "trecho" traz as 3 a 6 palavras exatas da narração em que ela entra,
  em ordem. A primeira cena do vídeo usa as primeiras palavras do gancho; a de cada bloco, as da primeira frase.
  No último bloco, inclua cenas para o CTA. Em Shorts, conte gancho e narração juntos.
- Troque de cena quando muda a ideia: de {direcao.MIN_PALAVRAS} a {direcao.MAX_PALAVRAS} palavras por cena; gráfico pode ficar até {direcao.MAX_GRAFICO}.
- Nunca repita o mesmo par tipo e ação em cenas seguidas. "titulo" tem até 7 palavras e pode ficar vazio.
- Os primeiros 30 segundos mostram, nesta ordem: o número ou objeto do choque, o que está em jogo, para onde a história vai.
- "broll" descreve em inglês o que a câmera veria, com 1 a 3 palavras concretas e alternativas separadas por "|"
  ("warehouse shelves|warehouse"). Vale em qualquer tipo: atrás de número, gráfico e documento a foto aparece escurecida.
  Não peça pessoa famosa, político, criança nem marca que não esteja na história.
- Quando a fala trata de crime, acusação ou investigação, "broll" mostra prédio, objeto ou tela, nunca gente: o rosto de um
  desconhecido ao lado de uma acusação o associa ao caso.
- Mostre o objeto concreto do setor da empresa (avião, máquina de cartão, lavoura, aplicativo), não símbolos genéricos.
- Número importante merece "numero", "grade" ou gráfico, com os fatos em "fatos". Sem dado, use metáfora com "cena";
  "sobe" e "cai" em cena são ilustrativas, sem escala: só use quando um fato sustentar o sentido do movimento.

Tipos:
- "foto": a imagem de "broll" em tela cheia, até {direcao.MAX_FOTO} palavras no ar. "texto" é uma chamada de 1 a 3 palavras em letra
  gigante e "titulo", uma linha menor; use os dois vazios na maioria das fotos.
  O público quer ver o assunto de verdade: ao menos 60% do vídeo, e de cada Short, é foto, vídeo ou tela real, a começar pela primeira cena.
  Peça a coisa, o lugar ou o objeto exato de que a voz fala; sala, notebook e prédio qualquer não servem.
  Animação do canal só explica ou resume o que a imagem real mostrou: comece "broll" com "animação:nome|" e deixe a foto como reserva.
  Nomes: {", ".join(cenas_proprias.CENAS)}. A mesma animação só volta depois de 15 cenas.
  Jogo: use "oficial:nome", com os trechos oficiais que o pedido lista, cada um uma vez só e até 8 segundos, com a voz comentando o que aparece.
  Nunca peça gameplay, trailer ou captura de outra origem.
- "tela": gravação do sistema rodando; "texto" traz o nome da gravação, entre as que o pedido lista. "foco" [x0, y0, x1, y1],
  de 0 a 1, aproxima uma parte; vazio mostra a tela inteira. "unidade" diz o que é: "Dados de exemplo", "Tela do site tal, tradução nossa"
  (imagem do site da própria empresa, poucos segundos) ou "Jogabilidade própria: editora".
  Quem abre um vídeo sobre uma IA quer ver a IA: use todas as gravações dela que o pedido lista, a primeira já no primeiro minuto,
  sempre na hora em que a voz explica aquela ação. Em vídeo de jogo, faça o mesmo com as gravações de jogabilidade, se houver.
  Tudo o que aparece escrito é em português do Brasil: tela ou documento em inglês entra traduzido, com "tradução nossa".
- "documento": folha com texto curto escrito por você; "titulo" diz de onde vem e *asteriscos* marcam o trecho principal.
- "cena" com "acao" e "icones":
  destaque (1 objeto principal e até 4 em volta), fluxo (2 a 4 em cadeia, dinheiro correndo), ciclo (3 a 4 em roda),
  comparacao (2 lados; "eventos" dá uma linha a cada lado), balanca (2; o segundo pesa mais), sobe, cai (1 a 3),
  caminha (quem anda e o cenário), entra e sai (centro e o que entra ou sai), cresce (multidão em 3D), encolhe (1),
  quebra (1 que racha), aperta (centro e os 2 que pressionam), lista (2 a 5 "rotulos", um ícone para cada).
- "numero": número em "texto", legenda em "titulo", 1 ícone; "acao" sobe, cai ou vazia.
  Parte de um todo em "%" fica com "acao" vazia e vira anel que se enche; variação em "%" usa sobe ou cai.
- "barras" (3D; "acao": "entra" vira pilhas de moedas), "barras_h" ("acao": "corrida" solta todas as barras juntas, no mesmo passo,
  e a menor para antes: use para comparar recordes ou rivais), "linha": "rotulos", "series" e "unidade" (ex.: "R$ bilhões", "%").
- "grade": parte de um total. Uma série [parte, total], dois rótulos ("lojas fechadas", "que existiam em junho"), 1 ícone,
  "unidade" no plural; "acao" cai apaga a parte.
- "linha_tempo": "rotulos" (datas), "eventos" e 1 ícone para cada; de 2 a 5 pontos.
- "mapa": Brasil em relevo; "rotulos" com siglas ({", ".join(sorted(BRASIL))}), "eventos" com o nome do lugar.
- "logo": marcas em "rotulos"; "acao" une (duas), troca (a primeira vira a segunda), cai ou vazia. Só empresas citadas na fala.
Ícones disponíveis (use só estes nomes): {", ".join(CATALOGO)}."""


def _noticia(p):
    n = p.get("noticia") or {}
    return f"{n.get('titulo', p['empresa'])} ({str(n.get('data', ''))[:10]}, {n.get('url', '')})"


def revisar(ctx, r):
    """Leitura de quem assiste: aponta onde o vídeo sai do assunto."""
    texto = f"Assunto: {r['historia']['assunto']}\nPergunta: {r['historia']['pergunta']}\nGancho: {r['gancho']}\n\n" + "\n\n".join(
        f"[{b['parte']}] {b['titulo']}\n{b['narracao']}" for b in r["blocos"]) + "\n\n" + "\n\n".join(
        f"[short] {s['titulo']}\n{s['gancho']} {s['narracao']}" for s in r["shorts"])
    return llm.gerar_json(ctx, REVISOR, texto, REVISAO, rotulo="a05_revisor")["desvios"]


def executar(ctx, entrada):
    p, dossie, combo = entrada["pauta"], entrada["dossie"], entrada["combo"]
    v = ctx.cfg["video"]
    alvo = round((v["duracao_min_s"] + v["duracao_max_s"]) / 120 * v["palavras_por_minuto"])
    plano = entrada.get("molde")
    base = (f"Assunto: {p['empresa']}. Pilar: {p['pilar_nome']}.\nNotícia do vídeo, a única: {_noticia(p)}\n"
            f"Caminho do meio da história: {combo['ordem']}.\n"
            f"Gancho ({combo['gancho']}): {GANCHOS[combo['gancho']]}\nGráfico principal: {combo['grafico']}.\n"
            f"Ritmo visual: uma cena nova a cada {RITMOS[combo['ritmo']]} segundos, em média.\n"
            + (instrucoes(plano) + "\nO caminho do meio diz o conteúdo; o molde diz o tempo. Una partes do caminho se o molde tiver menos blocos.\n" if plano else "Não há molde de retenção: devolva \"loops\" vazio.\n") +
            f"Tamanho: cerca de {alvo} palavras de narração, somando todos os blocos.\n"
            f"Shorts: {ctx.cfg['shorts']['por_video']}, de 70 a 110 palavras, cada um com gancho próprio.\n"
            + ("Gravações de tela disponíveis:\n" + "\n".join(f"- {k}: {t}" for k, t in entrada["telas"].items()) + "\n" if entrada.get("telas") else "Não há gravação de tela: não use o tipo \"tela\".\n") +
            "Aprendizados de vídeos anteriores:\n" + ("\n".join(f"- {a}" for a in ctx.db.aprendizados()) or "- nenhum") +
            "\n\nFatos verificados:\n" + "\n".join(f"[{f['id']}] {f['texto']} ({f['fonte']})" for f in dossie["fatos"]))
    pedido, motivos = base, []
    for _ in range(3):
        r = llm.gerar_json(ctx, SISTEMA, pedido, ESQUEMA, rotulo="a05_roteirista")
        motivos = gates.fatos(r, dossie) + gates.linguagem(r, p.get("pilar") == "E") + gates.tamanho(ctx.cfg, r) + direcao.conferir(r, v["imagem_real_min"], entrada.get("telas")) + gates.historia(r) + gates.molde(r, plano) + direcao.autoria(r, v.get("imagem_propria_min", 0)) + direcao.realidade(r, v["imagem_real_min"], ctx.cfg["mostrar"]["oficial_max"])
        motivos = motivos or [f"fora do assunto: {x}" for x in revisar(ctx, r)]
        if not motivos:
            return r
        ctx.log("a05_roteirista").info("reprovado: %s", motivos)
        pedido = base + "\n\nA versão anterior foi reprovada. Escreva de novo corrigindo:\n- " + "\n- ".join(motivos[:40])
    raise GateReprovado(motivos)