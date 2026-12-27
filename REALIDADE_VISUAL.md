# REALIDADE_VISUAL.md — Mostrar o real: prova na tela, não ilustração

> Análise profunda do Mestre em 2026-12-26, a partir do retorno do Matheus:
> os Shorts estão saindo melhores, mas o vídeo de GTA VI não tem nada do jogo,
> só criação própria — e as pessoas querem ver coisas reais. Vale para todo o
> nicho (jogos, IA, tecnologia, negócios), não só para games.
> Este arquivo corrige o excesso do visual 100% inventado sem revogar o
> `MONETIZACAO.md` nem o gate GTA/Rockstar. Em conflito, monetização ganha.

## Diagnóstico: por que o vídeo "só criação própria" perde

1. **Promessa quebrada nos primeiros segundos.** Título e thumbnail prometem
   GTA VI / Claude / o produto; a tela entrega desenho, ícone e gráfico
   genérico. O espectador sente a troca e sai — e o algoritmo lê a saída.
2. **Ilustração não é prova.** Quem clica quer ver a coisa funcionando: o jogo
   rodando, a sessão da IA escrevendo, a tela do app, o documento, o preço na
   loja. Gráfico nosso explica; imagem real convence. Sem o real, parece
   vídeo de IA sobre o tema, não vídeo sobre o tema.
3. **Shorts melhores confirmam a tese:** formato curto obriga gancho e imagem
   direta; o longo, com tempo sobrando, enche de ilustração e perde o real.
4. **O erro foi a interpretação da trava.** "Visual original" virou "nada real
   pode aparecer". Errado: a lei de monetização pune reutilizar material de
   terceiro **sem valor próprio** e pune molde genérico — ela não proíbe
   mostrar o real com comentário, análise e edição nossos. O problema nunca
   foi mostrar; é mostrar sem transformar, ou mostrar o que não temos direito.

## Doutrina nova: evidência real primeiro, ilustração depois

Todo vídeo segue a ordem: **mostrar o real → explicar com o nosso visual →
concluir com a nossa tese.** Meta de tela: a maior parte do tempo com evidência
real ou dado verificável na tela; ilustração/animação própria só para conectar,
comparar e resumir — nunca como substituta do assunto.

### Por pilar, o que é "real" na tela

**Jogos (incl. GTA VI)**
- Gameplay real capturado por nós quando a política da publisher permite uso
  comercial/comentado; trechos curtos e comentados de trailer/material oficial
  como evidência; tela do jogo, mapa, menus, HUD, comparação lado a lado.
- **GTA/Rockstar é a exceção dura:** a política da Take-Two só tolera uso não
  comercial do material; monetizar footage de GTA não tem permissão escrita,
  diferente de Minecraft/Fortnite/Roblox/Nintendo/EA. Portanto, em GTA o real
  entra como **evidência curta, comentada e transformada** (análise, fact-check,
  comparação com dados, ângulo Brasil), nunca como gameplay/guia/cutscene
  isolada, nunca música licenciada do rádio, nunca vazamento/cheat/mod não
  oficial. Se um dia houver licença escrita da Take-Two, o gate é revisto;
  até lá, quem quer gameplay puro de GTA abre mão da monetização — decisão do
  Matheus, registrada, nunca por padrão do pipeline.
- Nos demais jogos, verificar a política de cada publisher antes da captura e
  registrar no projeto; gameplay nosso com comentário/análise é o padrão.

**IA (Claude, ChatGPT e concorrentes)**
- **Sessões reais na tela:** gravação da nossa sessão escrevendo o prompt,
  a IA respondendo, o código/documento sendo gerado, erro acontecendo e sendo
  corrigido. Mostrar a escrita acontecendo (digitação, streaming da resposta,
  diff, terminal, arquivo final aberto) — não print estático nem mockup.
- Comparação real lado a lado: mesmo prompt nas duas IAs, cronômetro, resultado
  aberto e testado. Se a demonstração falhar, mostrar a falha: é prova de
  honestidade e segura retenção.
- Nunca simular sessão, inventar resposta da IA ou editar para parecer milagre.
  Dado pessoal/chave/token fora da tela sempre (borrar antes de gravar).

**Tecnologia**
- Produto real na mão ou na tela: interface aberta, teste rodando, medição
  (velocidade, bateria, preço na loja com data), antes/depois real.
- Sem acesso ao produto: material oficial curto e comentado + dado primário
  na tela, dizendo claramente o que não foi testado por nós.

**Negócios**
- Documento e dado reais na tela: balanço, gráfico de fonte primária, preço,
  loja/app funcionando, linha do tempo com fonte citada em cada número.
- História de empresa sem documento vira opinião; com documento, vira prova.

## Como montar (regras de edição)

1. **Primeiros 3 segundos com o real:** o jogo rodando, a sessão escrevendo,
   o produto funcionando ou o número-fonte na tela. Gancho visual é a coisa
   de verdade, não desenho dela.
2. **Comentário sobre a evidência, não ao lado dela:** narração aponta o que
   olhar (zoom, destaque, pausa, replay curto comentado). Trecho real sem
   comentário nosso é reutilização; com análise, é prova.
3. **Proporção:** evidência real/dado é a base; nosso gráfico/animação entra
   para comparar e resumir. Se tirar nossa parte e sobrar vídeo de terceiro
   assistível sozinho, está errado. Se tirar o real e sobrar só ilustração,
   também está errado.
4. **Captura própria sempre que possível:** nossa gameplay, nossa sessão,
   nossa tela, nosso teste. Material de terceiro só curto, oficial/licenciado
   e comentado; nunca baixar vídeo de outro canal como B-roll.
5. **Áudio do real com cuidado:** som do jogo/sessão baixo sob a narração;
   música licenciada (rádio do GTA, trilha de trailer) fora ou mutada.
6. **Shorts seguem a mesma doutrina:** real nos 2 primeiros segundos, um fato,
   uma prova na tela, conclusão. Short de ilustração genérica está proibido
   como padrão.

## Gate de realidade (somado ao gate de monetização e ao gate GTA)

- [ ] O assunto real aparece na tela nos primeiros 3 segundos
- [ ] Evidência real/dado primário é a base visual; ilustração só conecta/resume
- [ ] Captura é nossa ou material oficial/licenciado curto e comentado
- [ ] Política da publisher/empresa verificada e registrada (GTA: só evidência
      curta comentada, sem gameplay/guia/cutscene/música licenciada)
- [ ] Sessão de IA é real, sem simulação, sem dado pessoal/chave na tela
- [ ] Narração comenta a evidência; sem nossa parte, não sobra vídeo de terceiro
- [ ] Número/preço com fonte e data na tela

## Ordem de implementação

1. Ajustar templates do longo e dos Shorts para a doutrina evidência-primeiro.
2. Criar biblioteca de captura própria (sessões de IA, telas, testes, gameplay
   permitida) com registro de origem/direito de cada material.
3. Refazer 1 vídeo longo e 3 Shorts de prova já no padrão (um de jogos dentro
   do gate, um de IA com sessão real) e relatar no `MESTRE.md` antes de escalar
   para a cadência de 1 longo + 3 Shorts/dia.

## Máximo de realidade: vídeo real do que é apresentado (pedido do Matheus, 27/12/2026)

> "usuarios atualmente querem ver o maximo de realidade e vídeo real de algo apresentado."
> Exemplo dado por ele no mesmo dia: "video real de gameplay do GTA VI".

1. **Tudo o que o roteiro apresenta aparece de verdade na tela, e em vídeo** (imagem em
   movimento) sempre que o vídeo existir com direito de uso: o jogo rodando, a IA
   respondendo, o produto funcionando, o lugar filmado.
2. **Ordem de escolha de cada cena:** vídeo real do assunto → tela gravada real → foto real
   do assunto → gráfico ou mapa nosso. Só se desce um degrau quando o de cima não existe ou
   não pode ser usado, e o motivo fica anotado no roteiro.
3. **60% é piso, não meta.** Usar o máximo de real que o assunto permitir, mantendo a parte
   de análise nossa na tela que a monetização exige (`imagem_propria_min`).
4. **Real é a coisa de que a fala trata.** Foto genérica de banco de imagens (sala de
   reunião, cartão, calendário) não mostra o assunto e não substitui o vídeo dele.
5. **Exemplo: vídeo de GTA VI mostra gameplay real de GTA VI, em vídeo**, não foto nem
   desenho sobre o jogo. Dentro do gate GTA/Rockstar: trecho curto e comentado, de material
   oficial ou de captura nossa, nunca de outro canal, sem música licenciada, e o vídeo fica
   sem anúncio. É um exemplo: a regra vale igual para IA, tecnologia e negócios.
6. Em conflito, a lei de monetização continua ganhando.

**Garantia hoje:** a trava `realidade` reprova menos de 60% de imagem real e abertura com
animação, mas conta foto e vídeo do mesmo jeito. A preferência por vídeo é conferida à mão
na seção 1 do `PEDIDOS_E_ERROS.md` até virar trava.

## Vídeo real só com liberação da fonte, para não quebrar a monetização (pedido do Matheus, 27/12/2026)

> "pode-se incluir gameplay real apenas quando a fonte do video disponibilizar mostrar para
> nao perder monetização, ex. rockstar liberou varios trechos para marketing, sempre
> verificar se tem e se esta disponivel e liberado."
> "Isso não vale somente para rockstar, é uma regra para tudo que for criado, o maximo de
> video real sobre o conteudo se for liberado para não quebrar monetização."

Vale para tudo o que o canal cria: jogo, IA, tecnologia, empresa, produto, lugar.

1. **Máximo de vídeo real do assunto, e só o que está liberado.** O vídeo real entra o
   quanto o assunto pedir, desde que a dona do material tenha liberado o uso que fazemos.
2. **Três conferências antes de cada material entrar, toda vez:**
   - **Tem?** Existe vídeo real do assunto oferecido pela própria fonte (trecho de
     divulgação, trailer, kit de imprensa, página oficial), ou dá para gravarmos o nosso.
   - **Está disponível?** Sai do endereço oficial da fonte. Nunca de outro canal, nunca de cópia.
   - **Está liberado?** A regra escrita da fonte permite uso em vídeo que ganha dinheiro.
     Estar disponível para assistir ou baixar não é o mesmo que estar liberado para anúncio.
3. **Registro da conferência:** endereço da regra, data da leitura e o que ela permite. Jogo
   fica em `mostrar.jogos` no `config.yaml`; o resto, no crédito do vídeo. A regra é relida
   a cada vídeo que usar a fonte, porque as empresas mudam a política.
4. **O que a conferência decide:**
   - Liberado para vídeo com anúncio: entra, sempre comentado e dentro do teto `oficial_max`.
   - Liberado só para uso sem ganho, ou sem regra escrita: não entra em vídeo com anúncio.
     O vídeo usa captura nossa, tela ou documento real e foto com licença comercial.
     Exceção só por decisão do Matheus, registrada, e o vídeo fica com os anúncios desligados.
5. **Rockstar, como exemplo (conferido na fonte em 27/12/2026):** os trechos de divulgação
   existem e estão no site oficial. A regra escrita da Take-Two (atualizada em 10/01/2025)
   só aceita uso não comercial, e define assim: "you don't make money through the game
   footage" (tradução nossa: você não ganha dinheiro com a imagem do jogo). Resultado:
   tem, está disponível, mas não está liberado para vídeo com anúncio. Licença por escrito
   se pede em copyright@take2games.com. Até o Matheus decidir, vale o que ele já aprovou em
   26/12: imagem da Rockstar só em trecho curto e comentado, e esse vídeo sai sem anúncio.
   Fonte: https://support.rockstargames.com/articles/7bNaeoMFTV0iUDGhStTXvz/policy-on-posting-copyrighted-rockstar-games-material

6. **Decisão do Matheus sobre GTA VI (27/12/2026, no chat): "Manter, sem anúncio".** Os vídeos
   de GTA VI levam os trechos oficiais da Rockstar, curtos e comentados, e saem com os
   anúncios desligados. Vale só para a Rockstar; outra fonte na mesma situação pede decisão
   própria. Se a Take-Two der licença por escrito ou mudar a regra, a decisão é revista.

**Garantia hoje:** as travas `direitos` e `jogabilidade` reprovam imagem de jogo de editora
sem regra registrada ou que não aceita anúncio, e licença de foto que não serve para vídeo
monetizado; `sem_anuncio` marca o vídeo que leva imagem de editora que só aceita uso sem
ganho. A releitura da regra a cada vídeo e a conferência de fontes que não são jogo são
manuais (seção 1 do `PEDIDOS_E_ERROS.md`).
