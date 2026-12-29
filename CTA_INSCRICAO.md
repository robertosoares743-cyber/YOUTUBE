# CTA de inscrição/seguidor — análise do Mestre

2026-12-28. Pergunta do Matheus: vale incluir "se inscreva no canal" no meio ou
no final do vídeo?

## Resposta

Vale, e não é bobo: é o que transforma visualização em inscrito. Mas o pedido
genérico ("curte, comenta e se inscreve") no começo do vídeo faz o contrário —
sinaliza que a parte útil acabou e a pessoa sai. O que converte é **um pedido
só, com motivo, depois de entregar valor**:

- **Um pedido por vídeo.** Inscrever OU comentar OU compartilhar. Cinco
  pedidos = nenhum.
- **Motivo concreto, não favor.** "Se inscreve: amanhã sai a parte 2" /
  "Segue para o próximo caso" — promessa específica do que vem, nunca "se
  inscreve para mais conteúdo".
- **Falado e na tela ao mesmo tempo**, nos segundos finais, para quem assiste
  sem som. Texto na tela igual ao falado, fora das zonas da interface.
- **Nunca nos primeiros segundos** e nunca como transição no meio que quebra
  o ritmo. Pedido no meio só colado numa entrega (logo após a revelação/
  resposta), em uma frase curta, e o vídeo continua.
- **Medir:** inscritos por 100 visualizações e a curva de retenção no ponto
  do CTA. Se a retenção cai no pedido, mover para mais tarde ou encurtar.
  Um segundo a mais de retenção em toda view vale mais que um inscrito a mais
  vindo de pedido gritado.

## YouTube longo

- CTA principal no meio, logo após a primeira grande entrega (resposta,
  resultado, virada), em 10-15 segundos: o que a pessoa já recebeu + o que
  ganha se inscrevendo. É o ponto que mais converte, porque alcança quem não
  chega ao fim.
- Repetir uma vez perto do fim, curto, ligado ao próximo vídeo.
- Tela final: próximo vídeo + botão de inscrição. Descrição: convite na
  primeira linha. Comentário fixado com pergunta + convite quando o tema gera
  dúvida.

## Aplicado no sistema (Claude Code, 28/12/2026)

- O roteirista (`a05_roteirista.py`) recebe a regra no pedido. A trava `cta` (`src/gates.py`) reprova: mais de um
  pedido na mesma fala, pedido nos 30 segundos iniciais, pedido genérico ("para mais conteúdo"), pedido sem motivo
  ligado ao próximo vídeo, pedido que não aparece na tela, longo sem o pedido no meio ou na chamada final, e Short
  com mais de um pedido ou com pedido fora da última frase.
- A descrição publicada começa pela chamada final. O pacote guarda a posição do pedido (`peca.json`, campo `cta`).
- Inscritos por 100 visualizações, por formato e tema: `REGISTRO_PECAS.md`. Retenção no ponto exato do pedido a API
  não entrega por peça: vem do gráfico do YouTube Studio.
