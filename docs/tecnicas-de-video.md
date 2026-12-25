# Técnicas de vídeo que o sistema segue

O canal copia técnica, nunca conteúdo. Cada técnica abaixo diz de onde veio e onde o sistema a aplica.
Pesquisa feita em 25/12/2026. Números de ritmo são opinião de quem vende edição, não estudo validado: a palavra final
é a curva de retenção do próprio canal: 7 dias após cada vídeo, o agente 10 descobre quais tipos de cena seguraram o
público e quais perderam, e o roteirista recebe essa lista no vídeo seguinte.

## O que foi medido nos grandes canais

Dados da API do YouTube, últimos 50 envios de cada canal, só vídeos com mais de 4 minutos.

| Canal | Duração mediana | Visualizações medianas |
|---|---|---|
| MagnatesMedia | 33 min | 824 mil |
| ColdFusion | 19 min | 1,0 milhão |
| Modern MBA | 38 min | 457 mil |
| Business Casual | 9 min | 887 mil |
| PolyMatter | 19 min | 391 mil |
| How Money Works | 19 min | 963 mil |
| Johnny Harris | 50 min | 3,8 milhões |
| Kurzgesagt | 15 min | 9,6 milhões |

A API não mostra cortes, câmera nem retenção de outros canais. O agente 2 relê essa lista a cada ciclo
(`canais_referencia` em `config.yaml`) e compara os títulos mais vistos com os demais.

## Técnicas e onde viram regra

| Técnica | Fonte | Onde o sistema aplica |
|---|---|---|
| Trocar a imagem quando a ideia muda; documentário fica entre 4 e 7 s por imagem | [OverSeeros, ritmo](https://www.overseeros.com/blog/how-often-should-visuals-change-youtube-video) (opinião) | `direcao.py`: foto até 16 palavras, demais cenas até 26 |
| Gráfico pode ficar mais tempo se continuar mudando com a fala | idem | `direcao.py`: até 40 palavras; `animacao.py`: barras e linhas crescem uma a uma |
| Mapa evolui em vez de ser trocado | idem | cena `mapa`: a câmera desce e os estados sobem em ordem |
| Primeiros 30 s: objeto e número do choque, o que está em jogo, para onde vai. A vinheta de 4 s entra só depois do gancho, como fazem WSJ e ColdFusion | [OverSeeros, edição](https://www.overseeros.com/blog/how-to-edit-faceless-youtube-videos) (opinião) | instruções do roteirista |
| Texto curto na tela, separado da legenda | idem | títulos até 7 palavras; legenda do vídeo longo só em arquivo `.srt` |
| Aproximação lenta cria tensão; afastar alivia | [AIR Media-Tech](https://air.io/en/youtube-hacks/advanced-retention-editing-cutting-patterns-that-keep-viewers-past-minute-8) (opinião) | toda cena se aproxima devagar; `cresce` recua a câmera |
| Efeito sonoro só em impacto, ação ou revelação | OverSeeros, edição | `sons()` em `a08_editor.py`: no mínimo 6 s entre efeitos |
| Voz sempre à frente da música | as duas | música a 7% do volume |
| Imagem parada, texto corrido e efeitos empilhados cansam | as duas | duas cenas iguais seguidas reprovam o roteiro |

As cenas em 3D (barras, pilhas de moedas, multidão, mapa em relevo, logo que gira) são decisão nossa: nenhuma fonte lida
detalha 3D. São desenhadas por conta própria em perspectiva, sem programa pesado, para caber na máquina gratuita do GitHub.

## Limite do YouTube

A [política de monetização](https://support.google.com/youtube/answer/1311392) exclui conteúdo produzido em massa ou
repetitivo, incluindo slides e texto rolando com pouca narrativa. Por isso o sistema varia gancho, ordem, gráfico, paleta e
ritmo a cada vídeo, exige imagem real em 60% do vídeo, pelo menos 6 combinações de cena e tese própria.
