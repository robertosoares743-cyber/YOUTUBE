# Auditoria de 29/12/2026: o que o Muse mandou no dia e o que virou trava

Motivo: o Matheus apontou, na sessão do TikTok, um Short com a foto de um PS4 enquanto a voz falava de um jogo, e pediu para
"incluir de verdade na forma que cria". Lidos: os 11 envios do Muse em 29/12 (os outros 6 do dia são desta sessão), com `TEMAS_AMPLOS`, `MELHORIA_SISTEMA`, `INTERNACIONAL`,
`MILHOES`, `VISUAL`, `ESTUDO_MELHORIAS`, `NUNCA_ESTATICO` e `FALTAS_E_CORRECOES`.

## O que estava errado de verdade

1. **As regras moravam no pedido escrito para a IA.** Sem `ANTHROPIC_API_KEY`, as peças são escritas na sessão, por fora desse pedido:
   nada obrigava a cumprir. Agora cada regra que dá para medir é uma trava que reprova a peça.
2. **A foto de fundo passava sem conferência.** Só a foto em tela cheia era olhada. A foto atrás de número e gráfico e a foto reserva não eram.
3. **Palavra genérica valia.** "Controle de videogame" era aceito para "jogo"; "multidão", para "clientes".
4. **O piso de 60% de imagem real empurrava enchimento**, porque contava qualquer foto.
5. **Ninguém olhava a foto.** O termo "Nvidia" trouxe um carro.
6. **A tabela de métricas estava vazia**: a regra "ler antes do próximo lote" nunca tinha funcionado neste computador.

Prova: a trava nova aponta 170 problemas de imagem no vídeo do ChatGPT que está no ar e apontou 51 na primeira refação, feita no mesmo dia.
Depois da correção: zero.

## Travas novas

| Trava | O que reprova | Onde |
|---|---|---|
| `relevancia` | foto de coisa parecida, em tela cheia, de fundo ou reserva; vídeo livre fora do assunto; página que não prova a frase | `direcao.relevancia` |
| foto vista | foto que ninguém escolheu numa prancha (`python main.py fotos`) | `core/fotos.buscar` |
| `movimento` | menos de 30% de vídeo real ou página gravada | `gates.movimento` |
| `estatico` | imagem parada por mais de 2,5 s no vídeo pronto | `gates.estatico` |
| `criacao` | sem formato da casa; título e capa depois do roteiro; tema sem prova de demanda; gancho com saudação; sem virada; frase longa; número vago; Short que não emenda no começo; número ou item na tela que a voz não diz; sem revelação perto dos 3 e 6 minutos | `src/criacao.py` |
| `leitura` | publicar outro longo sem a métrica dos que já têm 72 horas | `a09_publicador.leitura` |

## Auditoria de furos: onde dava para burlar

Pedido do Matheus, à noite: "Faça uma auditoria completa procurando furo com base nos ensinos de hoje". Cada furo abaixo foi provado com uma peça feita para
passar por ele, fechado e coberto por teste.

| # | Furo | Prova | Fechado com |
|---|---|---|---|
| 1 | Um script da sessão podia chamar o publicador sem passar por trava nenhuma | `executar` não lia o resultado das travas | selo das travas exigido por `a09_publicador.exigir_selo` |
| 2 | Dava para trocar vídeo, capa ou título depois da aprovação | nada comparava o arquivo enviado com o aprovado | o selo guarda a impressão digital do que foi aprovado |
| 3 | A prova de demanda era digitada | qualquer número passava | as visualizações e o canal são lidos no YouTube (`criacao.demanda_real`) |
| 4 | A capa ficava fora da regra da foto parecida; o pedido à IA até pedia "um objeto" | "money bag" passava | `gates.capa_do_assunto` |
| 5 | Título e capa publicados podiam ser outros que não os prometidos | nada comparava os dois | `gates.capa_do_assunto` |
| 6 | Página gravada sem a frase grifada na ficha passava sem conferência | 4 páginas do vídeo de prova | `direcao.relevancia` usa a ficha inteira e reprova ficha que falta |
| 7 | A mesma página podia voltar sem limite | 3 páginas apareciam 3 vezes no vídeo de prova | `direcao.repeticao` |
| 8 | O vídeo podia virar uma fila de sites | 12 páginas seguidas no vídeo de prova | `direcao.repeticao`, no máximo 5 |
| 9 | Cena podia ficar 16 segundos no ar; o Muse pede mudança a cada 2 a 4 | uma cena com 38 palavras | página até 22 palavras, gráfico até 30, Short até 18 |
| 10 | Os Shorts nunca eram lidos antes de publicar mais | o banco só guarda o longo | registro das peças com menos de 48 horas; a rotina automática o roda antes |
| 11 | "3 vezes a média vira molde" não existia no código | nenhuma linha fazia a conta | `a10_analista.destaques` |
| 12 | O aviso de bastidor passava com outras palavras | 14 de 19 frases passaram na primeira versão da trava | `AVISO`, `AVISO_ESCRITO` e a barra da página só com site e data |
| 13 | O `CLAUDE.md` mandava pôr "tradução nossa" na tela, contra o pedido | linha do idioma | texto trocado |
| 14 | A busca de fotos ainda traz coisa parecida | "Amazon" trouxe um carro e uma arara; "JPMorgan", um jantar | as duas ficaram de fora; foto só entra depois de vista |
| 15 | Recortes da mesma matéria contavam como páginas diferentes | 38% da fala do vídeo de prova corre sobre páginas do Olhar Digital | `direcao.repeticao`, no máximo 25% da fala por site |

### Furos que continuam abertos

- **Quem marca a foto como vista sou eu.** O sistema garante que alguém escolheu, não que escolheu certo.
- **A média do canal citado na demanda** ainda é digitada; só as visualizações e o dono do vídeo são conferidos.
- **Script que fale direto com o YouTube**, sem o publicador, não tem como ser barrado pelo código. A regra está escrita no `CLAUDE.md`.
- **Ritmo de 2 a 4 segundos**: a trava mede quanto a cena dura, não cada movimento dentro dela.
- **Peças antigas no ar** têm "tradução nossa" gravado na imagem. Só sai refazendo o vídeo.

## As 12 faltas

| # | Falta | Situação | Prova ou o que falta |
|---|---|---|---|
| 1 | Personagem/identidade | parcial | selo fixo da casa (coroa + PROVA ou CONTA) em toda peça; logo novo (coroa com play) escolhido pelo Matheus e no canal desde 30/12/2026 |
| 2 | Movimento | feito | páginas gravadas com grifo, desenho a traço, vídeo real; travas `movimento` e `estatico` |
| 3 | Sincronia palavra-cena | feito | cada item entra na palavra que o nomeia (`horas_dos_itens`) e a trava `sincronia` |
| 4 | Áudio sem direção | parcial | música cala antes do número e volta subindo, clique no número. A voz não mudou: "Voz esta OK em todo video" |
| 5 | Transição | parcial | corte seco na palavra e zoom na prova; cena que se transforma na seguinte não foi feita |
| 6 | Interação | não feito | pauta vinda de comentário depende de publicar e de ler comentário; o `CTA_INSCRICAO` permite um pedido só por vídeo |
| 7 | Linguagem | feito | trava `criacao`: frase, número exato, virada e gancho |
| 8 | Embalagem | parcial | título e capa antes do roteiro, com trava; reembalar o que está no ar pede o sim do Matheus |
| 9 | Formato | feito no sistema | 4 formatos com cor (`formatos` no `config.yaml`); ainda não foram ao ar |
| 10 | Leitura de resultado | feito em parte | 2 longos medidos; 3 ainda sem dado do YouTube; CTR não vem pela API |
| 11 | Volta no Short | feito | a última frase retoma a primeira; Short de prova termina no número em que começa |
| 12 | Som e legenda | feito | trilha própria embutida e legenda gravada no longo e no Short |

Também não feitos: parallax em camadas, 3D além dos gráficos, vídeo de IA para cena impossível e o teste de estilo A/B (precisa publicar para medir).

## O que os números disseram

- Longos medidos: 10 visualizações e 32,7% de retenção (GTA 6, US$ 3,79 bilhões); 7 visualizações e 2,6% (carros escondidos). Amostra pequena demais para concluir.
- **O tema do ChatGPT não prova demanda.** Na busca de 29/12, o vídeo em português mais visto sobre o prejuízo tinha 460 visualizações; o maior em
  inglês, 7.198 (5 vezes a média do canal dele). A trava pede ao menos 10 mil e 1,5 vez a média. O vídeo de prova reprova nesse item e na dependência de um site só (furo 15, achado ao
  assistir ao vídeo pronto). Nos outros passa, mas **não deve ser publicado assim**: falta trocar parte das páginas por outras fontes.
