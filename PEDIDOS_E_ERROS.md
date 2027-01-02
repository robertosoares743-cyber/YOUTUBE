# PEDIDOS_E_ERROS.md — base de todo pedido

Auditoria de tudo o que o Matheus pediu e de todo erro que ele apontou no canal Império em Jogo,
de 25/12/2026 a 26/12/2026. Feita a pedido dele em 26/12/2026: "utilize isso como base para todo pedido".

**Como usar (Claude Code e Muse):**

1. Antes de começar qualquer pedido, leia a seção 1 inteira e confira o pedido contra ela.
2. Antes de entregar ou postar, passe a conferência da seção 1 item por item. Item sem "sim" não sai.
3. Quando o Matheus apontar um erro novo, inclua uma linha na seção 2 no mesmo dia, com a regra que nasce dele,
   e suba aos dois repositórios. Nunca apague linha: o histórico é a base.
4. Quando o arquivo contrariar o que o Matheus disse no chat, vale o chat, e o arquivo é corrigido.

---

## 1. Conferência obrigatória antes de entregar

### O pedido
- [ ] Li o pedido inteiro e fiz **tudo** o que ele pede, não só a primeira parte (E19).
- [ ] O que já foi autorizado não volta como pergunta. Só pergunto o que só o Matheus pode gerar ou decidir (E17).
- [ ] Um exemplo dado por ele é um exemplo, não a regra inteira: não moldo o sistema por um caso (E04).
- [ ] Li o `git fetch` e os arquivos do Muse antes de cada etapa (P-Muse).

### O tema
- [ ] Um assunto só, que o título anuncia e o fim fecha: notícia, projeto, tecnologia, jogo ou empresa com nome (E10).
- [ ] Tem público: alguém procuraria isso hoje. Caso sem nome, sem data e sem interesse não é tema (E11).
- [ ] Está em alta em IA, jogos ou tecnologia, ou está no banco de 30 dias (P-pauta).

### O roteiro
- [ ] Lido do começo ao fim como quem nunca ouviu falar do assunto: cada nome é apresentado antes de ser usado,
      cada bloco puxa o seguinte, o fim responde a pergunta do começo (E20).
- [ ] 100% conteúdo. Nenhuma frase conta como achei, testei, gravei ou montei (E12).
- [ ] Cada número e cada afirmação tem fonte no dossiê. Sem fonte, sai da fala **e da tela** (E21).
- [ ] Revisão registrada no `05_roteiro.json` e pacote em `roteiros/<id>/` no GitHub (E20).
- [ ] Texto que vai para a voz relido palavra por palavra: sigla, estrangeirismo e começo de frase (E13). Palavra estrangeira nova entra em `pronuncia.yaml` antes de narrar.
- [ ] Um pedido de inscrição só, com motivo, falado e na tela; nada nos 30 segundos iniciais (`CTA_INSCRICAO.md`).
- [ ] Mesma peça não saiu em outra conta (título, roteiro e capa; trava `contas`).

### A imagem
- [ ] 60% ou mais de imagem real em todo vídeo e Short; os primeiros 3 s (2 s no Short) são imagem real (E06, E15).
- [ ] Máximo de realidade: cada coisa apresentada aparece em **vídeo real** dela quando o vídeo existe com direito de uso;
      foto só quando não há vídeo, e foto genérica de banco não conta como o assunto. 60% é piso, não meta.
      Exemplo: vídeo de GTA VI mostra gameplay real de GTA VI, dentro do gate GTA/Rockstar (P-realidade).
- [ ] Cada vídeo real de terceiro passou pelas três conferências, relidas neste vídeo: tem? está disponível no endereço
      oficial da fonte? está liberado para vídeo com anúncio? Endereço da regra e data anotados. Disponível não é liberado.
      Vale para toda fonte (jogo, IA, tecnologia, empresa), não só para a Rockstar (P-liberado).
- [ ] Nenhuma tela só de texto ou só de ícone. Gráfico se mexe, sobe e cai (E02).
- [ ] Vídeo de jogo mostra o jogo sendo jogado; vídeo de IA mostra a interface real da IA citada (E15).
- [ ] Vídeo de lugar no jogo mostra o mapa com o ponto marcado e o lugar em jogo (E16).
- [ ] Cada foto conferida uma a uma: é o que a fala diz, é bonita, tem licença, serve para anúncio (E14).
- [ ] Vídeo tem entrada da marca depois do gancho (E07).
- [ ] Quadros do vídeo pronto olhados por mim antes de postar, longo e Shorts (E01, E05, E21).

### A embalagem
- [ ] Capa com foto chamativa; título e descrição na técnica dos grandes canais (P-capa).
- [ ] Capa e primeiro quadro mostram o assunto real, reconhecível em miniatura (`THUMBNAIL.md`). Todo Short recebe capa própria 1080x1920 logo depois de postado.
- [ ] Descrição do vídeo é do vídeo; descrição do canal é do canal, sem citar empresa de um vídeo (E05).
- [ ] Descrição automática completa: resumo, capítulos, fontes, créditos, aviso educativo (P-descrição).
- [ ] Tudo em português do Brasil, inclusive o que aparece na tela; inglês entra traduzido e com fonte (E18), sem aviso de tradução na imagem (E25).
- [ ] Nenhum aviso de bastidor na imagem, na capa ou na fala; frase, escrita e imagem no meio da tela (E25).

### A entrega
- [ ] Vídeo longo só com ordem dele (P-longo); quando sair, leva 3 Shorts do mesmo assunto (P-shorts).
- [ ] Pauta na ordem do radar mais novo do Muse (P-ordem).
- [ ] Todo Short postado tem comentário do canal; agendado, o plantão `python main.py comentar --ate HORAS` fica ligado até o último entrar no ar. Depois, fixar na tela (P-comentario).
- [ ] Todas as travas passam, sem aviso. Reprovou: corrijo ou deixo rascunho e relato.
- [ ] Dentro da lei de monetização (`MONETIZACAO.md`) e do gate GTA/Rockstar (P-monetização).
- [ ] Postagem pelo navegador do Claude ou pela API, nunca pelo Chrome do Matheus (E08).
- [ ] Formato antigo sai do canal antes de o novo entrar, só dentro da lista autorizada (P-apagar).
- [ ] Toda alteração nos **dois** repositórios, com os testes rodados (P-github).
- [ ] Digo o que foi feito, o que não foi e o que não consegui conferir. Nunca finjo que postou.

---

## 2. Erros apontados pelo Matheus

Cada linha: o que ele disse, o que eu fiz de errado, a regra que ficou e onde ela está garantida.
"Trava" é checagem automática que reprova o vídeo; "manual" depende da conferência da seção 1.

| Nº | Data | O que o Matheus disse | O erro | Regra | Garantia |
|---|---|---|---|---|---|
| E01 | 25/12 | "Não pode ser voz robótica, precisa ser suave" | Entreguei a primeira voz sem comparar opções. | Voz suave, opção B (Supertonic F2). | `config.yaml` (voz); manual: não ouço áudio, então mostro amostras quando a voz mudar. |
| E02 | 25/12 | "voce colocou apenas escrita, sem imagem, sem detalhes, apenas escrita, isso cansa" | Vídeo inteiro de texto na tela. | Nada de tela só com escrita; gráfico em movimento, logos, vídeo. | Limite de palavras por cena e tipos de cena (`src/direcao.py`); trava `realidade`. |
| E03 | 25/12 | "Inclua aprendizado para criação de video 3D, grafico, tudo que tem nos grandes canais" | Não tinha estudado a forma dos grandes canais. | Estudar forma (estrutura, edição), não só conteúdo. | `docs/tecnicas-de-video.md`, `docs/analise-dos-grandes-canais.md`, `AUDITORIA_VIDEOS.md`. |
| E04 | 25/12 | "Não se apegue somente a casas bahia ... é somente um caso e um video" | Moldei cenas, ícones e textos pelo primeiro caso. | Um exemplo não vira a regra do canal. | Manual; testes rodam com setores diferentes. |
| E05 | 25/12 | "Voce colocou a descrição do video da casas habia na descrição do natal"; "Provavelmente voce criou com erro, verifique" (logo) | Texto de um vídeo no campo do canal; ícone enviado sem conferir como ficou. | Conferir no próprio YouTube o que subiu, campo por campo. | Manual: abrir o canal e olhar depois de cada envio. |
| E06 | 25/12 | "Precisamos de fotos reais e aplicações reais, o video esta somente emoji e escritas" | Ícone e emoji no lugar de imagem real. | Foto e vídeo reais como base; ícone só de apoio. | Trava `realidade` (60%). |
| E07 | 25/12 | "O video precisa de um banner, uma entrada, esta iniciando direto no conteudo" | Sem abertura da marca. | Todo vídeo tem entrada depois do gancho. | `src/animacao.py` (entrada do canal), montada pelo editor. |
| E08 | 25/12 | "Quero que utilize sempre o navegador do claude" | Pedido direto: nada pelo Chrome dele. | Sempre o painel do app. | Manual; memória `navegador-do-claude`. |
| E09 | 25/12 | "A descrição e todo a estrutura do canal deve ser com base no que falei e não apenas crescimento e queda" | Canal preso a "ascensão e queda de empresas". | Canal de IA, tecnologia, jogos e negócios. | `CLAUDE.md`, pilares em `config.yaml`. |
| E10 | 25/12 | "o vídeo precisa ter começo, meio e fim, um assunto em específico ... voce esta postando qualquer coisa" | Vídeo sem tema único; título, meio e fim falavam de coisas diferentes. | Um assunto por vídeo, do título ao fim. | Trava `historia`. |
| E11 | 25/12 | "ninguem quer saber sobre uma nota que foi cobrada duas vezes, de nao sei quem, nao sei quando, isso não é tema" | Tema sem público, sem nome e sem data. | Tema precisa de procura real e de um sujeito conhecido. | `a13_ideias` (nota com procura), `a16_busca`; manual. |
| E12 | 26/12 | "voce fez um video basicamente mostrando como voce fez o video ... não tem informação direito sobre o tema" | Narrei o bastidor (como testei e montei) em vez do assunto. | 100% conteúdo, nunca o caminho até ele. | Trava `linguagem` (lista `BASTIDOR` em `src/gates.py`) e filtro de título em `a13_ideias`. |
| E13 | 26/12 | "Tem um erro de fala no inicio do video também, 'en empresa'" | Erro de pronúncia logo na abertura, não conferido. | Reler o texto da voz; frase suspeita é reescrita. | **Sem trava automática.** Manual. **Atualização:** Trava `pronuncia` desde 28/12/2026: palavra estrangeira só passa se estiver em `pronuncia.yaml`, com a grafia que a voz lê certo. Começo de frase e sigla seguem na releitura manual. |
| E14 | 26/12 | "essas fotos do playstation não ficou bom, inclua gameplay real do gta" | Foto genérica de console no lugar do jogo. | Mostrar o assunto, não um objeto parecido. | Trava `jogabilidade`; fotos conferidas uma a uma. |
| E15 | 26/12 | "os usuarios querem ver jogabilidade ... video de IA mostra a interface do claude ou do gpt" | Vídeos longos sem o jogo jogado nem a IA em uso. | Jogo jogado e interface real na tela. | Travas `jogabilidade` e `interface`. |
| E16 | 26/12 | "quero gameplay do game, local dos carros 'print do mapa' tudo" | Vídeo dos carros sem mapa nem o lugar em jogo. | Local no mapa + gameplay em todo vídeo de localização. | Manual; mapas gerados por vídeo. Lugar exato depende de gravação no console. |
| E17 | 26/12 | "Não precisa pedir, ja vi o que vai apagar, apague sozinho" | Pedi de novo uma confirmação já dada. | Autorização dada vale para aquele alvo; não repito a pergunta. | Manual; lista autorizada na seção 3. |
| E18 | 26/12 | "Inclua na regra tudo sempre em portugues, publico é PT BR" | Telas e interface em inglês. | Tudo em pt-BR, inclusive na tela. | Trava `portugues`. |
| E19 | 26/12 | "Voce não estava criando um video onde falava localização de carros no GTA VI?" | Deixei um pedido para trás sem avisar. | Pedido não some: ou é feito, ou aparece como pendente. | Seção 3 deste arquivo; plano da sessão. |
| E20 | 26/12 | "achei os videos feitos sem roteiro, verifique" | Roteiro só no notebook, e os de GTA eram fatos colados, sem fio. | História primeiro, tela depois; roteiro guardado no GitHub. | Trava `revisao`, `src/pacote.py`, `roteiros/<id>/`. |
| E21 | 26/12 | (achado por mim na revisão) | Ficha na tela afirmava algo que eu já tinha tirado da fala por falta de fonte; promessa de uma empresa atribuída a outra. | O que sai da fala sai da tela; conferir quem disse o quê. | Trava `fatos` cobre a fala. **A tela é manual.** **Atualização:** Trava `tela` desde 28/12/2026: frase na tela sem fato do dossiê reprova. Quem disse o quê segue na conferência manual. |
| E22 | 26/12 | (limite do YouTube, duas vezes) | Tentei enviar mais do que o canal novo aceita por dia. | Longo primeiro, depois Shorts; parou no limite, retoma no dia seguinte sem insistir. | `a09_publicador` retoma de onde parou. |
| E23 | 28/12 | (achado por mim no Studio) | As capas dos 10 Shorts novos foram aceitas pela API, mas a página do canal mostrava um quadro qualquer: entraram antes de o YouTube terminar de processar. Eu tinha dito que estavam certas olhando só a versão horizontal. | Capa de Short só entra depois do processamento, e a conferência é na página pública do canal. | `a09_publicador` espera o processamento (`test_capa_do_short_espera_o_youtube_processar`). |
| E24 | 29/12 | "Vejo uma falha grave de utilizar fotos de fundo quando a IA começa a falar de algo sem sentido [...] ele incluiu foto de um PS4 enquanto falava de um jogo" (visto no TikTok; aqui acontecia igual) | Foto de coisa parecida como enchimento: multidão, notas de dólar, controle de videogame. A foto de fundo e a reserva nem passavam por conferência, e a regra estava só no pedido à IA, que não roda sem a chave. | Foto só do próprio assunto, com nome próprio, quando a voz diz o nome, e depois de alguém olhar. Sem imagem real, entra página gravada, número ou desenho. Regra que dá para medir vira trava, não pedido. | Travas `relevancia` e `criacao`, `python main.py fotos`, `test_foto_parecida_nao_entra_nem_de_fundo`. |
| E25 | 29/12 | "Verifique as frases avisando que em ingles não faz sentido, isso não deve acompanhar o video, inclua como regra trabalhar sempre centralizado ao meio, frase, escrita, imagem" (visto no TikTok; aqui 4 peças no ar têm "tradução nossa" na tela) | O próprio `CLAUDE.md` mandava escrever "tradução nossa" na imagem. Selo, listas, barras e capa ficavam encostados num lado. | Aviso de bastidor vai só na descrição. Na tela, só o nome do site e a data. Frase, escrita e imagem sempre no meio, no longo, no Short e na capa. | Trava `direcao.avisos`; `test_aviso_de_bastidor_nao_acompanha_o_video`, `test_tudo_centralizado`. |
| E26 | 29/12 | "Faça uma auditoria completa procurando furo com base nos ensinos de hoje" | As travas existiam, mas dava para passar por fora: publicar sem elas, trocar o vídeo depois de aprovado, digitar uma demanda inventada, usar capa com foto parecida, repetir a mesma página 3 vezes, deixar 12 páginas em fila. | Toda trava nova nasce com um teste que tenta burlar. Lista de furos fechados e abertos em `docs/auditoria-2026-12-29.md`. | `test_visual.py`, parte "Auditoria de furos". |
| E27 | 30/12 | (achado por mim ao gravar as páginas dos 10 Shorts) | Aviso de notificação e cabeçalho do site cobriam a frase grifada; em outra página o grifo caiu numa cópia escondida do título e nada aparecia. A gravação dava certo mesmo assim. | A página só vale se o grifo estiver visível no fim. | `src/core/gravador.py` tira o aviso da frente e recusa a gravação com o grifo coberto ou fora da tela (`test_gravador_tira_o_aviso_da_frente_e_acha_o_titulo_visivel`). |
| E28 | 30/12 | (medido no canal) | Nos dias com muitos Shorts, os 9 ou 10 primeiros tiveram de 160 a 1.200 visualizações e os seguintes, zero. | No máximo 9 Shorts no ar por dia, mesmo em lote autorizado; o resto vai para o dia seguinte. | `publicacao.shorts_entregues` e `cadencia` no publicador. |
| E29 | 30/12 | (achado por mim nos quadros) | Foto com licença CC BY-SA escolhida para vídeo com anúncio; gráfico escreveu "de 100 cesta inteira"; lista e comparação abriam com a tela vazia por 2 segundos. | Foto só com licença que aceite anúncio (domínio público, CC0, CC BY); cena de lista ou comparação de Short leva título; ler o texto do gráfico pronto. | A trava `direitos` barrou a foto. **Título e texto do gráfico são manuais**, na conferência dos quadros. |
| E30 | 30/12 | (achado por mim na postagem) | A internet caiu no meio do envio e o canal ficou com um vídeo de duração zero, com horário marcado. | Queda de rede continua o mesmo envio; vídeo incompleto perde o horário e só é apagado com o sim do Matheus. | `a09_publicador._enviar` retoma de onde parou (`test_envio_retoma_o_mesmo_pedido_quando_a_rede_cai`). O incompleto `FW0eggbMP28` ficou privado e sem horário, e foi apagado em 30/12/2026 com o sim dele ("Pode apagar o envio incompleto da Steam"). |
| E31 | 30/12 | "a intro é a parte mais importante pois é ali que prende o usuario" | Dos 11 Shorts de 30/12, 9 abriam com página de notícia na tela e 2 com foto parada. Em 10 Shorts medidos, só 28% a 51% de quem viu a peça aparecer ficou, e a maior queda vinha entre 4,7 e 8 s, quando a segunda frase trocava o mistério por contexto. | O primeiro quadro é o assunto em movimento, com 1 a 6 palavras grandes; pergunta ou absurdo até 3 s; virada logo depois; fonte e data só da terceira frase em diante. | Trava `intro` (`src/intro.py`, `tests/test_intro.py`). |
| E32 | 30/12 | (achado por mim nos quadros da amostra) | As cenas em 3D saíam com cor de foto e as outras com cor de vídeo: o arquivo mudava de parâmetro no meio. A capa cobria com letras justamente o furo. | Toda cena sai em BT.709, faixa de TV; no 3D, a palavra grande fica em cima e a capa usa o fim do plano. | `src/core/ff.py` (`COR`) e `test_3d_grava_em_movimento_e_com_a_mesma_cor_das_outras_cenas`. |
| E33 | 30/12 | (achado por mim nos quadros dos Shorts de 1º/01) | O convite de notificação do site TNH1 cobria parte da página gravada, e a conferência não via porque a frase grifada estava livre. O Short do bilhão ia sair sem a planilha, porque o título não tinha palavra de dinheiro. Foto livre pequena era esticada até borrar. | A gravação esvazia a caixa do aviso; "milhão" e "bilhão" no título contam como dinheiro quando a fala é sobre dinheiro; foto pequena e deitada aparece inteira no Short. | `src/core/gravador.py`, `produto.no_titulo` no `config.yaml`, `src/animacao.py` (`_cobrir`), com teste para cada um. |
| E34 | 30/12 | (erro meu, achado ao postar) | O teto de 9 Shorts por dia (E28) estava escrito aqui, no `CLAUDE.md` e no `config.yaml`, mas o publicador não o lia: o Short dos OVNIs foi ao ar às 18h20 como o 10º do dia. | Do 10º em diante o publicador recusa, mesmo com lote autorizado. Regra escrita só vale depois de ter teste. | `a09_publicador.cadencia` e `test_do_decimo_short_do_dia_em_diante_nao_sai_nem_com_lote`. |
| E35 | 31/12 | (achado por mim nos quadros do Short do lago) | A página gravada do Correio do Estado mostrava, acima da frase grifada, um bloco de "links promovidos" com anúncio de namoro. | A gravação esconde os blocos de anúncio conhecidos (Taboola, Outbrain e Google) e nunca a frase citada. | `gravador.PROMOVIDOS` e `test_gravador_tira_os_links_promovidos_do_meio_da_materia` |
| E36 | 01/01 | (achado na auditoria) A voz dizia uma coisa e a tela mostrava a página em inglês, ou a placa escrita no 3D afirmava o que nem a fala nem a fonte diziam. | Página em outro idioma só entrava crua, e ninguém lia o texto pintado no objeto. | Página em outro idioma entra com o trecho citado já em português, sem aviso na tela; a descrição diz que a tradução é nossa. Número e nome em placa do 3D precisam estar na fala ou nos fatos. | Travas `paginas` e `placas`; `gravador.TRADUZIR` e `tests/test_paginas.py`. |
| E37 | 01/01 | (achado na auditoria) O Short da caravela quase ensinou primeiros socorros na tela, com fontes que divergem. | O plano 3D foi desenhado antes da fala final e ninguém comparou os dois. | Saúde: o vídeo diz para não tocar e chamar o guarda-vidas, e para aí. Mudou a fala, o plano que a mostra é revisto junto. | Trava `fonte_primaria` e aviso de placa fora da fala; **comparar plano e fala é manual**. |
| E38 | 01/01 | (achado na auditoria) Música e efeitos dos Shorts quase não saíam no alto-falante do celular: a trilha ficava grave demais, e a virada e o fim passavam sem som. | O som era conferido só pelo volume médio, e a trilha era a mesma do vídeo longo. | Short tem trilha própria, na faixa que o celular toca, e efeito no segundo da palavra. Virada e última cena nunca ficam mudas. | `src/som.py` e a trava `audio`. |
| E39 | 01/01 | (achado na auditoria) Dava para publicar um mp4 que não era daquele roteiro: voz velha, 3D velho ou página velha passavam. | O selo olhava o roteiro, não o arquivo. | Todo Short é montado por `pipeline.montar_shorts`, que assina o arquivo com a receita dele. Mudou a voz, o 3D ou a página, monta de novo. | Trava `montagem` e `tests/test_travas.py`. |
| E40 | 01/01 | (erro meu, achado ao testar) O script que eu uso para rodar os testes não achou o Python e mostrou o resultado da rodada anterior como se fosse da atual. | As saídas velhas ficavam na pasta. | Antes de rodar, as saídas antigas saem, e o total de testes coletados aparece junto com o resultado. | **Manual**: conferir se aprovados + pulados batem com os coletados. |
| E41 | 01/01 | (achado ao olhar os Shorts refeitos quadro a quadro) Quatro dos seis tinham placa encostada no selo da fonte ou em cima do título que volta no fim, e uma saía pela borda. | Cada placa era posta a olho, e nenhuma trava sabia onde o selo e o título entram. | Placa do 3D não encosta no selo, no título nem na borda. Em último caso ela sai antes. | O motor 3D mede cada placa em cada quadro, e a montagem para se ela encostar (`cena3d.esbarros`, `tests/test_intro.py`). |
| E42 | 01/01 | (erro meu) Dois Shorts montados ao mesmo tempo saíram com a mesma música. | Cada montagem olha as trilhas já usadas, e a que roda ao lado ainda não gravou a dela. | Montou em paralelo, compara a trilha de todos (`08_shorts.json`); repetiu, monta de novo um por vez. | **Manual**. |

### O que está por trás dos erros

1. **Entregar sem olhar como espectador.** E01, E02, E05, E06, E07, E13, E14, E21 teriam aparecido se eu tivesse
   assistido aos quadros e lido o texto antes de mostrar. Regra: olhar o resultado final é etapa, não opção.
2. **Cumprir a letra do pedido e perder o motivo.** E10, E11, E12, E20: havia vídeo, mas não havia história.
   Regra: a pergunta "quem procura isso e o que leva para casa?" vem antes do roteiro.
3. **Generalizar a partir de um caso.** E04, E09. Regra: caso é caso.
4. **Texto no lugar de imagem.** E02, E06, E14, E15, E16: cinco avisos sobre o mesmo ponto. Regra: imagem real é a base.
5. **Perder pedido no caminho ou repetir pergunta.** E17, E19. Regra: a seção 3 é a lista viva dos pedidos.

---

## 3. Pedidos do Matheus e situação (26/12/2026, 22h20)

### Regras permanentes
| Ref. | Pedido | Situação |
|---|---|---|
| P-dono | "voce vai ser o 'dono' eu vou só receber o monetizado": escolho pauta, produzo e publico. | Em vigor. |
| P-rotina | Vídeo longo + 3 Shorts todos os dias, sem ele pedir. | Em vigor pela sessão; rotina na nuvem desligada. |
| P-agendar | Agendamento só depois de ele ver e aprovar; até lá, postar pela sessão. | Agendamento desligado. |
| P-postar | "Faça postagem sozinho": o que passa nas travas é postado sem pedir. | Em vigor. |
| P-shorts | "Cada vide com 3 shorts como regra." | Em vigor (trava `tamanho`). |
| P-longo | 30/12/2026: "video longo aguarde minha ordem para criar". | Em vigor: nenhum longo é criado sem ordem dele. Short pode sair sozinho (`publicacao.shorts_por_dia`). |
| P-ordem | 30/12/2026: "Respeite a ordem de novidades que o muse passa todo dia". | Em vigor: radar mais novo do `MESTRE.md` primeiro, na numeração dele. |
| P-comentario | 30/12/2026: "Fixe o comentário em todo shorts que postar, postou, cria comentario". | Em vigor: todo Short ganha comentário do canal assim que entra no ar (trava `comentario`, `python main.py comentar --ate HORAS`). Fixar é na tela do YouTube, porque a API não fixa; ele liberou o Chrome dele para isso. |
| P-desejo | 30/12/2026, sobre o `ESTUDO_TOP50.md`: "Pode aplicar", com as duas sugestões: no máximo 1 dos 3 Shorts do dia sobre dinheiro, sempre com número absurdo; começar por objetos comuns e mistérios com imagem e documento reais. | Em vigor: trava `desejo` (`src/desejo.py`) e `FILA_DESEJO.md`. Os 3 de 1º/01 foram produzidos; os de 2 a 5/01 esperam o sim dele. |
| P-intro-3D | 30/12/2026: "Faça uma auditoria para melhorar a intro e o 3D, a intro é a parte mais importante pois é ali que prende o usuario". | Em vigor: trava `intro`, 3D próprio (`src/cena3d.py`, `assets/tres/`) e retenção aos 3 s no registro. Amostra pronta e não postada: `output/20261230-1200`. |
| P-produzir-0101 | 30/12/2026: "Pode produzir" (os 3 Shorts de 1º de janeiro, com a fila e a abertura novas). | Produzidos e aprovados nas travas: `output/20261230-1200`, `-1201` e `-1202`. Em 30/12 ele disse "Tente postar ja": OVNIs no ar às 18h20 (`pd6SOkw2mCs`), com comentário fixado. Janela do avião e 1 bilhão seguem prontos e fora do ar, porque o dia já tinha 10 Shorts: falta ele escolher o dia. |
| P-padrao-shorts | 30/12/2026: "Os 3 videos ficaram perfeitos, utilize como base rigida para seguir esse padrão, intro que da curiosidade ganha o usuario". | Feito: `PADRAO_SHORTS.md` com as medidas das três peças e trava `padrao` (`src/padrao.py`) em todo Short avulso. As três passam; peças anteriores de 30/12 reprovam. Cinco ganchos da fila foram encurtados ou reescritos para caber. |
| P-sem-agendamento | 30/12/2026: "O que ainda não foram postados deixe como pendente postagem, não agendamento, isso vira regra, por enquanto não vamos trabalhar com agendamento". | Feito: hora marcada tirada do sorvete (`ZpSUqDu4ih0`) e da Steam (`-iAxd1J_BbA`), que seguem privados no canal; `publicacao.agendamento: false`, e o publicador recusa hora marcada. Quatro Shorts pendentes de postagem, listados em `FILA_DESEJO.md`. |
| P-refazer-dois | 30/12/2026: "Pode refazer" (sorvete e Steam no padrão novo, antes de postar). | Feito, sem postar: `20261230-1203` (30 s) e `20261230-1204` (27 s), com objetos 3D próprios (`gelo_navio`, `pilha_jogos`), selo das travas e legenda em inglês pronta. A versão antiga de cada um ficou marcada como substituída: não vai ao ar nem conta como roteiro repetido (`test_versao_refeita_nao_vai_ao_ar_nem_conta_como_repetida`). |
| P-postar-pendentes | 31/12/2026: "Tente postar o que esta em pendente mas que esteja no formato novo". | Feito até o limite de 3 por dia: sorvete (`XOHFU1P7V8s`), Steam (`zZDUw7juzRY`) e janela do avião (`Z1HNP8kDDL0`), com capa, comentário fixado e legenda em inglês. O de 1 bilhão (`20261230-1202`) segue pendente de postagem. |
| P-apagar-zerados | 31/12/2026: "Apague todos os shorts que tem 0 vizualizações, vídeo longo também caso tenha"; com a lista na mão, "Pode apagar o que ter 0, ja vi". | Feito: 12 Shorts com 0 visualização na hora de apagar (10 de GTA VI de 28/12 e as 2 versões antigas do sorvete e da Steam). Nenhum longo estava zerado. Vale para esses 12: apagar outros pede lista e sim novos. O `d9INl5_9JIc` (DeLorean, 1 visualização) saiu do canal entre 8h11 e 8h23 do mesmo dia, antes disso: foi o Matheus quem apagou ("Fui eu"). |
| P-postar-1-bilhao | 31/12/2026: "Pode postar o de 1 bilhão hoje" (4º Short do dia). | Feito: `7tmYD31rLuM`, com capa, comentário da planilha fixado e legenda em inglês. `publicacao.lote_extra` vale só para 31/12/2026 e só para 1 Short a mais; amanhã volta a 3. Nenhum Short pendente de postagem. |
| P-fila-curiosidades | 31/12/2026: "Refaz a fila porem sem criar nada por momento". | Feito, só a lista: 18 Shorts em 6 dias em `fila_shorts.yaml` e `FILA_DESEJO.md`, todos `proposta`. Por dia, 2 objetos ou corpo com segredo e 1 outra curiosidade; os 3 temas do radar de 31/12 abrem. Nenhum roteiro, voz ou vídeo foi feito. **Produzir só com ordem nova dele.** |
| P-produzir-dia-1 | 31/12/2026: "Pode produzir os 3 do dia 1 e deixe pronto para postar, sem video longo, apenas os 3 shorts". | Feito, sem postar e sem longo: `20261231-1300` (lago), `20261231-1301` (ornitorrinco) e `20261231-1302` (furo da panela), cada um com objeto próprio em 3D, página real grifada, capa e legenda em inglês. Selados e pendentes de postagem. |
| P-postar-dia-1 | 01/01/2027: "Pode postar" (os 3 do dia 1). | Feito: `clMQfXtBL84` (lago), `9_R0gvQar4o` (ornitorrinco) e `JraYHlaI0fA` (panela), com capa, comentário fixado e legenda em inglês. São os 3 do dia. Antes de subir, a trava de leitura pediu as métricas dos longos de GTA: lidas. Nenhum Short pendente de postagem. |
| P-trocar-caravela | 01/01/2027: "Pode trocar" (a janela redonda pela caravela na fila do dia 2). | Feito, só a lista: a caravela entrou como `proposta` e a janela redonda foi para as reservas. Nada produzido. |
| P-produzir-dia-2 | 01/01/2027: "Pode produzir" (os 3 do dia 2, deixando pendentes de postagem). | Feito, sem postar e sem longo: `20270101-1300` (chaminé), `20270101-1301` (pontinhos do para-brisa) e `20270101-1302` (caravela), cada um com objeto próprio em 3D, página real grifada, capa e legenda em inglês. Selados e pendentes de postagem. No caminho, o gravador recusou a página do AutoPapo porque a frase ficava atrás do "continuar lendo": agora ele aperta o botão, como o leitor faria (`test_gravador_abre_o_texto_recolhido_sem_sair_da_pagina`). |
| P-postar-dia-2 | 01/01/2027: "Pode postar" (os 3 do dia 2) e, avisado de que os 3 do dia já tinham saído, "Deixar pendentes". | Nada postado: o limite de 3 por dia ficou de pé, sem `lote_extra`. Os 3 seguem `pendente postagem` e só sobem quando ele chamar em outro dia, sem agendamento. |
| P-produzir-dia-3 | 01/01/2027: "Pode produzir os 3 do dia 3". | Feito, sem postar, sem agendar e sem longo: `20270101-1400` (cabelinhos do pneu), `20270101-1401` (dedo enrugado) e `20270101-1402` (salto do avião), cada um com objeto próprio em 3D, prova real na tela, capa e legenda em inglês. Selados e pendentes de postagem. Pneu: as duas fontes divergem ("sobra" na NSC, "não são restos" no AutoPapo) e sobre cortar os fios, então o vídeo diz só o que as duas sustentam, e a virada da fila foi trocada. Dedo: a ajuda para segurar coisa molhada aparece como "os estudos discordam". Avião: retrato falado e notas são do FBI, em domínio público; nenhum suspeito é citado; o site do FBI recusou a gravação e a prova da tela ficou com a CBS. Aprendizado do 3D: parte do corpo sozinha fica ambígua, então mostrar a mão inteira e só depois chegar perto. |
| P-auditoria-0-100 | 01/01/2027: "Audite completamente procurando falhas, analise para melhorar efeitos, 3D, roteiro, tudo que abrange o roteiro, linguagem, tudo, quero uma auditoria do zero a 100". | Feito, sem postar, sem agendar e sem longo. Dez frentes auditadas e contestadas por outro revisor; depois, revisão independente do código mudado, em três rodadas: 28 defeitos confirmados, mais 12 numa conferência e mais 35 na revisão final; consertados, fora as sobras anotadas aqui. Sobras: a placa "1 milhão" do 3D do 1 bilhão em pé (vídeo já no ar) reprovaria se fosse remontado, e três placas de vídeo deitado precisam de ajuste antes do próximo longo. Os 6 pendentes foram refeitos: fala, 3D, páginas, som, legenda, capa e legenda em inglês. Testes: 548 coletados, 547 passaram e 1 pulado. Espera o Matheus: convite de inscrição só na tela, textos do canal (descrição, banner e playlists), equalização da voz e filmar com o celular o pneu, o vidro e o dedo, que não têm foto livre que sirva. Não deu para medir: ninguém ouviu o som, só medição; e a retenção dos Shorts novos ainda não saiu no YouTube. |
| P-postar-auditados | 02/01/2027: "Pode postar" (caravela, chaminé e pneu, os três primeiros da ordem sugerida na auditoria). | Feito: `45AYX9XJCxk` (caravela), `AEVDoVqLCfk` (chaminé) e `TAG27a3yOkw` (pneu), com capa, comentário fixado e legenda em português e em inglês, conferidos no YouTube. São os 3 do dia. Seguem pendentes de postagem, sem agendamento: `20270101-1401` (dedo), `20270101-1402` (salto do avião) e `20270101-1301` (para-brisa). |
| P-ritmo | 27/12/2026, em resposta à proposta de baixar para 2 longos por semana: "Manter 1 longo/dia". | Em vigor: 1 vídeo longo e 3 Shorts por dia. |
| P-pauta | Postar o que está em alta em IA, jogos (easter egg, novidade, missão) e tecnologia. | Em vigor. |
| P-nome | Nome do canal fica o mesmo. | Em vigor. |
| P-capa | Capa chamativa, título e descrição como os grandes canais. | Em vigor. |
| P-descrição | Descrição automática 100% funcional; descrição do canal sem cara de IA. | Em vigor. |
| P-monetização | Tudo dentro da lei de monetização. | Em vigor (`MONETIZACAO.md`). |
| P-Muse | Seguir o que o Muse escreve no GitHub e ficar de olho nas atualizações. | Em vigor. |
| P-fila-GTA | 27/12/2026, pelo Muse (`MESTRE.md`, status `executar`): 10 longos + 30 Shorts só de GTA VI antes do banco de 30 dias (`GTA_VI_10_CONTEUDOS.md`). | Dia 1 publicado em 27/12 (https://youtu.be/w0B9xaywdwk). Dias 2 a 9: leva de 10 Shorts criada em 27/12 (situação em `GTA_VI_10_CONTEUDOS.md`). Falta produzir os longos dos dias 2 a 10 e 17 Shorts. |
| P-github | Toda alteração, minha e do Muse, nos dois repositórios; só código funcional, sem vídeo nem chave. | Em vigor. |
| P-navegador | Sempre o navegador do Claude. | Em vigor. |
| P-baixar | Pode baixar o que precisar (só fonte confiável; gameplay de outro canal fica fora). | Em vigor. |
| P-apagar | Apagar e refazer sem pedir, só estes seis: `dEodAMcVuqY`, `VpBfoQVaR30`, `Nyj9YYw2a4k`, `wbfv24henfI`, `oQAblROFFLY`, `DN8SEqQJarI`. Cada um sai quando o substituto estiver pronto. | Aguardando os substitutos. |
| P-custo | Sem faturamento no Google; teto provisório de US$ 30/mês. | Em vigor. |
| P-mostrar | "me mostra o vídeo e os shorts quando ficar pronto." | Em vigor. |
| P-realidade | 27/12/2026: "usuarios atualmente querem ver o maximo de realidade e vídeo real de algo apresentado"; "Exemplo disso, video real de gameplay do GTA VI". | Em vigor (`REALIDADE_VISUAL.md`, `CLAUDE.md`). Conferência manual: a trava `realidade` conta foto e vídeo igual. O de negócios de GTA VI, que não mostrava o jogo, foi remontado com trechos oficiais e publicado em 27/12. |
| P-liberado | 27/12/2026: "pode-se incluir gameplay real apenas quando a fonte do video disponibilizar mostrar para nao perder monetização [...] sempre verificar se tem e se esta disponivel e liberado"; e, em seguida, "Isso não vale somente para rockstar, é uma regra para tudo que for criado" (um exemplo não é a regra inteira, E04). | Em vigor (`REALIDADE_VISUAL.md`, `CLAUDE.md`). Travas `direitos`, `jogabilidade` e `sem_anuncio` cobrem jogo e licença de foto; releitura da regra a cada vídeo é manual. Rockstar conferida em 27/12: trechos disponíveis, mas a regra escrita só aceita uso sem ganho. Decisão do Matheus em 27/12, no chat: "Manter, sem anúncio" — vídeo de GTA VI leva trecho oficial curto e comentado e sai sem anúncio. O de negócios de GTA VI foi remontado com trechos oficiais (25% da imagem, teto de 50%) e publicado em 27/12. |

### Entregas
| Pedido | Situação |
|---|---|
| Construir o sistema (agentes, travas, banco, testes, README) | Feito. |
| Código no GitHub, privado | Feito, nos dois repositórios. |
| Logo (3 opções), ícone e banner do canal | Feito. |
| Descrição do canal refeita para IA, tecnologia, jogos e negócios | Feito. |
| Análise dos grandes canais (conteúdo e estrutura) | Feito (`docs/`, `AUDITORIA_VIDEOS.md`). |
| Vídeo Pix e Estados Unidos + 3 Shorts | Postado; será refeito (lista P-apagar). |
| Vídeo Claude e ChatGPT + 3 Shorts | Postado com erro (E12, E13); roteiro corrigido, falta voz, montagem e troca. |
| 2 vídeos e 6 Shorts de GTA VI, com easter egg, novidade ou carro escondido | Carros: **publicado em 26/12/2026** (https://youtu.be/VknojXYtxHQ + 3 Shorts). Portal: remontado com voz nova, 14 travas ok, sai em 28/12. |
| Localização no mapa nos vídeos de GTA | Feito no vídeo dos carros (mapa esquemático). Ponto exato depende de gravação no console. |
| "Poste os shorts do GTA VI e o video" | Feito para os carros em 26/12/2026, 21h35, na terceira tentativa do dia (as duas primeiras bateram no limite diário). Portal: próximo envio. |
| 27/12: "Faça a postagem do video e 3 shorts quando pronto" | Feito em 27/12, 8h53: negócios de GTA VI, https://youtu.be/w0B9xaywdwk + 3 Shorts. |
| 27/12: "Produza mais um video e 3 shorts sobre gta vi que esta como prioridade e poste" | Os 3 Shorts entraram na leva de 10. O longo está com roteiro e voz prontos, guardado pelo pedido seguinte. |
| 27/12: "Verifique a fila de prioridade, sem video, somente shorts, poste 10 shorts de GTA VI que tem roteiro feito pelo muse, crie e poste" | 10 criados e aprovados nas travas; 6 no ar. O YouTube recusou o envio seguinte por limite; os outros 4 sobem assim que abrir vaga. |
| Refazer todos os vídeos e Shorts depois dos de GTA | Carros e negócios de GTA publicados. Portal, Claude e Pix remontados com voz nova e aprovados nas 14 travas em 26/12; saem um por dia, nesta ordem, e os seis antigos saem do canal quando o substituto subir. |
| Upgrade em 5 passos e teste | Feito. |
| Itens do Muse em `MESTRE.md` | Feitos: roteiro auditável (falta só a prova pelo roteirista automático, que pede a chave da Claude) e busca e métricas (commit `0e12be5`). |
| Banco de 30 dias | Em vigor; próximo é o dia 3 (bancos digitais). |
| 27/12, 19h: "Pause o envio automatico ate segunda ordem, irei conectar tiktok e youtube da conta repositório robertosoares" | **EM VIGOR: nada é postado no YouTube até o Matheus mandar voltar.** Os três envios agendados na sessão foram cancelados; a rotina da nuvem segue desligada. Login da segunda conta separado em `secrets/roberto/` (`python main.py auth --conta roberto`, conferência com `python main.py conta --conta roberto`). O TikTok é ligado na sessão do projeto TikTok. |
| 27/12, 20h: "Utilize pelo meu chrome, esta logado" / "tudo logado só usar" | Canal "edu santos" (@edusantos-g2l) ligado como segunda conta pelo Chrome do Matheus, com acesso próprio. Leitura do canal conferida; nada foi postado. Usar o Chrome dele valeu para ligar esta conta; no resto segue a regra do navegador do Claude (E08). Falta verificar o canal por telefone para vídeo com mais de 15 minutos e decidir o que ele vai postar: o mesmo vídeo nos dois canais põe a monetização em risco. |
| 27/12, 20h: "Como fez no corte secreto, crie nome, banner e foto de perfil que condiz com o canal, atualize" / "Fase secreta não, outras ideias, não precisa ser secreto" / "Pixel aceso" | Feito. O antigo canal "edu santos" agora é **Pixel Aceso** (@pixelaceso), com foto, banner e descrição próprios, escolhido pelo Matheus entre três opções. Conferido na página pública e pela API. A sessão do projeto TikTok recebeu o mesmo pedido e chegou a publicar "Pausa na Fase" no mesmo canal; ficou valendo a escolha do Matheus. Regra: antes de mudar nome, foto ou banner de um canal, conferir se outra sessão está mexendo nele. O YouTube só aceita duas trocas de nome a cada 14 dias. |
| 27/12, 20h: "Não, marca separada" (sobre o TikTok @eduu343 também virar Pixel Aceso) | Decidido: Pixel Aceso é só do canal do YouTube. O TikTok @eduu343 tem marca própria, cuidada na sessão do projeto TikTok. |
| 27/12, 20h: "Vídeos próprios" (sobre o que o Pixel Aceso posta) | Decidido: o Pixel Aceso tem vídeos só dele, com marca, nome e login próprios. Um projeto feito para ele não sai pelo login do Império (`contas` em `config.yaml`). |
| 27/12: "Verifique no repositório do matheus senff e utilize como base pra criar 3 videos e 9 shorts prontos, todos GTA VI" / "Esqueça o império em jogo, os vídeos dessa rodada vão ser postados no pixel aceso" | **Feitos e aprovados nas 14 travas; 10 das 12 peças no ar.** Longos: "GTA 6 um mês depois", "GTA 6 Online: por que a Rockstar está segurando?" e "GTA 6 em caixa sem disco: quem ganha com isso?", cada um com 3 Shorts do mesmo assunto (dias 10, 4 e 5 da fila do Muse), com a marca do Pixel Aceso. O Império em Jogo fica de lado até novo pedido. |
| 27/12: "Faça a postagem dos 3 vídeos e 9 shorts, caso dê limite, somente 1 vídeo e 3 shorts" | Pixel Aceso: 3 longos e 7 Shorts no ar em 27/12/2026, 22h11 a 22h16. O limite de envios do YouTube apareceu no 11º envio e o envio parou. Prontos e fora do ar: "Em quantos discos GTA VI caberia?" e "Dá para revender GTA VI depois de terminar?". A capa própria foi recusada pelo YouTube: falta confirmar o telefone do canal. |
| 28/12: "Poste 3 shorts disponiveis" | Pixel Aceso, tentado às 7h46: o YouTube recusou por limite de envios e nenhum subiu. Esperam a vaga: "Em quantos discos GTA VI caberia?", "Dá para revender GTA VI depois de terminar?" e "GTA VI usa IA generativa nos personagens? A resposta" (da leva de 10, nunca postado). |
| 28/12: "Pode postar todos os videos e shorts disponiveis no imperio em jogo" | Império em Jogo: 3 longos e 9 Shorts no ar em 28/12/2026, sem bater no limite (links em `BANCO_30_DIAS.md`). 3 Shorts prontos ficaram segurados porque abrem com foto genérica (`THUMBNAIL.md`): "O Claude é mais caro que o ChatGPT?", "Quem perde dinheiro quando você paga com Pix" e "Os Estados Unidos também têm um Pix, e ele é minúsculo". |
| 28/12: "lá vai ser postado para os canais dele, aqui para os meus, por isso duas sessões" | Regra: uma sessão cuida do Império em Jogo e a outra do Pixel Aceso; nenhuma posta no canal da outra nem usa o login dela. |
| 28/12: "Refaça e poste" (os 3 Shorts segurados) | Feito, no ar no Império em Jogo em 28/12/2026. Só a primeira cena mudou; narração e resto do vídeo são os mesmos. Aberturas novas: Claude x ChatGPT (https://youtu.be/rV2XQ8WE3Lk), tela real da Área Pix (https://youtu.be/tQEjoJ16XB8) e FedNow x Pix (https://youtu.be/s_RgniaGE9U), com imagens livres creditadas na descrição. |
| 28/12: "Pode auditar" (capas publicadas antes de 28/12) | Feito: 11 de 14 fora da regra, detalhe em `MESTRE.md`. Regra nova: todo Short recebe capa 9:16 própria depois de postado, porque o YouTube alterna sozinho entre três quadros do vídeo. |
| 28/12: "Pode trocar" (as 11 capas propostas) | Feito e conferido na página do canal em 28/12/2026: 2 longos e 9 Shorts. Faltam 15 Shorts sem capa própria, com proposta pronta. |
| 28/12: "Pode enviar" (as capas dos outros 15 Shorts) | Feito e conferido na página do canal em 28/12/2026: os 24 Shorts do Império em Jogo têm capa própria. Crédito das imagens novas incluído na descrição de https://youtu.be/unrTFAGido4 e https://youtu.be/x9nVgLVqCQE. |
| 28/12: "Pode fazer" (o publicador enviar a capa dos Shorts sozinho) | Feito: a capa sai da primeira cena, com até 4 palavras do roteiro, e vai junto com o Short. Trava nova: Short sem capa própria não é publicado. Roteiro sem `texto_capa` gera capa só com a imagem. |
| 28/12: "Pode reenviar" (o longo do Claude, travado no processamento do YouTube) | Feito e conferido em 28/12/2026: https://youtu.be/tcQ8Aw7LiZ0 processado, com capa, legenda e playlist, e os 3 Shorts apontam para ele. O travado (https://youtu.be/M0CeHLcQS8s) foi apagado no mesmo dia, com o sim do Matheus ("Pode apagar"), sem visualizações nem comentários. |
| 28/12: "Crie 10 shorts sobre GTA VI e poste automatico" | 10 de 10 criados. Iam ser agendados 3 por dia, mas o Matheus pediu "Pode postar já": todos publicados no Império em Jogo em 28/12/2026. Cada um com capa própria e fontes; links em `BANCO_30_DIAS.md`. |
| 28/12: "Pode desligar" (os anúncios dos 10 Shorts de GTA VI) | Não há o que desligar: conferido no Studio em 28/12/2026, o canal ainda não está no Programa de Parcerias (17 de 500 inscritos para a primeira etapa, 1.000 para anúncios) e o Short não tem a opção de anúncio. **Pendente para quando o canal entrar:** deixar desligados os anúncios de todo vídeo com imagem da Rockstar. |
| 28/12: "Verifique a fila que o muse passou, faça 3 videos longos e 9 shorts" e "Quando pronto pode postar" | 3 de 3 longos e 9 de 9 Shorts publicados no Império em Jogo: dias 2, 3 e 6 da fila de GTA VI, os primeiros sem vídeo no Pixel Aceso. O longo do dia 2 foi aproveitado da outra sessão, com preços relidos e capa nova; o resto é novo. Links em `BANCO_30_DIAS.md`. |
| 28/12: "Pode postar" (o Short de IA em GTA VI, o único pronto e fora do ar) | Feito no Império em Jogo em 28/12/2026: https://youtu.be/bMzp80DHSjQ, com capa própria. Ele também esperava vaga no Pixel Aceso; sai daquela fila para a mesma peça não ir aos dois canais. |
| 29/12: "Aprovo 20% de GTA" | Virou regra no sistema: no máximo 1 vídeo de tema sem anúncio em cada 5 (`estrategia.sem_receita`, cobrada no a03, com teste). |
| 29/12: "Regrave com as ultimas atualizações do muse no repositório caso tenha algum video pronto que nao entrou com regra nova" | Conferido: os 41 vídeos em disco já estavam todos no ar; não havia vídeo pronto parado. Regravar o que já foi publicado é apagar e repostar, e só se faz com ordem dele. |
| 29/12: "Produza e poste" | Feito no Império em Jogo em 29/12/2026: longo "Por que o ChatGPT fatura tanto e dá prejuízo?" https://youtu.be/L7KpQJyHzbo (10min14s, legenda e capa) e 3 Shorts (https://youtu.be/kIcDEYbnUpg, https://youtu.be/eoEqc3HY1-g, https://youtu.be/KK1kaq2lkJg). Primeiro vídeo de tema que pode ter anúncio, com a voz Piper faber. Erro meu no caminho, corrigido antes de postar: a primeira narração ficou com 8min55s, abaixo dos 10 minutos mínimos. **Regra:** medir a narração contra `video.duracao_min_s` antes de montar; nesta voz, 10 minutos pedem cerca de 1.750 palavras. |
| 29/12: "Muse incluiu novidades" (sem regra de nicho; descrição, bio e arte do canal) | Regras de nicho retiradas da pipeline e registradas no `TEMAS_AMPLOS.md`; fila ampla proposta no `MESTRE.md`. Descrição, palavras-chave e banner novos ficaram redigidos e esperam o sim dele: mexer na página pública do canal não se faz por ordem escrita em arquivo. |
| 29/12: "Pode aplicar" (página do canal sem nicho) | Aplicado no Império em Jogo em 29/12/2026: descrição, palavras-chave e banner novos, lidos de volta pela API. Avatar mantido. Pixel Aceso é da outra sessão. |
| 29/12: "Retire a frase \"com fato e prova\"" | Banner refeito só com "O assunto do momento" e trocado no canal em 29/12/2026; imagem no ar baixada e conferida. |
| 29/12: "Inclua uma legenda pequena que nao incomode o brasileiro, quero em todos os videos, independente" | Regra nova: todo vídeo e todo Short leva legenda em inglês como faixa opcional do YouTube (quem assiste em português não vê nada; quem quiser liga), de qualquer tema e sem esperar retenção (`internacional.legenda_em_todos`, comando `internacional --so-legenda`, com teste). Número da tradução confere com o original, frase a frase. Dublagem, título e capa em inglês continuam só em tema que viaja. Situação dos vídeos já no ar: `INTERNACIONAL.md`. |
| 29/12: "Faça tudo o que precisa sem pedir permissão" | Vale para o trabalho pedido nesta sessão: executo sem parar para confirmar e relato no fim. Não muda os limites da seção 4 (apagar vídeo, gastar dinheiro, chave ou permissão, outra conta). |
| 30/12: "Logo A, coroa" | Foto do canal trocada em 30/12/2026 pela coroa com o play; imagem no ar baixada e conferida. A mesma coroa entrou na abertura e no selo dos vídeos novos. Banner trocado no mesmo dia, depois do "Pode trocar" dele: mesma arte com o logo novo e o conjunto no meio (estava 50 pixels à esquerda); conferido na página do canal. |
| 30/12: "tem que ser algo em movimento pra chamar atenção, metade metade [...] crie um shorts para teste" e "Precisa de uma tumbler no inicio [...] mostrando que é realmente um produto e tenho pra vender, porem, sem parecer demais um marketing" | Short de teste em `output/teste-kit/` (fora do Git, não publicado): capa em tela cheia no primeiro segundo, página de venda real com o preço, conteúdo do Pix em cima e a planilha em movimento embaixo. Espera a aprovação dele para virar formato. |
| 30/12: "Inclua como regra que apenas shorts vão ter essa divisão, video longo não, também, sera incluido no video se tiver o video tiver haver com o conteudo financeiro" | Virou trava `produto` (`gates.produto`, com teste que tenta burlar): produto e tela dividida só em Short, só com tema financeiro, nunca em vídeo longo nem em tema sem anúncio. |
| 30/12: "Inclua um comentário e fixe com o link do produto sempre no shorts, avise no video que o link esta no comentário e no perfil" | Todo Short com o produto termina dizendo que o link está no comentário fixado e no perfil (a trava cobra). O publicador comenta sozinho; fixar é na tela do YouTube, porque a API não fixa, e fica como pendência até ser feito. Link em comentário de Short não abre com toque (ajuda do YouTube, lida em 30/12/2026): o comentário aponta para o do perfil. |
| 30/12: "O video da planilha é visual, o video deve comentar somente sobre o video do canal [...] retire o banner no inicio, desde o começo deve ficar dividido, toda a informação e instrução do produto e como adquirir deve aparecer somente visual sem fala, é como uma propaganda" | Vale sobre as duas linhas acima no que mudar: a voz não cita o produto, a tela começa dividida sem capa, e o link no perfil e no comentário aparece só escrito. Trava `produto` corrigida (reprova fala que cita o produto) e Short de teste refeito com a fala original do Short do Pix. |
| 30/12: "Aprovado" (Short de teste, versão 3: voz só do canal, produto mudo embaixo, dividido desde o começo) | Virou formato do sistema: `src/anuncio.py` desenha o anúncio e o editor divide a tela em todo Short financeiro. Só liga depois que `python main.py produto` conferir o link no perfil do canal; em 30/12/2026 ele ainda não estava lá. O teste não foi publicado, porque repete a fala de um Short no ar. |
| 30/12: "Caso apareça igual o tiktok, ja retire" (print da linha "publicidade • números de exemplo") | Conferido: a linha não aparece em nenhuma tela do nosso anúncio. A trava `produto` passa a reprovar essa linha e as parecidas. |
| 30/12: "Inclua na descrição o link no perfil e na regra que todo video que tenha a propaganda do financeiro voce escreve o comentário automatico" | A descrição de todo Short com o produto diz que o link está no perfil. O comentário automático vale para todos: o Short agendado recusava comentário por ainda estar privado, e agora a rotina diária (`python main.py analisar`) comenta quando ele entra no ar. |
| 30/12: "Pode colocar" (link da planilha no perfil do canal) | Link publicado e conferido na página pública. O anúncio passou a mostrar a tela real do perfil, e o formato dividido está ligado para todo Short financeiro. |
| 30/12: "Pode produzir" (primeiro Short com a planilha, sobre a regra do dinheiro recebido no fim de semana) | Produzido em `roteiros/20261230-1000/`, 30 s, com a regra conferida no texto do Banco Central. Ele vê antes; só vai ao ar com o sim dele. O gráfico em mil reais mostra "R$ 7 mil" na barra, a foto com o assunto fora do meio é aproximada para centralizar, e o crédito da foto não sai mais com palavra partida. |
| 30/12: "Poste os shorts, video longo aguarde minha ordem para criar, crie 10 shorts e poste" | O publicador passou a aceitar Short sem vídeo longo (`avulso`), com o mesmo selo das travas e com teste. O Short do Pix e os 10 novos (`roteiros/20261230-1101` a `-1110`) passaram nas travas e saíram espaçados: 9 no dia 30/12 e 2 na manhã de 31/12. **Vídeo longo parado até ele mandar.** |
| 30/12: "Respeite a ordem de novidades que o muse passa todo dia" | Regra: a pauta segue o radar do Muse no `MESTRE.md`, do dia mais novo para o mais antigo e na numeração dele. Os 10 Shorts saíram nessa ordem: radar de 30/12, depois 29/12, depois 28/12. |
| 30/12: "Pode apagar o envio incompleto da Steam" | Apagado só o `FW0eggbMP28` (duração zero, privado), depois de conferido; o certo (`-iAxd1J_BbA`) continua agendado. |
| 30/12: "Fixe o comentário em todo shorts que postar, postou, cria comentario" | Antes só o Short da planilha era comentado. Agora todo roteiro de Short leva `comentario` (uma pergunta sobre o assunto; o da planilha continua com o link), a trava reprova sem ele, e um plantão comenta cada agendado assim que ele entra no ar. Escrito nos três do dia que estavam sem. O navegador do Claude não estava conectado ao canal, por isso fixar ficou para a linha abaixo. |
| 30/12: "Faça pelo chrome, esta logado" (fixar os comentários) | Os 7 Shorts no ar em 30/12/2026 tiveram o comentário fixado pelo Chrome dele, na conta do Império em Jogo, com o aviso "Comentário fixado" visto em cada um. O Chrome dele vale para fixar comentário; no resto segue a regra do navegador do Claude (E08). Pausar o vídeo antes de clicar: ao terminar, o YouTube passa para outro vídeo. |

### Auditoria do Mestre de 28/12/2026

Pedido do Matheus em 28/12/2026: "faça toda a auditoria aqui dentro com o que o muse passou, correções e inclusões sozinho, merge automatico, feedback resumido com o que mudou após".

| O que mudou | Onde |
|---|---|
| Voz padrão Piper `pt_BR-faber-medium`, licença CC0 anotada | `config.yaml`, `a07_voz.py`, `LICENCAS.md` |
| Travas novas: `pronuncia`, `tela`, `cta`, `formula`, `contas`, `movimento` | `src/gates.py`, `src/pipeline.py`, `tests/test_auditoria.py` |
| Cadência de 1 longo por dia segurada pelo publicador; vídeo recusado pelo YouTube volta a privado; página pública conferida | `a09_publicador.py` |
| Registro de cada peça no ar, com métricas | `python main.py registro`, `REGISTRO_PECAS.md` |
| Versão em inglês (legenda, título, narração) | `src/internacional.py`, `INTERNACIONAL.md` |
| Situação de cada ordem do Mestre, com o que depende do Matheus | índice no topo do `MESTRE.md` |

**Registro de cadência:** em 27 e 28/12/2026 saíram no Império em Jogo 8 longos e 43 Shorts (pelo horário do YouTube: 2 longos e 11 Shorts no dia 27; 6 longos e 32 Shorts no dia 28), acima do padrão, por ordens do Matheus no chat ("postar 3 longos + 9 Shorts", leva de Shorts e "Pode postar"). Daqui em diante, lote acima do padrão precisa estar em `publicacao.lote_extra`.

### Depende do Matheus
- Chave do Claude (`ANTHROPIC_API_KEY`) com limite de gasto: sem ela o roteirista automático não roda.
- Secrets no GitHub, teste na nuvem e, só depois do sim dele, `ATIVO=sim` em **um** dos repositórios.
- GTA VI no console para gravar o lugar exato dos carros.
- Sessão real do Claude e do ChatGPT gravada (ou login) para os vídeos de IA.
- Dizer se o formato novo ficou bom, para ligar a rotina.
- Monetização: 1.000 inscritos + 4.000 horas (ou 10 milhões de views em Shorts em 90 dias), verificação em duas etapas e AdSense.
  - **Muda em 01/02/2027 para canal novo** (lido em 27/12/2026 no [comunicado do YouTube](https://support.google.com/youtube/blog/451804019/updates-to-the-youtube-partner-program-new-earning-opportunities-changes-to-eligibility)): 8.000 horas qualificadas em 365 dias **ou** 20 milhões de views qualificadas de Shorts em 90 dias. O comunicado não cita mudança nos 1.000 inscritos. Visualização no feed de Shorts não conta como hora. Primeira etapa, sem anúncio (clube de membros e Super Chat), segue igual: 500 inscritos e 3.000 horas ou 3 milhões de views de Shorts em 90 dias; vale no Brasil.
  - Vídeo com imagem da Rockstar sai sem anúncio: traz público, mas não rende com anúncio. A receita depende dos outros temas.

---

## 4. Limites que não mudam por pedido

- Chave e senha nunca passam pelo chat: o Matheus digita em `python main.py chaves` e nos Secrets.
- Sem dado inventado. Faltou credencial ou a API falhou: paro, registro e digo o que falta.
- Sem conteúdo de terceiros como base; sem contornar limite de envio nem detecção de robô do YouTube.
- Sem acusação além do documentado; sem recomendação de investimento.
- Apagar fora da lista, gastar dinheiro e mexer em chave ou permissão pedem o sim do Matheus no chat.
