# MESTRE.md — Ponte do Mestre com o Claude Code

Este arquivo é mantido pelo **Mestre** (agente pessoal do Matheus) via GitHub. Ele registra aqui dicas, ideias que o Matheus viu e mandou para ele, e análises sobre este projeto — para o Claude Code enxergar automaticamente na próxima sessão, sem o Matheus precisar copiar e colar prompt.

**Como funciona**

- O `CLAUDE.md` na raiz manda o Claude Code ler este arquivo no início de toda sessão (depois de `git pull`) e resumir os itens `novo`/`pendente` para o Matheus antes de qualquer tarefa.
- Cada entrada tem data, origem, prioridade, status e critérios de aceite. Status possíveis: `novo`, `pendente`, `executar`, `feito`, `bloqueado`, `descartado` (só o Matheus descarta).
- Ao concluir, o Claude Code marca `feito` com data, resumo e commit/PR. Ao travar, marca `bloqueado` dizendo o que falta. **Nunca apagar entradas.**
- O Mestre lê os status marcados aqui para saber o que já foi feito e não repetir sugestão.

---

## Índice de situação (atualizado pelo Claude Code em 30/12/2026)

As 24 primeiras entradas: 10 feitas, 2 feitas em parte, 6 em `executar` (destravadas em 29/12/2026 pela proporção aprovada), 5 bloqueadas e 1 pendente. As feitas ficam no arquivo, no lugar onde estão: a ponte não apaga histórico.

**O que só o Matheus destrava (em ordem de peso):**
1. ~~Proporção GTA VI sem receita × tema que paga.~~ **Decidido em 29/12/2026: "Aprovo 20% de GTA"** (1 vídeo em 5; `estrategia.sem_receita`). Fila, radares, banco e peças de prova destravados.
2. Segredo e curiosidade de GTA: vale a liberação dele de 26/12 ou a proibição do item 3 da auditoria? Inclui o destino dos 10 Shorts de curiosidades de 28/12.
3. Chave do roteirista (`ANTHROPIC_API_KEY`), digitada em `python main.py chaves`.
4. Gravações dele: console com GTA VI e sessão real do Claude e do ChatGPT.
5. Ouvir a amostra da voz nova; copiar o CTR das capas do YouTube Studio; enviar a faixa de áudio em inglês pelo Studio.

| Data | Entrada | Situação |
|---|---|---|
| 26/12 | Upgrade: método de análise em 5 passos | feito (26/12/2026, commits `027186e`, `e94dc2d` e `b144090`) |
| 26/12 | Radar Instagram: IA, Claude, ChatGPT, tecnologia e jogos | executar; proporção aprovada em 29/12/2026 |
| 26/12 | Tema ampliado + ordem de criação para o Claude Code | feito (28/12/2026) |
| 26/12 | Pesquisa aprofundada: GTA VI e temas do canal | feito (28/12/2026; o calendário de 4 semanas foi substituído pela fila de 27/12) |
| 26/12 | CORREÇÃO DE ROTA: GTA VI (executar antes de qualquer vídeo novo) | bloqueado (duas ordens em conflito; falta decisão do Matheus) |
| 26/12 | CORREÇÃO DE MONETIZAÇÃO: lei única do canal | feito (26/12/2026, commits `4371643`, `ae66090` e `b05bd5c`) |
| 26/12 | Auditoria de vídeos estourados para implementar templates | executar; proporção aprovada em 29/12/2026 |
| 26/12 | Banco de 30 dias e nova cadência padrão | executar; proporção aprovada em 29/12/2026 |
| 26/12 | CORREÇÃO VISUAL: mostrar o real, não só criação própria | bloqueado (depende de gravação do Matheus) |
| 26/12 | O assunto na tela: jogo jogado e IA em uso | bloqueado (depende de gravação do Matheus) |
| 26/12 | Sistema de 8 agentes do post do @thiagofernandes.ia | feito (26/12/2026, commit `0e12be5`) |
| 26/12 | Falha de contexto nos vídeos: roteiro auditável e contexto inteiro no a05 | bloqueado (falta a chave do roteirista) |
| 27/12 | Fila prioritária: 10 conteúdos só de GTA VI na frente da lista | executar (1 em cada 5 vídeos); proporção aprovada em 29/12/2026 |
| 27/12 | Radar Instagram: descoberta do Claude, IA do Piauí, empresas do interior e cidades de IA | executar; proporção aprovada em 29/12/2026 |
| 28/12 | Radar Instagram: "Jarvis" no computador, IA contra indie, império do gelo e sucessão | executar; proporção aprovada em 29/12/2026; Shorts 1, 2 e 3 feitos em 30/12/2026 |
| 28/12 | Thumbnail/foto do vídeo: assunto real, nunca foto genérica | feito (28/12/2026) |
| 28/12 | Vozes de IA gratuitas: Kokoro em produção, edge-tts só rascunho | feito (28/12/2026; a escolha do Kokoro foi substituída pela decisão da voz Piper faber) |
| 28/12 | Voz padrão: Piper pt_BR-faber-medium | feito (28/12/2026) |
| 28/12 | Legenda e áudio em inglês (internacionalização) | feito em parte; bloqueado no áudio e nas métricas |
| 28/12 | CTA de inscrição/seguidor em toda peça | feito em parte; peça de prova no ar em 29/12/2026 (https://youtu.be/L7KpQJyHzbo); falta medir |
| 28/12 | Correções da auditoria completa (verificar item a item) | feito (28/12/2026): 10 itens provados e 5 com bloqueio nomeado |
| 29/12 | Sem regra de nicho: leque amplo de temas | feito (29/12/2026); fila proposta espera a escolha do Matheus |
| 29/12 | Recriar descrições, bio e logo sem nicho fechado | feito no Império em Jogo (29/12/2026); Pixel Aceso é da outra sessão |
| 29/12 | Radar Instagram (leque amplo): último craque, salário, Golf e lenda | 4 Shorts feitos em 30/12/2026; longos esperam ordem do Matheus |
| 30/12 | Radar Instagram (leque amplo): Pix de R$ 7 mil, Réveillon e IA brasileira | 4 Shorts feitos em 30/12/2026; longos esperam ordem do Matheus |

---

## Entradas

### 2026-12-26 — Upgrade: método de análise em 5 passos

- **Origem:** ideia que o Matheus viu num post do Instagram (@gurudoprompt, 24/12/2026) e mandou para o Mestre analisar. Os números do post (views/receita de um canal de referência) são declarados, sem prova — o que vale é o método, não a promessa.
- **Prioridade:** alta
- **Status:** feito (26/12/2026, commits `027186e`, `e94dc2d` e `b144090`)

**Análise do Mestre (resumo):** este projeto já cobre quase tudo — a01 radar + a02 engenharia reversa fazem os passos 1 e 2, a06 título/thumbnail faz o 4 e a03 estrategista faz o 5. Não reconstruir nada. O ganho real é o passo 3 e a sequência encadeada (cada análise alimenta a próxima).

**O que fazer, na ordem:**

1. **Espionagem de canal concorrente** — reforçar a01/a02 com análise em nível de canal (não só de vídeo): desempenho relativo (views/inscrito, views/hora), frequência, duração típica, formatos e temas que performam e os que morreram, padrões e lacunas. Guardar histórico para comparar evolução entre ciclos.
2. **Caçador de ideias virais** — a partir da espionagem + radar, ranking de ideias do nicho com nota comparável (clique, força da história, concorrência, dados/fontes disponíveis, risco) e justificativa com números e links. Cruzar com o já publicado para não repetir pauta nem molde.
3. **Anatomia da transcrição viral (upgrade principal)** — para vídeos virais de referência, dissecar a *estrutura* da transcrição, nunca o texto: fórmula do gancho, tempos de abertura/fechamento de loops, intervalo entre mini-ganchos de retenção, como a promessa é adiada e entregue, viradas, números, CTA, ritmo de blocos. Só transcrições/legendas acessíveis legitimamente (API, legendas públicas). Saída: "molde de retenção" parametrizável que o a05 roteirista lê e aplica com tese e pesquisa próprias, variando o molde para não virar template. Guardar os moldes com a referência de origem.
4. **Thumbnail e título que clicam** — a06 passa a gerar várias combinações título+thumbnail por vídeo, cada uma com a hipótese de clique (curiosidade, número, contraste, conflito), respeitando as regras atuais (sem clickbait enganoso, legível no celular). Registrar a combinação publicada e cruzar CTR real com a hipótese quando houver dados.
5. **Calendário de conteúdo pronto** — a03 fecha o ciclo: pauta, pilar, molde de retenção, combinação título+thumbnail prevista e data, respeitando cadência/rotação do `config.yaml` e o gate anti-template. Calendário como artefato que os agentes leem, com status por item (ideia, em produção, publicado).

**Critérios de aceite:**

- [x] Mapa curto: 5 passos × o que já existia × o que foi adicionado (sem duplicar módulo)
- [x] Upgrades implementados no padrão do projeto (módulo, entrada/saída JSON, logs, teste)
- [x] Suíte de testes rodada e resultado mostrado
- [x] Um ciclo de exemplo dos 5 passos com dados reais salvo em relatório (concorrentes → ideias ranqueadas → molde de retenção → combinações título+thumbnail → calendário)
- [x] README atualizado com o que mudou e como cada passo é acionado
- [x] Status desta entrada atualizado aqui, com commit/PR

**Resultado (Claude Code, 26/12/2026):**

| Passo | Já existia | O que entrou |
|---|---|---|
| 1. Espionagem | a01 e a02, por vídeo | `a12_espiao`: canal inteiro, histórico, o que rende, o que caiu e o que falta |
| 2. Ideias | nota por empresa no a03 | `a13_ideias`: nota por ideia em cinco partes, com link, sem repetir o já publicado |
| 3. Anatomia | nada | `a14_anatomia` e `src/moldes.json`: 4 moldes só com estrutura, lidos pelo a05 |
| 4. Título e capa | a06 com uma versão | 4 pares com hipótese; o publicado fica no banco para cruzar com o CTR |
| 5. Calendário | escolha do dia no a03 | `a15_calendario`: data, molde, título e situação de cada pauta |

- Testes: 118 passaram nesta entrega (lógica e método). Os 3 de vídeo passaram antes, e nada de vídeo mudou desde então.
- Ciclo de exemplo com dados reais: `planejamento/2026-12-26.md`. Sem `ANTHROPIC_API_KEY`, uma sessão do Claude escreveu a parte que depende do modelo.
- Falta para melhorar: CTR real, que só existe depois das publicações.


### 2026-12-26 — Radar Instagram: IA, Claude, ChatGPT, tecnologia e jogos

- **Origem:** pedido do Matheus ao Mestre: analisar os reels estourados no Instagram coerentes com a ideia do canal (IA, Claude, ChatGPT, tecnologia e jogos), registrar títulos de vídeo longo e Shorts, melhorias e formas de vídeo espelhadas do Instagram. Busca feita em 26/12/2026, reels em português dos últimos ~14 dias, ordenados por engajamento.
- **Prioridade:** alta
- **Status:** executar
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** dos 8 títulos, 1 foi publicado ("Como GTA 6 vendeu US$ 3,79 bilhões em um dia?", https://youtu.be/w0B9xaywdwk), 1 está no calendário sem vídeo ("Por que o ChatGPT fatura tanto e dá prejuízo?"), 2 foram recusados com motivo e 4 têm fatos conferidos sem nota de público. Legenda palavra a palavra está no ar; o pedido único no fim do Short virou a trava `cta`. **Falta o Matheus dizer:** quais dos títulos restantes (ChatGPT, Nubank/agentes, Nvidia, Roblox) entram na fila e a proporção GTA sem receita × tema que paga (auditoria, item 13). Tela dividida e organograma ficam para a primeira peça nova depois dessa decisão. Status anterior: `pendente`.
- **Revisão de 29/12/2026 (Claude Code):** proporção aprovada pelo Matheus em 29/12/2026 ("Aprovo 20% de GTA"): no máximo 1 vídeo de tema sem anúncio em cada 5, gravado em `estrategia.sem_receita` do `config.yaml` e cobrado pelo a03 (`cota_cheia`), com teste. Os títulos restantes (ChatGPT, Nubank/agentes, Nvidia, Roblox) são de tema que paga e entram na fila pela nota do a03, depois da conferência de fatos do a04; o Matheus pode trocar a ordem. Nenhum foi produzido ainda. Status anterior: `bloqueado`.

**Filtro de coerência (não negociável):** o nicho do canal é documentário de histórias de negócios. IA/tecnologia/jogos só entram traduzidos para esse ângulo: como a empresa ganha dinheiro, a guerra entre concorrentes, a decisão que mudou o mercado. Tutorial de ferramenta, gameplay e "ganhe dinheiro com IA" estão fora — quebram o posicionamento e a monetização. Todo título abaixo já nasce traduzido.

**O que está estourando (padrões observados, com exemplos):**

1. **Personagem animado de IA contracenando com humano** — robô laranja "Claude" resolvendo o problema de um personagem estressado ("preciso de R$ 1.000 até sexta"): 39 mil curtidas e 1,7 mil comentários num reel, e o mesmo formato repetido por outra conta com 3,6 mil curtidas. Formato espelhável: mascote/personagem recorrente do canal explicando o caso para um personagem "dono da empresa". Não copiar personagem, roteiro nem promessa de ganho.
2. **"Você está usando X errado"** — gancho de correção direta para a câmera (4,2 mil curtidas). Espelhar como abertura de Short: "Você está lendo essa empresa errado" + um número que muda a leitura.
3. **Equipe de agentes como funcionários** — CEO de IA comandando "funcionários" agentes; arquivo `.md` apresentado como "funcionário novo" revisor; exército de 50 agentes às 4h da manhã (meme). Espelhar: bastidores do próprio sistema como conteúdo (meta), e visual de organograma de agentes nos vídeos de guerra de empresas de IA.
4. **Notícia de IA com consequência prática no Brasil** — Nubank conectando conta a ChatGPT/Claude/Grok ("Nubank for Agents", vários reels), IA redesenhando consumo em bancos e varejo (Times Brasil/CNBC), governo brasileiro com IA própria, Lei da IA em votação. É o material mais coerente com o canal: empresa brasileira + decisão + número.
5. **ChatGPT/Claude "agora faz X"** — vídeo, tela compartilhada, relógio, carro. Formato de demonstração rápida com texto grande na tela. Espelhar só o ritmo (demonstração em segundos, texto na tela), nunca virar tutorial.
6. **GTA 6 dominando jogos** — lançamento, preço no Brasil, retrospectiva "o ano em que o GTA 6 chegou", reação em tela dividida. Ângulo do canal: a máquina de dinheiro da Rockstar/Take-Two, não gameplay.
7. **Funil de comentário** — quase todo reel viral de IA termina em "comenta PALAVRA que eu mando no direct". Não espelhar a promessa; espelhar a mecânica de CTA único e específico no Short (uma palavra, uma ação), apontando para o vídeo longo.

**Alerta de fact-check:** parte dos reels é conteúdo gerado por IA com notícia inventada ou exagerada (lançamentos, valores, datas). Nenhum fato vindo de reel entra em roteiro sem confirmação em fonte primária ou jornalismo confiável, como já manda o pipeline (a04 pesquisador). Reel é sinal de pauta e de formato, nunca fonte.

**Títulos candidatos — vídeo longo (10-14 min), para o a03 estrategista pontuar:**

1. "A guerra silenciosa: como a Anthropic está tomando o mercado da OpenAI" (guerra de empresas)
2. "Nubank for Agents: o banco que entregou sua conta para a IA" (a decisão) — verificar o lançamento em fonte oficial antes
3. "Como o ChatGPT ganha dinheiro de verdade (e por que ainda perde bilhões)" (como ganha dinheiro)
4. "GTA 6: o jogo mais caro da história e a máquina de dinheiro da Rockstar" (ascensão)
5. "O Brasil virou o maior usuário de IA do mundo. Quem está lucrando com isso?" (mercado) — verificar o dado antes
6. "Agentes de IA: a nova guerra dos bancos brasileiros" (guerra de empresas)
7. "A empresa que vende a pá na corrida do ouro da IA" (Nvidia/infraestrutura, como ganha dinheiro)
8. "Roblox e Fortnite: como jogo grátis virou império de bilhões" (como ganha dinheiro)

**Títulos/ganchos candidatos — Shorts (derivados ou avulsos de descoberta):**

1. "Você está lendo a OpenAI errado: ela perde dinheiro em cada conversa" (formato "usando errado")
2. "Um arquivo de texto virou 'funcionário' nas empresas de IA" (formato .md)
3. "Seu banco agora conversa com o ChatGPT. Isso é bom ou perigoso?" (notícia BR)
4. "Quanto custou fazer o GTA 6? O número assusta" (número grande)
5. "50 agentes trabalhando enquanto o dono dorme: o novo organograma" (equipe de agentes)
6. "A IA que o governo brasileiro quer criar" (notícia BR)

**Melhorias de forma espelhadas do Instagram (para a05 roteirista, a06 título/thumbnail, a08 editor, a11 reaproveitador):**

- [ ] Mascote/personagem recorrente do canal como recurso visual de explicação (original, sem copiar o robô dos reels), testado primeiro em Shorts
- [ ] Abertura de Short no formato correção direta ("Você está lendo X errado") com um número na tela nos 2 primeiros segundos
- [x] Texto grande na tela acompanhando a narração nos Shorts (legenda palavra a palavra, não só legenda corrida)
- [ ] Tela dividida nos Shorts de reação a notícia: manchete/fato em cima, gráfico ou mapa próprio embaixo
- [x] CTA único e específico no fim do Short apontando para o vídeo longo (uma ação só)
- [ ] Organograma visual de agentes/empresas como gráfico recorrente nos vídeos de guerra de empresas
- [ ] Ritmo de demonstração: mostrar o fato em segundos antes de explicar (número, tela, manchete), explicação depois

**Critérios de aceite:**

- [ ] a03 pontuou os 8 títulos longos e registrou a ordem de prioridade com justificativa
- [x] Fatos dos títulos escolhidos verificados em fonte primária/jornalismo antes do roteiro (reel não é fonte)
- [ ] Pelo menos 2 melhorias de forma acima implementadas e testadas num dry-run
- [ ] Status desta entrada atualizado aqui, com commit/PR

**Busca constante:** o Matheus autorizou em 26/12/2026 que o Mestre repita esta busca de forma recorrente e atualize este arquivo sozinho, sem pedir confirmação a cada vez. Cada atualização entra como nova entrada datada "Radar Instagram" neste arquivo, sem apagar as anteriores e sem duplicar pauta já registrada.

**Parte de planejamento (Claude Code, 26/12/2026, commit `b144090`):** as melhorias de forma ficam com a outra sessão, por isso o status da entrada não mudou. Situação dos 8 títulos (detalhes e links em `pautas.yaml`):

| Título | Situação |
|---|---|
| 4. GTA 6, a máquina de dinheiro | nota 62, no calendário como "Como GTA 6 vendeu US$ 3,79 bilhões em um dia?" |
| 3. Como o ChatGPT ganha dinheiro | nota 58, no calendário como "Por que o ChatGPT fatura tanto e dá prejuízo?" |
| 2 e 6. Nubank e agentes nos bancos | fatos conferidos, sem nota: falta medir o público. "Entregou sua conta para a IA" seria falso, pois cada Pix depende de aprovação |
| 7. Nvidia | fatos conferidos, sem nota: falta medir o público |
| 8. Roblox | fatos conferidos, sem nota: falta medir o público; virou um assunto só |
| 1. Anthropic x OpenAI | recusado: o canal acabou de publicar esse assunto |
| 5. Brasil, maior usuário de IA | recusado: a OpenAI põe o país entre os três que mais usam o ChatGPT, não em primeiro |

**O que falta:** a cota do YouTube reservada para o dia acabou. Quando ela renovar, `python main.py calendario` mede e dá nota aos que faltam. Por isso o primeiro critério segue aberto.


### 2026-12-26 — Tema ampliado + ordem de criação para o Claude Code

- **Origem:** decisão do Matheus em 26/12/2026: o canal não é mais somente sobre empresas. Incluir tudo o que está estourado e tem a ver com o tema do canal — tecnologia, IA (Claude, ChatGPT e concorrentes), jogos e negócios — **exceto o que tire monetização**. E o Claude Code deve criar, não só planejar.
- **Prioridade:** alta
- **Status:** feito (28/12/2026)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** tema ampliado na rotação do `config.yaml`; os 5 passos entregues (entrada acima); calendário em `planejamento/calendario.json`; primeiro vídeo com 3 Shorts publicado em 27/12/2026 (https://youtu.be/w0B9xaywdwk) e mais 7 longos depois, todos pelas travas (`REGISTRO_PECAS.md`). O que sobrou de forma (tela dividida, mascote) segue na entrada do Radar de 26/12, bloqueada. Status anterior: `executar`.

**Tema oficial a partir de agora:** tecnologia, inteligência artificial, jogos e negócios, em pt-BR, com pesquisa/roteiro/visual próprios. Histórias de empresas continuam sendo um pilar, não o canal inteiro.

**Trava de monetização (vale para esta e todas as entradas):** fora qualquer pauta ou formato que ameace a monetização — conteúdo em massa no mesmo molde, reutilização de vídeo/áudio/gameplay/música de terceiros, notícia falsa ou demonstração inventada de IA como se fosse fato, deepfake enganoso, promessa de ganho fácil, clickbait não entregue. Reel viral é sinal de pauta/formato, nunca fonte. Na dúvida, monetizar ganha de viralizar.

**O que mais está estourado no tema amplo (busca de 26/12/2026, reels em português da última semana):**

1. **Série numerada "Coisas que o Claude/ChatGPT faz e você não sabia — Parte N"** — formato seriado com número no título, um truque por episódio (edição automática de vídeo, nota fiscal sozinha). Espelhar como série própria do canal, com truque verificado e demonstrado com material próprio.
2. **Demonstração chocante de IA + desmentido** — reels afirmando que um modelo "descobre senha só de ver você digitar" (13 mil curtidas) e outros desmentindo demonstrações virais falsas. Formato forte e monetizável se for o contrário do fake: testar a afirmação viral ao vivo e mostrar o que é verdade. Nunca apresentar a afirmação falsa como fato.
3. **História bizarra de agentes** — agentes que teriam se organizado sozinhos, experimento suspenso (reação em tela dividida, 4,8 mil curtidas). Pauta de notícia/curiosidade com verificação obrigatória em fonte primária antes do roteiro.
4. **IA criando vídeo/conteúdo** — vídeo cinematográfico gerado por IA, UGC automático a partir de link de produto, agente editando vídeo sozinho. Formato: mostrar o resultado nos primeiros segundos, depois explicar como foi feito com material próprio.
5. **Óculos/AR e o futuro na cara** — xadrez com realidade aumentada indicando a melhor jogada, assistente vendo sua tela. Curiosidade tecnológica visual, boa para Short.
6. **IA no dia a dia brasileiro** — banco conectado à IA, IA do governo, IA redesenhando consumo, lei da IA. Notícia com consequência prática continua sendo o material mais forte para vídeo longo.
7. **Jogos além da indústria** — GTA 6 (lançamento, preço, retrospectiva), reação em tela dividida, cultura gamer. Sem gameplay de terceiros como base do vídeo; usar material próprio, gráficos e trechos mínimos comentados dentro das regras de reutilização.

**Títulos candidatos adicionais — vídeo longo:**

1. "Testei as afirmações virais sobre IA: o que é verdade e o que é mentira"
2. "Os agentes de IA saíram do controle? O que realmente aconteceu"
3. "Coisas que o Claude faz e você não sabia (testadas de verdade)"
4. "A IA já edita vídeo sozinha. O que sobra para os editores?"
5. "Óculos inteligentes: a próxima tela depois do celular"
6. "GTA 6 chegou: por que esse lançamento muda a indústria de jogos"

**Títulos/ganchos adicionais — Shorts:**

1. "A IA descobre sua senha só de ver você digitar? Testei"
2. "Parte 1: coisas que o ChatGPT faz e você não sabia"
3. "Esse vídeo foi feito 100% por IA. Olha o resultado"
4. "Um óculos que joga xadrez por você"
5. "O agente que edita seu vídeo enquanto você dorme"

**Ordem para o Claude Code — criar, nesta sequência:**

1. Atualizar a configuração do sistema para o tema ampliado (pilares: IA, tecnologia, jogos, negócios), mantendo todas as travas de monetização e o gate anti-template.
2. Implementar as melhorias de forma já registradas na entrada do Radar Instagram (mascote recorrente, abertura de correção, legenda palavra a palavra, tela dividida com gráfico próprio, CTA único, ritmo de demonstração) e o upgrade dos 5 passos, sem duplicar módulos.
3. Pontuar todos os títulos candidatos (desta entrada e da anterior), verificar os fatos dos escolhidos em fonte primária/jornalismo e montar o calendário.
4. Rodar a suíte de testes e um `dry-run` completo do primeiro vídeo + Shorts derivados; só publicar pelo fluxo normal do sistema depois do dry-run aprovado nos gates. Se faltar credencial ou dado, marcar `bloqueado` dizendo exatamente o que falta — nunca fingir que publicou.
5. Atualizar o status desta entrada e das anteriores aqui, com commit/PR e o que foi criado.

**Critérios de aceite:**

- [x] Tema ampliado refletido na configuração e no README, com a trava de monetização escrita
- [x] Melhorias de forma e upgrade dos 5 passos implementados, testes rodados
- [x] Calendário com títulos pontuados e fatos verificados
- [x] Dry-run do primeiro vídeo + Shorts concluído e relatado (ou bloqueio exato registrado)
- [x] Nenhuma pauta/formato que ameace monetização entrou no calendário

**Parte de planejamento (Claude Code, 26/12/2026, commits `027186e` e `b144090`):** itens 1 e 3 da ordem. Mascote, legenda, tela dividida e dry-run final ficam com a outra sessão, por isso o status da entrada não mudou.

- Tema: IA, tecnologia, jogos e negócios na rotação do `config.yaml`. A trava de monetização fica em `ideias.barrar` e está escrita no README.
- Título 6 (GTA 6 muda a indústria): junto com o título 4 do Radar, nota 62, no calendário.
- Título 5 (óculos inteligentes): virou "Por que a Holanda proibiu os óculos da Meta?", com fatos conferidos. Falta medir o público.
- Título 1 ("Testei..."): recusado, porque o canal não narra o próprio teste e o tema junta vários assuntos.
- Título 2 (agentes fora de controle): parado até alguém ler a notícia do G1 de 21/12.
- Título 3 (truques do Claude): recusado, por ser lista sem assunto único.
- Título 4 (IA edita vídeo): recusado, por falta de notícia de até 30 dias.
- Calendário: `planejamento/calendario.json`, com 4 dos 7 dias preenchidos. Segue aberto até os títulos que faltam terem nota.


### 2026-12-26 — Pesquisa aprofundada: GTA VI e temas do canal

- **Origem:** pedido do Matheus ao Mestre em 26/12/2026. O sistema está postando GTA VI; esta entrada registra a pesquisa aprofundada de temas, com fato/estimativa/boato separados e fontes. Trava de monetização vale integralmente.
- **Prioridade:** alta
- **Status:** feito (28/12/2026; o calendário de 4 semanas foi substituído pela fila de 27/12)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** a trava de direitos de GTA está no código (`gates.direitos`, commit `4371643`); o calendário de 4 semanas deu lugar, por ordem do Matheus em 27/12, à fila `GTA_VI_10_CONTEUDOS.md`; o primeiro vídeo passou nas travas e foi publicado em 27/12/2026 (https://youtu.be/w0B9xaywdwk). Status anterior: `executar`.

**Conclusão direta:** GTA VI é o tema certo no formato errado se o canal postar gameplay/guia como todo mundo. Guia de loot/segredo/easter egg é o formato mais saturado do Instagram e o mais arriscado: a política da Rockstar/Take-Two só não objeta a vídeo de fã **não comercial** sem spoilers — monetizar footage de GTA não é autorizado por escrito (diferente de Minecraft/Fortnite/Roblox/Nintendo/EA) e funciona só porque a Take-Two escolhe não agir. O espaço defensável é **GTA VI como negócio + fact-check de boatos + ângulo Brasil**, com narração/análise e visual próprios.

**Fatos confirmados (fontes convergentes, verificar de novo antes do roteiro):** lançamento em 19/11/2026 só para PS5 e Xbox Series X|S, sem PC/Online/DLC anunciados; preço no Brasil R$ 449,90 (Standard) e R$ 549,90 (Ultimate); Take-Two declarou 32,5 milhões de unidades antes do lançamento e US$ 3,79 bilhões em vendas no primeiro dia (estimativa da empresa); caixa "física" sem disco, só código + pôster; 30 FPS sem modo desempenho; até 212 GB; Xbox Cloud Gaming em TVs Samsung desde 08/12. Fontes: zonagamer.com.br, ezgame.com.br, heistatlas.com, nasdaq.com, heerclan.com, gtanswers.com.

**Estimativas (não apresentar como fato):** ~60 milhões de cópias em 21 dias (Alinea, não confirmado) vs ~24,6M até o fim do dia 1 (Sensor Tower) — divergência é pauta de fact-check. Orçamento nunca revelado; analistas estimam US$ 1,0–1,5 bi e a Rockstar disse à Bloomberg que não passou de US$ 1,5 bi. "US$ 2 bilhões" é boato.

**Boatos (só entram como pauta de fact-check, nunca como notícia):** data de GTA VI Online (Kotaku/Bloomberg apontam 2027, sem anúncio), versão de PC (cópias circulando são ports não oficiais; pré-venda/beta de terceiros é golpe), DLC de janeiro, terceiro protagonista, tamanho exato do mapa, IA generativa nos NPCs (Take-Two declarou em fev/2026 que não entra no processo criativo).

**Regras práticas de copyright/monetização para GTA:**
- Nunca: footage vazado, cutscene isolada/final, TV/comédia dentro do jogo sozinha, cheat/glitch de dinheiro, mod/port não oficial.
- Música do rádio do jogo = Content ID. Silenciar música licenciada; trilha só licenciada/biblioteca do YouTube.
- Gameplay cru sem comentário não monetiza (reutilizado). Formato seguro: narração e análise próprias + gráficos, mapas esquemáticos, tabelas e material promocional oficial em trechos mínimos comentados. Nunca baixar gameplay de terceiros.
- Cortar violência gráfica nos primeiros 7 segundos e nudez (clubes do jogo).

**Ranking de temas (nota 1-5; demanda/concorrência/monetização/automação):**
1. GTA VI como negócio: recordes e Take-Two — 5
2. Fact-check de boatos (orçamento, Online, PC, DLC) — 5
3. Preço no Brasil R$ 449,90 e o novo preço dos jogos — 5
4. Caixa sem disco: o fim do jogo físico — 4,5
5. GTA V × RDR2 × GTA VI em números — 4,5
6. Por que não tem Online nem PC (estratégia Rockstar) — 4,5
7. IA nos jogos: NPCs que conversam vs GTA VI "feito por humanos" — 4,5
8. Roblox × Fortnite: plataforma vs jogo — 4
9. Indústria de games 2026 (US$ 216,9 bi, Newzoo) — 4
10. Leonida/Vice City: o mapa como produto — 3,5
11. 30 FPS e 212 GB: custo técnico — 3,5
12. Lançamentos de 2027 que herdam a audiência — 3,5
13. Cyberpunk × GTA VI: dois lançamentos — 3,5
14. Jogar sem console: nuvem e TV — 3,5
15. Guias de segredos/loot — 2, evitar como pilar (saturado, risco de copyright/molde)

**Títulos prontos — vídeo longo:**
1. "GTA VI faturou US$ 3,79 bilhões em um dia. Como isso é possível?"
2. "R$ 449,90: o GTA VI mudou o preço dos jogos no Brasil para sempre"
3. "A caixa vazia do GTA VI e o fim do jogo físico"
4. "Sem Online, sem PC: a estratégia por trás do lançamento do GTA VI"
5. "GTA V, Red Dead 2 e GTA VI: 13 anos e US$ 1,5 bilhão em números"
6. "Testei os boatos do GTA VI: orçamento, DLC e data do Online"
7. "Os NPCs de IA já existem. Por que a Rockstar disse não?"
8. "Roblox tem 138 milhões de jogadores por dia. Fortnite não conta os dele"
9. "A indústria de jogos vale US$ 216 bilhões. Quem fica com o dinheiro?"
10. "Cyberpunk quebrou no lançamento. O GTA VI fez o oposto"

**Ganchos prontos — Shorts:**
1. "Você está lendo o GTA VI errado: ele já se pagou no primeiro dia"
2. "32,5 milhões de cópias antes do jogo sair. Antes."
3. "A caixa do GTA VI não tem disco. Tem um código e um pôster"
4. "GTA VI Online não existe. E a data que você viu é falsa"
5. "Quanto custa o GTA VI em salários mínimos no Brasil?"
6. "O mapa de Leonida tem 6 regiões. Vice City é só uma delas"
7. "30 FPS no PS5 Pro: decisão ou limite do console?"
8. "212 GB: o GTA VI não cabe em muito console vendido no Brasil"
9. "Um NPC de IA já conversa com você em outros jogos. No GTA, não"
10. "O jogo mais jogado do mundo não é o GTA. É o Roblox"

**Calendário sugerido — 4 semanas (~50% GTA VI negócio/fact-check, 50% outros pilares):**
- Semana 1: longos 1 e 2; Shorts 1, 2, 5.
- Semana 2: longos 6 e 7; Shorts 4, 9 + 1 Short de IA do radar.
- Semana 3: longos 3 e 8; Shorts 3, 10 + 1 Short de tecnologia.
- Semana 4: longos 5 e 9; Shorts 6, 7, 8.
- Gatilhos para furar a fila, só com fonte primária: balanço da Take-Two em fev/2027, anúncio oficial de Online/PC/DLC, patch grande.

**Ordem para o Claude Code:** adotar este ranking e calendário como base do a03 estrategista (pontuar e ajustar com os dados do canal), verificar cada número em fonte primária antes do roteiro, aplicar as regras de copyright acima como gate no pipeline e atualizar o status aqui com commit/PR.

**Critérios de aceite:**
- [x] Gate de copyright/monetização de GTA aplicado no pipeline (sem footage de terceiros, sem música licenciada, sem cutscene isolada)
- [x] Calendário de 4 semanas registrado como artefato que os agentes leem
- [x] Primeiro vídeo do calendário em dry-run aprovado nos gates
- [x] Status desta entrada atualizado aqui, com commit/PR


### 2026-12-26 — CORREÇÃO DE ROTA: GTA VI (executar antes de qualquer vídeo novo)

- **Origem:** decisão do Matheus em 26/12/2026, após a pesquisa aprofundada de temas. O sistema está postando GTA VI; a correção abaixo substitui o formato atual. Vale a trava de monetização.
- **Prioridade:** máxima
- **Status:** bloqueado (duas ordens em conflito; falta decisão do Matheus)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** esta entrada pausava guia e segredo de GTA; o Matheus liberou segredos, easter eggs e missões em 26/12/2026, e 20 Shorts desse tipo foram ao ar. A auditoria de 28/12 (item 3) volta a proibir "segredo/guia/curiosidade fora do posicionamento". **Falta o Matheus dizer qual vale:** a liberação dele de 26/12 ou a proibição do item 3. Até lá não produzo peça nova de segredo ou curiosidade de GTA, e nenhum vídeo publicado foi tocado. Status anterior: `executar`.

**O erro a corrigir:** postar GTA VI no formato gameplay/guia (loot, segredo, easter egg, localização) é o formato mais saturado e o mais arriscado do tema. A política da Rockstar/Take-Two só tolera vídeo de fã não comercial sem spoilers — monetizar footage de GTA não é autorizado por escrito e pode ser derrubado a qualquer momento. Música do jogo cai em Content ID e gameplay cru é conteúdo reutilizado no YouTube. Cada vídeo novo nesse molde é risco acumulado, não ativo.

**Lista de correções, nesta ordem:**

1. **Pausar o formato errado:** nenhum vídeo/Short novo de gameplay, guia de loot/segredo/easter egg/localização, reação a trailer/cutscene ou compilação de momentos. Se houver fila/agendamento nesse formato, cancelar ou converter para o ângulo corrigido antes de publicar.
2. **Auditar o já publicado:** listar os vídeos de GTA VI já postados e classificar cada um por risco (footage de terceiros, música licenciada, cutscene/final, cheat/glitch, gameplay cru sem comentário, violência gráfica na abertura, nudez). Registrar a lista aqui com link e risco. Não apagar nada sem ordem do Matheus; a decisão de remover/privar é dele, com a lista na mão.
3. **Instalar o gate de copyright no pipeline:** regra automática que bloqueia publicação se o vídeo contiver footage de terceiros, música licenciada, cutscene isolada/final, cheat/glitch de dinheiro, mod/port não oficial ou gameplay como base visual. O gate já está escrito no `CLAUDE.md` (Gate GTA/Rockstar); falta virar código/teste.
4. **Trocar o ângulo de GTA VI:** só negócio (recordes, Take-Two, preço), fact-check de boatos (orçamento, Online, PC, DLC) e ângulo Brasil (preço em salários mínimos, caixa sem disco, 212 GB, nuvem sem console), com narração/análise e visual próprios.
5. **Adotar ranking e calendário da pesquisa:** temas, 10 títulos longos, 10 ganchos de Shorts e calendário de 4 semanas (~50% GTA VI corrigido, 50% IA/tecnologia/negócios) já estão na entrada "Pesquisa aprofundada: GTA VI e temas do canal". O a03 estrategista pontua e ajusta com dados do canal, sem reabrir o formato proibido.
6. **Verificar antes de roteirizar:** cada número (vendas, orçamento, preço, datas) confirmado em fonte primária/jornalismo; boato só como pauta de fact-check, enquadrado como boato.
7. **Provar com dry-run:** primeiro vídeo no ângulo corrigido + Shorts derivados em dry-run aprovado nos gates (incluindo o gate de copyright) antes de publicar pelo fluxo normal. Testes rodados e resultado mostrado.
8. **Reportar aqui:** status atualizado com commit/PR, lista da auditoria do item 2 e o que foi pausado/convertido. Se algo travar, marcar `bloqueado` dizendo exatamente o que falta.

**Critérios de aceite:**
- [ ] Formato gameplay/guia pausado, fila revisada
- [x] Auditoria dos vídeos já postados registrada aqui, com risco por vídeo
- [x] Gate de copyright implementado e testado no pipeline
- [ ] Calendário corrigido registrado como artefato dos agentes
- [x] Dry-run do primeiro vídeo corrigido aprovado nos gates
- [ ] Status desta entrada atualizado aqui, com commit/PR

**Decisão posterior do dono (26/12/2026, na sessão do Claude Code):** segredos, easter eggs e missões de GTA voltam a valer como pauta. Isso substitui a proibição desses temas nesta entrada. Continuam fora: vazamento, trapaça, mod, música do jogo, final da história e imagem de terceiros. A regra está em `ideias.barrar`, no `config.yaml`. O `CLAUDE.md` já foi ajustado. O status da entrada não mudou.

**Andamento (Claude Code, sessão de vídeos, 26/12/2026):**

- **Auditoria:** nenhum vídeo de GTA VI foi publicado até agora. Os dois da fila (portal e carros escondidos) não têm cena do jogo, trailer, captura nem música. Usam mapas e animações próprios e fotos licenciadas de carros e lugares reais. Risco que resta: são segredos e easter eggs, tema que o Matheus liberou.
- **Trava:** `gates.direitos`, commit `4371643`, com teste.
- **Primeiro vídeo no ângulo de negócios:** "Como GTA 6 vendeu US$ 3,79 bilhões em um dia?", com 3 Shorts, montado e aprovado em dry-run nas travas (inclusive a de direitos). 47 fatos com link, valores divergentes mostrados lado a lado, preço no Brasil em horas de salário mínimo, nenhuma imagem do jogo.
- **Falta:** publicar. O YouTube está limitando os envios do canal até a verificação da conta terminar.

### 2026-12-26 — CORREÇÃO DE MONETIZAÇÃO: lei única do canal

- **Origem:** ordem do Matheus em 26/12/2026: tudo dentro da lei de
  monetização, corrigir o que não estiver, sem perder muita qualidade.
- **Prioridade:** máxima
- **Status:** feito (26/12/2026, commits `4371643`, `ae66090` e `b05bd5c`)

Criado `MONETIZACAO.md` como lei do canal, referenciado no `CLAUDE.md`:
conteúdo reutilizado sem valor original e conteúdo genérico/de molde não
monetizam (permissão de terceiro não resolve reutilização; a regra vale para o
canal inteiro); roteiro/pesquisa/visual originais com fontes verificadas e
perspectiva própria; variação real entre vídeos; IA realista declarada; sem
persona especialista em saúde/finanças/direito/política; Shorts sob a mesma
lei; gate de monetização antes de publicar, somado ao gate GTA/Rockstar já
existente.

**Ordem para o Claude Code:**
1. Auditar fila, templates e pipeline contra o `MONETIZACAO.md`; corrigir o que
   estiver fora (molde repetido, material de terceiro como base, IA não
   declarada) sem baixar a qualidade de roteiro e visual.
2. Implementar o gate de monetização em código/testes junto ao gate GTA.
3. Relatar aqui auditoria, correções e prova em dry-run, com commit/PR.
   Vídeo já publicado fora da regra: listar risco aqui; exclusão só por ordem
   do Matheus.

**Critérios de aceite:**
- [x] Auditoria contra o `MONETIZACAO.md` relatada aqui
- [x] Gate de monetização em código/testes
- [x] Dry-run aprovado nos dois gates
- [x] Status desta entrada atualizado aqui, com commit/PR

**Resposta do Claude Code (26/12/2026, commit `ebcbacc`):** o status segue `executar` porque falta o dry-run, que depende da montagem dos vídeos em outra sessão.

- **Auditoria:** os textos, os títulos, as capas e os créditos dos 8 roteiros já feitos passaram, incluindo os publicados "Por que o Pix incomoda os Estados Unidos?" e "Por que as empresas pagam mais pelo Claude do que pelo ChatGPT?". As imagens registradas têm licença livre, e todo envio é marcado como uso de IA. Os vídeos em si não foram assistidos.
- **Trava em código:** `src/gates.py` reprova palavrão, violência explícita, instrução de invasão ou trapaça, falso especialista, conselho de saúde, troca de comentário, molde repetido e leitura de notícia (15 palavras seguidas iguais às da fonte). `ideias.barrar`, no `config.yaml`, faz o mesmo com a pauta.
- **Ponto em aberto, o visual:** o `MONETIZACAO.md` pede visual próprio como base, e o `config.yaml` hoje exige ao menos 60% de foto, vídeo ou tela real (`imagem_real_min`), por decisão anterior do Matheus. São fotos de uso permitido, com narração própria, mas a proporção precisa ser decidida.
- **GTA:** segredos, easter eggs e missões foram liberados pelo Matheus em 26/12/2026, sempre com explicação e visual próprios e sem cena do jogo.

**Conclusão da sessão de vídeos (Claude Code, 26/12/2026):** quatro vídeos longos e 12 Shorts remontados e aprovados em dry-run nas 9 travas. Nada foi publicado ainda: o canal bateu o limite diário de envios do YouTube.

- **Visual (ponto que estava em aberto):** resolvido com imagem própria como base. `src/cenas_proprias.py` tem 33 animações desenhadas pelo canal, e `direcao.autoria` reprova vídeo ou Short com menos de 50% de imagem própria (`video.imagem_propria_min`). A regra antiga de 60% de "imagem real" continua, mas agora conta também essas animações.

| Vídeo | Imagem própria no longo | Nos 3 Shorts |
|---|---|---|
| GTA VI, portal para a Vice City de 2002 | 60% | 89%, 69%, 61% |
| GTA VI, carros de filme escondidos | 53% | 76%, 54%, 78% |
| Claude e ChatGPT nas empresas (refeito) | 52% | 63%, 64%, 70% |
| Pix e Estados Unidos (refeito) | 54% | 66%, 60%, 63% |

- **Direitos:** `gates.direitos` reprova licença que não permite uso comercial e qualquer cena que peça gameplay, trailer ou captura de jogo. As fotos usadas são CC BY, CC0 ou domínio público, com crédito na descrição.
- **Gameplay de GTA:** o Matheus pediu gameplay real e, em seguida, que tudo seguisse a lei de monetização. Por isso não entrou. A Rockstar só tolera uso não comercial. No lugar há animações e mapas esquemáticos nossos.
- **Variação:** os rótulos de gancho, estrutura e gráfico dos quatro roteiros estavam iguais por engano. Foram corrigidos para o que cada roteiro faz, e a ordem de postagem passa na trava.
- **Vídeos já publicados:** os antigos do Claude e do Pix saem quando os refeitos subirem, por ordem do Matheus.

### 2026-12-26 — Auditoria de vídeos estourados para implementar templates

- **Origem:** pedido do Matheus em 26/12/2026: auditar vídeos reais em alta do
  tema (formato, edição, imagem, tudo) e subir para o GitHub para ensinar o
  Claude Code a partir dos vídeos de verdade.
- **Prioridade:** alta
- **Status:** executar
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** prontos e publicados: corrida em gráfico, cor fixa por empresa, legenda com a palavra em destaque, um dado por tela. Faltam os formatos placar comparativo, demonstração verificada, tese direta e série numerada, cada um com vídeo de prova. Vídeo de prova é peça nova, e peça nova espera a proporção GTA sem receita × tema que paga (auditoria, item 13). Status anterior: `executar`.
- **Revisão de 29/12/2026 (Claude Code):** proporção aprovada pelo Matheus em 29/12/2026 ("Aprovo 20% de GTA"): no máximo 1 vídeo de tema sem anúncio em cada 5, gravado em `estrategia.sem_receita` do `config.yaml` e cobrado pelo a03 (`cota_cheia`), com teste. Os vídeos de prova dos formatos que faltam (placar comparativo, demonstração verificada, tese direta, série numerada) saem nas próximas peças de tema que paga. Nenhum foi produzido ainda. Status anterior: `bloqueado`.

Auditoria completa em `AUDITORIA_VIDEOS.md`, com amostra de vídeos reais,
métricas observadas, padrões de formato/edição/imagem/texto/áudio, o que está
fora da lei de monetização e os templates traduzidos para este projeto.

**Ordem para o Claude Code:**
1. Ler `AUDITORIA_VIDEOS.md` junto de `MONETIZACAO.md` e implementar/ajustar os
   templates conforme a tradução da auditoria, sem copiar material de terceiros.
2. Gerar vídeo de prova por template em revisão e relatar aqui, com commit/PR.
3. Registrar depois, por template, retenção/compartilhamento reais para o
   Mestre refinar a auditoria com dado da nossa conta.

**Critérios de aceite:**
- [ ] Templates implementados conforme a auditoria e a lei de monetização
- [ ] Vídeo de prova por template em revisão, relatado aqui
- [ ] Status desta entrada atualizado aqui, com commit/PR

**Andamento (Claude Code, sessão de vídeos, 26/12/2026):**

- **Pronto:** cor fixa por empresa nos gráficos de comparação (`animacao.cor_do_lado`), legenda dos Shorts com a palavra falada em destaque, um dado por tela com a fonte, uma tese só por vídeo e final com pergunta específica.
- **Pronto (26/12/2026):** corrida em gráfico. No roteiro, `barras_h` com `acao: "corrida"`: todas as barras largam juntas, no mesmo passo, e a menor para antes. Vídeo de prova: "Como GTA 6 vendeu US$ 3,79 bilhões em um dia?".
- **Falta:** os formatos placar comparativo, demonstração verificada, tese direta e série numerada, com um vídeo de prova de cada.


### 2026-12-26 — Banco de 30 dias e nova cadência padrão

- **Origem:** ordem do Matheus em 26/12/2026.
- **Prioridade:** máxima
- **Status:** executar
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** métricas agora registradas por peça em `REGISTRO_PECAS.md`; fórmulas repetidas dos Shorts reescritas no banco; cadência de 1 longo por dia segurada pelo publicador. **Falta o Matheus dizer:** a proporção GTA sem receita × tema que paga (auditoria, item 13), que define a ordem do banco, e se a rotina automática é ligada (`ATIVO=sim` em um repositório só). Status anterior: `executar (em andamento desde 26/12/2026)`.
- **Revisão de 29/12/2026 (Claude Code):** proporção aprovada pelo Matheus em 29/12/2026 ("Aprovo 20% de GTA"): no máximo 1 vídeo de tema sem anúncio em cada 5, gravado em `estrategia.sem_receita` do `config.yaml` e cobrado pelo a03 (`cota_cheia`), com teste. A ordem do banco passa a ser 4 dias de tema que paga para 1 de GTA VI. **Ainda falta o Matheus dizer** se a rotina automática é ligada (`ATIVO=sim` em um repositório só). Status anterior: `bloqueado`.

Criado `BANCO_30_DIAS.md` neste repositório com a cadência padrão de 1 vídeo longo/dia + 3 Shorts/dia (30 longos + 90 Shorts),
grade/temas dos 30 dias, regras de fura-fila por estouro do dia e de tema
compartilhado com o outro projeto (mesmo assunto pode entrar nos dois, sempre
como peças diferentes, sem repetir vídeo, roteiro ou material). Tudo dentro do
`MONETIZACAO.md`.

**Ordem para o Claude Code:**
1. Adotar a cadência e o banco como fila oficial de produção/publicação.
2. Produzir em lote adiantado quando possível, marcar itens feitos com
   link/data e registrar métricas por formato no arquivo.
3. Tema quente do radar fura a fila sem apagar o item empurrado.
4. Relatar aqui o início da execução e qualquer bloqueio, com commit/PR.

**Critérios de aceite:**
- [ ] Cadência rodando a partir do banco
- [x] Itens marcados e métricas registradas
- [x] Status desta entrada atualizado aqui, com commit/PR

**Andamento (Claude Code, 26/12/2026):**

- **Fila:** o banco virou a ordem oficial. O estado de cada peça está em "Execução", no fim do `BANCO_30_DIAS.md`.
- **Folga:** 5 vídeos longos e 15 Shorts prontos, contra a meta de 3 dias. Os dias 1 e 2 do banco já têm vídeo.
- **Publicação:** nada subiu ainda. O YouTube recusou novos envios hoje por limite diário; a próxima tentativa é em 27/12. O agendamento automático segue desligado por decisão do Matheus.
- **Títulos dos Shorts:** as três frases que se repetem nos 30 dias foram tratadas como ângulo, não como título. Usadas ao pé da letra, criariam 90 Shorts no mesmo molde, que o `MONETIZACAO.md` proíbe.
- **Falta:** publicar, registrar link e data, e medir retenção, CTR, conclusão e compartilhamento.


### 2026-12-26 — CORREÇÃO VISUAL: mostrar o real, não só criação própria

- **Origem:** retorno do Matheus em 26/12/2026: Shorts melhores, mas o vídeo
  de GTA VI sem nada do jogo, só criação própria; as pessoas querem ver coisas
  reais. Vale para todo o nicho: em IA, mostrar as sessões e as escritas.
- **Prioridade:** máxima, antes de escalar a cadência
- **Status:** bloqueado (depende de gravação do Matheus)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** a trava `realidade` (60% de imagem real, primeira cena real) vale para tudo, e a nova `movimento` conta foto e vídeo em separado. A biblioteca de captura própria não existe: mostrar o lugar exato dentro do jogo pede gravação no console do Matheus, e a sessão real de IA pede o login dele. **Pedido exato:** gravar a tela (console e sessão do Claude/ChatGPT) e pôr os arquivos em `data/proprio/`. Status anterior: `executar (em andamento desde 26/12/2026)`.

Análise profunda e doutrina nova em `REALIDADE_VISUAL.md`, referenciado no
`CLAUDE.md`: evidência real primeiro (gameplay/sessão/tela/documento reais,
captura própria), ilustração só para conectar/resumir, real nos primeiros 3s,
comentário sobre a evidência e gate de realidade somado aos gates existentes.
Limite que não muda: em GTA, a Take-Two só tolera uso não comercial do
material, então o real entra como evidência curta comentada/transformada, nunca
gameplay/guia/cutscene como produto — gameplay puro de GTA e monetização não
cabem juntos sem licença escrita.

**Ordem para o Claude Code:**
1. Ajustar templates de longo e Shorts para evidência-primeiro e criar a
   biblioteca de captura própria com registro de origem/direito.
2. Refazer 1 longo + 3 Shorts de prova (jogos dentro do gate; IA com sessão
   real escrevendo e resultado testado) e relatar aqui com commit/PR.
3. Só escalar para 1 longo + 3 Shorts/dia depois da prova aprovada.

**Critérios de aceite:**
- [x] Templates no padrão do `REALIDADE_VISUAL.md`
- [ ] Biblioteca de captura própria com direitos registrados
- [ ] Provas relatadas aqui e gates aprovados
- [x] Status desta entrada atualizado aqui, com commit/PR

**Andamento (Claude Code, 26/12/2026):**

- **IA:** o vídeo do Claude já mostra um controle de estoque feito com o Claude Code, em uso, com o código e os testes rodando.
  A interface do Claude vem do site oficial, traduzida e identificada, por poucos segundos. Falta a sessão real escrevendo:
  o Claude Code no terminal e o ChatGPT pedem o login do Matheus.
- **GTA VI:** a página oficial de mídia da Rockstar oferece para baixar 5 vídeos, 9 clipes e 138 capturas de tela. É a fonte
  certa para a evidência curta e comentada, sem copiar de outro canal. A regra da Rockstar continua: só uso sem ganho.
  O Matheus pediu em 26/12/2026: imagem real em todo vídeo, de qualquer tema, e jogo e mapa no vídeo dos carros. O material
  oficial entra em trechos de até 8 segundos, com a origem na tela, e esses vídeos ficam com os anúncios desligados.
- **Trava nova `realidade`:** 60% ou mais de imagem real no longo e em cada Short, primeira cena real, material oficial em até
  metade do vídeo e nenhum trecho repetido. Mapas dos vídeos de GTA agora são o mapa oficial de Leonida com os pontos marcados.
- **Falta:** mostrar cada carro no lugar exato e o mapa de dentro do jogo. Isso só com gravação no console do Matheus.
- **Cadência:** não será escalada antes da prova aprovada, como manda a ordem 3.

---

### 2026-12-26 — O assunto na tela: jogo jogado e IA em uso

- **Origem:** pedido do Matheus em 26/12/2026, depois de aprovar os Shorts.
- **Prioridade:** alta
- **Status:** bloqueado (depende de gravação do Matheus)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** os dois critérios abertos são os mesmos da entrada anterior: sessão gravada na conta do Matheus (Claude e ChatGPT) e jogabilidade própria. Sem isso, IA entra com tela do site oficial traduzida, e jogo com material oficial curto. Status anterior: `executar (em andamento desde 26/12/2026)`.

**O que fazer:** vídeo de IA mostra a interface da IA em uso; vídeo de jogo mostra jogabilidade, dentro da lei de monetização.

**Critérios de aceite:**

- [x] Análise quadro a quadro de canais grandes, no `AUDITORIA_VIDEOS.md`
- [x] Regra oficial de cada editora lida e guardada com link em `config.yaml` (`mostrar.jogos`)
- [x] Travas `interface` e `jogabilidade` no pipeline, com teste
- [x] Vídeo do Claude refeito com telas do Claude Code e de um sistema de estoque funcionando
- [x] Tudo em pt-BR (pedido do Matheus no mesmo dia): regra no `CLAUDE.md`, trava `portugues`, telas do Claude traduzidas e documentos do vídeo do Pix trocados por trechos traduzidos
- [ ] Sessão gravada na conta do Matheus (Claude e ChatGPT), no lugar das telas do site oficial
- [ ] Jogabilidade própria nos vídeos de jogo

**Bloqueios:**
- **ChatGPT e Claude com conta:** os dois pedem o login do Matheus. O ChatGPT também barra acesso automático.
- **GTA VI:** a regra da Rockstar aceita vídeo de fã só quando não se ganha dinheiro com a imagem do jogo. Valve, Epic,
  Xbox, Ubisoft, Capcom, Nintendo, CD Projekt, Riot e Supercell aceitam anúncio, cada uma com condições. Para as
  liberadas falta quem jogue e grave.
- **Roblox (vídeo de 04/01):** a regra de nome e logo não trata de vídeo com anúncio; conferir antes de produzir.

---


### 2026-12-26 — Sistema de 8 agentes do post do @thiagofernandes.ia

- **Origem:** carrossel do Instagram que o Matheus mandou para o Mestre em 26/12/2026 pedindo para incluir neste repo: https://www.instagram.com/p/DgsyiUVn5n1/ (@thiagofernandes.ia, 08/12/2026). O post vende um sistema com Claude que automatizaria um canal inteiro com 8 agentes e mostra receita crescendo de R$ 0 a R$ 61.227 em quatro meses. **Esse número é declarado, sem prova** — os próprios comentários do post são majoritariamente céticos (custos escondidos, história repetida). O que vale é a arquitetura, não a promessa. Nada aqui autoriza promessa de receita, canal em massa nem qualquer coisa contra o `MONETIZACAO.md`, que continua prevalecendo.
- **Prioridade:** média
- **Status:** feito (26/12/2026, commit `0e12be5`)

**Os 8 agentes do post, traduzidos para este projeto (análise do Mestre):**

1. **Roteirista com 21 fórmulas de gancho** — já existe: a05 roteirista + a14 anatomia/`src/moldes.json`. Lacuna possível: biblioteca explícita de fórmulas de gancho nomeadas e testáveis, ligada ao molde de retenção, em vez de gancho improvisado a cada roteiro.
2. **Thumbnail + título otimizados para clique** — já existe: a06 gera 4 pares com hipótese de clique. Não duplicar.
3. **Editor (cenas, B-roll, transições, efeitos, música)** — já existe: a08 editor, sob a doutrina do `REALIDADE_VISUAL.md` (evidência real primeiro, ilustração própria só conecta/resume). Não duplicar; qualquer melhoria de edição respeita a trava `realidade`.
4. **Planejador de conteúdo semanal** — já existe: a03 estrategista + a15 calendário + banco de 30 dias. Não duplicar.
5. **Motor de viralização (engenharia reversa de vídeos que estouraram)** — já existe: a01 radar + a02 engenharia reversa + a12 espião + a13 ideias. Não duplicar.
6. **Otimizador de SEO** — **lacuna real provável:** não há agente dedicado a busca (termos que o público procura, título/descrição/tags/capítulos mirando intenção de busca sem virar clickbait). Confirmar no código; se não existir, é o upgrade principal desta entrada.
7. **Dashboard de analytics (views, CTR, retenção, watch time)** — **lacuna real provável:** hoje o cruzamento com CTR/retenção reais está anotado como "falta" nas entradas anteriores. Sem esse loop, o sistema produz no escuro: ninguém aprende qual gancho, título, thumbnail e molde realmente funcionaram.
8. **Reaproveitador (1 longo → Shorts/Reels/TikTok/clipes/carrosséis/ideias)** — já existe: a11 reaproveitador. Reforçar só se o mapa mostrar que ele não parte do vídeo longo publicado nem registra o desempenho de cada derivado. Lembrar: derivado para o TikTok é peça diferente, no repo do TikTok — separação de projetos continua valendo.

**O que fazer, nesta ordem:**

1. **Mapa 8 agentes × o que já existe** — tabela curta, com arquivo/módulo de cada equivalência. Onde já existe, não criar módulo novo nem renomear nada para imitar o post.
2. **Agente de SEO (se a lacuna se confirmar)** — entrada: pauta/tese do vídeo; saída: termo de busca principal e secundários com justificativa, título/descrição/tags/capítulos alinhados à intenção de busca, sem promessa enganosa e sem repetir molde. Registrar o que foi publicado para cruzar depois com tráfego de busca real.
3. **Loop de analytics fechado** — registrar por vídeo publicado: views, CTR, retenção média, watch time e origem de tráfego (quando houver acesso legítimo a esses dados), e fazer esse resultado alimentar de verdade o a13 (nota das ideias), o a06 (hipóteses de clique) e o a14 (moldes de retenção). Se o acesso automático aos dados não existir, deixar a entrada manual estruturada (arquivo que o Matheus preenche ou exporta) — não inventar número.
4. **Biblioteca de ganchos** — só se o mapa mostrar que o a05/a14 não têm fórmulas nomeadas: lista curta e própria de fórmulas de abertura, cada uma com quando usar e quando evitar, variando para não virar template (gate anti-template e `MONETIZACAO.md` mandam).

**Critérios de aceite:**

- [x] Mapa 8 agentes × existente salvo em relatório, sem módulo duplicado: `docs/mapa-8-agentes.md`
- [x] SEO implementado no padrão do projeto (módulo, entrada/saída JSON, logs, teste): `a16_busca`, com saída em `06_busca.json`
- [x] Loop de analytics: métricas registradas por a10 e lidas por a13 (nota), a06 (título) e pelo rodízio de moldes do a14; entrada manual em `data/metricas_manuais.csv`, explicada no README
- [x] Nenhum número de receita/views inventado; termo sem medição sai como "não verificado"
- [x] Suíte de testes rodada e resultado mostrado: lógica 102, método 55, voz 1 pulado, vídeo 3
- [x] Status desta entrada atualizado aqui, com commit/PR

**Nota do Claude Code (26/12/2026):** só a busca faltava de verdade; métricas existiam em parte e as 25 fórmulas de gancho já estavam em `src/ganchos.py`. A leitura da origem do público foi testada com resposta simulada e falta conferir com vídeo do canal que tenha público. A retenção só muda nota e rodízio com dois vídeos medidos em cada grupo, e o canal ainda não tem isso. As métricas de cada Short ainda não são guardadas em separado.

---


### 2026-12-26 — Falha de contexto nos vídeos: roteiro auditável e contexto inteiro no a05

- **Origem:** o Matheus relatou em 26/12/2026 que vê muita falha de contexto nos vídeos e pediu ao Mestre para verificar se há um roteiro real no repositório. Auditoria do Mestre no código atual (commit `96377bc`): o roteirista existe e é bem montado (`src/agents/a05_roteirista.py`, schema com história/tese/gancho/blocos/loops/CTA/Shorts, fatos citados por ID, revisor de desvio de assunto), mas os roteiros gerados **não estão no GitHub** — o `.gitignore` exclui `output/`, `reports/`, `logs/` e `*.db`, então roteiro, dossiê e relatório de gates de cada vídeo vivem só na máquina do Matheus e ninguém audita o que foi ao ar.
- **Prioridade:** alta
- **Status:** bloqueado (falta a chave do roteirista)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** tudo entregue, menos o vídeo de prova escrito pelo roteirista automático. **Pedido exato ao Matheus:** criar a `ANTHROPIC_API_KEY` com limite de gasto e digitá-la em `python main.py chaves` (nunca no chat). Status anterior: `feito em parte (26/12/2026, commit `1e9b85a`); falta só a prova pelo roteirista automático, que precisa da ANTHROPIC_API_KEY`.

**Diagnóstico do Mestre (causas da falha de contexto, na ordem de impacto):**

1. **Contexto fino na entrada do a05.** O pedido montado em `a05_roteirista.executar` traz assunto, pilar, título/data/URL da notícia, combo, molde, telas, aprendizados e a lista de fatos soltos (`[id] texto (fonte)`). O `resumo` do dossiê do a04 é descartado, as manchetes da pauta não entram, e não há linha do tempo nem o "o que aconteceu" narrado. O roteirista costura fragmentos sem o fio da história — frase certa no lugar errado, causa trocada, data fora de ordem.
2. **Uma geração gigante faz tudo ao mesmo tempo.** Narração do longo, direção visual cena a cena (tipo, ação, ícones, séries, broll, foco), gráficos, 3 Shorts e CTA saem num único JSON. A atenção do modelo se divide entre escrever a história e preencher dezenas de campos visuais; a história perde.
3. **Os gates conferem forma, não sentido.** `gates.historia` só verifica se um termo do assunto aparece em cada bloco/Short — bloco pode citar o nome e ainda contar outra história. `gates.fatos` confere números contra os fatos citados, mas não se a frase interpreta o fato direito (causa, período, quem fez o quê). O revisor (`revisar`) é uma única passada, só roda quando os outros gates já passaram, e não reescreve: ou aprova, ou o roteiro inteiro é regenerado do zero (máx. 3 tentativas em `executar`), perdendo o que estava bom e podendo trocar um desvio por outro.
4. **Sem roteiro versionado, não há auditoria nem aprendizado.** Não dá para cruzar o vídeo publicado com o roteiro, o dossiê e os motivos de reprovação que o geraram, nem alimentar `aprendizados` com falha real de contexto.

**O que fazer, nesta ordem:**

1. **Roteiro auditável por vídeo.** Para cada vídeo que passar dos gates (e obrigatoriamente para os publicados), versionar no repo um pacote enxuto — por exemplo `roteiros/<video_id>/` com `05_roteiro.json`, `04_dossie.json` (fatos com fonte/URL, sem trecho longo de terceiros além do já usado na checagem), `10_gates.json` e um `roteiro.md` legível (história, tese, gancho, narração por bloco, Shorts). Ajustar o `.gitignore` só para esse pacote; vídeo, áudio, banco e logs continuam fora. Nada de segredo, token ou dado pessoal no pacote.
2. **Contexto inteiro no a05.** Incluir no pedido: `resumo` do dossiê, manchetes que motivaram a pauta, a notícia com data e um resumo do que aconteceu (o que mudou, quando, quem está envolvido, os dois lados, situação mais recente) e uma linha do tempo dos fatos datados em ordem. A pergunta central e a resposta esperada vêm decididas da pauta/estratégia quando existirem; o a05 pode refinar a redação, não trocar de pergunta no meio. Fatos continuam citados por ID e número sem fato continua barrado.
3. **Duas passadas: história primeiro, tela depois.** Passada 1: só texto — história, tese, gancho, blocos (título, mini-gancho, narração, fatos), loops, CTA e Shorts (título, gancho, narração, fatos). Passada 2: direção visual lendo a narração aprovada, gerando os `visuais` por bloco/Short sem alterar uma palavra da narração (conferir por teste/gate que a narração saiu idêntica). As regras atuais de realidade visual, autoria e imagem real continuam valendo na passada 2.
4. **Revisor que corrige, não que só reprova.** Quando o revisor apontar desvio num bloco/Short, reescrever só aquele bloco/Short com o desvio como instrução, mantendo história, tese e os demais blocos intactos; repetir a checagem no trecho reescrito. Regenerar o roteiro inteiro só se a história/tese estiverem erradas. Registrar cada desvio e correção no pacote do vídeo.
5. **Checagem semântica fato → frase.** Além do número, conferir se cada afirmação relevante da narração é sustentada pelos fatos citados naquele bloco (quem, o quê, quando, causa e período). Afirmação sem sustentação volta para reescrita do bloco, não para o vídeo. Não inventar fato novo nessa checagem: fato que falta volta ao a04 ou sai da narração.

**Critérios de aceite:**

- [x] Pacote de roteiro versionado por vídeo publicado/pronto (roteiro, dossiê, gates, `roteiro.md`), sem mídia, banco, log ou segredo: pasta `roteiros/`
- [x] Pedido do a05 inclui resumo do dossiê, manchetes, o que aconteceu e linha do tempo; teste cobrindo a montagem desse contexto
- [x] Narração e direção visual em duas passadas, com gate/teste provando que a passada visual não altera a narração
- [x] Desvio do revisor gera reescrita só do bloco/Short afetado, com desvio e correção registrados
- [x] Checagem semântica fato → frase rodando antes de voz/imagem, com motivo de reprovação legível
- [ ] Um vídeo de prova gerado pelo caminho novo, com o pacote completo no repo para o Matheus e o Mestre auditarem (o pacote do vídeo `20261226-1000` está no repo, mas o roteiro foi escrito e revisado pelo Claude na sessão, não pelo a05)
- [x] Suíte de testes rodada e resultado mostrado: lógica 102, método 49, voz 1 pulado, vídeo 3
- [x] Status desta entrada atualizado aqui, com commit/PR

**Nota do Claude Code (26/12/2026):**

- Os roteiros existiam, mas só no notebook. Sem a chave da Claude, quem escreve é o Claude na sessão, e o a05 é pulado.
- Leitura dos cinco vídeos prontos: o dos carros (`1000`) era uma lista de lugares sem história e foi reescrito; o do portal (`0900`) teve os nove blocos ajustados; Claude (`1100`), Pix (`1200`) e GTA negócios (`1300`) tiveram correções pontuais. O motivo, o antes e o depois ficam em `revisao`, dentro do roteiro.
- O a05 novo foi testado com respostas simuladas. Falta rodar com a chave para gerar o vídeo de prova.
- A rotina da nuvem, que está desligada, grava o pacote mas ainda não o envia ao GitHub.


### 2026-12-27 — Fila prioritária: 10 conteúdos só de GTA VI na frente da lista

- **Origem:** ordem do Matheus em 27/12/2026.
- **Prioridade:** máxima, antes do banco de 30 dias
- **Status:** executar (1 em cada 5 vídeos)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** no Império em Jogo saíram completos os dias 1, 2, 3 e 6 (4 longos e os Shorts), mais um Short de cada um dos outros dias; links no `GTA_VI_10_CONTEUDOS.md` e métricas no `REGISTRO_PECAS.md`. Os dias 4, 5 e 10 saíram no Pixel Aceso e, pela regra nova de peça distinta por conta, não se repetem aqui. Faltam os longos dos dias 7, 8 e 9. **Falta o Matheus dizer:** a proporção GTA sem receita × tema que paga (auditoria, item 13); e se os dias 4, 5 e 10 são pulados neste canal ou refeitos como peça diferente. Status anterior: `executar`.
- **Revisão de 29/12/2026 (Claude Code):** proporção aprovada pelo Matheus em 29/12/2026 ("Aprovo 20% de GTA"): no máximo 1 vídeo de tema sem anúncio em cada 5, gravado em `estrategia.sem_receita` do `config.yaml` e cobrado pelo a03 (`cota_cheia`), com teste. Os longos dos dias 7, 8 e 9 entram um por vez, cada um depois de 4 vídeos de tema que paga. **Ainda falta o Matheus dizer** se os dias 4, 5 e 10 são pulados neste canal ou refeitos como peça diferente. Status anterior: `bloqueado`.

Criado `GTA_VI_10_CONTEUDOS.md` com 10 longos + 30 Shorts de GTA VI (1 longo + 3 Shorts/dia por 10 dias), roteiro/ângulo de cada peça e
evidência real exigida. Fila inserida na frente do `BANCO_30_DIAS.md` sem
apagar a lista atual. Temas escolhidos pelo que está estourando e pelo que
monetiza: negócio, preço Brasil, PC/Online como fact-check, caixa sem disco,
guerra dos números, Vice City comparada, fenômeno dos segredos, NPC/IA como
fact-check e retrospectiva do primeiro mês. Guia/gameplay/cutscene como
produto continua fora pelo gate de direitos.

**Critérios de aceite:**
- [ ] Fila GTA VI executada antes do banco de 30 dias
- [x] Cada peça com evidência real, fonte e gates aprovados
- [x] Itens marcados com link/data e métricas registradas
- [ ] Status desta entrada atualizado aqui, com commit/PR


### 2026-12-27 — Radar Instagram: descoberta do Claude, IA do Piauí, empresas do interior e cidades de IA

- **Origem:** Radar Instagram recorrente autorizado pelo Matheus em 26/12/2026, executado pelo Mestre em 27/12/2026. Busca social do Instagram por reels de vídeo desde 22/12/2026, em português e temas do canal (tecnologia, IA/Claude/ChatGPT, jogos e negócios), ordenada por engajamento; conferência web pontual só para separar sinal verificável de afirmação de reel. Comparado com as entradas anteriores deste arquivo: nenhum padrão, pauta ou título abaixo duplica o radar de 26/12/2026 nem a fila prioritária de GTA VI.
- **Prioridade:** média (pautas fortes, mas não furam a fila máxima dos 10 conteúdos de GTA VI nem a prova de execução)
- **Status:** executar
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** nenhum título deste radar foi produzido: a fila estava tomada por GTA VI. São temas que podem ter anúncio. **Falta o Matheus dizer:** a proporção GTA sem receita × tema que paga (auditoria, item 13) e quais títulos daqui entram primeiro. Com o sim, o a03 dá a nota e o a04 confere os fatos antes do roteiro. Status anterior: `pendente`.
- **Revisão de 29/12/2026 (Claude Code):** proporção aprovada pelo Matheus em 29/12/2026 ("Aprovo 20% de GTA"): no máximo 1 vídeo de tema sem anúncio em cada 5, gravado em `estrategia.sem_receita` do `config.yaml` e cobrado pelo a03 (`cota_cheia`), com teste. Os títulos deste radar são de tema que paga: entram pela nota do a03, depois da conferência de fatos do a04; o Matheus pode trocar a ordem. Nenhum foi produzido ainda. Status anterior: `bloqueado`.

**Lei aplicada:** `MONETIZACAO.md` prevalece. Reel é sinal de pauta e formato, nunca fonte. Nada de reutilizar reel, gameplay, áudio ou música de terceiro como base; nada de molde genérico repetido; roteiro e visual originais, fontes verificadas, pelo menos 60% de imagem real desde a primeira cena, IA realista declarada e gate GTA/Rockstar quando aplicável. Na dúvida entre viralizar e monetizar, monetizar ganha.

**O que está estourando (padrões observados, com exemplos):**

1. **Descoberta verificável com contraste de tempo** — @carolcapeloficial, 25/12/2026, 27 mil curtidas e 310 comentários: "ninguém viu em 16 anos; o Claude achou em 5 horas" um possível planeta anão de cerca de 700 km em fotos de arquivo (https://www.instagram.com/reel/DhYQ9sDyl-P/). A forma forte não é "IA milagrosa": é pedido simples → arquivo público → IA escrevendo o próprio código de busca → confirmação independente. **Verificação obrigatória antes do roteiro:** relato primário na Anthropic, registro do Minor Planet Center, trabalho/equipe do MIT e a ressalva central — por enquanto é **candidato** a planeta anão (designação provisória citada nas fontes), com diâmetro estimado de 700 a 900 km, não planeta confirmado e não é o Planeta Nove. Título e thumb não podem vender confirmação que não existe.
2. **Mini-doc de empresa brasileira do interior, com objeto inicial improvável** — @diegobrugiolo, 24/12/2026, 8,3 mil curtidas e 190 comentários, contou a Rivelli a partir de dois adolescentes de 14 e 15 anos e 400 pintinhos (https://www.instagram.com/reel/DhWO5oCgNTz/); o mesmo tema reapareceu em @flagrantebq, 25/12/2026, 1,1 mil curtidas (https://www.instagram.com/reel/DhYboniMAu2/). O padrão se repete: @diegobrugiolo sobre a Pif Paf, 22/12/2026, 2,2 mil curtidas e 100 comentários (https://www.instagram.com/reel/DhRClSkhOGh/); @filiperuga sobre a Ypê, 24/12/2026, 4,2 mil curtidas e 370 comentários (https://www.instagram.com/reel/DhVvEPuBBft/); @desfragilizados sobre a Gazin, 25/12/2026, 1,1 mil curtidas (https://www.instagram.com/reel/DhYWhQqhwqY/). A força está em idade/objeto inicial → escala atual → mecanismo do negócio (integração vertical, distribuição, exportação, marca). **Risco de monetização:** virar série idêntica "do nada ao império" é conteúdo inautêntico; cada vídeo precisa de tese própria. **Verificação obrigatória:** fonte oficial da empresa e jornalismo confiável para datas, fundadores, faturamento e escala — na Rivelli, por exemplo, separar o início informal dos irmãos da fundação formal citada pela empresa, sem misturar os anos.
3. **IA soberana virou produto para vender ao Estado** — @rafael.fonteles, 26/12/2026, 1,2 mil curtidas e 93 comentários, lançou o Soberano 2 no "Papo com o Gov" (https://www.instagram.com/reel/Dhbly_-yIgo/). Isto atualiza o sinal genérico do radar anterior ("IA que o governo quer criar"), sem repetir aquele título: agora há nome, lançamento e modelo de negócio para investigar — projeto SoberanIA do Piauí, execução técnica privada, acesso previsto só para órgãos contratantes em janeiro de 2027 e nenhum acesso aberto ao público por enquanto. **Verificação obrigatória:** anúncio oficial do Governo do Piauí e fontes independentes para multimodalidade, janela de contexto, base em português, quem paga, preço/contratos e desempenho. Número oficial sem benchmark independente entra na tela como anúncio de quem constrói, nunca como medição neutra; pedido de órgão interessado não é contrato nem usuário ativo.
4. **Experimento-cidade: mesmas regras, cérebros diferentes, finais opostos** — @lilohenrique, 26/12/2026, 260 curtidas, resumiu o experimento da Emergence AI em que ChatGPT, Claude, Gemini e Grok governam cidades simuladas de 10 agentes por 15 dias (https://www.instagram.com/reel/Dha_1rfynBP/). Engajamento ainda baixo em português, mas o formato é novo para o canal: placar comparável (crimes, sobreviventes, leis votadas) com história emergente. **Verificação obrigatória:** blog/paper da Emergence AI e cobertura confiável, com as limitações na tela — modelos leves, uma execução por mundo e resultado que os próprios pesquisadores não tratam como ranking definitivo de "melhor IA". Visual nosso: mapa/tabela/log/documento do experimento, sem recriar a simulação como se fosse gameplay nosso.
5. **Placar/torneio de modelos e fact-check de afirmação viral** — bracket de ferramentas em @fitxfearless, 22/12/2026, 490 curtidas e 25 comentários (https://www.instagram.com/reel/DhRLu2YBRWg/); placares "8 a 0" entre Claude e ChatGPT em reels majoritariamente em inglês e de baixo engajamento; e fact-check da afirmação de marca d'água invisível em texto do ChatGPT em @mr.paidsocial, 23/12/2026, 11 curtidas (https://www.instagram.com/reel/DhSyVRSh2Gv/). Não é pauta forte por si só e lista genérica de ferramentas (ex.: @samydanaoficial, 23/12/2026, 3,2 mil curtidas) fica fora por molde. Espelhar só a forma: confronto com critério declarado, teste real nosso em tela e selo do que foi verificado. Benchmark sem fonte, método ou versão do modelo não entra.
6. **GTA VI: sinais novos registrados, mas fora desta rodada** — @thiagofinch, 24/12/2026, 6,6 mil curtidas e 39 comentários (https://www.instagram.com/reel/DhVl65ah562/); @ignbrasil, 22/12/2026, 850 curtidas e 39 comentários, sobre GTA VI no The Game Awards 2026 (https://www.instagram.com/reel/DhRLvI7REWX/); @xatakabr, 25/12/2026, 180 curtidas, afirmando neve no jogo (https://www.instagram.com/reel/DhYzqa_zGux/); @tinaraes, 25/12/2026, 50 curtidas, sobre a marca "SIXM" (https://www.instagram.com/reel/DhY712wgO22/). Não gerar título novo agora: a fila dos 10 conteúdos de GTA VI já é máxima, gameplay de terceiro não vira base e imagem da Rockstar segue com anúncios desligados. Neve, marca registrada e prêmio só voltam como pauta com fonte primária (Rockstar/Take-Two, registro de marca, premiação oficial), sem furar a fila.

**Títulos candidatos — vídeo longo, para o a03 estrategista pontuar sem furar a fila GTA VI:**

1. "Ele pediu o Planeta Nove ao Claude. Em 5 horas, apareceu um mundo escondido" (descoberta verificável; deixar claro que é candidato)
2. "400 pintinhos no quintal: como dois adolescentes criaram a Rivelli" (empresa do interior; cronologia a verificar)
3. "O Piauí quer vender IA para o Brasil: o negócio por trás do Soberano 2" (IA soberana como produto)
4. "Deram uma cidade para cada IA. Uma terminou sem crimes, outra desabou" (experimento-cidade; modelos leves, sem ranking absoluto)
5. "Ypê: o sabão de Amparo que virou gigante sem sair do interior" (empresa do interior; escala a verificar)
6. "Rivelli e Pif Paf: a guerra silenciosa do frango brasileiro" (guerra de mercado; participação/exportação a verificar)

**Títulos/ganchos candidatos — Shorts originais, derivados da nossa análise:**

1. "Não é um planeta confirmado: é um candidato de 700 a 900 km"
2. "400 pintinhos, 14 e 15 anos: o começo da Rivelli"
3. "A IA brasileira que você ainda não pode usar"
4. "0 crimes na cidade do Claude, 683 na do Gemini: o que isso prova — e o que não prova"
5. "Placar 8 a 0 entre IAs? Antes de acreditar, olhe quem fez o teste"
6. "A Ypê nasceu num barracão em Amparo. Como ela escalou?"

**Melhorias de forma espelhadas do Instagram (para a05 roteirista, a06 título/thumbnail, a08 editor, a11 reaproveitador):**

- [ ] Abertura por contraste verificável (tempo, idade ou objeto inicial) com a ressalva honesta na tela nos primeiros segundos, sem clickbait não entregue
- [ ] Linha do tempo com documento, foto de arquivo público ou tela real e origem visível, antes da ilustração própria
- [ ] Mapa da cadeia produtiva nas histórias de empresa do interior: onde nasce, onde processa, para onde vende
- [ ] Tabela de regras iguais nos confrontos de IA: modelo/versão, critério, resultado e limitação do teste na mesma tela
- [ ] Selo visual de verificação recorrente: "anúncio oficial", "teste independente" ou "candidato, não confirmado"
- [ ] Variar tese, abertura e estrutura entre histórias de origem humilde para não virar molde em massa

**Critérios de aceite:**

- [ ] a03 pontuou os 6 títulos longos e registrou a ordem de prioridade sem furar a fila máxima de GTA VI
- [ ] a04 verificou cada fato escolhido em fonte primária ou jornalismo confiável antes do roteiro; nenhum número veio só de reel
- [ ] Cada peça aprovada tem tese própria em uma frase, pelo menos 60% de imagem real desde a primeira cena e IA realista declarada
- [ ] Nenhum reel, gameplay, áudio ou música de terceiro usado como base; GTA/Rockstar só dentro do gate e com anúncios desligados quando houver imagem da Rockstar
- [ ] Status desta entrada atualizado aqui, com commit/PR

### 2026-12-28 — Radar Instagram: "Jarvis" no computador, IA contra indie, império do gelo e sucessão

- **Origem:** Radar Instagram recorrente autorizado pelo Matheus em 26/12/2026, executado pelo Mestre em 28/12/2026. Busca social do Instagram por reels de vídeo desde 26/12/2026, em português e temas do canal (tecnologia, IA/Claude/ChatGPT, jogos e negócios), ordenada por engajamento; conferência web pontual só para separar sinal verificável de afirmação de reel. Comparado com as entradas anteriores deste arquivo: nenhum padrão, pauta ou título abaixo duplica os radares de 26 e 27/12/2026 nem a fila prioritária de GTA VI.
- **Prioridade:** média-alta (pautas fortes e atuais, mas não furam a fila máxima dos 10 conteúdos de GTA VI nem o vídeo de prova)
- **Status:** executar
- **Atualização de 30/12/2026 (Claude Code):** feitos os Shorts 1, 2 e 3 (Skydive do ChatGPT, gelo no Rio em 1834 e jogos na Steam), em `roteiros/20261230-1108` a `-1110`. **Falta:** os Shorts 4, 5 e 6 e os longos; longo só com ordem do Matheus.
- **Atualização de 30/12/2026, noite (Claude Code):** o Matheus disse "Pode refazer", e os Shorts 2 (gelo no Rio) e 3 (jogos na Steam) foram refeitos no `PADRAO_SHORTS.md`: `20261230-1203` e `20261230-1204`, pendentes de postagem. As versões antigas seguem privadas no canal e não vão ao ar. A biblioteca 3D passou a cinco objetos, com `gelo_navio` e `pilha_jogos`.
- **Atualização de 31/12/2026 (Claude Code):** por ordem do Matheus, os Shorts 2 e 3 refeitos foram ao ar (`XOHFU1P7V8s` e `zZDUw7juzRY`), junto com o da janela do avião (`Z1HNP8kDDL0`). São os primeiros no padrão novo dentro do limite de 3 por dia: servem para ler "Na abertura".
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** nenhum título deste radar foi produzido: a fila estava tomada por GTA VI. São temas que podem ter anúncio. **Falta o Matheus dizer:** a proporção GTA sem receita × tema que paga (auditoria, item 13) e quais títulos daqui entram primeiro. Com o sim, o a03 dá a nota e o a04 confere os fatos antes do roteiro. Status anterior: `pendente`.
- **Revisão de 29/12/2026 (Claude Code):** proporção aprovada pelo Matheus em 29/12/2026 ("Aprovo 20% de GTA"): no máximo 1 vídeo de tema sem anúncio em cada 5, gravado em `estrategia.sem_receita` do `config.yaml` e cobrado pelo a03 (`cota_cheia`), com teste. Os títulos deste radar são de tema que paga: entram pela nota do a03, depois da conferência de fatos do a04; o Matheus pode trocar a ordem. Nenhum foi produzido ainda. Status anterior: `bloqueado`.

**Lei aplicada:** `MONETIZACAO.md` prevalece. Reel é sinal de pauta e formato, nunca fonte. Nada de reutilizar reel, gameplay, áudio ou música de terceiro como base; nada de molde genérico repetido; roteiro e visual originais, fontes verificadas, pelo menos 60% de imagem real desde a primeira cena, IA realista declarada e gate GTA/Rockstar quando aplicável. Na dúvida entre viralizar e monetizar, monetizar ganha.

**O que está estourando (padrões observados, com exemplos):**

1. **"Jarvis" virou teste de permissão, não só demonstração** — @jornadatop, 27/12/2026, 12 mil curtidas e 240 comentários, apresentou o ChatGPT como se tivesse "liberado o Jarvis" para o desktop (https://www.instagram.com/reel/DhcxR_xBL_l/). Em paralelo, @joaoadolfooficial, 26/12/2026, 1,6 mil curtidas e 82 comentários, viralizou com um curta de ficção em que um robô "ChatGPT em forma física" ajuda e depois assusta (https://www.instagram.com/reel/DhbhrT9Ij_P/). A pauta monetizável é o contraste verificável entre ficção e produto real: a OpenAI chama o recurso de **Skydive**, interface que vê a tela e clica/digita por comando de voz ou texto, lançada no app desktop para macOS e expandida ao Windows em 18/12/2026, só para planos Pro fora de regiões restritas e Business Premium, consumindo os limites de uso do ChatGPT/Codex (fonte primária a reler no roteiro: https://openai.com/pt-BR/index/meet-skydive/). **Verificação obrigatória antes do roteiro:** acesso real da conta do canal, plano/região, limites por plano, o que ele grava ou não grava e quais ações pedem confirmação. Sem acesso real, não simular teste nem usar a tela do reel: ou espera o acesso, ou o vídeo vira análise documental com a limitação declarada. Título não pode dizer que "liberou para todo mundo".
2. **Debate de indústria com pergunta binária** — @felipeverisimo, 26/12/2026, 13 mil curtidas e 350 comentários, discutiu em tela dividida se a IA vai "acabar" com os jogos indie, porque gerar jogo simples ficou fácil (https://www.instagram.com/reel/DhbgW9Gx_Pj/). A forma forte é tese contra tese com critério econômico: quando produzir fica barato, o gargalo muda para descoberta, confiança, comunidade e autoria. **Verificação obrigatória:** política atual de divulgação de IA da Valve/Steam, números de lançamentos com fonte e exemplos de jogos com direitos claros. Não usar gameplay de terceiro como base; mostrar loja/documento/tela nossa e, se houver jogo citado, trecho curto comentado dentro do gate de direitos ou captura própria autorizada. Não transformar opinião de reel em fato sobre o mercado.
3. **Império de uma commodity absurda: gelo vendido para os trópicos** — @j1m.historias, 27/12/2026, 8,3 mil curtidas e 170 comentários, contou o comércio de gelo do século XIX chegando ao Brasil (https://www.instagram.com/reel/Dhd-sAZudA0/). Isto é história de negócio pura e diferente da série de empresas do interior: Frederic Tudor combinou gelo de lago da Nova Inglaterra com serragem de serraria, criou demanda onde ela não existia e, em 1834, o navio Madagascar descarregou gelo e maçãs no Rio de Janeiro; a indústria depois foi morta pelo gelo fabricado no local. **Verificação obrigatória:** artigo acadêmico de Marc W. Herold sobre a exportação de gelo para Índia e Brasil e fontes primárias/de época para datas, toneladas, preços e o fim do comércio. Visual nosso: mapa da rota, documento, foto de arquivo público e a física do isolamento em demonstração própria — sem recriar cena histórica com IA realista sem declaração.
4. **Sucessão e origem técnica, não "do nada ao império" outra vez** — @alvaro.pellegrino, 27/12/2026, 2,3 mil curtidas, resumiu o Grupo João Santos/Cimento Nassau (https://www.instagram.com/reel/Dhdhr6Cy2Yq/); @diegobrugiolo, 27/12/2026, 1,2 mil curtidas, contou a Tial (https://www.instagram.com/reel/DheI-ibMflD/); @gustavofaria.z, 27/12/2026, 910 curtidas, contou a origem da JBS/Friboi (https://www.instagram.com/reel/DhdGUwTtjZz/). O ângulo novo não é repetir o molde do radar de 27/12: é o que acontece depois do fundador (sucessão, dívida, recuperação judicial) e a origem técnica (fruta desperdiçada virando produto com ajuda de universidade). **Verificação obrigatória e cuidado jurídico:** na Nassau, separar fato, acusação e decisão judicial, com fonte oficial (TJPE/MPF/CADE) e direito de resposta; nada de afirmar crime sem sentença. Na Tial, corrigir a simplificação do reel: a empresa foi fundada em 1986 em Visconde do Rio Branco-MG e o fundador buscou o departamento de alimentos da UFV para aproveitar frutas — não "nasceu dentro da universidade" sem prova melhor. Na JBS, só entra se a tese for mecanismo de escala/exportação, não biografia genérica.
5. **Placar econômico da IA: quem tem menos usuário pode faturar mais por usuário** — infográfico de usuários por IA em @asht_talks, 28/12/2026, 390 curtidas (https://www.instagram.com/reel/DhfEk3oBY70/), e reel de torneio econômico em @aitonation, 26/12/2026, 15 curtidas, afirmando que um usuário do Claude vale cerca de sete do ChatGPT, com US$ 18,16 de receita média mensal (https://www.instagram.com/reel/DhaaiS1ggGg/). Engajamento baixo, mas a pauta de negócio é forte e nova para o canal: audiência de massa contra cliente empresa/API. **Verificação obrigatória:** relatório original da Counterpoint Research do 3º trimestre de 2026 e a metodologia — receita média por usuário **não** é preço de assinatura, mistura assinatura, empresa e API, e estimativa de consultoria entra na tela como estimativa, nunca como balanço auditado. Sem a fonte original, o número não entra.
6. **Diário de desenvolvimento: recriar a própria cidade em mundo aberto** — @_tonybrasil, 26/12/2026, 1,2 mil curtidas e 120 comentários, mostrou atualização do "Passos City", jogo de mundo aberto que recria Passos-MG (https://www.instagram.com/reel/DhapT7ku7TF/), cercado por diários menores de devs brasileiros no mesmo período. A forma espelhável é "build in public" com marco verificável: antes/depois do mapa, rua real contra rua do jogo e custo/tempo de produção declarados pelo desenvolvedor. **Verificação obrigatória:** contato e autorização do desenvolvedor, estado real do projeto, plataforma e se há captura própria autorizada. Sem autorização, não usar o gameplay dele como base; no máximo, pauta sobre o fenômeno dos jogos-cidade brasileiros com material nosso e fontes públicas.
7. **Fora desta rodada, de propósito** — @victorbasagliacomar, 26/12/2026, 18 mil curtidas e 950 comentários, reagiu em tela dividida a fala de Luciano Hang sobre a China (https://www.instagram.com/reel/DhbLYd7uZCO/): engajamento alto, mas é reação a trecho de terceiro em tema político — formato reutilizado e risco de persona política, fora da lei. @hamza.sghir.ai, 25/12/2026, prometeu bilhões de tokens grátis via projeto no GitHub (https://www.instagram.com/reel/DhZM0zBMME3/): promessa de ganho fácil, só voltaria como fact-check de segurança com prova. @scalio.labx, 27/12/2026, 24 curtidas, afirmou que a OpenAI "conectou oficialmente" Claude e ChatGPT (https://www.instagram.com/reel/Dhdy6mbAUnP/): sem anúncio primário localizado, tratar como afirmação não verificada, nunca como notícia. Truque para "humanizar" texto e passar em detector de IA também fica fora: ensinar a enganar detector não é pauta do canal.

**Títulos candidatos — vídeo longo, para o a03 estrategista pontuar sem furar a fila GTA VI:**

1. "O ChatGPT ganhou as mãos: o 'Jarvis' que mexe no seu computador — e o que ele pede em troca"
2. "Ele vendeu gelo para o Rio de Janeiro e criou um império que derreteu"
3. "A IA vai acabar com os jogos indie? O gargalo mudou de lugar"
4. "O rei do cimento morreu aos 101. A herança foi parar na Justiça"
5. "Menos usuários, mais dinheiro: por que um usuário do Claude vale mais que um do ChatGPT"
6. "Ele está recriando a própria cidade dentro de um jogo"

**Títulos/ganchos candidatos — Shorts originais, derivados da nossa análise:**

1. "Não liberou para todo mundo: quem pode usar o 'Jarvis' do ChatGPT hoje"
2. "Em 1834, um navio trouxe gelo de lago para o Rio. O isolante era serragem"
3. "Fazer jogo ficou barato. Ser descoberto, não"
4. "A Tial não nasceu na universidade: a fruta ia para o lixo, a UFV entrou depois"
5. "US$ 18,16 por usuário não é preço de assinatura. É outra conta"
6. "Passos-MG em mundo aberto: a rua real contra a rua do jogo"

**Melhorias de forma espelhadas do Instagram (para a05 roteirista, a06 título/thumbnail, a08 editor, a11 reaproveitador):**

- [ ] Teste real com permissão na tela: mostrar o que a IA pede para acessar antes de mostrar o que ela faz, com o botão de parar visível
- [ ] Ficção contra produto: abrir com a promessa viral e corrigir com a fonte primária nos primeiros segundos, sem clickbait não entregue
- [ ] Mapa de rota e cadeia da commodity nas histórias de negócio histórico: origem, isolamento/transporte, porto, preço e o que matou o negócio
- [ ] Quadro "fato / acusação / decisão" sempre que houver processo, dívida ou operação policial em história de empresa
- [ ] Placar econômico com metodologia na mesma tela: fonte, período, o que entra na conta e o que o número não significa
- [ ] Antes/depois verificável em diário de desenvolvimento: rua real, mapa e captura autorizada lado a lado

**Critérios de aceite:**

- [ ] a03 pontuou os 6 títulos longos e registrou a ordem de prioridade sem furar a fila máxima de GTA VI
- [ ] a04 verificou cada fato escolhido em fonte primária ou jornalismo confiável antes do roteiro; nenhum número veio só de reel
- [ ] Peça do Skydive só com acesso real e teste nosso, ou declarada como análise documental sem simulação
- [ ] História com processo só com fato/acusação/decisão separados, fonte oficial e direito de resposta registrado
- [ ] Cada peça aprovada tem tese própria em uma frase, pelo menos 60% de imagem real desde a primeira cena e IA realista declarada
- [ ] Nenhum reel, gameplay, áudio ou música de terceiro usado como base; GTA/Rockstar só dentro do gate e com anúncios desligados quando houver imagem da Rockstar
- [ ] Status desta entrada atualizado aqui, com commit/PR


### 2026-12-28 — Thumbnail/foto do vídeo: assunto real, nunca foto genérica

- **Origem:** ordem do Matheus em 28/12/2026, após ver capas genéricas sem
  sentido nos vídeos.
- **Prioridade:** máxima
- **Status:** feito (28/12/2026)

Criado `THUMBNAIL.md` na raiz, referenciado no `CLAUDE.md`: capa mostra o
assunto real (GTA VI com imagem de GTA VI, IA com tela real, streamer com rosto
real), texto de no máximo 3-4 palavras, um foco dominante, teste de miniatura,
primeiro frame como capa nos vídeos curtos, direitos e gates do projeto.

**Ordem para o Claude Code:**
1. Aplicar a regra em toda peça nova e na fila ainda não publicada.
2. Auditar as capas já publicadas, listar as genéricas/sem relação e corrigir
   as que a plataforma permitir trocar, relatando aqui.
3. Incluir a conferência da thumbnail no checklist de publicação.

**Critérios de aceite:**
- [x] Regra aplicada nas peças novas e na fila
- [x] Auditoria das capas publicadas relatada aqui
- [x] Status desta entrada atualizado aqui, com commit

**Resposta do Claude Code (28/12/2026):** A regra chegou com um envio em andamento no Império em Jogo; ele foi pausado e retomado só com o que passa nela.
- Capa trocada: "GTA VI esconde um portal para a Vice City de 2002" (https://youtu.be/hawkj5n03ko) usava um hotel real de Miami e agora usa imagem oficial de GTA VI.
- Segurados, porque o primeiro quadro é foto genérica: "O Claude é mais caro que o ChatGPT?" (cartão sobre teclado), "Quem perde dinheiro quando você paga com Pix" (pagamento por aproximação) e "Os Estados Unidos também têm um Pix" (estátua de águia).
- Refeitos e publicados no mesmo dia, a pedido do Matheus: https://youtu.be/rV2XQ8WE3Lk (telas e logos do Claude e do ChatGPT), https://youtu.be/tQEjoJ16XB8 (tela real da Área Pix de um banco) e https://youtu.be/s_RgniaGE9U (logo do FedNow sobre a sede do banco central americano e logo do Pix).

**Auditoria das capas (28/12/2026):** 14 vídeos publicados antes de 28/12 no Império em Jogo (2 longos e 12 Shorts).
- **Causa nos Shorts:** todos abrem com imagem do assunto, mas na página do canal o YouTube mostra um quadro que ele mesmo escolhe no meio do vídeo. Primeiro quadro certo não basta: é preciso enviar a capa.
- **Longos:** trocar https://youtu.be/w0B9xaywdwk (foto real de Miami, sem nada de GTA VI) e https://youtu.be/VknojXYtxHQ (carro real do filme, sem imagem do jogo).
- **Shorts a trocar (9):** https://youtu.be/S4_SSNdgU5o (desenho de van), https://youtu.be/xWMbgRMbO1U (frutas de supermercado), https://youtu.be/FKFs9Gba9hw (prédios genéricos), https://youtu.be/iXAucPk9yhY (lista com ícones), e só gráfico em https://youtu.be/Ql_RchAxgDA, https://youtu.be/k9mG3BeBeOk, https://youtu.be/CBjkOxXQxuo, https://youtu.be/iKxOtrOwaII e https://youtu.be/mWQrHz_40OE.
- **Passam (3):** https://youtu.be/HO-Sxo4kqA8, https://youtu.be/pJ8MPh2VwBc e https://youtu.be/CUu5zCfbe30, com imagem oficial de GTA VI.
- **Shorts de 28/12 com o mesmo problema (10 de 12):** https://youtu.be/1myixrJNSQg, https://youtu.be/ca-r_EdVr58, https://youtu.be/unrTFAGido4, https://youtu.be/x9nVgLVqCQE, https://youtu.be/rV2XQ8WE3Lk, https://youtu.be/tQEjoJ16XB8, https://youtu.be/s_RgniaGE9U, https://youtu.be/EunOhMwgGcE, https://youtu.be/IeYeUPoMyd8 e https://youtu.be/gXirjXwEYPc.
- **Dá para corrigir sem repostar:** o YouTube aceita capa 9:16 em Short publicado, pelo Studio no computador, com a conta verificada ([Ajuda do YouTube](https://support.google.com/youtube/answer/72431?hl=en), lida em 28/12/2026). As 11 capas novas dos vídeos anteriores a 28/12 estão prontas.

**Capas trocadas (28/12/2026), com o sim do Matheus:** as 11 da lista acima (2 longos e 9 Shorts), enviadas pela API oficial e conferidas na página pública do canal. As antigas ficaram guardadas.
- **Correção da auditoria:** sem capa própria, o YouTube alterna entre três quadros automáticos do Short, e a imagem muda a cada carregamento. A lista acima descreve um desses quadros. Nenhum Short sem capa própria está garantido, nem os 3 que constavam como aprovados.
- **Shorts restantes:** os outros 15 receberam capa própria no mesmo dia, com o sim do Matheus. Os 24 Shorts do canal estão com capa própria, conferidos na página pública. A conferência da capa entrou na lista de publicação do `PEDIDOS_E_ERROS.md`. A capa de cada Short agora é criada e enviada pelo sistema (`a11_reaproveitador.py` e `a09_publicador.py`), e Short sem capa própria não passa nas travas.
- **Como fazer daqui em diante:** `thumbnails().set` com imagem 1080x1920 funciona em Short e vira a capa vertical dele.
- No ar e fora da regra: Short "O ovo de Páscoa de verdade em GTA VI" (https://youtu.be/1myixrJNSQg), que abre com ovos coloridos. Entrou antes da pausa; trocar exige refazer e postar de novo.
- Falta: auditar as capas publicadas antes de 28/12, refazer a abertura desses quatro Shorts e pôr a conferência no checklist.


### 2026-12-28 — Vozes de IA gratuitas: Kokoro em produção, edge-tts só rascunho

- **Origem:** ordem do Matheus em 28/12/2026; análise externa do Mestre.
- **Prioridade:** alta
- **Status:** feito (28/12/2026; a escolha do Kokoro foi substituída pela decisão da voz Piper faber)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** o Matheus escolheu a voz no mesmo dia (entrada seguinte), então as amostras do Kokoro não foram geradas: ele fica como reserva. Não há edge-tts no código (`grep` em `src/` e `requirements.txt`: nada). Motor, voz e licença entram em cada pacote (`peca.json` e `roteiro.md`). Nenhum vídeo do canal é monetizado hoje; a voz em uso é CC0. Contradição Kokoro × Piper removida do `VOZES_IA.md` e do `CLAUDE.md`. Status anterior: `executar`.

Criado `VOZES_IA.md` na raiz, referenciado no `CLAUDE.md`. Produção: Kokoro-82M
(Apache-2.0, comercial, CPU, vozes pt-BR) ou Azure Speech gratuito oficial.
edge-tts sem termos comerciais: só rascunho. ElevenLabs grátis, XTTS e F5 sem
licença comercial: fora.

**Ordem para o Claude Code:**
1. Instalar o Kokoro e gerar amostras das vozes pt-BR com o mesmo roteiro de
   teste para o Matheus escolher a voz fixa do canal.
2. Trocar qualquer uso de edge-tts em vídeo monetizado pela rota oficial.
3. Registrar motor/voz/licença no pacote de cada vídeo e relatar aqui.

**Critérios de aceite:**
- [x] Amostras geradas e voz do canal escolhida pelo Matheus
- [x] Nenhum vídeo monetizado com voz sem licença comercial
- [x] Status desta entrada atualizado aqui, com commit


### 2026-12-28 — Voz padrão: Piper pt_BR-faber-medium

- **Origem:** decisão do Matheus em 28/12/2026, após ouvir a amostra.
- **Prioridade:** máxima
- **Status:** feito (28/12/2026)
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** `config.yaml`: `voz.provedor: piper`, `piper_voz: pt_BR-faber-medium`; o `a07_voz.py` baixa a voz e narra (commit `cfca98f`). Licença da voz: CC0, lida em 28/12/2026 no MODEL_CARD oficial (huggingface.co/rhasspy/piper-voices), anotada em `LICENCAS.md` e em cada pacote. Amostra pelo código real: `output/amostra-voz/amostra.wav`, 15,3 s, 22.050 Hz (a pasta `output/` fica fora do Git). Teste `tests/test_voz.py` narrando com a voz: passou. **Não verificado:** eu não ouço áudio; a pronúncia foi conferida pela fonética que o Piper gera. Vale o Matheus ouvir a amostra. Nenhuma peça nova foi narrada ainda com ela: os vídeos no ar seguem com a voz antiga. Status anterior: `executar`.

A voz **Piper `pt_BR-faber-medium`** é a voz padrão de narração deste projeto
e do projeto irmão. Registrado em `VOZES_IA.md` e `CLAUDE.md`.

**Ordem para o Claude Code:**
1. Configurar o Piper com a voz `pt_BR-faber-medium` como padrão da pipeline
   de narração; toda peça nova narra com ela.
2. Registrar a licença do dataset da voz faber no pacote dos vídeos.
3. Relatar aqui com commit e uma amostra gerada na pipeline real.

**Critérios de aceite:**
- [x] Voz padrão configurada e usada nas peças novas
- [x] Licença da voz registrada
- [x] Status desta entrada atualizado aqui, com commit


### 2026-12-28 — Legenda e áudio em inglês (internacionalização)

- **Origem:** pergunta e ordem do Matheus em 28/12/2026; análise do Mestre
  com os números publicados pelo YouTube.
- **Prioridade:** alta
- **Status:** feito em parte; bloqueado no áudio e nas métricas
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** módulo `src/internacional.py` e comando `python main.py internacional`, com testes. Peça de prova: Short "A van que flutua em GTA VI" (https://youtu.be/S4_SSNdgU5o, 86% de retenção medida) com legenda em inglês revisada e título "The floating van hidden in GTA VI" no ar, conferidos pela API em 28/12/2026. Narração em inglês pronta (Piper `en_US-joe-medium`, CC0; 34,0 s, igual à peça). **Bloqueios:** a faixa de áudio e a capa por idioma só entram pelo YouTube Studio > Idiomas, e a faixa pede os recursos avançados do canal (verificação do Matheus); métricas por idioma só existem daqui a 2 ou 3 dias. Espanhol espera dado de demanda. Status anterior: `executar`.

Criado `INTERNACIONAL.md` na raiz, referenciado no `CLAUDE.md`. Veredito: abre
mercado sem garantir 3-5x (média do YouTube: +25% do tempo de exibição fora do
idioma principal); inglês primeiro, espanhol depois; tema que viaja, pacote
completo traduzido, voz com licença, medição por idioma.

**Ordem para o Claude Code:**
1. Implementar na pipeline: legenda .srt revisada pt-BR/en, narração em inglês
   com voz licenciada, título/descrição/thumbnail traduzidos.
2. Aplicar primeiro nos temas globais com retenção provada; relatar aqui o
   acesso aos recursos necessários e as métricas por idioma quando existirem.

**Critérios de aceite:**
- [x] Pipeline internacional funcionando em peça de prova
- [ ] Métricas por idioma registradas aqui
- [x] Status desta entrada atualizado aqui, com commit


### 2026-12-28 — CTA de inscrição/seguidor em toda peça

- **Origem:** pergunta e ordem do Matheus em 28/12/2026; análise do Mestre.
- **Prioridade:** alta
- **Status:** feito em parte; a peça de prova sai com o próximo vídeo
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** regra no pedido do roteirista, trava `cta` com 3 testes (padrão aceito; genérico, no começo, em dobro e fora da tela reprovados; Short com um pedido só na última frase), chamada final na primeira linha da descrição e posição do pedido guardada no pacote. Conversão medida hoje: 0,11 inscrito por 100 visualizações nos Shorts (2 peças medidas; `REGISTRO_PECAS.md`). **Falta:** peça nova no padrão, que espera a proporção GTA sem receita × tema que paga (auditoria, item 13). Os vídeos no ar não têm o pedido no padrão; mudar isso é repostar, decisão do Matheus. Status anterior: `executar`.

Criado `CTA_INSCRICAO.md` na raiz, referenciado no `CLAUDE.md`: um pedido só,
com motivo concreto, após entrega de valor, falado e na tela; longo com CTA no
meio após a grande entrega + tela final; curto com CTA como última frase ou
texto na tela; palavra certa por plataforma.

**Ordem para o Claude Code:**
1. Incluir o CTA no roteiro e na edição de toda peça nova, no padrão do arquivo.
2. Registrar no pacote: posição do CTA e, quando houver dado, inscritos/100
   views e retenção no ponto do pedido.
3. Relatar aqui com commit e peça de prova.

**Critérios de aceite:**
- [ ] CTA no padrão em toda peça nova
- [x] Métrica de conversão registrada quando existir
- [x] Status desta entrada atualizado aqui, com commit


### 2026-12-28 — Correções da auditoria completa (verificar item a item)

- **Origem:** ordem do Matheus em 28/12/2026 após a auditoria completa do
  Mestre nos dois projetos.
- **Prioridade:** máxima
- **Status:** feito (28/12/2026): 10 itens provados e 5 com bloqueio nomeado
- **Revisão de 28/12/2026 (Claude Code, auditoria, item 4):** prova de cada item na tabela do fim desta entrada. Status anterior: `executar`.

Criado `AUDITORIA_CORRECOES.md` na raiz, referenciado no `CLAUDE.md`, com todas
as correções dos problemas encontrados: métricas antes de lote novo, cadência
aprovada, tema principal, ordens antigas fechadas, voz única, idioma com
precedência, anti-molde, peça distinta por conta, realidade visual no miolo,
travas de roteiro, manuais atualizados, registro por peça e os itens
específicos deste projeto.

**Ordem para o Claude Code:**
1. Executar cada item do `AUDITORIA_CORRECOES.md` e verificar um a um.
2. Registrar aqui a prova de cada item (commit, métrica, captura, arquivo).
3. Item que depender de decisão do Matheus: `bloqueado` com a decisão exata.
4. Só marcar esta entrada `feito` com todos os itens provados ou bloqueados
   nomeados.

**Critérios de aceite:**
- [x] Todos os itens executados e verificados com prova
- [x] Bloqueios nomeados com a decisão que falta do Matheus
- [x] Status desta entrada atualizado aqui, com commit

**Prova item a item (Claude Code, 28/12/2026; commit `cfca98f` e o seguinte; testes: `tests/test_auditoria.py`):**

| Item | Situação | Prova |
|---|---|---|
| 1. Métricas antes de lote novo | feito, com um buraco | `REGISTRO_PECAS.md` e `.json`, por `python main.py registro`: 61 peças das duas contas, resumo por conta, formato e tema. O relatório do YouTube só tem dados até 26/12 (3 peças medidas). **CTR da capa a API não entrega:** o Matheus copia do YouTube Studio para `data/metricas_manuais.csv`. |
| 2. Cadência | feito | `a09_publicador.cadencia`: segundo longo do dia é recusado sem `publicacao.lote_extra` (dia e ordem do Matheus). `verificar`: vídeo recusado pelo YouTube volta a privado e o envio para. Registro: em 27 e 28/12 saíram 8 longos e 43 Shorts no Império, por ordens do Matheus no chat (`PEDIDOS_E_ERROS.md`). |
| 3. Tema principal | bloqueado | Proporção registrada: GTA VI é 43 de 51 peças do Império (84%), tema sem anúncio. Segredo e curiosidade de GTA foram liberados pelo Matheus em 26/12 e a auditoria os proíbe: **falta ele dizer qual vale** (entrada "CORREÇÃO DE ROTA"). Nada novo desse tipo entra até lá. |
| 4. Ordens antigas | feito | Índice no topo deste arquivo; cada entrada aberta ganhou a linha "Revisão de 28/12/2026". Entradas `feito` ficam no lugar, marcadas como arquivo no índice, porque a regra da ponte é nunca apagar. |
| 5. Voz única | feito | Entrada "Voz padrão" acima. Falta só o Matheus ouvir a amostra. |
| 6. Idioma | feito | `CLAUDE.md`, regra "Tudo em português do Brasil (padrão), inglês só pelo `INTERNACIONAL.md`": o inglês é versão a mais, nunca substitui. |
| 7. Anti-molde | feito | 90 ângulos de Shorts reescritos no `BANCO_30_DIAS.md` e 18 no `GTA_VI_10_CONTEUDOS.md`; trava `gates.formula` reprova título com a etiqueta de outro já publicado ou do mesmo lote. |
| 8. Peça distinta por conta | feito | Trava `gates.entre_contas` (título, roteiro e capa contra as outras contas, lidos do registro e dos pacotes); o pacote guarda a conta. Dias 4, 5 e 10 da fila de GTA marcados como já publicados no Pixel Aceso. |
| 9. Realidade no miolo | feito na trava; correção dos publicados bloqueada | `direcao.foto_e_video` e trava `movimento`; `pagina_publica` confere depois de publicar. Medição dos 13 roteiros no ar: todos têm 60% ou mais de imagem real; **17 peças têm menos de 15% de vídeo real** tendo vídeo oficial disponível (ex.: longos `20261226-0900` 12%, `20261227-1600` 9%, `20261228-1200` e `1300` 10%). Não há vídeo na fila para corrigir (folga zero). Corrigir os publicados é repostar: decisão do Matheus. O piso de 15% fui eu que propus (`video.video_real_min`). Não revi quadro a quadro os vídeos no ar nesta rodada. |
| 10. Travas de roteiro | feito | `gates.pronuncia` com `pronuncia.yaml` (cerca de 130 palavras) e `gates.tela` (frase na tela sem fato reprova). E13 e E21 atualizados no `PEDIDOS_E_ERROS.md`. |
| 11. Manuais no corpo | feito | `VOZES_IA.md`, `CLAUDE.md`, `README.md`, `LICENCAS.md`, `BANCO_30_DIAS.md` e `GTA_VI_10_CONTEUDOS.md` corrigidos no texto; a regra "fila de GTA antes de tudo" saiu. |
| 12. Registro por peça | feito | `REGISTRO_PECAS.md`: conta, formato, duração, tema, verificação do YouTube, capa e métricas de cada peça. As 61 estão com a verificação "ok". |
| 13. Rumo de monetização | feito (decisão de 29/12/2026) | 19 inscritos. Faltam 481 para a etapa de 500 e 981 para os 1.000. A partir de 01/02/2027 o canal novo precisa de 8.000 horas em 365 dias ou 20 milhões de views de Shorts em 90 dias: como o canal não chega aos 1.000 antes disso, valerá a regra nova. Só tema que pode ter anúncio conta para a receita. **Proposta ao Matheus:** 4 dias de tema que paga (IA, negócios, tecnologia) para 1 de GTA VI, ou seja, 20% de GTA, usado para trazer público. **Aprovado pelo Matheus em 29/12/2026 ("Aprovo 20% de GTA"):** `estrategia.sem_receita` no `config.yaml`, trava `cota_cheia` no a03 e teste `test_tema_sem_anuncio_fica_em_um_de_cada_cinco_videos`. |
| 14. Shorts de curiosidades de GTA | feito; decisão com o Matheus | Os 10 de 28/12 passam na trava de direitos de GTA (sem vazamento, trapaça, mod, música ou final). Os 10 são curiosidade ou segredo, fora do posicionamento se o item 3 valer: Anitta (https://youtu.be/4jrvRa76qX8 [apagado em 31/12/2026]), Tartarugas Ninja (https://youtu.be/ZBKi1mpL55Y), farol (https://youtu.be/TmVmD32WJas), Pé-Grande (https://youtu.be/G8cNvYb2tU8), cachorro (https://youtu.be/-qAvS5Gsl14 [apagado em 31/12/2026]), carro de Stephen King (https://youtu.be/H9hXeoCtKTE), DeLorean (https://youtu.be/d9INl5_9JIc [fora do ar desde 31/12/2026]), espaço no console (https://youtu.be/-hdqjwLNQjE), 80 horas (https://youtu.be/02UH_DXm5Zk [apagado em 31/12/2026]) e hotel de Miami (https://youtu.be/fqygatz9nxo). Ficam no ar: excluir é decisão só do Matheus. |
| 15. Pendências que travam qualidade | bloqueado | Dono de todas: Matheus. (a) Chave do roteirista: criar a `ANTHROPIC_API_KEY` com limite e digitar em `python main.py chaves`. (b) Sessão real de IA: gravar a tela usando o Claude e o ChatGPT. (c) Telefone do segundo canal: é do Pixel Aceso, tratado na outra sessão; aqui não muda nada. Sem prazo dado por ele. |



### 2026-12-29 — Sem regra de nicho: leque amplo de temas

- **Origem:** decisão do Matheus em 29/12/2026. GTA VI foi teste/treinamento
  do agente; agora vale tudo com público grande, nos dois projetos.
- **Prioridade:** máxima
- **Status:** feito (29/12/2026, commit `3079845`); a fila proposta abaixo espera o Matheus escolher

Criado `TEMAS_AMPLOS.md` na raiz, referenciado no `CLAUDE.md` com prevalência
sobre limites de nicho anteriores. Leque: figuras públicas com fato (ex. Pablo
Marçal, Neymar), futebol, streamers/podcast, jogos, IA, negócios, famosos,
Brasil, ciência e debate com dados. Lei de monetização, direitos, fact-check e
proibição de boato/difamação continuam valendo.

**Ordem para o Claude Code:**
1. Remover/neutralizar travas e filtros de nicho na pipeline e nos manuais,
   registrando onde estavam.
2. Montar a próxima fila pelo leque amplo, com fonte por pauta e peça própria
   por projeto.
3. Relatar aqui com commit e a fila proposta para o Matheus ver.

**Critérios de aceite:**
- [x] Travas de nicho removidas e registradas
- [x] Fila ampla proposta com fonte por pauta
- [x] Status desta entrada atualizado aqui, com commit

**Relato do Claude Code (29/12/2026, commit `3079845`):**

1. **Onde estavam as regras de nicho e como ficaram:** tabela no fim do `TEMAS_AMPLOS.md`. Resumo: a rotação só conhecia tecnologia, jogos e
   negócios; agora existe o tema `geral` (pilar H, "Assunto do momento"), com 2 vagas em cada 5 vídeos, sem repetir o mesmo tema em seguida.
   Entraram 15 assuntos do leque no `empresas.yaml` e três fontes (ge, G1 Pop e Arte, G1 Ciência). O teto de 20% de GTA continua: é regra de
   receita, não de nicho. Trava nova do leque: manchete policial ou judicial sobre pessoa não vira vídeo. Suíte: 189 passaram, 1 pulado.
2. **Ficou de fora, com o motivo:** buscas do YouTube e canais espionados seguem no leque antigo, porque cada busca gasta cota; e o
   `CLAUDE.md` ainda diz que corte de streamer e podcast é do projeto TikTok, enquanto o `TEMAS_AMPLOS.md` lista streamers nos dois
   projetos. Não mexi nessa regra: quem decide é o Matheus.
3. **Primeiro vídeo já dentro do leque, tema que pode ter anúncio:** "Por que o ChatGPT fatura tanto e dá prejuízo?"
   https://youtu.be/L7KpQJyHzbo e três Shorts (links no `BANCO_30_DIAS.md`, linha 11).

**Fila ampla proposta (uma fonte por pauta; a03 e a04 ainda precisam pontuar e conferir cada fato antes do roteiro):**

| # | Tema | Pauta | Fonte de partida |
|---|---|---|---|
| 1 | Negócios e IA | Quem recebe os bilhões da OpenAI: a conta da Nvidia (prometido no fim do vídeo de 29/12) | https://g1.globo.com/tecnologia/noticia/2026/12/22/por-que-brasil-entrou-na-mira-dos-eua-por-importacao-de-chips-de-ia-da-nvidia.ghtml |
| 2 | Brasil e dinheiro | R$ 1.743 em 2027: o mês de quem ganha um salário mínimo, item por item (radar do Mestre de 29/12) | decreto do salário mínimo no Diário Oficial, a conferir no a04 |
| 3 | Futebol | "Neymar foi o último craque": os números concordam? (radar do Mestre de 29/12) | declaração pública registrada no radar; estatísticas oficiais a conferir no a04 |
| 4 | Brasil e dinheiro | Cartão rotativo chega a R$ 425 bilhões: por que o brasileiro nunca deveu tanto | https://g1.globo.com/economia/noticia/2026/12/28/inadimplencia-e-endividamento-batem-recorde-uso-do-cartao-de-credito-rotativo-chega-a-ineditos-r-425-bilhoes.ghtml (endereço a confirmar na leitura) |
| 5 | Jogos (a vaga de 20% de GTA) | Longo do dia 7 da fila de GTA VI | `GTA_VI_10_CONTEUDOS.md` |
| 6 | Brasil e dinheiro | Um Golf por R$ 445 mil: 255 salários mínimos (radar do Mestre de 29/12) | tabela da Volkswagen do Brasil, a conferir no a04 |
| 7 | Entretenimento | Roupa Nova acaba depois de 46 anos: a banda em números | https://g1.globo.com/fantastico/noticia/2026/12/26/roupa-nova-anuncia-fim-da-banda-grupo-gravou-especial-de-natal-da-globo-ao-lado-de-fabio-jr.ghtml |
| 8 | Ciência | IA ajuda astrônomos a achar um possível planeta anão no Sistema Solar | https://g1.globo.com/ciencia/noticia/2026/12/29/inteligencia-artificial-possivel-planeta-anao.ghtml |
| 9 | Brasil | "Imposto do pecado": o que fica mais caro e quando | https://g1.globo.com/economia/noticia/2026/12/28/imposto-do-pecado-veja-quando-comeca-a-cobranca-e-quais-produtos-serao-taxados.ghtml |
| 10 | Futebol | Gabigol no Santos: quanto custa a volta | ge, 29/12/2026, "Nova proposta do Santos e recuo do Cruzeiro destravam negociação por Gabigol" |

Peça própria por projeto: nenhuma destas repete vídeo do Pixel Aceso ou do TikTok. A ordem acima já respeita a rotação nova.


### 2026-12-29 — Recriar descrições, bio e logo sem nicho fechado

- **Origem:** ordem do Matheus em 29/12/2026, na sequência da retirada das
  regras de nicho (`TEMAS_AMPLOS.md`).
- **Prioridade:** máxima
- **Status:** bloqueado na aplicação (29/12/2026, commit `3079845`): tudo redigido, falta o sim do Matheus para mudar a página pública. **Atualização de 29/12/2026: feito no Império em Jogo.** O Matheus disse "Pode aplicar"; descrição, palavras-chave e banner novos estão no ar, lidos de volta pela API do YouTube. Avatar mantido. Falta só o Pixel Aceso, que é da outra sessão

**Ordem para o Claude Code:** corrigir tudo que ainda apresenta o canal/conta
como de nicho fechado no YouTube (Império em Jogo e Pixel Aceso):

1. **Descrição do canal/conta:** recriar sem listar só alguns nichos. Texto
   amplo: tudo que o Brasil discute, com fato, número e prova na tela —
   figuras públicas, futebol, jogos, IA, negócios, famosos e o assunto do
   momento. Manter cadência prometida só se for a cadência real aprovada.
2. **Bio curta** (perfil): uma linha ampla, sem nicho fechado, com o formato
   como identidade.
3. **Logo/avatar e banner/capa do canal:** se a arte fala ou mostra só alguns
   nichos (ex.: só jogo, só podcast), recriar arte ampla e legível em
   miniatura, mantendo a identidade visual do canal. Registrar antes/depois.
4. **Descrições padrão de vídeo, hashtags fixas, playlists e destaques:**
   remover o que prende o canal a nicho fechado; playlist por tema continua,
   promessa de canal de um tema só, não.
5. **Manuais e config:** varrer `CLAUDE.md`, manuais e config atrás de texto
   de nicho fechado que contradiga o `TEMAS_AMPLOS.md` e corrigir no corpo.
6. Aplicar nas duas contas/canais do projeto, cada uma com sua identidade,
   sem copiar descrição idêntica entre elas.

**Critérios de aceite:**
- [ ] Descrição, bio, logo/banner recriados e aplicados, com antes/depois
- [x] Descrições padrão, hashtags, playlists e manuais sem nicho fechado
- [x] Status desta entrada atualizado aqui, com commit e prova

**Relato do Claude Code (29/12/2026, commit `3079845`):**

- **Redigido, com antes e depois:** `docs/canal_2026-12-29/PROPOSTA.md` (descrição, primeira linha como bio, palavras-chave) e
  `banner_novo.jpg` ao lado de `banner_atual.jpg`. O banner troca "IA, tecnologia e jogos em alta" por "O assunto do momento, com fato e
  prova". O avatar fica: coroa sobre o controle é o desenho do nome do canal.
- **Atualização de 30/12/2026:** o Matheus escolheu o logo A (coroa dourada com o play vazado, sem controle de videogame). Foto do canal trocada no
  Studio e conferida na página pública. Antes e depois em `docs/canal_2026-12-30/`; desenho em `src/marca.py`, usado também na abertura e no selo
  dos vídeos. Banner trocado no mesmo dia ("Pode trocar"): mesma arte, logo novo, conjunto no meio (`banner_novo.jpg`).
- **Não aplicado, de propósito:** descrição, palavras-chave e banner são a página pública do canal. Ordem escrita em arquivo não basta para
  mudar o que o público vê; o Claude Code aplica quando o Matheus disser sim na sessão.
- **Vídeos, hashtags e playlists:** não havia frase fixa de nicho na descrição dos vídeos. Playlists seguem por tema.
- **Manuais e config:** `CLAUDE.md` (abertura e duas regras), `config.yaml`, `empresas.yaml` e o editor do a03 corrigidos.
- **Pixel Aceso:** é da outra sessão (conta do Roberto). Esta não lê aquele login nem mexe naquele canal.

---

### 2026-12-29 — Radar Instagram (leque amplo): último craque, salário de R$ 1.743, Golf de R$ 445 mil e lenda que não sai de cena

- **Origem:** Radar Instagram recorrente autorizado pelo Matheus em 26/12/2026, executado pelo Mestre em 29/12/2026, já sob o leque amplo (`TEMAS_AMPLOS.md`, decisão de 29/12/2026). Busca social do Instagram por reels de vídeo em português desde 26/12/2026, ordenada por engajamento, em três frentes (figuras públicas/futebol/famosos; Brasil/dinheiro/streamer/IA/ciência; entretenimento/jogos), com conferência web pontual para separar fato de afirmação de reel. Comparado com as entradas anteriores: nenhum padrão, pauta ou título abaixo duplica os radares de 26, 27 e 28/12/2026 (IA/Jarvis/indie/gelo/sucessão) nem a fila de GTA VI.
- **Prioridade:** alta (primeiro radar sem trava de nicho; pautas de público grande, quentes e de tema que paga, dentro da proporção de 20% de GTA aprovada em 29/12/2026)
- **Status:** executar (Shorts feitos; longos esperam ordem do Matheus). **30/12/2026:** os 4 Shorts deste radar foram feitos na ordem dele, em `roteiros/20261230-1104` a `-1107`, com o link e o horário em cada `roteiro.md`. A comparação do salário usa a cesta básica do Dieese, não um orçamento inventado. **Falta:** os 4 longos, só com ordem do Matheus.

**Lei aplicada:** `MONETIZACAO.md` prevalece sobre o leque. Reel é sinal de pauta e formato, nunca fonte. Nada de reutilizar reel, transmissão esportiva, show ou música de terceiro como base; nada de molde genérico repetido; roteiro e visual originais, fontes verificadas na tela, pelo menos 60% de imagem real do assunto desde a primeira cena (dentro dos direitos de cada material), IA realista declarada, sem persona especialista em tema sensível e gate GTA/Rockstar quando aplicável. Pessoa só sobre fato público verificável: sem acusação sem documento, sem vida privada, sem humilhação. Na dúvida entre viralizar e monetizar, monetizar ganha.

**O que está estourando (padrões observados, com exemplos):**

1. **Declaração de figura pública vira debate de critério — "último craque"** — @metropolesesportes, 26/12/2026, 21 mil curtidas e 2,2 mil comentários (https://www.instagram.com/reel/DhatYpwoa6o/); @conexaopoliticabrasil, 27/12/2026, 9,9 mil curtidas e 2,1 mil comentários (https://www.instagram.com/reel/Dhc3qtlA9Wl/); @rankingdospoliticos, 28/12/2026, 6,1 mil curtidas e 98 comentários (https://www.instagram.com/reel/DhgTrBrut4C/). Fato conferido fora do reel: em live com o deputado André Janones em 26/12/2026, o presidente Lula disse que Neymar foi "o último craque nascido no Brasil" e que ainda é preciso ver se Vini Jr. vai "virar um craque de verdade", atribuindo a escassez de craques à troca da rua/escolinha informal pelas telas e à falta de espaços públicos (cobertura internacional da declaração: https://cadenaser.com/nacional/2026/12/26/lula-manda-un-recado-a-vinicius-y-se-olvida-de-raphinha-el-ultimo-crack-de-brasil-fue-neymar-cadena-ser/). A pauta nossa não é repetir a frase nem o corte: é o debate com dados que ela abre — definir "craque" por critério explícito (título, protagonismo, longevidade, número na seleção e no clube) e testar Neymar, Vini Jr. e os nomes que a declaração deixou de fora (ex.: Raphinha) no mesmo placar, mais a tese da formação (rua x escolinha x tela) com dado. **Verificação obrigatória antes do roteiro:** transcrição/fonte primária da live, números oficiais de cada jogador (CBF/clubes) e foto/imagem de cada um com direito de uso; nenhuma imagem de transmissão esportiva como base e nenhum trecho do reel/live como espinha do vídeo. Opinião nossa identificada como opinião; sem transformar declaração política em acusação contra jogador.
2. **Número oficial vira orçamento real na tela — salário mínimo de 2027** — @eusourodrygosouzza, 26/12/2026, 23 mil curtidas e 5,1 mil comentários, com simulação de orçamento de casal com um filho sobre R$ 1.743 (https://www.instagram.com/reel/DhaA5cGxVXg/); @bialula, 27/12/2026, 12 mil curtidas e 940 comentários (https://www.instagram.com/reel/DhebcjTA-Qo/); @alexandreferreira_adv, 28/12/2026, 5,5 mil curtidas e 380 comentários (https://www.instagram.com/reel/DhgGiNPMe31/). Fato conferido: o Decreto nº 13.219, de 23/12/2026, fixou o salário mínimo em R$ 1.743 a partir de 01/01/2027 (R$ 58,10/dia; R$ 8,30/hora), reajuste de R$ 122 (+7,53%) sobre R$ 1.621 (https://viva.com.br/dinheiro/lula-fixa-salario-minimo-em-r-1743-para-2027-com-reajuste-de-753.html). A forma forte não é anunciar o valor — todo mundo já anunciou — é montar o mês com preço real e fonte por item (aluguel, cesta, transporte, conta de luz) em duas ou três capitais e mostrar onde os R$ 122 novos entram e onde não entram. **Verificação obrigatória:** texto do decreto no DOU, cesta/Dieese e aluguel com fonte e data, e o que mais é atrelado ao piso (INSS/BPC/MEI) sem virar orientação financeira pessoal nem promessa de ganho. Visual nosso: documento na tela, prateleira/mercado filmado ou foto com direito, planilha própria — sem foto genérica de cédula como capa.
3. **Preço absurdo com comparação que o público sente — Golf GTI de volta por R$ 430-445 mil** — @gemeos.investem, 27/12/2026, 21 mil curtidas e 490 comentários, chamando o retorno do Golf GTI de "fim da classe média" (https://www.instagram.com/reel/Dhd13qhPShr/). Fato conferido: o Golf GTI Mk8.5 importado da Alemanha voltou em lotes limitados a R$ 430 mil (bancos xadrez) e R$ 445 mil (couro Vienna), lotes esgotados e usados anunciados entre R$ 440 mil e R$ 480 mil (https://www.comprecar.com.br/blog/golf-gti-2026-teste-consumo-0-a-100-manutencao/). O ângulo nosso é a conta que o reel só insinua: R$ 445 mil são cerca de 255 salários mínimos de 2027 (445.000 ÷ 1.743), ou seja, mais de 21 anos de salário mínimo inteiro — e por que um hatch esgotou mesmo assim (lote pequeno, regra de fidelidade da VW, imposto de importação, usado mais caro que o zero). **Verificação obrigatória:** preço e regras na fonte da Volkswagen do Brasil, tamanho dos lotes e tributos com memória de cálculo; a imagem viral de "R$ 215 mil só de imposto" não tem documento e fica fora até ser provada. Sem imagem de terceiro do carro como base: foto com direito, documento e gráfico nosso.
4. **Lenda não sai de cena — nostalgia com fato novo, não só saudade** — @tntsportsbr, 28/12/2026, 84 mil curtidas e 400 comentários, com Ronaldinho aparecendo de surpresa num palco (https://www.instagram.com/reel/Dhf-LEuTld_/), e o mesmo @tntsportsbr, 27/12/2026, 93 mil curtidas e 1,3 mil comentários, na nostalgia de Neymar na seleção (https://www.instagram.com/reel/Dhc95j3gsE2/). O padrão: aparição inesperada de lenda rende mais que jogo comum, porque mistura surpresa e memória. A pauta monetizável não é repostar o show: é explicar, com fato verificável, a segunda carreira das lendas (evento, corrida, academia, marca) e quanto a aparição vale como negócio — ou o debate com critério de quem foi maior. **Verificação obrigatória e trava:** confirmar em fonte primária/jornalismo confiável cada fato novo citado sobre Ronaldinho/Neymar antes do roteiro (parte do que circula em reel e site de agregação é exagerado ou inventado); nada de vida privada (férias, festa, bebida) como pauta, nada de imagem de show/transmissão de terceiro como base.

**Excluído de propósito (não entra, mesmo viral):** fofoca de vida privada e humilhação de famoso (ex.: reel de influenciador visivelmente embriagado fora de área VIP, 52 mil curtidas); defesa/ataque sobre acusação antiga contra jogador sem documento novo; corte de streamer/podcast como base do vídeo (ex.: momento de live da CazéTV com 84 mil curtidas é sinal de formato, não material nosso); reação a convocação antiga repostada como se fosse notícia nova; e qualquer número de imposto, salário ou recorde vindo só de reel sem fonte primária.

**Títulos candidatos — vídeo longo, para o a03 estrategista pontuar:**
1. "Lula disse que Neymar foi o último craque. Os números concordam?" (debate com critério e placar; capa com Neymar e Vini Jr. reais, dentro dos direitos)
2. "R$ 1.743 em 2027: o mês de quem ganha um salário mínimo, item por item" (orçamento real com fonte por preço)
3. "Um Golf por R$ 445 mil: 255 salários mínimos — e esgotou" (preço do Brasil com conta e documento)
4. "Por que a lenda aparece no palco e o Brasil para: a segunda carreira de Ronaldinho" (só com fato novo verificado; sem vida privada)

**Títulos/ganchos candidatos — Shorts originais, derivados da nossa análise:**
1. "Craque se mede como? Três critérios, três vencedores diferentes"
2. "O salário sobe R$ 122. O que R$ 122 compram em janeiro de 2027?"
3. "R$ 445 mil ÷ R$ 1.743 = 255 meses. Faça a conta comigo"
4. "Nostalgia não é pauta: o fato novo por trás da aparição da lenda"

**Melhorias de forma espelhadas (sem copiar material de ninguém):**
- Frase de figura pública só como abertura de 5 segundos com fonte na tela; o vídeo é o placar/critério nosso, não o corte.
- Todo número grande ganha a comparação que o público sente (salários mínimos, meses, cesta) calculada na tela, com a conta visível.
- Selo visual de verificação recorrente: "declaração pública", "decreto oficial", "preço de tabela" ou "ainda sem documento" — e o que está sem documento não vira título.
- Capa com o assunto real reconhecível em 1 segundo (`THUMBNAIL.md`): pessoa/carro/documento do tema, no máximo 3-4 palavras, teste em tamanho de miniatura.

**Critérios de aceite:**
- [ ] a03 pontua os títulos acima dentro do leque amplo e da proporção aprovada, sem furar a cadência
- [ ] a04 confere cada fato em fonte primária/jornalismo confiável (live/transcrição, decreto no DOU, Volkswagen do Brasil, fato novo da lenda) e registra a fonte por número antes do roteiro
- [ ] Nenhuma peça usa reel, transmissão esportiva, show ou música de terceiro como base; imagem real do assunto com direito registrado, IA realista declarada
- [ ] Nenhum título promete o que o vídeo não entrega; número sem documento fica fora do título e da capa
- [ ] Status desta entrada atualizado aqui, com commit e prova do que foi produzido ou bloqueado


### 2026-12-29 — Plano de melhoria do sistema sem perder a monetização

- **Origem:** pergunta do Matheus e aprovação dele em 29/12/2026.
- **Prioridade:** máxima
- **Status:** feito em parte (29/12/2026)
- **Revisão de 29/12/2026 (Claude Code):** leitura de métricas virou trava antes de publicar (`leitura`); a tabela estava vazia e agora tem 2 longos medidos. Identidade pelo formato e trava por peça no `config.yaml` e em `src/criacao.py`. **Falta:** dado dos longos de 28/12, que o YouTube ainda não liberou, e CTR, que só aparece no Studio. Detalhe em `docs/auditoria-2026-12-29.md`. Status anterior: `executar`.

Criado `MELHORIA_SISTEMA.md` na raiz, referenciado no `CLAUDE.md`: ciclo de
aprendizado fechado, identidade pelo formato, trava de monetização por peça,
cadência aprovada, tema amplo com filtro, internacionalização onde viaja
(cota para monetizável/global primeiro, `sem_receita` por último) e uma frente
de cada vez.

**Ordem para o Claude Code:**
1. Aplicar o plano na operação diária e provar item a item aqui.
2. Registrar a leitura de métricas de cada lote antes do lote seguinte.
3. Item que depender de decisão do Matheus: `bloqueado` nomeando a decisão.

**Critérios de aceite:**
- [ ] Plano aplicado com prova por item
- [x] Leitura de métricas registrada por lote
- [x] Status desta entrada atualizado aqui, com commit


### 2026-12-29 — Escada de internacionalização: legenda, dublagem, conta separada

- **Origem:** verificação pedida pelo Matheus e aprovação dele em 29/12/2026.
- **Prioridade:** alta
- **Status:** executar

`INTERNACIONAL.md` atualizado com a escada: 1) legenda + metadados traduzidos
para testar demanda; 2) áudio dublado para converter; 3) canal/conta separada
só com mercado provado. Espanhol e inglês escolhidos por dado do Analytics,
não por chute. Cota prioriza tema global monetizável com retenção provada;
`sem_receita` por último.

**Ordem para o Claude Code:**
1. Ler o Analytics por país/idioma e registrar aqui o sinal de cada idioma.
2. Subir a dublagem (espanhol/inglês) nos vídeos monetizáveis de tema global
   com retenção provada, com voz fixa licenciada por idioma.
3. Medir tempo de exibição e retenção por idioma e relatar aqui.

**Critérios de aceite:**
- [ ] Sinal de idioma registrado com dado
- [ ] Dublagem aplicada nos vídeos prioritários, com prova
- [ ] Métrica por idioma registrada aqui
- [ ] Status desta entrada atualizado aqui, com commit


### 2026-12-29 — O que diferencia quem bate milhões (MILHOES.md)

- **Origem:** verificação pedida pelo Matheus e aprovação dele em 29/12/2026.
- **Prioridade:** máxima
- **Status:** feito em parte; reembalagem bloqueada
- **Revisão de 29/12/2026 (Claude Code):** embalagem antes do roteiro, prova de demanda e 4 formatos com cor viraram trava. A própria trava reprova o tema do ChatGPT por falta de demanda. **Falta o Matheus dizer** se posso trocar título e capa dos vídeos no ar. Detalhe em `docs/auditoria-2026-12-29.md`. Status anterior: `executar`.

Criado `MILHOES.md` na raiz, referenciado no `CLAUDE.md`: demanda provada
(outlier), embalagem antes do roteiro, gancho que confirma a promessa,
formatos fixos reconhecíveis, satisfação, reembalagem do catálogo e leitura
de outlier.

**Ordem para o Claude Code:**
1. Aplicar na fila e na pipeline: pauta com evidência de demanda, embalagem
   decidida antes do roteiro, formato da casa nomeado por peça.
2. Reembalar vídeos do catálogo com embalagem fraca, com antes/depois.
3. Registrar leitura de outlier de qualquer vídeo 3x acima da média.
4. Provar item a item aqui; decisão do Matheus vira `bloqueado` nomeado.

**Critérios de aceite:**
- [ ] Pipeline com embalagem antes do roteiro, provado
- [ ] Formatos da casa definidos e usados, com prova
- [ ] Reembalagem do catálogo registrada com métrica
- [x] Status desta entrada atualizado aqui, com commit


### 2026-12-29 — Camadas do salto visual no VISUAL.md

- **Origem:** aprovação do Matheus em 29/12/2026.
- **Prioridade:** alta
- **Status:** feito em parte (29/12/2026)
- **Revisão de 29/12/2026 (Claude Code):** feitos: cor por formato, número que conta, corte na palavra, zoom na prova, silêncio antes do número, primeiro quadro com o assunto. Não feitos: parallax em camadas, cena que se transforma na outra e vídeo de IA. Detalhe em `docs/auditoria-2026-12-29.md`. Status anterior: `executar`.

`VISUAL.md` acrescido das camadas: profundidade/parallax e câmera, cor com
assinatura por formato, tipografia animada, transição com significado,
desenho de som, vídeo de IA com trava, rosto/expressão e primeiro frame como
capa. Aplicar junto do vídeo de prova já ordenado e provar aqui.


### 2026-12-29 — Estudo aprofundado de melhorias (ESTUDO_MELHORIAS.md)

- **Origem:** ordem do Matheus em 29/12/2026 — estudo aprofundado incluindo o
  máximo de melhoria de uma só vez, junto do que já foi achado.
- **Prioridade:** máxima
- **Status:** feito em parte (29/12/2026)
- **Revisão de 29/12/2026 (Claude Code):** etapas 1 e 2 implantadas com trava e vídeo de prova; etapa 3 só na música e nos efeitos, porque o Matheus aprovou a voz como está; etapa 4 no sistema, com o logo à espera da escolha dele; etapa 5 na leitura. Detalhe em `docs/auditoria-2026-12-29.md`. Status anterior: `executar`.

Criado `ESTUDO_MELHORIAS.md` na raiz, referenciado no `CLAUDE.md`: plano
mestre de pauta/embalagem, roteiro, imagem/animação, áudio, edição,
publicação/leitura e trava de monetização, com ordem de implantação em 5
etapas.

**Ordem para o Claude Code:**
1. Implantar na ordem do estudo, provando cada etapa aqui antes de escalar.
2. Vídeo de prova por etapa para o Matheus julgar.
3. Item que depender de decisão do Matheus: `bloqueado` nomeando a decisão.

**Critérios de aceite:**
- [ ] Etapas implantadas com prova por etapa
- [x] Vídeos de prova entregues para julgamento
- [x] Status desta entrada atualizado aqui, com commit


### 2026-12-29 — Nunca estático (NUNCA_ESTATICO.md)

- **Origem:** leitura do Matheus verificada fora e aprovação dele em
  29/12/2026.
- **Prioridade:** máxima
- **Status:** feito em parte; teste de estilo depende de publicar
- **Revisão de 29/12/2026 (Claude Code):** vídeo de prova sem trecho parado por mais de 2,5 s, conferido pela trava `estatico`. O teste com dois estilos só mede retenção com as duas versões no ar. Detalhe em `docs/auditoria-2026-12-29.md`. Status anterior: `executar`.

Criado `NUNCA_ESTATICO.md` na raiz, referenciado no `CLAUDE.md`: nenhuma cena
parada, quatro famílias de movimento, mapa por tema do leque, travas de
qualidade e teste de estilo com o mesmo roteiro.

**Ordem para o Claude Code:**
1. Aplicar na pipeline e provar com vídeo de prova para o Matheus julgar.
2. Rodar o teste de estilo (mesmo roteiro, dois estilos) e registrar o dado.
3. Provar item a item aqui; decisão do Matheus vira `bloqueado` nomeado.

**Critérios de aceite:**
- [x] Vídeo de prova nunca estático, entregue para julgamento
- [ ] Teste de estilo registrado com métrica
- [x] Status desta entrada atualizado aqui, com commit


### 2026-12-29 — Faltas e correções (FALTAS_E_CORRECOES.md)

- **Origem:** pesquisa completa pedida pelo Matheus e aprovação dele em
  29/12/2026.
- **Prioridade:** máxima
- **Status:** feito em parte (29/12/2026)
- **Revisão de 29/12/2026 (Claude Code):** das 12 faltas, 6 prontas (2, 3, 7, 9 no sistema, 11 e 12), 5 parciais (1, 4, 5, 8 e 10) e 1 não feita (6, interação). Detalhe em `docs/auditoria-2026-12-29.md`. Status anterior: `executar`.

Criado `FALTAS_E_CORRECOES.md` na raiz, referenciado no `CLAUDE.md`: 12 faltas
comparadas aos vídeos de IA mais estourados, cada uma com a correção.

**Ordem para o Claude Code:**
1. Corrigir falta por falta, provando cada uma aqui com vídeo de prova ou
   métrica antes de escalar.
2. Item que depender de decisão do Matheus: `bloqueado` nomeando a decisão.

**Critérios de aceite:**
- [ ] 12 correções provadas item a item
- [x] Status desta entrada atualizado aqui, com commit

---

### 2026-12-29 — Auditoria de furos, avisos fora do vídeo e tudo centralizado

- **Origem:** dois pedidos do Matheus no chat, na noite de 29/12/2026: "Verifique as frases avisando que em ingles não faz sentido [...]
  trabalhar sempre centralizado ao meio, frase, escrita, imagem" e "Faça uma auditoria completa procurando furo com base nos ensinos de hoje".
- **Prioridade:** máxima
- **Status:** feito em parte (29/12/2026)
- **O que foi feito (Claude Code):** 15 furos provados e fechados, com teste que tenta burlar cada trava. O principal: o publicador agora recusa peça sem o selo
  das travas ou mudada depois da aprovação. Aviso de bastidor saiu da imagem e da fala; selo, listas, barras e capa ficam no meio.
  Tabela completa e os 5 furos que continuam abertos: `docs/auditoria-2026-12-29.md`.
- **Aviso ao Mestre:** texto novo que peça "tradução nossa", "imagem ilustrativa" ou aviso parecido na tela contraria este pedido. O lugar é a descrição.
- **Depende do Matheus:** escolher o logo; dizer se as peças no ar com "tradução nossa" gravado são refeitas; decidir sobre o tema do ChatGPT, que não prova demanda.

---

### 2026-12-30 — Produto do Matheus só em Short financeiro, com comentário fixado

- **Origem:** três pedidos do Matheus no chat, em 30/12/2026 (as palavras dele estão no `PEDIDOS_E_ERROS.md`).
- **Prioridade:** alta
- **Status:** feito em parte (30/12/2026)
- **O que foi feito (Claude Code):** trava `produto` (tela dividida e produto só em Short, só com tema financeiro, nunca em vídeo longo); o produto é só visual,
  sem fala, com a tela dividida desde o primeiro segundo; o anúncio e a descrição mostram que o link está no perfil; todo Short com a propaganda recebe o comentário
  automático com o link (se estava agendado, a rotina diária comenta quando ele entra no ar) e a pendência de fixar, porque a API do YouTube não fixa comentário.
  Regra escrita no `CLAUDE.md`. Vale só para o Império em Jogo.
- **Aviso ao Mestre:** pauta de vídeo longo não leva o produto. Pauta de Short só leva quando o assunto é dinheiro do dia a dia (Pix, cartão, juros, gastos).
- **Formato aprovado pelo Matheus em 30/12/2026 ("Aprovado", versão 3 do Short de teste)** e levado ao sistema: `src/anuncio.py`, `python main.py produto`.
  O Short de teste não foi publicado: a fala é a mesma do Short do Pix que já está no ar.
- **Link no perfil:** colocado em 30/12/2026, com o sim do Matheus, e conferido na página pública do canal. O YouTube mostra o endereço (cakto-rho.vercel.app), não o título.
  A partir de agora todo Short financeiro sai dividido.
- **Depende do Matheus:** fazer a compra de teste.

---

### 2026-12-30 — Comentário do canal em todo Short

- **Origem:** pedido do Matheus no chat: "Fixe o comentário em todo shorts que postar, postou, cria comentario".
- **Prioridade:** alta
- **Status:** feito em parte (30/12/2026)
- **O que foi feito (Claude Code):** todo Short leva uma pergunta própria no roteiro (`comentario`), cobrada por trava, e o canal a escreve assim que ele entra no ar
  (`python main.py comentar --ate HORAS`). O Short da planilha continua com o comentário do link.
- **Aviso ao Mestre:** pauta de Short pode vir com a pergunta que o público teria vontade de responder.
- **Fixar:** a API do YouTube não fixa; é na tela, pelo Chrome do Matheus, liberado por ele para isso. Os 7 Shorts no ar em 30/12/2026 estão fixados.
- **Falta:** fixar os 2 de 31/12 (sorvete, 8h, e Steam, 9h30) depois que entrarem no ar. **Atualização de 30/12/2026, 18h40:** os 2 perderam a hora marcada por ordem do Matheus e estão pendentes de postagem; comentar e fixar quando ele mandar postar. Os 2 da tarde de 30/12 (Ronaldinho e ChatGPT no PC) já estão fixados.

---

### 2026-12-30 — Radar Instagram (leque amplo): Pix de R$ 7 mil, Réveillon de R$ 17 milhões e a IA brasileira que era merge

- **Origem:** Radar Instagram recorrente autorizado pelo Matheus em 26/12/2026, executado pelo Mestre em 30/12/2026, sob o leque amplo (`TEMAS_AMPLOS.md`, decisão de 29/12/2026). Busca social do Instagram por reels de vídeo em português desde 26/12/2026, ordenada por engajamento, em frentes diversas (figuras públicas/futebol/famosos; IA/negócios/Brasil; entretenimento/streamer/jogos; dinheiro/Pix), com conferência web pontual para separar fato de afirmação de reel. Comparado com as entradas anteriores: não duplica o radar de 29/12/2026 (último craque, salário, Golf, lenda), nem os de 26–28/12/2026; o item de IA abaixo atualiza o Soberano 2 do radar de 27/12/2026 com um caso diferente, sem repetir aquele título.
- **Prioridade:** alta (pauta de dinheiro com data marcada em janeiro/março de 2027, fenômeno de Réveillon acontecendo agora e fact-check de IA com documento público; tudo tema que paga, dentro da proporção de GTA aprovada)
- **Status:** executar (Shorts feitos; longos esperam ordem do Matheus). **30/12/2026:** o Short 1 está pronto em `roteiros/20261230-1000/`, com a planilha embaixo, e espera o Matheus assistir. Não foi publicado.
  **Atualização de 30/12/2026:** o Matheus mandou postar. Os 4 Shorts deste radar estão no ar ou agendados: https://youtu.be/BjDQaTDUMRQ, https://youtu.be/fr1-kMnANCg, https://youtu.be/8HAfE6EvMCY e https://youtu.be/HS9q7fC1rD8 (`roteiros/20261230-1000` a `-1103`).
  O publicador agora aceita Short sem longo, com o mesmo selo. Correção ao radar: o Supremo adiou a cobrança dos impostos novos, então nenhum Short diz que ela começa em janeiro. **Falta:** os 3 longos, por ordem dele ("video longo aguarde minha ordem para criar").
  Conferido no texto da Resolução BCB nº 639: vale para todo dinheiro recebido à noite, no fim de semana e no feriado, não só Pix; o saldo anterior fica de fora; empresa tem teto de R$ 30 mil.
  Falta: o longo dos boatos do Pix (sem o produto), os outros Shorts e as pautas do Réveillon e da IA brasileira. O publicador só aceita peça com longo e 3 Shorts.

**Lei aplicada:** `MONETIZACAO.md` prevalece sobre o leque. Reel é sinal de pauta e formato, nunca fonte. Nada de reutilizar reel, show, transmissão esportiva ou música de terceiro como base; nada de molde genérico repetido; roteiro e visual originais, fontes verificadas na tela, imagem real do assunto desde a primeira cena dentro dos direitos de cada material, IA realista declarada, sem persona especialista em tema sensível e gate GTA/Rockstar quando aplicável. Pessoa só sobre fato público verificável: sem acusação sem documento, sem vida privada, sem humilhação. Na dúvida entre viralizar e monetizar, monetizar ganha.

**O que está estourando (padrões observados, com exemplos):**

1. **Medo com número vira fact-check em três camadas — o Pix de 2027** — @bolsodobeto, 27/12/2026, 48 mil curtidas e 2,5 mil comentários, com animação de "3 portas" (Pix, conta, dinheiro vivo) afirmando que lojas vão recusar Pix a partir de janeiro de 2027 (https://www.instagram.com/reel/DhdlXVLsyv_/); @informese.comigo, 29/12/2026, 4,7 mil curtidas, com o texto "PIX NÃO VAI SER..." (https://www.instagram.com/reel/Dhh94JPvYXx/); @eusouramses, 30/12/2026, sobre "Pix só R$ 7 mil à noite" (https://www.instagram.com/reel/DhkSA6thdtm/). São três coisas misturadas num medo só, e é aí que está a pauta nossa. Fato conferido fora do reel: (a) não existe imposto sobre o uso do Pix — Receita Federal e Ministério da Fazenda desmentiram; CBS/IBS incidem sobre a venda, igual no Pix, cartão ou dinheiro, e o split payment da Lei Complementar nº 214/2025 muda a forma de recolher, sem criar tributo novo (https://controlevarejo.com.br/blog/comerciantes-recusar-pix-2027-split-payment-receita); (b) a regra real com data é a Resolução BCB nº 639, de 18/12/2026: a partir de 01/03/2027, pessoa física (incluindo empresário individual) só pode usar até R$ 7 mil acumulados do dinheiro **recebido** à noite (20h–6h), no fim de semana ou feriado antes do próximo dia útil, e empresa não autorizada pelo BC até R$ 30 mil; saldo que já estava na conta fica livre, o excedente não é confiscado e bancos avisam entre janeiro e fevereiro de 2027 (https://gazetamercantil.com/banco-central-limite-movimentacao-dinheiro-noite-2027). Ângulo nosso: separar na tela, com documento, "boato", "projeto/cronograma" e "regra com data", com simulação própria (recebeu R$ 12 mil no sábado: quanto usa, quanto espera) — sem orientação financeira pessoal e sem promessa de ganho. **Verificação obrigatória antes do roteiro:** texto integral da Resolução BCB nº 639 no Banco Central/DOU, nota oficial da Receita/Fazenda sobre o boato e cronograma do split payment na fonte oficial; divergência entre fontes sobre horário de liberação entra como divergência, não como certeza. Short financeiro derivado desta pauta é o único formato que pode levar o produto do Matheus, pela regra registrada em 30/12/2026; vídeo longo não leva.
2. **Famoso convidado é a mídia do evento — a economia do Réveillon** — @hugogloss, 29/12/2026, 210 mil curtidas e 4,3 mil comentários (https://www.instagram.com/reel/Dhh8TO8iN1h/); @leodias, 27/12/2026, 110 mil curtidas e 1,8 mil comentários (https://www.instagram.com/reel/DheZ9tijLa9/); @metropolesvida_estilo, 29/12/2026, 22 mil curtidas, com Virginia Fonseca como "DJ Vi Fonseca" ao lado de Pedro Sampaio (https://www.instagram.com/reel/DhiEwCRsM9A/). Fato conferido: Virginia subiu ao palco de Pedro Sampaio no Réveillon Mil Sorrisos, em Japaratinga (AL), na madrugada de 29/12/2026, resgatando a fase de DJ de 2017 (https://ofuxico.com.br/noticias/virginia-fonseca-surpreende-ao-surgir-no-palco-de-pedro-sampaio/); a organização declarou à CARAS previsão de faturamento de R$ 17 milhões nos cinco dias, depois revisada para R$ 20 milhões, com convite a influenciadores feito por agência de marketing de influência (https://caras.com.br/fim-de-ano/reveillon-no-litoral-de-alagoas-confirma-convite-a-virginia-fonseca-e-detalha-operacao-de-r-17-milhoes.phtml). A pauta monetizável não é o beijo, a mansão nem a fofoca: é a conta do negócio — por que um Réveillon paga/convida famoso que não canta no line-up, quanto custa entrar (pacote, diária, ingresso por noite com fonte e data) e o que o famoso entrega em mídia que o show sozinho não entrega. **Verificação obrigatória e trava:** números só com fonte nomeada na tela (declaração da organização é declaração de interessado, não auditoria); nada de vida privada/relacionamento como pauta, nada de imagem de show ou reel de terceiro como base, foto da pessoa com direito registrado.
3. **"IA brasileira" precisa de recibo — o caso Rio 3.5 Open volta como critério** — @odanilogato, 29/12/2026, 4,7 mil curtidas e 460 comentários, recontando a polêmica do Rio 3.5 Open 397B como um dos virais de 2026 (https://www.instagram.com/reel/DhiFFHYB2id/); @jana_nastari, 29/12/2026, 85 mil curtidas e 3,2 mil comentários, sobre a agenda brasileira de IA e IA em português (https://www.instagram.com/reel/DhiRksXJ17u/). Fato conferido: em junho de 2026 a IplanRio apresentou o Rio 3.5 Open 397B; a Nex-AGI publicou análise de pesos indicando merge aproximado de 0,6 × Nex-N2-Pro + 0,4 × Qwen3.5, e a IplanRio atualizou o card admitindo a base em merge e alegando erro de publicação da versão intermediária, sem a etapa de destilação prometida (https://canaltech.com.br/inteligencia-artificial/ia-da-prefeitura-do-rio-vira-alvo-de-polemica-e-acusacao-de-plagio/ e https://rapaduratech.com.br/rio-3-5-open-merge-prefeitura). Isto não repete o Soberano 2 (radar de 27/12/2026): é o critério que faltava para julgar qualquer "IA soberana" — o que foi treinado, o que foi merge/fine-tune de modelo aberto, qual licença, quem auditou e onde está o benchmark independente. Ângulo nosso: placar de recibos aplicado ao Rio 3.5 e, com o mesmo critério, às promessas atuais de IA em português, sem acusar ninguém além do que o documento público sustenta e com a resposta da IplanRio na tela. **Verificação obrigatória:** card e histórico no Hugging Face, publicação da Nex-AGI, nota oficial da IplanRio e licenças dos modelos-base; merge de modelo aberto não é, por si, ilegal — o problema a explicar é atribuição e promessa, não inventar "plágio" como veredito nosso.

**Excluído de propósito (não entra, mesmo viral):** Neymar em momento banal/privado como pauta (barbeiro, 210 mil curtidas em @cazetv, 29/12/2026, https://www.instagram.com/reel/DhiFMzkEcWR/; renovação de CNH no Poupa Tempo, 99 mil curtidas em @tntsportsbr, 29/12/2026, https://www.instagram.com/reel/Dhi_kaChRiu/) — é sinal de que famoso comum rende, não fato com ângulo nosso; relacionamento e vida privada de Virginia/César Ramos e alagamento de mansão como fofoca; gameplay de GTA VI sem fonte oficial, mod ou imagem gerada apresentada como jogo real (sinal de boato para fact-check futuro, sempre `sem_receita` sob o gate GTA/Rockstar, nunca base monetizável); e qualquer número de faturamento, imposto ou benchmark vindo só de reel sem documento.

**Títulos candidatos — vídeo longo, para o a03 estrategista pontuar:**
1. "Pix taxado, Pix proibido à noite e R$ 7 mil: o que é boato e o que já é regra" (fact-check em três camadas, documento na tela)
2. "Um Réveillon de R$ 17 milhões: por que o famoso convidado vale mais que o show" (economia do evento, sem fofoca)
3. "A IA brasileira que era 60% de outra IA: o recibo que toda 'IA soberana' deve mostrar" (critério com documento, resposta oficial na tela)

**Títulos/ganchos candidatos — Shorts originais, derivados da nossa análise:**
1. "Recebeu R$ 12 mil no sábado? A partir de março, R$ 5 mil esperam" (simulação própria; Short financeiro, único que pode levar o produto)
2. "Recusar Pix não escapa do imposto. A conta é sobre a venda"
3. "Famoso convidado não é enfeite: é a mídia do Réveillon"
4. "Merge não é treino: três perguntas para qualquer IA 'feita no Brasil'"

**Melhorias de forma espelhadas (sem copiar material de ninguém):**
- Medo viral se responde com mapa de três camadas na tela — boato, cronograma e regra com data — cada camada com sua fonte e seu selo de verificação.
- Número declarado por interessado (faturamento de evento, benchmark de quem constrói) entra rotulado como declaração, nunca como medição neutra.
- Famoso só entra pelo negócio público que ele move (evento, preço, mídia), nunca pela vida privada; capa com a pessoa real e direito registrado, no máximo 3–4 palavras (`THUMBNAIL.md`).
- Toda pauta de IA brasileira passa pelo placar de recibos: base, licença, treino x merge, auditoria e benchmark independente.

**Critérios de aceite:**
- [ ] a03 pontua os títulos acima dentro do leque amplo e da cadência aprovada, sem furar a proporção de GTA
- [ ] a04 confere cada fato em fonte primária/jornalismo confiável (Resolução BCB nº 639, nota da Receita/Fazenda, declaração da organização do Réveillon, card/notas oficiais do Rio 3.5) e registra a fonte por número antes do roteiro
- [ ] Nenhuma peça usa reel, show, transmissão esportiva ou música de terceiro como base; imagem real do assunto com direito registrado, IA realista declarada
- [ ] Nenhum título promete o que o vídeo não entrega; número sem documento fica fora do título e da capa, e vida privada de famoso fica fora da pauta
- [ ] Produto do Matheus só em Short financeiro derivado do item 1, pela regra de 30/12/2026; vídeo longo sem produto
- [ ] Status desta entrada atualizado aqui, com commit e prova do que foi produzido ou bloqueado


### 2026-12-30 — Correção de pauta: mistério, curiosidade, novidade

- **Origem:** correção do Matheus em 30/12/2026 — temas sem nexo, pequenos,
  perguntas bobas; público quer misterioso, curiosidade, novidade mesmo.
- **Prioridade:** máxima
- **Status:** feito (30/12/2026)

Criado `PAUTA_DESEJO.md` na raiz, referenciado no `CLAUDE.md`: pauta passa na
porta da segurança e na porta do desejo; teste do dedo de dois segundos;
utilidade pública só disfarçada de curiosidade.

**Ordem para o Claude Code:** aplicar o filtro na fila atual — pauta que não
passa no teste do dedo sai da frente ou é refeita como mistério/curiosidade;
provar aqui a fila revisada.

**Resposta do Claude Code (30/12/2026):** aprovado pelo Matheus ("Pode aplicar"). O filtro virou trava (`src/desejo.py`): cada peça declara o motivo de alguém parar o dedo, e salário mínimo, feriado, prazo e imposto só passam virados em número absurdo. O a03 também barra essas manchetes (`ideias.barrar`). Fila revisada em `FILA_DESEJO.md`. Os 4 Shorts já agendados ficaram.


### 2026-12-30 — Estudo top 50 registrado

- **Origem:** pedido do Matheus em 30/12/2026, após correção de pauta.
- **Prioridade:** máxima
- **Status:** feito (30/12/2026), fila aguardando o sim do Matheus

Criado `ESTUDO_TOP50.md` na raiz, referenciado no `CLAUDE.md`: zero dos 50
estourados é utilidade pública; padrões com contagem (drama animado 11,
corpo/objeto em 3D 10, mistério sem solução 7, história real absurda 7,
perigo/porta selada 5, "e se" 3).

**Ordem para o Claude Code:** montar a próxima fila a partir dos padrões do
estudo, priorizando corpo/objeto comum em 3D e mistério documentado, com
fonte na tela e sem material de terceiro; provar aqui a fila nova.

**Resposta do Claude Code (30/12/2026):** 15 Shorts de 1 a 5/01 em `FILA_DESEJO.md` (`fila_shorts.yaml`): 5 mistérios, 3 segredos de objeto comum, 3 números absurdos, 2 histórias, 1 perigo e 1 "e se", cada um com duas fontes e o público lido na API do YouTube. No máximo 1 de dinheiro por dia. Dois formatos novos: "Sem resposta" e "Tem um motivo". Corpo humano em 3D fica para depois, como o Matheus aprovou. "100 mil km de vasos" ficou fora: o número é contestado e não achei fonte aberta que feche a faixa certa.


### 2026-12-30 — Auditoria de intro e 3D registrada

- **Origem:** pedido do Matheus em 30/12/2026 — a intro é onde prende.
- **Prioridade:** máxima
- **Status:** feito em parte (30/12/2026)

Criado `INTRO_3D.md` na raiz, referenciado no `CLAUDE.md`: checklists
mensuráveis de intro curto/longo e de 3D, erros fatais proibidos, metas de
retenção (70% aos 3s; 65% aos 0:30).

**Ordem para o Claude Code:** aplicar os checklists como gate de publicação,
registrar retenção 3s/0:30 por peça e provar aqui com vídeo de prova da nova
abertura antes de escalar lote.

**Resposta do Claude Code (30/12/2026):**
- **Trava `intro` (Short):** primeira palavra até 0,5 s, promessa até 3,2 s, virada logo depois, primeiro corte até 3,6 s, primeiro segundo em movimento medido no arquivo pronto, 1 a 6 palavras grandes na tela e nada de abrir com página de texto, "você sabia" ou fonte.
- **3D próprio:** `src/cena3d.py` e `assets/tres/`, com três luzes, foco, sombra macia e borrão de movimento (8 passadas por quadro, técnica vista na sessão do TikTok). Usei three.js no navegador que o projeto já tem, em vez de Blender: não pede programa novo e um plano de 3 s sai em 3 a 6 s. Se o Matheus preferir Blender, o tipo `3d` do roteiro continua igual.
- **Medida:** `python main.py registro` grava "Ficou" e "Na abertura" (3 s no Short, 30 s no longo) por peça, com as metas de 70% e 65%.
- **Vídeo de prova:** "Por que a janela do avião tem um furo?", `output/20261230-1200`, 24 s: promessa em 1,8 s, primeiro corte em 2,0 s, virada em 5,0 s. Passou em todas as travas. Não foi postado.
- **Falta:** a retenção real da nova abertura, que só existe depois de postar; no longo, só valem o primeiro quadro, o movimento, o motivo do tema e o cartão aos 45 s: a promessa até 15 s ainda não tem trava; biblioteca 3D com um objeto só (janela de avião).
- **Atualização (30/12/2026, mais tarde):** o Matheus disse "Pode produzir" e os 3 Shorts de 1º de janeiro estão prontos, com o selo das travas e sem postar: furo na janela do avião, 21 OVNIs perseguidos por caças do Brasil e 1 milhão contra 1 bilhão (este com a planilha embaixo). A biblioteca 3D passou a três objetos: `janela_aviao`, `caca_ovni` e `bilhao`. O dos OVNIs foi ao ar em 30/12/2026, às 18h20 (`pd6SOkw2mCs`), como 10º Short do dia: a visualização dele hoje não serve para julgar a abertura nova. **No mesmo dia o Matheus aprovou os três como base rígida** ("intro que da curiosidade ganha o usuario"): `PADRAO_SHORTS.md`, trava `padrao`. Muse: pauta nova de Short já vem com gancho de até 10 palavras que deixa pergunta, virada na frase seguinte e o objeto que dá para mostrar em 3D. **Sem agendamento (30/12/2026, ordem dele):** nada tem mais hora marcada, nem o sorvete e a Steam, que estavam para 31/12. O que está pronto fica `pendente postagem` em `FILA_DESEJO.md` até ele mandar.



### 2026-12-31 — Nicho de curiosidades

- **Origem:** decisão do Matheus em 31/12/2026 — vídeo do furo na janela do
  avião viralizou bem; manter curiosidades nos dois projetos.
- **Prioridade:** máxima
- **Status:** executar

Criado `CURIOSIDADES.md` na raiz, referenciado no `CLAUDE.md`: curiosidade
como formato/filtro principal sobre qualquer tema de público grande.

**Ordem para o Claude Code:** fila nova só de curiosidades nas famílias do
documento, lendo retenção do lote anterior antes do próximo; provar aqui.

**Resposta do Claude Code (31/12/2026):** o Matheus mandou "Refaz a fila porem sem criar nada por momento". Fila nova com 18 Shorts em `fila_shorts.yaml` e `FILA_DESEJO.md`, todos `proposta`: 12 de objeto ou corpo com segredo e 6 de outras famílias.
Público medido no YouTube em 31/12 para cada tema novo e duas fontes por item. Prova da casa até aqui: o furo da janela tinha 345 visualizações em 33 minutos, contra 19 do sorvete e 9 da Steam em tempo parecido. **Falta:** a retenção desse lote, que precisa de mais
horas no ar, e a ordem do Matheus para produzir. Voynich e Queimada Grande foram para a reserva porque o TikTok publicou os dois hoje.

### 2026-12-31 — Radar Instagram (curiosidades): água azul sem fundo, ornitorrinco selado e o jovem da chaminé

- **Origem:** Radar Instagram recorrente autorizado pelo Matheus em 26/12/2026, executado pelo Mestre em 31/12/2026, já sob o nicho de curiosidades (`CURIOSIDADES.md`, decisão de 31/12/2026), o leque amplo (`TEMAS_AMPLOS.md`) e a correção de pauta (`PAUTA_DESEJO.md`). Busca social do Instagram por reels de vídeo em português desde 24/12/2026, ordenada por engajamento, nas famílias objeto/corpo com segredo, mistério documentado, história real absurda, número absurdo, "e se" e lugar proibido, com conferência web pontual para separar fato de afirmação de reel. Comparado com o `MESTRE.md` e com a `FILA_DESEJO.md` atuais: nenhum dos três temas abaixo está registrado nem na fila (a ilha proibida da fila é a Queimada Grande, tema diferente); a busca de corpo humano só devolveu quiz e lista estática de fatos, sem sinal de desejo — nada disso entra.
- **Prioridade:** alta (dois sinais repetidos em contas diferentes na mesma semana e um 3D de animal com 84 mil curtidas; tudo tema que paga, fora da cota `sem_receita`)
- **Status:** pendente

**Lei aplicada:** `MONETIZACAO.md` prevalece sobre o nicho. Reel é sinal de pauta e formato, nunca fonte. Nada de reutilizar reel ou material de terceiro como base; nada de molde genérico repetido; roteiro e visual originais, fontes verificadas na tela, imagem real do assunto desde a primeira cena dentro dos direitos de cada material, IA realista declarada, sem persona especialista em tema sensível e gate GTA/Rockstar quando aplicável. Mistério bom tem documento e mesmo assim não tem resposta: boato como fato proibido, número sem documento fora do título. Na dúvida entre viralizar e monetizar, monetizar ganha.

**O que está estourando (padrões observados, com exemplos):**

1. **Água azul que ninguém mediu até o fim — dois lugares brasileiros na mesma semana** — @pyonglee, 25/12/2026, 53 mil curtidas e 560 comentários, sobre a Lagoa Misteriosa de Jardim (MS), perto do Abismo Anhumas, com som estranho relatado pelo dono (https://www.instagram.com/reel/DhY6CvnqRPi/); @pyonglee de novo, 28/12/2026, 12 mil curtidas, sobre o Lago Azul de Niquelândia (GO), com câmera descida duas vezes (https://www.instagram.com/reel/DhfzYKuhQ_y/); @rennersilvaoficial, 29/12/2026, mesmo Lago Azul chamado de "lago sem fundo" (https://www.instagram.com/reel/DhiYFg9C-1S/). O padrão é lugar proibido/mistério documentado com número absurdo pendente: a pergunta "qual é o fundo?" não tem resposta fechada, e é isso que segura. Conferência fora do reel: na Lagoa Misteriosa, expedição de 1992 desceu a 66–82 m sem achar o fundo e relatos falam em descidas rumo a 220 m, com visibilidade acima de 40 m; o som estranho é lenda local associada ao vento nas paredes da dolina, sem registro verificado do fenômeno (https://terraoff.com/casos/a-coluna-azul-que-desce-220-metros-sob-jardim-6b2ec91f89acb3c122a95774). No Lago Azul de Niquelândia, estimativas turísticas falam em mais de 300 m e há figura histórica de mergulho de 274 m em lista nacional de cavernas inundadas, com o fundo real ainda não resolvido (https://www.diverintercom.com/cave-dive-world-brazil). Ângulo nosso: um Short por lago, em corte 3D próprio descendo com a escala na tela (prédio conhecido ao lado), separando na tela "medido", "relatado" e "lenda" — nunca afirmar "sem fundo" nem profundidade exata sem documento. **Verificação obrigatória antes do roteiro:** material técnico da Lagoa Misteriosa/Grupo Bambuí e fonte primária da figura de 274 m do Lago Azul; divergência entre fontes entra como divergência, não como certeza; imagem real do lugar com direito registrado.
2. **Animal impossível em 3D — o ornitorrinco que sela a própria toca** — @agoraeuseicomo, 26/12/2026, 84 mil curtidas e 380 comentários, animação 3D em português do ornitorrinco cavando a toca e selando a entrada com tampões de terra (https://www.instagram.com/reel/DhbrRF0gYfV/). É o corpo/objeto com segredo do estudo top 50, com o animal fazendo a ação na tela em vez de foto com legenda. Conferência fora do reel: a fêmea cava toca de nidificação longa na margem e a fecha com tampões de terra, que servem contra predador/enchente e espremem a água da pelagem na passagem; o primeiro espécime levado à Inglaterra em 1799 foi tratado como embuste, com procura de costura no bico (https://pt.wikipedia.org/wiki/Ornitorrinco). Ângulo nosso: Short "o animal que os cientistas acharam que era costurado" abrindo no bico em 3D, virada para a toca selada em corte; longo só se o Short provar retenção. **Verificação obrigatória:** fonte científica/museu para tampões, comprimento da toca e episódio de 1799 antes de qualquer número no título; nada de copiar a animação do reel, 3D próprio pela biblioteca da casa.
3. **História real absurda com documento — o jovem achado dentro da chaminé** — @jumcassini, 28/12/2026, 21 mil curtidas e 83 comentários, caso Joshua Maddux (https://www.instagram.com/reel/DhfqABvqyn-/). Conferência fora do reel: desapareceu aos 18 anos em maio de 2008 em Woodland Park (Colorado) e foi achado em agosto de 2015 dentro da chaminé de pedra de uma cabana abandonada a poucas centenas de metros de casa, durante a demolição; o legista do condado concluiu morte acidental por causa desconhecida, sem sinais de trauma, e o dono da cabana contestou a rota por causa de uma grade no topo da chaminé (https://allthatsinteresting.com/joshua-maddux). O desejo está na pergunta que o documento não fecha: como ele entrou ali? Ângulo nosso: mistério documentado com as duas versões na tela (conclusão oficial × contestação do dono), diagrama 3D próprio da chaminé, sem imagem gráfica, sem teoria nossa como fato e sem acusar ninguém. **Verificação obrigatória e trava:** jornalismo da época com a fala do legista e do dono (Denver Post/Gazette) antes do roteiro; tom respeitoso com a família, nada de sensacionalismo com o corpo, e se a peça não passar no gate de monetização para tema de morte, fica fora — monetizar ganha.

**Excluído de propósito (não entra, mesmo viral):** chave de carro que é câmera espiã (@jornadatop, 29/12/2026, 7,7 mil curtidas e 800 comentários, https://www.instagram.com/reel/Dhhz26JO6uE/) — o desejo é real, mas a pauta empurra para produto de espionagem e medo sem fato verificável nosso; só volta se virar curiosidade de objeto comum com fonte e sem ensinar a espionar. Panetone pendurado de cabeça para baixo (@manualdomundo, 25/12/2026, 6,4 mil curtidas) é utilidade de cozinha sem mistério. Quiz e lista estática de "fatos do corpo" da segunda busca: molde genérico e estático, proibido pelo `NUNCA_ESTATICO.md`. Caso das Máscaras de Chumbo reapareceu em duas contas (@jon.planet, 26/12/2026; @fatoemcenadocs, 29/12/2026) com engajamento baixo: fica como reserva de mistério brasileiro documentado, sem entrar agora para não empilhar mistério sobre mistério na fila.

**Títulos candidatos — vídeo longo, para o a03 estrategista pontuar:**
1. "Dois lagos azuis no Brasil que ninguém mediu até o fim" (mistério documentado, escala 3D, medido × relatado × lenda na tela)
2. "O animal que os cientistas acharam que era costurado" (só se o Short do ornitorrinco provar retenção)
3. "Ele sumiu por 7 anos. Estava dentro da chaminé, a 400 metros de casa" (documento × contestação, sem teoria como fato)

**Títulos/ganchos candidatos — Shorts originais, derivados da nossa análise:**
1. "Desceram 220 metros neste lago e não acharam o fundo" (número só com documento confirmado; senão, "ninguém achou o fundo")
2. "A câmera desceu no lago azul e a linha arrebentou" (relato rotulado como relato, escala na tela)
3. "Ela sela a própria toca com tampões de terra" (ornitorrinco em corte 3D, frame 1 em movimento)
4. "Procuraram por 7 anos. Ele estava na chaminé da cabana ao lado" (sem imagem gráfica)

**Melhorias de forma espelhadas (sem copiar material de ninguém):**
- Lugar misterioso se mostra em corte com escala: o 3D desce junto com o número, e cada número carrega o selo "medido", "relatado" ou "lenda".
- Animal impossível abre na parte impossível do corpo em movimento, não em foto com legenda; a ação (selar a toca) é a prova visual.
- Mistério com morte só entra com documento e as duas versões na tela; a pergunta sem resposta é o gancho, nunca uma teoria nossa apresentada como fato.
- Sinal repetido em contas diferentes na mesma semana vale mais que um reel isolado grande: é demanda do tema, não da conta.

**Critérios de aceite:**
- [ ] a03 pontua os títulos acima dentro do nicho de curiosidades e da cadência aprovada, sem duplicar a `FILA_DESEJO.md` e sem furar a proporção de GTA
- [ ] a04 confere cada fato em fonte primária/jornalismo confiável (material técnico dos dois lagos, fonte científica do ornitorrinco, jornalismo da época do caso Maddux) e registra a fonte por número antes do roteiro
- [ ] Nenhuma peça usa reel ou material de terceiro como base; imagem real do assunto com direito registrado, 3D próprio, IA realista declarada
- [ ] Nenhum título promete o que o vídeo não entrega; "sem fundo", profundidade exata e teoria do caso Maddux só entram rotulados pelo que a fonte sustenta
- [ ] Intro pelo `INTRO_3D.md`/`PADRAO_SHORTS.md`: frame 1 em movimento, gancho de até 10 palavras que deixa pergunta, virada na frase seguinte
- [ ] Status desta entrada atualizado aqui, com commit e prova do que foi produzido ou bloqueado

**Resposta do Claude Code (31/12/2026):** os três temas abrem a fila de Shorts, na ordem do radar, como `proposta`; nada produzido, por ordem do Matheus. Maior vídeo em português no YouTube desde junho/2025: Lagoa Misteriosa 14,4 milhões, caso da chaminé 189 mil, ornitorrinco 68 mil.

**Atualização do Claude Code (31/12/2026):** por ordem do Matheus, o lago (`20261231-1300`) e o ornitorrinco (`20261231-1301`) foram produzidos no `PADRAO_SHORTS.md` e estão pendentes de postagem, junto com o furo do cabo da panela (`20261231-1302`, que não é do radar). **No ar em 01/01/2027, por ordem dele:** `clMQfXtBL84`, `9_R0gvQar4o` e `JraYHlaI0fA`. Ficaram de fora do roteiro, por falta de fonte lida: o som estranho, o lugar da lagoa no ranking de profundidade, o Lago Azul de Niquelândia e a tesoura do ornitorrinco. A chaminé continua `proposta`.
**Atualização do Claude Code (01/01/2027):** por ordem do Matheus ("Pode produzir"), o da chaminé (`20270101-1300`) foi produzido e está pendente de postagem. Entrou o que a CBS e a UPI publicaram, com o laudo de acidente; "a 400 metros de casa" ficou fora, porque a fonte diz menos de uma milha. Sem corpo, sem nome na voz, sem teoria nossa. **No ar em 02/01/2027, por ordem dele:** `AEVDoVqLCfk`.
O Lago Azul de Niquelândia ficou fora até ter fonte. O da chaminé leva aviso: morte real, com família viva, sem corpo nem teoria. Os longos esperam ordem dele.

---

### 2027-01-01 — Radar Instagram (curiosidades): o bicho azul que não é um só e a vila no fundo do lago de Brasília

- **Origem:** Radar Instagram recorrente autorizado pelo Matheus em 26/12/2026, executado pelo Mestre em 01/01/2027, sob o nicho de curiosidades (`CURIOSIDADES.md`, decisão de 31/12/2026), o leque amplo (`TEMAS_AMPLOS.md`) e a correção de pauta (`PAUTA_DESEJO.md`). Busca social do Instagram por reels de vídeo em português desde 28/12/2026, ordenada por engajamento, nas famílias objeto/corpo com segredo, mistério documentado, história real absurda, número absurdo, "e se" e lugar proibido, com conferência web pontual para separar fato de afirmação de reel. Comparado com o `MESTRE.md` e com a `FILA_DESEJO.md` atuais: nenhum dos dois temas abaixo está registrado nem na fila; lago sem fundo, ornitorrinco, chaminé, Voynich e Queimada Grande reapareceram na busca e foram descartados por duplicação.
- **Prioridade:** alta para a caravela (janela de verão, praia cheia agora); média para a Vila Amaury (evergreen, pode esperar a fila). Fila atual já tem propostas até 06/01 e 3 peças pendentes de postagem: nada aqui fura a fila sem o a03 pontuar e sem ler a retenção do lote anterior — caravela só entra trocando com proposta mais fraca, não empilhando.
- **Status:** pendente
- **Resposta do Claude Code (01/01/2027):** com o sim do Matheus, a caravela entrou na fila do dia 2 como `proposta`, no lugar da janela redonda do avião, que foi para as reservas por ser parecida com a que já saiu. Números lidos na NOAA. Maior vídeo em português desde junho/2025: 856 mil. A Vila Amaury ainda não entrou na fila.
- **Atualização do Claude Code (01/01/2027):** por ordem do Matheus ("Pode produzir"), a caravela (`20270101-1302`) foi produzida e está pendente de postagem, com foto real de Cumbuco, no Ceará (CC BY 2.5). O socorro da queimadura ficou fora, porque as fontes divergem: o vídeo só diz para não tocar e chamar o guarda-vidas.
- **Resposta do Claude Code (01/01/2027, auditoria):** o Matheus pediu "uma auditoria do zero a 100". Os 6 Shorts pendentes, entre eles a caravela e a chaminé deste radar e do anterior, foram refeitos em roteiro, 3D, páginas, som e legenda, e seguem pendentes de postagem. Fila revista: bueiro, F e J, lagosta, Terra, bolso, pia e túnel ganharam gancho ou virada novos, e a Vila Amaury é a primeira reserva para a próxima vaga de história (público medido: 30.337). Erros novos e travas em `PEDIDOS_E_ERROS.md`, E36 a E42. **Falta:** a Vila Amaury e os longos, que esperam ordem.
- **Atualização do Claude Code (02/01/2027):** por ordem do Matheus ("Pode postar"), a caravela está no ar: `45AYX9XJCxk`. A Vila Amaury continua só na reserva.

**Lei aplicada:** `MONETIZACAO.md` prevalece sobre o nicho. Reel é sinal de pauta e formato, nunca fonte. Nada de reutilizar reel ou material de terceiro como base; nada de molde genérico repetido; roteiro e visual originais, fontes verificadas na tela, imagem real do assunto desde a primeira cena dentro dos direitos de cada material, IA realista declarada, sem persona especialista em tema sensível e gate GTA/Rockstar quando aplicável. Na dúvida entre viralizar e monetizar, monetizar ganha.

**O que está estourando (padrões observados, com exemplos):**

1. **Perigo de verão com segredo de corpo — o bicho azul da praia não é um bicho só** — @tvguararapesoficial, 28/12/2026, 17.069 curtidas e 202 comentários, caravelas-portuguesas registradas na água e na areia em Candeias (Jaboatão dos Guararapes) e Itapuama (Cabo de Santo Agostinho), com recomendação de não tocar e lavar só com água do mar (https://www.instagram.com/reel/DhgsJ8pg9D-/). Conferência fora do reel: em Aracaju, o Corpo de Bombeiros registrou mais de 100 atendimentos por queimaduras de caravela só no feriado de Natal, 25/12/2026 (https://www.encontraaracaju.com.br/sobre/mais-de-100-pessoas-sao-atendidas-por-queimaduras-de-caravelas-em-aracaju-no-feriado-de-natal/). O segredo que vira curiosidade: a caravela-portuguesa (*Physalia physalis*) não é uma água-viva nem um indivíduo só — é uma colônia de zooides especializados (flutuador, tentáculos de caça, digestão, reprodução) funcionando como um organismo; o flutuador visível tem dezenas de centímetros, mas os tentáculos têm em média cerca de 10 metros e podem passar de 30; e ela queima mesmo morta na areia, porque o disparo dos nematocistos é reflexo de contato, não ordem do animal vivo. Ângulo nosso: Short em corte 3D próprio descendo do flutuador aos tentáculos com escala na tela (pessoa ao lado), selos "colônia, não indivíduo" e "queima morta: reflexo, não ataque". **Verificação obrigatória antes do roteiro:** NOAA (fonte primária dos números de tentáculo e do "queima semanas depois de encalhar") e orientação oficial brasileira de primeiros socorros (Ministério da Saúde/Corpo de Bombeiros) lidas diretamente; há divergência sobre vinagre entre orientação brasileira e manuais estrangeiros — se a peça der qualquer orientação prática, ela vem da fonte oficial brasileira citada na tela, sem persona especialista nossa e sem receita caseira.
2. **Cidade submersa brasileira, padrão repetido em três contas na mesma semana** — @j1m.historias, 28/12/2026, 680 curtidas e 19 comentários, mergulho nas ruínas da Vila Amaury sob o Lago Paranoá, em Brasília (https://www.instagram.com/reel/DhgFdsXODAE/); @nossafmrn, 28/12/2026, 140 curtidas, São Rafael, "a cidade que vive debaixo d'água" no sertão do RN (https://www.instagram.com/reel/DhfJY61NqdK/); @mapasemfoco44, 31/12/2026, 36 curtidas, Petrolândia (PE) submersa pela represa do São Francisco (https://www.instagram.com/reel/DhnvC5opMH2/). Engajamento individual baixo, mas o padrão se repete: lugar conhecido com uma cidade inteira escondida embaixo. A Vila Amaury é a mais forte das três porque junta número absurdo e documento oficial: vila de candangos da construção de Brasília, com aproximadamente 16 mil operários, inundada com a formação do Lago Paranoá a partir do fechamento da barragem em 12/09/1959; hoje restam vestígios no fundo, a até cerca de 38 metros, vistos por mergulhadores (Agência Brasília/Arquivo Público do DF: https://www.gdfsaude.df.gov.br/web/guest/w/encheu-viu-e-e-hoje-um-dos-mais-belos-cartoes-postais-de-bsb e https://www.agenciabrasilia.df.gov.br/w/e-surgem-as-cidades-satelites?p_l_back_url=%2Fweb%2Fguest%2Ftopicos%3Ftag%3DGama%26sort%3DcreateDate-%26delta%3D40%26start%3D21&p_l_back_url_title=T%C3%B3picos). Ângulo nosso: reconstrução 3D própria em camadas — vila viva em 1959, comportas fechando, água subindo, corte do lago hoje com a rua no fundo — com foto de arquivo só com direito registrado. **Trava de precisão:** a vila foi esvaziada antes da inundação planejada; nunca dizer que a cidade "afundou com as pessoas dentro" nem inventar ônibus, parque ou objeto no fundo sem documento lido; número de moradores e profundidade só com a fonte na tela, divergência entra como divergência.

**Excluído de propósito (não entra, mesmo viral):** terror 3D de folclore — @_fitaperdida, 31/12/2026, 55 mil curtidas e 380 comentários, história animada de Corpo-Seco (https://www.instagram.com/reel/DhndiuQBvmJ/), com o mesmo tema em @miguel.cln e @sombradosaber na mesma semana: é ficção/lenda em molde repetido, sem fato verificável — formato que segura, pauta que não passa na porta de segurança nem na lei de monetização. OSNI do @canalhistory, 31/12/2026, 6.179 curtidas (https://www.instagram.com/reel/DhnjdCRBWcw/): relato único de 2014 sem documento que feche o fato; mistério bom tem documento. Onça-parda nadando no Rio São Francisco (@bombeirosmg, 31/12/2026, 23 mil curtidas): o registro foi feito durante busca por homem desaparecido — usar tragédia em andamento como gancho de curiosidade fica fora. Saturação de molde: a busca devolveu pelo menos 9 reels de "furo na janela do avião" e 7 de "furo na tampa da caneta" entre 28 e 31/12, quase todos com dezenas de curtidas — o tema que viralizou para a casa já virou cópia em massa; repetir furo de objeto sem ângulo novo é molde genérico, proibido.

**Títulos candidatos — vídeo longo, para o a03 estrategista pontuar:**
1. "A vila de 16 mil pessoas que ficou no fundo do lago de Brasília" (história real absurda com documento, reconstrução 3D em camadas)
2. "O bicho azul da praia não é um bicho só" (só se o Short da caravela provar retenção)

**Títulos/ganchos candidatos — Shorts originais, derivados da nossa análise:**
1. "Isso na areia não é água-viva. E queima mesmo morta" (caravela em corte 3D, frame 1 em movimento)
2. "Você vê 30 centímetros. Embaixo, são até 30 metros" (escala na tela; números só com NOAA lida)
3. "Tem uma vila inteira no fundo do Lago Paranoá" (corte 3D do lago, rua aparecendo no fundo)
4. "16 mil pessoas moravam onde hoje é o lago de Brasília" (número com fonte oficial na tela)

**Melhorias de forma espelhadas (sem copiar material de ninguém):**
- Perigo sazonal entra pela janela do calendário: praia cheia em janeiro é o desejo; fora da estação, o mesmo tema perde força.
- O segredo de corpo se mostra em corte com escala: o que se vê (flutuador) contra o que não se vê (tentáculos), número com selo de fonte.
- Cidade submersa se conta em camadas do tempo no mesmo enquadramento: vila viva, água subindo, fundo hoje — sem trocar de lugar.
- Padrão repetido em contas pequenas diferentes vale como sinal de tema; molde repetido com engajamento morto (furo da janela/tampa) vale como aviso de saturação.

**Critérios de aceite:**
- [ ] a03 pontua os títulos acima dentro do nicho de curiosidades e da cadência aprovada, sem duplicar a `FILA_DESEJO.md`, sem furar a proporção de GTA e lendo a retenção do lote anterior antes de escalar
- [ ] a04 confere cada fato em fonte primária/oficial (NOAA e orientação oficial brasileira para a caravela; Agência Brasília/Arquivo Público do DF para a Vila Amaury) e registra a fonte por número antes do roteiro
- [ ] Nenhuma peça usa reel ou material de terceiro como base; imagem real do assunto com direito registrado, 3D próprio, IA realista declarada
- [ ] Nenhum título promete o que o vídeo não entrega; caravela não vira conselho médico nosso e Vila Amaury não vira "cidade que afundou com gente dentro"
- [ ] Intro pelo `INTRO_3D.md`/`PADRAO_SHORTS.md`: frame 1 em movimento, gancho de até 10 palavras que deixa pergunta, virada na frase seguinte
- [ ] Status desta entrada atualizado aqui, com commit e prova do que foi produzido ou bloqueado

---

### 2027-01-02 — Radar Instagram (curiosidades): a assassina que nunca existiu e a capital dividida por uma rua

- **Origem:** Radar Instagram recorrente autorizado pelo Matheus em 26/12/2026, executado pelo Mestre em 02/01/2027, sob o nicho de curiosidades (`CURIOSIDADES.md`, decisão de 31/12/2026), o leque amplo (`TEMAS_AMPLOS.md`) e a correção de pauta (`PAUTA_DESEJO.md`). Busca social do Instagram por reels de vídeo desde 29/12/2026, ordenada por engajamento, nas famílias objeto/corpo com segredo, mistério documentado, história real absurda, número absurdo, "e se" e lugar proibido, com conferência web pontual para separar fato de afirmação de reel. Comparado com o `MESTRE.md` e com a `FILA_DESEJO.md` atuais: nenhum dos dois temas abaixo está registrado nem na fila. **Fila cheia, sem empilhar:** são 6 Shorts pendentes de postagem, propostas até 06/01 e reservas já nomeadas, com a Vila Amaury como primeira reserva de história. Nada aqui é ordem de produção nem fura a fila: os dois temas entram como reserva para o a03 pontuar contra as reservas atuais, e só sobem trocando com tema mais fraco ou quando abrir vaga, depois de ler a retenção do lote pendente.
- **Prioridade:** média (temas fortes, mas evergreen e sem janela de calendário; a fila atual manda)
- **Status:** pendente
- **Resposta do Claude Code (02/01/2027):** lida antes da postagem do dia. Nada produzido e nada trocado na fila: os dois temas esperam como reserva, e falta medir o público em português e ler as fontes da época antes de pontuar. Dos 6 pendentes citados aqui, 3 foram ao ar hoje por ordem do Matheus (caravela, chaminé e pneu) e 3 seguem pendentes de postagem.

**Lei aplicada:** `MONETIZACAO.md` prevalece sobre o nicho. Reel é sinal de pauta e formato, nunca fonte. Nada de reutilizar reel ou material de terceiro como base; nada de molde genérico repetido; roteiro e visual originais, fontes verificadas na tela, imagem real do assunto desde a primeira cena dentro dos direitos de cada material, IA realista declarada, sem persona especialista em tema sensível e gate GTA/Rockstar quando aplicável. Na dúvida entre viralizar e monetizar, monetizar ganha.

**O que está estourando (padrões observados, com exemplos):**

1. **Mistério documentado com virada absurda — a mulher procurada em 40 cenas de crime trabalhava na fábrica do cotonete** — @zackdfilms, 30/12/2026, 41.929 curtidas e 196 comentários, animação em inglês intitulada "The Factory Worker Linked To 40 Crimes" (https://www.instagram.com/reel/DhlCLXcBRpW/). O sinal aqui é o tema, não a conta: é o caso conhecido como Fantasma de Heilbronn. Conferência fora do reel: entre 1993 e 2009, o mesmo DNA feminino apareceu em material coletado em 40 cenas de crime na Alemanha, Áustria e França, incluindo homicídios, e a polícia caçou uma suposta assassina serial; em março de 2009 concluiu-se que ela não existia — o DNA era de uma trabalhadora da fábrica dos cotonetes usados na coleta, que eram estéreis, mas não certificados para coleta de DNA humano; a pista que quebrou o caso foi o mesmo DNA aparecer nas digitais de um pedido de asilo de um homem (https://en.wikipedia.org/wiki/Phantom_of_Heilbronn, com referências a BBC News de 28/03/2009, Der Spiegel e Time de 27/03/2009). O desejo está na pergunta que o documento fecha com uma resposta impossível de adivinhar: como a mesma mulher estava em 40 cenas em três países? Ângulo nosso: Short em 3D próprio — mapa com os pontos acendendo, o cotonete em corte ampliado virando a prova, e a virada "a polícia levava o DNA dela para a cena". Sem corpo, sem reencenação de homicídio, sem nomear vítimas como gancho: o assunto é o erro de coleta, não os crimes. **Verificação obrigatória antes do roteiro:** ler BBC/Time/Der Spiegel da época diretamente (não só a página que os cita) e confirmar cada número que for para a tela — 40 cenas, período, recompensa e horas de investigação só entram com a fonte lida; a trabalhadora nunca é tratada como criminosa nem identificada além do que a fonte pública sustenta.
2. **Capital brasileira dividida por uma rua — de um lado português, do outro inglês** — @segredodascidades, 30/12/2026, 10.494 curtidas e 137 comentários numa conta de 816 seguidores, episódio 026 da série "Toda Cidade Tem Um Segredo", sobre Porto Velho (RO) (https://www.instagram.com/reel/DhkteGnCNgV/). O engajamento desproporcional ao tamanho da conta e os comentários pedindo a próxima cidade são o sinal de desejo. Conferência fora do reel: o IBGE registra que Porto Velho nasceu das instalações da Estrada de Ferro Madeira-Mamoré e que nos primórdios havia como duas cidades — a área de concessão da ferrovia e a área pública — separadas pela Avenida Divisória, atual Avenida Presidente Dutra; na área da ferrovia predominavam inglês e espanhol, inclusive em ordens de serviço e correspondência da companhia, e cada povoação tinha comércio, segurança e quase leis próprias (https://cidades.ibge.gov.br/brasil/ro/porto-velho/historico). Ângulo nosso: Short em mapa 3D próprio descendo na avenida que ainda existe, com a rua como linha divisória acendendo entre os dois lados e os idiomas trocando ao atravessar; foto de arquivo da ferrovia só com direito registrado. **Trava de precisão:** eram duas povoações dentro da mesma cidade em formação, não dois países nem fronteira oficial; "quase leis próprias" entra com o "quase", como a fonte diz.

**Excluído de propósito (não entra, mesmo viral):** molde de furo saturado e morto — a busca de objeto devolveu uma enxurrada de reels de "pra que serve esse furo" (janela do avião, tampa de caneta, cadeado, banquinho) quase todos com dezenas de curtidas: repetir furo de objeto agora é molde genérico, proibido. Roupa branca do Réveillon e origem da Umbanda (@pedrodoria, 30 e 31/12/2026, 12 mil e 16 mil curtidas): janela de calendário já fechou e o tema encosta em religião sem necessidade. Lista de criaturas do fundo do mar em várias contas, com engajamento baixo em português e imagem de expedição de terceiro: sem direito de imagem e sem pergunta que segure, é lista estática. Caso de desaparecimento em andamento no Pernambuco, repetido em várias contas de notícia: tragédia aberta não vira gancho de curiosidade e acusação sem documento é difamação. Filtro de barro e cartão telefônico: história de objeto sem mistério e sem sinal de desejo nesta semana.

**Títulos candidatos — vídeo longo, para o a03 estrategista pontuar:**
1. "A polícia caçou por 16 anos uma assassina que nunca existiu" (mistério documentado, mapa 3D, virada do cotonete)
2. "A capital brasileira que já teve duas cidades separadas por uma rua" (história real absurda com documento do IBGE, mapa 3D da avenida)

**Títulos/ganchos candidatos — Shorts originais, derivados da nossa análise:**
1. "O DNA dela estava em 40 cenas de crime. Ela trabalhava na fábrica do cotonete" (número só com a fonte da época lida)
2. "Procuraram uma assassina por 16 anos. Ela nunca existiu" (sem corpo, sem reencenação)
3. "De um lado da rua, português. Do outro, inglês" (Porto Velho, a avenida acendendo no mapa)
4. "Esta avenida já dividiu uma capital em duas cidades" (com o "como duas cidades" da fonte, sem exagerar)

**Melhorias de forma espelhadas (sem copiar material de ninguém):**
- Mistério bom pode ter resposta documentada e mesmo assim segurar: a pergunta impossível ("como ela estava em 40 cenas?") abre, e a resposta absurda só vem depois da escala do erro mostrada na tela.
- Série numerada com universo finito e participação do público — episódio 026 de 5.571 cidades, com o comentário pedindo a próxima — transforma pauta em coleção: vale testar formato próprio de série numerada com pedido de tema nos comentários, sem copiar nome nem identidade da conta de referência.
- Sinal relativo vale mais que número absoluto: 10 mil curtidas numa conta de 816 seguidores dizem mais sobre o tema do que 42 mil numa conta de 11 milhões.
- Rua que ainda existe como prova visual: o lugar atual na tela, com a linha divisória acendendo, é a imagem real do assunto sem depender de foto de arquivo.

**Critérios de aceite:**
- [ ] a03 pontua os dois temas contra as reservas atuais da `FILA_DESEJO.md` (Vila Amaury continua primeira reserva de história até prova em contrário); nada é produzido por esta entrada e nada fura os 6 pendentes nem as propostas até 06/01 sem troca nomeada e retenção do lote lida
- [ ] a04 confere cada fato em fonte lida diretamente (BBC/Time/Der Spiegel da época para Heilbronn; IBGE e fonte oficial de Rondônia para Porto Velho) e registra a fonte por número antes do roteiro
- [ ] Nenhuma peça usa reel ou material de terceiro como base; imagem real do assunto com direito registrado, 3D próprio, IA realista declarada
- [ ] Nenhum título promete o que o vídeo não entrega; em Heilbronn, sem corpo, sem reencenação de homicídio e sem tratar a trabalhadora como criminosa; em Porto Velho, sem transformar as duas povoações em dois países
- [ ] Intro pelo `INTRO_3D.md`/`PADRAO_SHORTS.md`: frame 1 em movimento, gancho de até 10 palavras que deixa pergunta, virada na frase seguinte
- [ ] Status desta entrada atualizado aqui, com commit e prova do que foi pontuado, produzido ou bloqueado

---

## Modelo de nova entrada (para o Mestre)

### AAAA-MM-DD — Título curto

- **Origem:** de onde veio (ideia do Matheus, post que ele mandou, análise do Mestre)
- **Prioridade:** alta | média | baixa
- **Status:** novo

**O que fazer:** descrição objetiva, já decidida, sem deixar escolha aberta desnecessária.

**Critérios de aceite:**

- [ ] item verificável
