# MESTRE.md — Ponte do Mestre com o Claude Code

Este arquivo é mantido pelo **Mestre** (agente pessoal do Matheus) via GitHub. Ele registra aqui dicas, ideias que o Matheus viu e mandou para ele, e análises sobre este projeto — para o Claude Code enxergar automaticamente na próxima sessão, sem o Matheus precisar copiar e colar prompt.

**Como funciona**

- O `CLAUDE.md` na raiz manda o Claude Code ler este arquivo no início de toda sessão (depois de `git pull`) e resumir os itens `novo`/`pendente` para o Matheus antes de qualquer tarefa.
- Cada entrada tem data, origem, prioridade, status e critérios de aceite. Status possíveis: `novo`, `pendente`, `executar`, `feito`, `bloqueado`, `descartado` (só o Matheus descarta).
- Ao concluir, o Claude Code marca `feito` com data, resumo e commit/PR. Ao travar, marca `bloqueado` dizendo o que falta. **Nunca apagar entradas.**
- O Mestre lê os status marcados aqui para saber o que já foi feito e não repetir sugestão.

---

## Entradas

### 2026-12-26 — Upgrade: método de análise em 5 passos

- **Origem:** ideia que o Matheus viu num post do Instagram (@gurudoprompt, 24/12/2026) e mandou para o Mestre analisar. Os números do post (views/receita de um canal de referência) são declarados, sem prova — o que vale é o método, não a promessa.
- **Prioridade:** alta
- **Status:** pendente

**Análise do Mestre (resumo):** este projeto já cobre quase tudo — a01 radar + a02 engenharia reversa fazem os passos 1 e 2, a06 título/thumbnail faz o 4 e a03 estrategista faz o 5. Não reconstruir nada. O ganho real é o passo 3 e a sequência encadeada (cada análise alimenta a próxima).

**O que fazer, na ordem:**

1. **Espionagem de canal concorrente** — reforçar a01/a02 com análise em nível de canal (não só de vídeo): desempenho relativo (views/inscrito, views/hora), frequência, duração típica, formatos e temas que performam e os que morreram, padrões e lacunas. Guardar histórico para comparar evolução entre ciclos.
2. **Caçador de ideias virais** — a partir da espionagem + radar, ranking de ideias do nicho com nota comparável (clique, força da história, concorrência, dados/fontes disponíveis, risco) e justificativa com números e links. Cruzar com o já publicado para não repetir pauta nem molde.
3. **Anatomia da transcrição viral (upgrade principal)** — para vídeos virais de referência, dissecar a *estrutura* da transcrição, nunca o texto: fórmula do gancho, tempos de abertura/fechamento de loops, intervalo entre mini-ganchos de retenção, como a promessa é adiada e entregue, viradas, números, CTA, ritmo de blocos. Só transcrições/legendas acessíveis legitimamente (API, legendas públicas). Saída: "molde de retenção" parametrizável que o a05 roteirista lê e aplica com tese e pesquisa próprias, variando o molde para não virar template. Guardar os moldes com a referência de origem.
4. **Thumbnail e título que clicam** — a06 passa a gerar várias combinações título+thumbnail por vídeo, cada uma com a hipótese de clique (curiosidade, número, contraste, conflito), respeitando as regras atuais (sem clickbait enganoso, legível no celular). Registrar a combinação publicada e cruzar CTR real com a hipótese quando houver dados.
5. **Calendário de conteúdo pronto** — a03 fecha o ciclo: pauta, pilar, molde de retenção, combinação título+thumbnail prevista e data, respeitando cadência/rotação do `config.yaml` e o gate anti-template. Calendário como artefato que os agentes leem, com status por item (ideia, em produção, publicado).

**Critérios de aceite:**

- [ ] Mapa curto: 5 passos × o que já existia × o que foi adicionado (sem duplicar módulo)
- [ ] Upgrades implementados no padrão do projeto (módulo, entrada/saída JSON, logs, teste)
- [ ] Suíte de testes rodada e resultado mostrado
- [ ] Um ciclo de exemplo dos 5 passos com dados reais salvo em relatório (concorrentes → ideias ranqueadas → molde de retenção → combinações título+thumbnail → calendário)
- [ ] README atualizado com o que mudou e como cada passo é acionado
- [ ] Status desta entrada atualizado aqui, com commit/PR


### 2026-12-26 — Radar Instagram: IA, Claude, ChatGPT, tecnologia e jogos

- **Origem:** pedido do Matheus ao Mestre: analisar os reels estourados no Instagram coerentes com a ideia do canal (IA, Claude, ChatGPT, tecnologia e jogos), registrar títulos de vídeo longo e Shorts, melhorias e formas de vídeo espelhadas do Instagram. Busca feita em 26/12/2026, reels em português dos últimos ~14 dias, ordenados por engajamento.
- **Prioridade:** alta
- **Status:** pendente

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
- [ ] Texto grande na tela acompanhando a narração nos Shorts (legenda palavra a palavra, não só legenda corrida)
- [ ] Tela dividida nos Shorts de reação a notícia: manchete/fato em cima, gráfico ou mapa próprio embaixo
- [ ] CTA único e específico no fim do Short apontando para o vídeo longo (uma ação só)
- [ ] Organograma visual de agentes/empresas como gráfico recorrente nos vídeos de guerra de empresas
- [ ] Ritmo de demonstração: mostrar o fato em segundos antes de explicar (número, tela, manchete), explicação depois

**Critérios de aceite:**

- [ ] a03 pontuou os 8 títulos longos e registrou a ordem de prioridade com justificativa
- [ ] Fatos dos títulos escolhidos verificados em fonte primária/jornalismo antes do roteiro (reel não é fonte)
- [ ] Pelo menos 2 melhorias de forma acima implementadas e testadas num dry-run
- [ ] Status desta entrada atualizado aqui, com commit/PR

**Busca constante:** o Matheus autorizou em 26/12/2026 que o Mestre repita esta busca de forma recorrente e atualize este arquivo sozinho, sem pedir confirmação a cada vez. Cada atualização entra como nova entrada datada "Radar Instagram" neste arquivo, sem apagar as anteriores e sem duplicar pauta já registrada.


### 2026-12-26 — Tema ampliado + ordem de criação para o Claude Code

- **Origem:** decisão do Matheus em 26/12/2026: o canal não é mais somente sobre empresas. Incluir tudo o que está estourado e tem a ver com o tema do canal — tecnologia, IA (Claude, ChatGPT e concorrentes), jogos e negócios — **exceto o que tire monetização**. E o Claude Code deve criar, não só planejar.
- **Prioridade:** alta
- **Status:** executar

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

- [ ] Tema ampliado refletido na configuração e no README, com a trava de monetização escrita
- [ ] Melhorias de forma e upgrade dos 5 passos implementados, testes rodados
- [ ] Calendário com títulos pontuados e fatos verificados
- [ ] Dry-run do primeiro vídeo + Shorts concluído e relatado (ou bloqueio exato registrado)
- [ ] Nenhuma pauta/formato que ameace monetização entrou no calendário

---

## Modelo de nova entrada (para o Mestre)

### AAAA-MM-DD — Título curto

- **Origem:** de onde veio (ideia do Matheus, post que ele mandou, análise do Mestre)
- **Prioridade:** alta | média | baixa
- **Status:** novo

**O que fazer:** descrição objetiva, já decidida, sem deixar escolha aberta desnecessária.

**Critérios de aceite:**

- [ ] item verificável
