# Leque amplo de temas — sem regra de nicho (decisão do Matheus)

2026-12-29. Decisão do Matheus: **retirar as regras de nicho** dos dois
projetos. GTA VI foi fase de teste e treinamento do agente em criação e
formatação de vídeo. A partir daqui, vale tudo que tenha público grande,
nos dois projetos, com peça própria em cada um.

O que NÃO cai com o nicho: lei de monetização, direitos de imagem/material,
fact-check com fonte, proibição de boato como fato, difamação, promessa de
ganho e conteúdo que derruba a conta. Nicho era escolha editorial; essas são
travas de sobrevivência do canal.

## Leque de temas com público grande

1. **Figuras públicas e polêmica com fato:** Pablo Marçal, Neymar, políticos,
   empresários e celebridades — sempre sobre fato público verificável,
   declaração pública ou número, com fonte na tela. Opinião nossa identificada
   como opinião. Nunca acusação sem documento, nunca vida privada.
2. **Futebol e esporte:** Neymar, seleção, clubes grandes, rivalidade,
   números e recordes, bastidor público. Sem imagem de transmissão oficial.
3. **Streamers, podcast e cultura de live:** momentos, debates, rankings com
   dados, comunidade como personagem.
4. **Jogos:** GTA VI e lançamentos grandes, fenômeno, negócio, comparação,
   fact-check de boato.
5. **IA e tecnologia:** Claude, ChatGPT e concorrentes, demonstração real,
   comparação com placar, o que muda para o bolso e o trabalho.
6. **Negócios e dinheiro:** impérios, falências, sucessões, preço das coisas,
   quanto ganha/quanto custa — com fonte por número, sem promessa de ganho.
7. **Famosos e entretenimento:** reality, música, cinema/séries, fenômeno
   viral explicado com fato.
8. **Brasil que o Brasil discute:** preço, cidade, obra, recorde, curiosidade
   verificável, comparação entre estados/países com dado.
9. **Ciência e mundo:** descoberta, espaço, animal, fenômeno natural —
   fonte primária, sem sensacionalismo inventado.
10. **Debate com dados:** A ou B, quem foi maior, verdade ou exagero —
    critério explícito que muda o vencedor e gera comentário sem fofoca.

## Como escolher (o filtro que substitui o nicho)

- Público grande e assunto quente ou perene forte.
- Fato verificável com fonte primária ou documento público.
- Ângulo nosso: tese, número, comparação ou fact-check — nunca repostar o
  material de outro como se fosse nosso.
- Imagem real do assunto na capa e nos primeiros segundos (`THUMBNAIL.md`,
  `REALIDADE_VISUAL.md`), dentro dos direitos de cada material.
- Se o tema é pessoa: fato público, sem humilhação, sem dado pessoal, sem
  acusação sem documento. Polêmica rende; processo e strike custam mais.

## Identidade sem nicho

Sem nicho, a identidade é o formato: mesma voz, mesma capa legível, mesmo
padrão de prova na tela, CTA e legenda. É o formato que faz o público
reconhecer o canal falando de qualquer assunto — e é ele que precisa ficar
impecável, porque o algoritmo testa cada tema com público novo.

## Onde estavam as regras de nicho (registro de 29/12/2026)

Retiradas ou neutralizadas na pipeline do Império em Jogo:

| Onde | Como era | Como ficou |
|---|---|---|
| `config.yaml`, `estrategia.rotacao` | `{tecnologia: 2, jogos: 2, negocios: 1}`: só três temas existiam | `{tecnologia: 1, jogos: 1, negocios: 1, geral: 2}`; o mesmo tema não sai duas vezes seguidas |
| `src/agents/a03_estrategista.py`, `PILARES` e `GRUPOS` | pilares A a G, todos de empresa, tecnologia ou jogo | pilar novo `H` ("Assunto do momento"), tema `geral`, categoria 24 no YouTube |
| `src/agents/a03_estrategista.py`, `avaliar` | todo assunto que não fosse jogo era lido como empresa | setores `pessoas`, `futebol`, `esporte`, `entretenimento`, `brasil` e `ciência` entram pelo pilar H |
| `src/agents/a03_estrategista.py`, `EDITOR` | "canal brasileiro sobre IA, jogos, tecnologia e empresas" | canal de assuntos com público grande, com a regra de pessoa pública |
| `empresas.yaml` | só empresas, IAs e jogos | 15 assuntos do leque (Neymar, Seleção, clubes, Fórmula 1, BBB, cinema, custo de vida, espaço e outros) |
| `config.yaml`, `radar.feeds` | só economia, tecnologia e jogos | ge, G1 Pop e Arte e G1 Ciência; o feed geral do G1 ficou fora, porque só traz notícia local |
| `CLAUDE.md` (abertura e duas regras) | apresentava o canal como de tecnologia, IA, jogos e negócios | texto amplo, apontando para este arquivo |

O que continua, porque não é nicho: o teto de 1 vídeo sem anúncio em cada 5 (`estrategia.sem_receita`), as travas de fato, fonte,
imagem real, direitos e CTA, e a trava nova do pilar H: manchete policial ou judicial sobre pessoa não vira vídeo
(`a03_estrategista.noticia`, teste `test_tema_geral_entra_pelo_pilar_h_e_barra_manchete_policial`).

Ainda preso ao leque antigo, por custo e não por regra: `radar.buscas_youtube` (cada busca gasta 100 unidades de cota) e a lista de
canais espionados (`espionagem`). Entram com a próxima medição de cota.
