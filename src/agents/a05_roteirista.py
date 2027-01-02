"""Agente 5: roteiro com tese própria, preso aos fatos do dossiê. Primeiro a história inteira, revisada; só depois a tela."""
import re

from .. import cena3d, cenas_proprias, criacao, desejo, direcao, gates, intro, padrao
from ..animacao import ACOES, BRASIL, CATALOGO, TRACOS
from ..core import livres, llm
from ..core.erros import ErroModulo, GateReprovado
from .a14_anatomia import instrucoes
from ..ganchos import GANCHOS
from ..variacao import RITMOS

VISUAL = llm.obj(
    trecho=llm.TXT, tipo={"type": "string", "enum": direcao.TIPOS}, acao={"type": "string", "enum": ["", *ACOES, "corrida"]},
    titulo=llm.TXT, texto=llm.TXT, icones=llm.lista(llm.TXT), unidade=llm.TXT, rotulos=llm.lista(llm.TXT),
    series=llm.lista(llm.obj(nome=llm.TXT, valores=llm.lista(llm.NUM))),
    eventos=llm.lista(llm.TXT), fatos=llm.lista(llm.TXT), broll=llm.TXT, foco=llm.lista(llm.NUM))
BLOCO = llm.obj(parte={"type": "string", "enum": ["comeco", "meio", "fim"]}, titulo=llm.TXT, mini_gancho=llm.TXT, narracao=llm.TXT,
                fatos=llm.lista(llm.TXT))
DESEJO = llm.obj(motivo={"type": "string", "enum": list(desejo.MOTIVOS)}, para=llm.TXT)
SHORT = llm.obj(titulo=llm.TXT, texto_capa=llm.TXT, destaque_capa=llm.TXT, gancho=llm.TXT, narracao=llm.TXT, fatos=llm.lista(llm.TXT),
                comentario=llm.TXT, desejo=DESEJO)
HISTORIA = llm.obj(assunto=llm.TXT, termos=llm.lista(llm.TXT), pergunta=llm.TXT, resposta=llm.TXT)
LOOP = llm.obj(pergunta=llm.TXT, abre_bloco={"type": "integer"}, fecha_bloco={"type": "integer"})
REVISAO = llm.obj(desvios=llm.lista(llm.obj(onde=llm.TXT, trecho=llm.TXT, motivo=llm.TXT)))
REVISOR = """Você é um espectador brasileiro impaciente e revisa o roteiro de um vídeo. O vídeo tem um assunto e uma pergunta.
Você só sabe o que a voz contou até ali. Liste em "desvios" só problemas reais, um por item:
- pessoa, lugar, empresa, objeto ou termo citado sem dizer quem ou o que é, na primeira vez;
- "ele", "ela", "isso" ou "lá" sem deixar claro de quem ou do que se fala;
- frase que não nasce da anterior: salto de assunto, causa trocada, data fora de ordem, passo contado depois do resultado;
- trecho que conta outra história ou caso que não ajuda a responder à pergunta;
- começo que não apresenta a notícia nem faz a pergunta em até 30 segundos;
- resposta completa entregue antes do último bloco, ou último bloco que não responde;
- título de bloco ou Short sobre outro assunto, ou Short que não se entende sozinho;
- assunto que não afeta nem desperta curiosidade em quem não trabalha na área.
"onde" é o rótulo entre colchetes ("bloco 2", "short 1"); use "historia" só quando a pergunta ou a tese é que está errada.
"trecho" copia a frase com problema. "motivo" diz o que falta, em uma frase. Se tudo se sustenta, devolva a lista vazia."""
CHECADOR = """Você confere se cada afirmação de um roteiro está nos fatos citados. Cada parte vem com o texto e só os fatos que ela cita.
Liste em "desvios" a frase que afirma o que os fatos dela não dizem: quem fez, o que fez, quando, por que, quanto, em que lugar ou em que
período. Vale também para dica prática que nenhum fato confirma e para causa que os fatos não ligam.
Não liste pergunta, convite, opinião apresentada como opinião, comparação do dia a dia nem o que decorre diretamente de um fato citado.
"onde" é o rótulo entre colchetes, "trecho" copia a frase e "motivo" diz o que não tem sustentação, em uma frase."""
CONSERTO = """Reescreva só a parte pedida do roteiro, corrigindo cada problema apontado. O resto do vídeo já foi aprovado e não muda:
a parte nova continua a anterior, prepara a seguinte e conta a mesma história. Afirmação sem fato sai do texto; não invente fato novo.
Mantenha o tamanho aproximado, o que já estava certo e as regras do canal."""
EMBALAGEM = llm.obj(titulo=llm.TXT, capa=llm.TXT, promessa=llm.TXT, desejo=DESEJO, demanda=llm.lista(llm.obj(titulo=llm.TXT, url=llm.TXT, views=llm.NUM, media_canal=llm.NUM)))
ESQUEMA = llm.obj(formato=llm.TXT, embalagem=EMBALAGEM, historia=HISTORIA, tese=llm.TXT, gancho=llm.TXT, blocos=llm.lista(BLOCO), loops=llm.lista(LOOP), cta=llm.TXT, shorts=llm.lista(SHORT))
TELA = llm.obj(visuais=llm.lista(VISUAL))
ESQUEMA_TELA = llm.obj(blocos=llm.lista(TELA), shorts=llm.lista(TELA))  # não tem campo de narração: esta passada não consegue mexer nela

SISTEMA = """Você escreve vídeos em português brasileiro sobre o que está em alta em inteligência artificial, jogos, tecnologia e empresas,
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

Embalar vem antes de escrever. Preencha primeiro "formato" (um dos formatos da casa que o pedido lista) e "embalagem": "titulo" e "capa"
(até 4 palavras) como uma promessa só, "promessa" com o que a pessoa leva, e "demanda" com vídeos de outros canais que o pedido lista,
com o link, as visualizações e a média daquele canal. Não invente vídeo nem número. O roteiro entrega o que a embalagem prometeu.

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
- Pedido ao público (CTA_INSCRICAO.md): um pedido só no vídeo longo, o de inscrição, sempre com motivo concreto. Ele entra duas vezes:
  no meio, logo depois da primeira grande entrega (até 40 palavras: o que a pessoa já recebeu e o que ganha se inscrevendo), e em
  "cta", até 35 palavras, ligado ao próximo vídeo ("Se inscreva: no próximo vídeo, ..."). Nunca nos primeiros 30 segundos, nunca
  "curta, comente e se inscreva", nunca "para mais conteúdo". Sem pedir comentário, curtida ou compartilhamento no longo.
- Em cada Short, no máximo um pedido, e só na última frase. Inscrição em Short também leva motivo concreto.
- "comentario" de cada Short é o que o canal escreve embaixo dele quando entra no ar: uma pergunta sobre aquele assunto, que dê vontade de responder,
  em até 200 letras, sem link, sem pedido ("comente", "se inscreva") e sem número que o vídeo não disse. Nunca a mesma pergunta em dois Shorts.

Regras de formato:
- "gancho" cabe em 5 segundos de fala. Cada bloco termina com um mini-gancho para o próximo.
- Escreva o gancho por último, em até duas frases, com a frase mais forte do roteiro. Sem saudação e sem "neste vídeo".
- No meio há uma virada: um "só que" com dado novo. Perto dos 3 e dos 6 minutos entra uma revelação.
- Quantidade sempre com o número: nunca "muitas pessoas" ou "milhões de reais" sem dizer quantos.
- A última frase de cada Short retoma a palavra ou o número da primeira, para o vídeo emendar em outra volta.
- Abertura do Short, a parte que decide tudo: metade de quem vê passa o dedo nos primeiros segundos. "gancho" é uma frase só, de até 10 palavras (3 segundos),
  que abre uma pergunta, um segredo ou um número absurdo ("Por que a janela do avião tem um furo?"). A frase seguinte já contraria o esperado ("Não é defeito").
  Teste da curiosidade: quem ouve só o gancho fica com uma pergunta que não sabe responder. Se já dá para responder, reescreva. Número grande sozinho não basta.
  Base aprovada pelo dono do canal: abre no objeto do assunto em 3D com até 3 palavras na tela, prova com página real no meio, e a última cena volta ao objeto da abertura.
  Fonte, data, lugar e quem calculou só entram da terceira frase em diante. Nunca "você sabia", nunca "segundo a pesquisa" no começo.
- "desejo": o motivo de alguém parar o dedo, um destes: §MOTIVOS§. Em "para", a frase que a pessoa pensaria.
  Utilidade pública (salário mínimo, feriado, prazo, lei, imposto) não é tema, a não ser virada em número absurdo.
- Frases de até 25 palavras, 14 em média, ritmo de fala. "mini_gancho" repete a última frase da narração.
- Campo que não se aplica fica vazio.
- O gancho e o primeiro bloco contam a promessa em até 30 segundos; a vinheta do canal entra logo depois, sozinha.

O fio da história. Quem assiste só sabe o que a voz já contou:
- Leia "O que aconteceu" e a linha do tempo antes de escrever, e conte nessa ordem. Voltar no tempo só com aviso ("antes disso").
- Na primeira vez, diga em poucas palavras quem é a pessoa, o que é a empresa, o lugar, o objeto ou o termo.
- Cada frase nasce da anterior: por isso, só que, então, enquanto isso. Fato solto, sem ligação, fica de fora.
- "Ele", "ela", "isso" e "lá" só com um dono claro na frase anterior. Item de lista segue sempre a mesma ordem de informação.
- Cada Short se entende sozinho, sem o vídeo longo.
- Capa do Short: "texto_capa" e "destaque_capa" somam de 1 a 4 palavras, dizem o assunto sem repetir o título e o vídeo cumpre o que elas prometem.
  O destaque é o número ou a palavra mais forte e pode ficar vazio. Número na capa é número da narração.
- Dica prática também é afirmação: só entra se um fato a confirma.""".replace("§MOTIVOS§", "; ".join(f"{k} ({v})" for k, v in desejo.MOTIVOS.items()))

SISTEMA_TELA = f"""Você dirige a imagem de um vídeo em português brasileiro cuja narração já está pronta e aprovada. Não mude nenhuma palavra dela:
devolva só as cenas ("visuais") de cada bloco e de cada Short, na mesma ordem e na mesma quantidade em que chegaram.
Só o assunto do vídeo aparece na tela. Todo número desenhado vem de um fato, citado pelo id em "fatos".

Direção visual. A base do vídeo é imagem REAL: foto, vídeo filmado e tela de sistema funcionando. Gráficos, mapas e logos explicam.
Ícone é apoio: no máximo {round(direcao.MAX_ICONES * 100)}% do vídeo. Ao menos 60% da narração corre sobre imagem real.
A voz explica; a tela mostra. Texto na tela é rótulo, nunca frase.
- Cada item de "visuais" é uma cena animada. "trecho" traz as 3 a 6 palavras exatas da narração em que ela entra,
  em ordem. A primeira cena do vídeo usa as primeiras palavras do gancho; a de cada bloco, as da primeira frase.
  No último bloco, inclua cenas para o CTA. O pedido de inscrição aparece escrito na tela na mesma hora em que é falado
  (no bloco do meio e no último): uma cena com "Inscreva-se" e o motivo no "titulo" ou no "texto". Em Shorts, conte gancho e narração juntos.
- Troque de cena quando muda a ideia: de {direcao.MIN_PALAVRAS} a {direcao.MAX_PALAVRAS} palavras por cena; gráfico pode ficar até {direcao.MAX_GRAFICO}; página gravada, até {direcao.MAX_TELA}; no Short, nenhuma passa de {direcao.MAX_CURTO}.
- A mesma página ou o mesmo vídeo aparece no máximo {direcao.MAX_REPETE} vezes no longo e uma no Short; no máximo {direcao.MAX_SEGUIDAS} páginas seguidas.
- Nunca repita o mesmo par tipo e ação em cenas seguidas. "titulo" tem até 7 palavras e pode ficar vazio.
- Os primeiros 30 segundos mostram, nesta ordem: o número ou objeto do choque, o que está em jogo, para onde a história vai.
- Prova primeiro: quando a voz cita um número, uma notícia ou uma promessa, mostre a página de onde ela saiu ("tela" gravada, com a
  frase grifada). Vídeo real em movimento ou página gravada cobre ao menos 30% da peça; print parado e foto não contam nisso.
  Foto de coisa parecida é proibida, em tela cheia, como reserva ou de fundo: um console não ilustra "um jogo", notas de dólar não ilustram
  "faturou". Foto só do próprio assunto, com nome próprio, no instante em que a voz diz esse nome, uma vez por peça.
  Sem imagem real daquilo, use desenho ("desenha"), número, gráfico ou mapa. A página gravada prova exatamente o que a voz diz ali.
- O item aparece na palavra que o nomeia: "rotulos" usa as palavras da narração, na ordem em que são ditas; número na tela é número falado ali.
- Nada fica parado: a cada 2 a 4 segundos a imagem muda ou evolui, sempre para provar, comparar ou revelar.
- "broll" de foto é o nome próprio do que aparece ("OpenAI", "Detroit skyline"), o mesmo que a voz diz naquele trecho. Atrás de número,
  gráfico e documento fica vazio. Não peça político, criança nem marca que não esteja na história.
- Quando a fala trata de crime, acusação ou investigação, "broll" mostra prédio, objeto ou tela, nunca gente: o rosto de um
  desconhecido ao lado de uma acusação o associa ao caso.
- Número importante merece "numero", "grade" ou gráfico, com os fatos em "fatos". Sem dado, use metáfora com "cena";
  "sobe" e "cai" em cena são ilustrativas, sem escala: só use quando um fato sustentar o sentido do movimento.

Tipos:
- "foto": a imagem de "broll" em tela cheia, até {direcao.MAX_FOTO} palavras no ar. "texto" é uma chamada de 1 a 3 palavras em letra
  gigante e "titulo", uma linha menor; use os dois vazios na maioria das fotos.
  O público quer ver o assunto de verdade: ao menos 60% do vídeo, e de cada Short, é foto, vídeo ou tela real, a começar pela primeira cena.
  Peça a coisa, o lugar ou o objeto exato de que a voz fala; sala, notebook e prédio qualquer não servem.
  Vídeo de licença livre: "livre:nome@segundo", só com os nomes que o pedido lista e quando ele mostra aquilo de que a voz fala.
  Animação do canal só explica ou resume o que a imagem real mostrou: comece "broll" com "animação:nome|" e deixe a foto como reserva.
  Nomes: {", ".join(cenas_proprias.CENAS)}. A mesma animação só volta depois de 15 cenas.
  Jogo: use "oficial:nome", com os trechos oficiais que o pedido lista, cada um uma vez só e até 8 segundos, com a voz comentando o que aparece.
  Nunca peça gameplay, trailer ou captura de outra origem.
- "3d": objeto da biblioteca do canal, em 3D e em movimento. "broll" é o objeto e "acao", o plano: {"; ".join(f"3d:{o} ({chr(44).join(ps)})" for o, ps in cena3d.objetos().items())}. "titulo" e "texto" como na foto.
  Serve para mostrar o que câmera nenhuma mostra (por dentro, em corte, em partes). Peça com 3D ainda mostra a coisa de verdade ou a página que prova em 20% da fala.
- Primeira cena do Short: vídeo real, foto do assunto ou 3D, já em movimento, com "texto" de 1 a 4 palavras. Nunca página de texto. O primeiro corte vem até 3 segundos.
- "tela": gravação do sistema ou da página real, em movimento; "texto" traz o nome da gravação, entre as que o pedido lista. "foco" [x0, y0, x1, y1],
  de 0 a 1, aproxima uma parte; vazio mostra a tela inteira. "unidade" traz só o nome do site e a data ("CNN Brasil, 04/08/2026")
  ou "Jogabilidade própria: editora".
  Quem abre um vídeo sobre uma IA quer ver a IA: use todas as gravações dela que o pedido lista, a primeira já no primeiro minuto,
  sempre na hora em que a voz explica aquela ação. Em vídeo de jogo, faça o mesmo com as gravações de jogabilidade, se houver.
  Tudo o que aparece escrito é em português do Brasil: tela ou documento em inglês entra traduzido.
  Aviso de bastidor não entra na imagem nem na fala ("tradução nossa", "destaque nosso", "imagem ilustrativa", "cena em inglês"): vai na descrição.
- "documento": folha com texto curto escrito por você; "titulo" diz de onde vem e *asteriscos* marcam o trecho principal.
- "cena" com "acao" e "icones":
  destaque (1 objeto principal e até 4 em volta), fluxo (2 a 4 em cadeia, dinheiro correndo), ciclo (3 a 4 em roda),
  comparacao (2 lados; "eventos" dá uma linha a cada lado), balanca (2; o segundo pesa mais), sobe, cai (1 a 3),
  caminha (quem anda e o cenário), entra e sai (centro e o que entra ou sai), cresce (multidão em 3D), encolhe (1),
  desenha (2 a 4 peças de um processo, traçadas na velocidade da voz; "icones" usa só {", ".join(TRACOS)}),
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


DATA = re.compile(r"\b(?:(\d{1,2}) de )?(?:(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro) de )?((?:19|20)\d{2})\b", re.I)
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()


def quando(fato):
    """Data do fato para pôr em ordem: a que o pesquisador marcou ou a primeira escrita no texto. Sem data, fica fora da linha do tempo."""
    if re.fullmatch(r"\d{4}(-\d{2}){0,2}", str(fato.get("quando") or "")):
        return fato["quando"]
    if not (m := DATA.search(fato["texto"])):
        return ""
    dia, mes, ano = m.groups()
    return ano + (f"-{MESES.index(mes.lower()) + 1:02d}" + (f"-{int(dia):02d}" if dia else "") if mes else "")


def contexto(p, dossie):
    """A história que o roteirista precisa saber antes de ver os fatos soltos."""
    n, a = p.get("noticia") or {}, dossie.get("aconteceu") or {}
    linhas = [f"Notícia do vídeo, a única: {_noticia(p)}"]
    if n.get("pergunta"):
        linhas.append(f"Pergunta central, já decidida (refine a redação, não troque a pergunta): {n['pergunta']}")
    if n.get("resposta"):
        linhas.append(f"Resposta esperada: {n['resposta']}")
    if dossie.get("resumo"):
        linhas.append(f"Resumo da pesquisa: {dossie['resumo']}")
    nomes = (("o_que", "O que aconteceu"), ("quando", "Quando"), ("quem", "Quem está envolvido"), ("lados", "Os dois lados"), ("agora", "Situação mais recente"))
    linhas += [f"{nome}: {a[k]}" for k, nome in nomes if a.get(k)]
    if p.get("manchetes"):
        linhas.append("Manchetes que motivaram a pauta:\n" + "\n".join(f"- {t}" for t in p["manchetes"]))
    if tempo := sorted((quando(f), f["id"], f["texto"]) for f in dossie["fatos"] if quando(f)):
        linhas.append("Linha do tempo, do mais antigo ao mais novo:\n" + "\n".join(f"- {d}: {x} [{i}]" for d, i, x in tempo))
    return "\n".join(linhas)


def _partes(r):
    return [(f"bloco {n}", b) for n, b in enumerate(r["blocos"], 1)] + [(f"short {n}", s) for n, s in enumerate(r["shorts"], 1)]


def _fala(x):
    return f"{x['gancho']} {x['narracao']}" if "gancho" in x else x["narracao"]


def _texto(r):
    return (f"Assunto: {r['historia']['assunto']}\nPergunta: {r['historia']['pergunta']}\nTese: {r['tese']}\nGancho, antes do bloco 1: {r['gancho']}\n\n" +
            "\n\n".join(f"[{onde}] {x['titulo']}\n{_fala(x)}" for onde, x in _partes(r)))


def revisar(ctx, r):
    """Leitura de quem assiste: aponta onde falta contexto ou o vídeo sai do assunto."""
    return llm.gerar_json(ctx, REVISOR, _texto(r), REVISAO, rotulo="a05_revisor")["desvios"]


def sustentar(ctx, r, dossie):
    """Cada afirmação precisa estar nos fatos citados na mesma parte: quem, o quê, quando, por quê."""
    por_id = {f["id"]: f["texto"] for f in dossie["fatos"]}
    texto = "\n\n".join(f"[{onde}] {r['gancho'] + ' ' if onde == 'bloco 1' else ''}{_fala(x)}\nFatos citados:\n" +
                         "\n".join(f"- {por_id[i]}" for i in x["fatos"] if i in por_id) for onde, x in _partes(r))
    return llm.gerar_json(ctx, CHECADOR, texto, REVISAO, rotulo="a05_checador")["desvios"]


def _local(motivo):
    m = re.search(r"\b(bloco|short) (\d+)", motivo, re.I)
    return f"{m[1].lower()} {int(m[2])}" if m else ""


def consertar(ctx, r, onde, motivos, base):
    """Troca só a parte com problema; história, tese e as outras partes ficam como estão."""
    tipo, n = onde.split()
    lista = r["blocos" if tipo == "bloco" else "shorts"]
    velho = lista[int(n) - 1]
    pedido = f"{base}\n\nRoteiro inteiro, para você continuar a mesma história:\n{_texto(r)}\n\nReescreva só o [{onde}]. Problemas:\n- " + "\n- ".join(motivos)
    novo = llm.gerar_json(ctx, SISTEMA + "\n\n" + CONSERTO, pedido, BLOCO if tipo == "bloco" else SHORT, rotulo="a05_conserto")
    if tipo == "bloco":
        novo["parte"] = velho["parte"]
    lista[int(n) - 1] = novo
    return {"onde": onde, "motivos": motivos, "antes": _fala(velho), "depois": _fala(novo)}


def aprovar(ctx, r, dossie, conferir, base):
    """Revisa e conserta por partes, até 3 vezes. Devolve (motivos que sobraram, o que foi corrigido)."""
    feitos, motivos = [], []
    for volta in range(4):
        motivos = conferir(r)
        if not motivos:
            for d in revisar(ctx, r) + sustentar(ctx, r, dossie):
                motivos.append(f"{_local(d['onde']) or 'historia'}: {d['motivo']} (\"{d['trecho']}\")")
        if not motivos or volta == 3:
            break
        por_parte = {}
        for m in motivos:
            por_parte.setdefault(_local(m), []).append(m)
        existe = {onde for onde, _ in _partes(r)}
        if set(por_parte) - existe:  # o problema é da história, não de uma parte: consertar pedaço não resolve
            break
        ctx.log("a05_roteirista").info("conserto: %s", motivos)
        feitos += [consertar(ctx, r, onde, ms, base) for onde, ms in por_parte.items()]
    return motivos, feitos


def escrever(ctx, base, dossie, conferir):
    """Primeira passada: só o texto."""
    pedido, motivos, historico = base, [], []
    for _ in range(3):
        r = llm.gerar_json(ctx, SISTEMA, pedido, ESQUEMA, rotulo="a05_roteirista")
        motivos, feitos = aprovar(ctx, r, dossie, conferir, base)
        historico += feitos
        if not motivos:
            return {**r, "revisao": {"assinatura": gates.assinatura(r), "por": "revisor e checador do a05", "correcoes": historico}}
        ctx.log("a05_roteirista").info("reprovado: %s", motivos)
        historico.append({"onde": "roteiro inteiro", "motivos": motivos, "antes": "", "depois": "escrito de novo"})
        pedido = base + "\n\nA versão anterior foi reprovada. Escreva de novo corrigindo:\n- " + "\n- ".join(motivos[:40])
    raise GateReprovado(motivos)


def dirigir(ctx, r, pedido_tela, conferir):
    """Segunda passada: a imagem de cada parte, com a narração já fechada."""
    vozes = [*direcao.falas(r), *(_fala(s) for s in r["shorts"])]
    partes = "\n\n".join(f"[{onde}] {x['titulo']}\n{fala}\nFatos: {', '.join(x['fatos'])}" for (onde, x), fala in zip(_partes(r), vozes))
    base, motivos = f"{pedido_tela}\n\nNarração pronta:\n\n{partes}", []
    pedido = base
    for _ in range(3):
        t = llm.gerar_json(ctx, SISTEMA_TELA, pedido, ESQUEMA_TELA, rotulo="a05_direcao")
        if (len(t["blocos"]), len(t["shorts"])) == (len(r["blocos"]), len(r["shorts"])):
            pronto = {**r, "blocos": [{**b, "visuais": v["visuais"]} for b, v in zip(r["blocos"], t["blocos"])],
                      "shorts": [{**s, "visuais": v["visuais"]} for s, v in zip(r["shorts"], t["shorts"])]}
            motivos = conferir(pronto) + gates.revisado(pronto)
            if not motivos:
                return pronto
        else:
            motivos = [f"devolva {len(r['blocos'])} blocos e {len(r['shorts'])} Shorts, na mesma ordem"]
        ctx.log("a05_roteirista").info("direção reprovada: %s", motivos)
        pedido = base + "\n\nAs cenas anteriores foram reprovadas. Refaça corrigindo:\n- " + "\n- ".join(motivos[:40])
    raise GateReprovado(motivos)


def executar(ctx, entrada):
    p, dossie, combo = entrada["pauta"], entrada["dossie"], entrada["combo"]
    v = ctx.cfg["video"]
    alvo = round((v["duracao_min_s"] + v["duracao_max_s"]) / 120 * v["palavras_por_minuto"])
    plano, telas = entrada.get("molde"), entrada.get("telas")
    if not ctx.conta and not telas:  # o padrão dos Shorts é deste canal e pede a página que prova; sem ela, nem gasta com IA
        raise ErroModulo(f"falta gravar a página de prova dos Shorts: grave com src/core/gravador.py, anote em output/{ctx.video_id}/telas.json e rode python main.py run --retomar {ctx.video_id}")
    lista_fatos = "\n\nFatos verificados:\n" + "\n".join(f"[{f['id']}] {f['texto']} ({f['fonte']})" for f in dossie["fatos"])
    aprendizados = "Aprendizados de vídeos anteriores:\n" + ("\n".join(f"- {a}" for a in ctx.db.aprendizados()) or "- nenhum")
    casa = "Formatos da casa:\n" + "\n".join(f"- {k}: {f['nome']}: {f['serve']}" for k, f in ctx.cfg["formatos"].items())
    provas = "\n".join(f"- {x.get('titulo')} | {x.get('url')} | {x.get('views')} visualizações | média do canal: {x.get('media_canal', 'não medida')}" for x in (p.get("publico") or {}).get("achados", [])) or "- nenhum"
    base = (f"Assunto: {p['empresa']}. Pilar: {p['pilar_nome']}.\n{contexto(p, dossie)}\n{casa}\nVídeos sobre o tema em outros canais:\n{provas}\n"
            f"Caminho do meio da história: {combo['ordem']}.\n"
            f"Gancho ({combo['gancho']}): {GANCHOS[combo['gancho']]}\n"
            + (instrucoes(plano) + "\nO caminho do meio diz o conteúdo; o molde diz o tempo. Una partes do caminho se o molde tiver menos blocos.\n" if plano else "Não há molde de retenção: devolva \"loops\" vazio.\n") +
            f"Tamanho: cerca de {alvo} palavras de narração, somando todos os blocos.\n"
            f"Shorts: {ctx.cfg['shorts']['por_video']}, de {padrao.FALA[0]} a {padrao.FALA[1]} palavras contando o gancho, cada um com gancho próprio.\n{aprendizados}{lista_fatos}")
    tela = (f"Assunto: {p['empresa']}. Pilar: {p['pilar_nome']}.\nGráfico principal: {combo['grafico']}.\n"
            f"Ritmo visual: uma cena nova a cada {RITMOS[combo['ritmo']]} segundos, em média.\n"
            + ("Gravações de tela disponíveis:\n" + "\n".join(f"- {k}: {t}" for k, t in telas.items()) + "\n" if telas else "Não há gravação de tela: não use o tipo \"tela\".\n") +
            ("" if ctx.conta else f"Cada Short, sem exceção: abre e fecha no mesmo objeto \"3d\", nunca no mesmo plano; a primeira cena leva de 1 a {padrao.TELA} palavras; no meio, ao menos {padrao.PROVA} cena \"tela\".\n") +
            "".join(f"- livre:{k}: {f['obra']} ({f.get('legenda', '')})\n" for k, f in livres.fichas(ctx.raiz).items()) +
            aprendizados + lista_fatos)
    do_canal = lambda r, com_tela=True: [] if ctx.conta else padrao.roteiro(r, com_tela)
    vazias = lambda r: {**r, **{k: [{"visuais": [], **x} for x in r[k]] for k in ("blocos", "shorts")}}  # na primeira passada ainda não há cena, e criacao.texto lê o campo
    texto = lambda r: (gates.fatos(r, dossie) + gates.linguagem(r, p.get("pilar") == "E") + gates.tamanho(ctx.cfg, r, False)
                       + gates.historia(r) + gates.molde(r, plano)
                       + criacao.embalagem(r, ctx.cfg["formatos"]) + criacao.texto(vazias(r)) + desejo.pecas(r) + intro.texto(r) + do_canal(r, False))
    imagem = lambda r: (gates.fatos(r, dossie) + gates.tamanho(ctx.cfg, r) + direcao.conferir(r, v["imagem_real_min"], telas)
                        + direcao.autoria(r, v.get("imagem_propria_min", 0)) + direcao.realidade(r, v["imagem_real_min"], ctx.cfg["mostrar"]["oficial_max"])
                        + direcao.relevancia(r, ctx.cfg["mostrar"]["nomes"], livres.fichas(ctx.raiz), telas)
                        + criacao.sincronia(r) + criacao.reengajamento(r) + intro.imagem(r) + do_canal(r))
    return dirigir(ctx, escrever(ctx, base, dossie, texto), tela, imagem)
