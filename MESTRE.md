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

---

## Modelo de nova entrada (para o Mestre)

### AAAA-MM-DD — Título curto

- **Origem:** de onde veio (ideia do Matheus, post que ele mandou, análise do Mestre)
- **Prioridade:** alta | média | baixa
- **Status:** novo

**O que fazer:** descrição objetiva, já decidida, sem deixar escolha aberta desnecessária.

**Critérios de aceite:**

- [ ] item verificável
