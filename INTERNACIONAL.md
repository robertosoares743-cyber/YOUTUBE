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

- **Precedência:** pt-BR é o padrão e nunca é substituído. Inglês é versão a mais da mesma peça, só em tema que
  viaja (`config.yaml`, `internacional.temas`) e com retenção provada.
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
