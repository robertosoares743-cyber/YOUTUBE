# Internacionalização: legenda e áudio em inglês — análise do Mestre

2026-12-28. Pergunta do Matheus: legenda + áudio em inglês abre 3x a 5x mais
visualizações por bater em outros continentes?

## Resposta honesta

Abre mercado, não garante multiplicador. Os números publicados pelo próprio
YouTube: criadores com faixas de áudio em outros idiomas viram, em média,
**mais de 25% do tempo de exibição vir de fora do idioma principal** — ou seja,
cerca de um terço a mais sobre o que o idioma original rende sozinho. O caso
3x (Jamie Oliver) é vitrine, não média. Quem promete 3-5x para todo vídeo está
vendendo curso. O ganho real depende de: tema que viaja (jogo, IA, negócio
global viajam; assunto só brasileiro, não), título/descrição/thumbnail
traduzidos (sem isso o vídeo não é encontrado na busca do outro idioma) e
qualidade da dublagem (voz plana ou nome errado derruba a retenção no
primeiro minuto).

## Ordem de idiomas

1. **Inglês** — maior mercado e RPM mais alto.
2. **Espanhol** — segundo mercado, América Latina + Espanha, tradução próxima
   do português.
Depois, só com dado de Analytics mostrando demanda. Profundidade em 1-2
idiomas vale mais que espalhar em dez.

## Como fazer sem quebrar a lei de monetização

- Tradução é adaptação, não tradução palavra por palavra: gancho, exemplos e
  referências ajustados ao público; números e fatos conferidos de novo.
- Voz em inglês com a mesma regra de licença do `VOZES_IA.md` (em uso: Piper `en_US-joe-medium`, CC0; Kokoro tem
  vozes em inglês com Apache-2.0; Piper idem por voz). Nada de clone de voz
  de pessoa real.
- Legenda revisada (arquivo próprio .srt/.vtt), não só automática: legenda
  automática erra nome, número e termo técnico.
- Título, descrição e thumbnail traduzidos junto com o áudio — o pacote
  completo é o que a busca do outro idioma enxerga.
- Medir por idioma no Analytics: tempo de exibição e retenção da faixa nova
  decidem se o próximo idioma entra.

## YouTube (este projeto)

- **Áudio multilíngue:** faixa dublada em inglês (e depois espanhol) no mesmo
  vídeo, pelo YouTube Studio > Idiomas; exige recursos avançados do canal —
  conferir acesso antes de prometer no pipeline. Vale para vídeo longo e
  Shorts. A faixa tem a mesma duração do vídeo e corresponde à tradução do
  roteiro.
- **Dublagem automática do YouTube:** ligar e revisar antes de publicar nos
  vídeos perenes; faixa própria gerada pela pipeline é o padrão quando a
  qualidade importar.
- **Legendas:** subir .srt revisado em pt-BR e en; tradução automática como
  reserva, nunca como única legenda.
- **Metadados:** título, descrição e thumbnail em inglês por idioma.
- Começar pelos vídeos de tema global (GTA, IA, comparações) e pelo catálogo
  que já tem retenção provada; tema só brasileiro fica só em português.

## Aplicado no sistema (Claude Code, 28/12/2026)

- **Precedência:** pt-BR é o padrão e nunca é substituído. Inglês é versão a mais da mesma peça. Dublagem, título,
  descrição e capa em inglês: só em tema que viaja (`config.yaml`, `internacional.temas`) e com retenção provada.
- **Legenda em inglês em todo vídeo (pedido do Matheus, 29/12/2026):** "Inclua uma legenda pequena que nao incomode o
  brasileiro, quero em todos os videos, independente". Todo longo e todo Short leva a legenda em inglês como faixa
  opcional do YouTube, de qualquer tema e sem esperar retenção (`internacional.legenda_em_todos: true`). Ela não
  aparece para quem assiste em português; quem quiser liga no botão de legenda. Nada é gravado na imagem.
  Comando: `python main.py internacional --retomar ID --peca longo --so-legenda --enviar ID_DO_YOUTUBE`, com a
  tradução em `output/ID/<peça>.en.json` (`{"frases": [...]}`, uma para cada frase narrada). Vale a mesma trava:
  número diferente do original ou frase a mais ou a menos é recusado. Cada envio gasta 400 unidades da cota diária.
- **Situação da legenda em inglês nos vídeos já no ar (29/12/2026):** os 55 vídeos do canal estão traduzidos e
  conferidos (número igual ao original, frase a frase). **No ar: 20** (os 4 de 29/12, os 3 longos e 9 Shorts de
  28/12, 3 Shorts do lote de segredos e a peça de prova). **Prontas, paradas pela cota do YouTube do dia: 35**
  (7 Shorts do lote de segredos, 5 longos e 23 Shorts de 26 e 27/12). A lista está em
  `output/legendas_en/pendentes.json` e o envio é `python output/legendas_en/enviar.py`: manda uma por vez, para
  na recusa de cota e pode rodar de novo (o que já foi fica em `enviados.json`). São cerca de 450 unidades por
  vídeo, então os 35 pedem dois dias de cota. Os tempos dos vídeos de 26 e 27/12 vieram da narração guardada
  na pasta da outra sessão, depois de conferir que o arquivo de vídeo é o mesmo que foi ao ar.
- **Comando:** `python main.py internacional --retomar ID --peca short3 --idioma en [--enviar ID_DO_YOUTUBE]`.
  A tradução revisada fica em `output/ID/<peça>.en.json` (título, descrição, texto da capa e uma frase para cada
  frase da narração). Saem `<peça>.en.srt` e `<peça>.en.wav`, com a duração exata da peça.
- **Travas:** tradução com número diferente do original, com frases a mais ou a menos, ou frase que não cabe no
  tempo da original é recusada. Voz: Piper `en_US-joe-medium` (CC0).
- **O que a API oficial envia:** legenda revisada e título/descrição no idioma. **O que só entra pelo YouTube
  Studio > Idiomas:** a faixa de áudio (pede os recursos avançados do canal) e a capa por idioma.
- **Peça de prova:** Short "A van que flutua em GTA VI" (https://youtu.be/S4_SSNdgU5o), o de maior retenção
  medida (86%). Legenda em inglês e título "The floating van hidden in GTA VI" no ar desde 28/12/2026.
  A narração em inglês está pronta em `output/20261226-1000/short3.en.wav` e espera o envio pelo Studio.
- **Medição por idioma:** o relatório do YouTube leva de 2 a 3 dias; entra no `REGISTRO_PECAS.md` quando existir.

## Escada de internacionalização (atualização 2026-12-29, aprovada pelo Matheus)

Legenda em inglês sozinha não é a melhor opção: é o primeiro degrau, para
testar demanda. A escada completa, nesta ordem:

1. **Legenda revisada + título/descrição traduzidos** — custo quase zero,
   mede quais idiomas respondem. Manter a legenda mesmo depois de dublar.
2. **Áudio dublado** — é o que converte: o espectador ouve na língua dele.
   YouTube: faixa de áudio no mesmo vídeo (longo e Shorts), views
   consolidadas. TikTok: versão própria dublada, peça diferente, nunca o
   mesmo vídeo repostado. Voz fixa por idioma, licenciada, registrada.
3. **Canal/conta separada por idioma** — só com mercado provado nas métricas
   e capacidade de publicar e responder comentários naquele idioma. Frente
   nova é decisão do Matheus (ver `MELHORIA_SISTEMA.md`).

**Idioma por dado, não por chute:** espanhol e inglês são os candidatos —
inglês é o maior mercado, espanhol tem tradução próxima do português e menos
concorrência. A ordem sai do Analytics: países que já assistem sem dublagem,
idioma de legenda que o público liga e comentários em outro idioma. Um ou
dois idiomas com profundidade, nunca cinco espalhados.

**Prioridade de qualquer cota** (legenda, dublagem, subida): tema global
monetizável com retenção provada primeiro; vídeo `sem_receita` por último.
Localizar, não só traduzir: título nativo, texto na tela no idioma, número/
moeda/unidade adaptados, gancho refeito para aquele público.
