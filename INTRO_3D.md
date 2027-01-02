# Auditoria de intro e 3D: a intro prende o usuário

2026-12-30, pedido do Matheus. Vale com `NUNCA_ESTATICO.md`, `VISUAL.md`,
`ESTUDO_TOP50.md` e `MONETIZACAO.md`. A intro é o portão de distribuição:
no longo, os primeiros 30s são ~6% da duração e concentram 33% de toda a
perda de audiência (VidCC, 123 vídeos); metade da perda em ~5s. Retenção aos
0:30 prediz o vídeo inteiro. No curto, ~70% decidem em 3s; segurar 70-85%
aos 3s rende ~2,2x views (benchmark). Texto+movimento nos primeiros 2s: até
+50% de retenção de 3s contra abertura estática (benchmark).

## Anatomia da intro que prende

1. Frame 1: imagem mais concreta/chocante do tema, já em movimento. Teste do
   estranho: pausado, dá para dizer quem/o quê e o que está errado.
2. Pergunta aberta falada até ~3s (curto, até ~14 palavras) / promessa
   confirmada até ~15s (longo), mistério na mesa até 30-60s.
3. Confirmação da capa/título nos primeiros segundos.
4. Texto na tela 2-3 palavras por beat, sincronizado, legível mudo.
5. Voz no primeiro segundo; ~3 palavras/s no curto 3D; som como interruptor,
   música em tensão, silêncio antes da revelação.
6. Virada programada: "mas" até ~6s (curto); primeira entrega parcial antes
   de 30s (longo).

Erros fatais proibidos: vinheta/logo/cartão antes do gancho (grandes põem
cartão aos 52-150s), saudação/roadmap, contexto antes da pergunta, foto
parada, narração atrasada ou "você sabia" genérico, hook que não confirma a
capa, CTA antes da entrega.

## Checklist de intro — curto (TikTok 61-120s e Shorts)

- Frame 1 em movimento, imagem mais chocante/concreta, assunto nos 60%
  centrais do 9:16.
- Primeira palavra até 0,5s; pergunta/promessa completa até 3s.
- Texto na tela até 0,5s, 2-3 palavras por beat, fora das zonas de interface.
- Dois beats visuais nos primeiros 3s; nenhum plano parado >3s.
- Virada até ~6s. Zero saudação, zero CTA antes da entrega.
- Meta: >=70% de retenção aos 3s; abaixo, o problema é a intro.

## Checklist de intro — longo (YouTube)

- Voz no primeiro segundo; primeira frase é fato/pergunta.
- Clique confirmado até 10s; promessa/direção até 15s; tese na mesa 30-60s.
- Intro falada <=15s antes da primeira entrega; cartão/logo só após 45s.
- Contexto mínimo; entrega parcial antes de 30s; loops nomeados (1+2).
- Evolução visual a cada 2-4s; 3D/prova real em movimento na abertura.
- Meta: >=65% aos 0:30 (forte), 60% mínimo; abaixo, refazer abertura.

## 3D que funciona

- Fundo liso, paleta fixa do formato, personagem/objeto reconhecível num
  frame, emoção legível mudo.
- Um movimento de câmera motivado por plano: push-in=tensão, órbita=volume,
  cutaway=interior. Easing nas pontas; nunca parado >1s, nunca tremendo.
- Beat novo a cada 2-3s (curto) / 2-4s (longo); transição pousa na palavra;
  elemento aparece quando nomeado.
- Luz de três pontos: key ~45 graus, fill ~25%, rim separando do fundo. Sem
  branco estourado nem sombra escondendo a prova.
- Material plausível (roughness/reflexo, bordas levemente arredondadas);
  nada de plástico barato no sujeito principal.
- Personagem atua: antecipação, follow-through, hold ~0,5s na expressão;
  rosto calmo -> curioso -> chocado na virada.
- three.js (`assets/tres/`) é o padrão da casa; Blender + Eevee é opção, e Cycles só capa/plano-herói. Look em
  still e movimento em preview antes do render final.
- Biblioteca da casa reutilizável (personagem, fundo, luz, câmeras, objetos)
  com registro de direitos; cena nova entra para a biblioteca.
- IA generativa só plano impossível curto e declarado, nunca base.
- Teste mudo e teste pausado antes de publicar.

## Implantação

1. Checklists de intro como gate: peça que falha não publica, refaz abertura.
2. Moldura corpo/objeto em 3D própria (pergunta, "mas" ~6s, número que vira
   comparação, última palavra é a revelação), sem copiar material.
3. Biblioteca 3D da casa em Blender+Eevee.
4. Longo: cold open fato preciso, 3D seletivo (hook/virada/revelação).
5. Medir retenção 3s (curto) e % aos 0:30 (longo) por peça antes do lote
   seguinte; uma variável por vez.
