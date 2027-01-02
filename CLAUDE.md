# CLAUDE.md — Império em Jogo

Sistema automático de canal de YouTube em pt-BR **sem nicho fechado** (decisão do Matheus, 29/12/2026, `TEMAS_AMPLOS.md`): tudo o que tem público grande, com fato, número e prova na tela — pessoas públicas, futebol, entretenimento, jogos, inteligência artificial, tecnologia, negócios, Brasil e ciência. Formatos: documentários e histórias (empresas, guerras de mercado, como ganha dinheiro), notícias e novidades de IA/tecnologia com consequência prática, demonstrações e curiosidades verificadas, bastidores de agentes/automação e cultura/indústria de jogos. Tudo com pesquisa, roteiro e visual próprios. Pipeline de agentes em `src/agents/` (a01 radar → a11 reaproveitador), entrada por `python main.py` (`radar`, `dry-run`, `run`, `analisar`, `status`), configuração em `config.yaml`, segredos só em `.env` (nunca no Git).

## Base de todo pedido — LEIA ANTES DE QUALQUER TAREFA (pedido do Matheus, 26/12/2026)

O `PEDIDOS_E_ERROS.md` reúne todo pedido do Matheus e todo erro que ele apontou, com a regra que nasceu de cada um.
Antes de começar qualquer pedido, leia a seção 1 dele; antes de entregar ou postar, passe a conferência item por item.
Erro novo apontado pelo Matheus entra no arquivo no mesmo dia, com a regra, e sobe aos dois repositórios. Nunca apague linha.

## Ponte com o Mestre — LEIA EM TODA SESSÃO

Este repositório tem uma ponte com o **Mestre**, o agente pessoal do Matheus, que acompanha o projeto de fora e registra dicas, ideias que o Matheus viu e mandou para ele, e análises no arquivo **`MESTRE.md`** na raiz deste repositório.

Protocolo obrigatório no início de **toda** sessão do Claude Code neste projeto:

1. Rode `git pull` (ou avise o Matheus se houver conflito/alterações locais que impeçam) para enxergar a versão mais recente do `MESTRE.md`.
2. Leia o `MESTRE.md` inteiro e identifique os itens com status `novo` ou `pendente`.
3. Antes de qualquer outra tarefa, mostre ao Matheus um resumo curto do que há de novo/pendente na ponte, em ordem de prioridade.
4. Para cada item: se o Matheus aprovar (ou se o item estiver marcado como `executar`), implemente seguindo os critérios de aceite do próprio item. Se ele não aprovar agora, deixe o status como está — não apague nem ignore silenciosamente.
5. Ao concluir um item, atualize o status dele no `MESTRE.md` para `feito`, com data, o que foi feito e o commit/PR correspondente, e faça commit dessa atualização junto com o trabalho. Se travar, marque `bloqueado` e escreva exatamente o que falta (credencial, decisão do Matheus, erro).
6. Nunca apague entradas do `MESTRE.md`. Histórico é parte da ponte: o Mestre lê o que você marcou para saber o que já foi feito sem o Matheus precisar repetir.

## Dois repositórios, sempre iguais (pedido do Matheus, 26/12/2026)

Toda alteração vai para os dois: `Matheus-Senff/YOUTUBE` (principal, `origin`) e `robertosoares743-cyber/YOUTUBE` (`espelho`).
O Mestre só escreve no principal: a cada `git fetch` com novidade dele, repasse para o espelho com
`git push espelho origin/main:main`. Nunca use `--force`; se o espelho tiver algo que o principal não tem, pare e avise.
A variável `ATIVO` (rotina automática) só pode ser `sim` em um deles, senão o canal posta em dobro.

## Regras do projeto (não negociáveis)

- **Separação de projetos:** este repositório é só o canal do YouTube (temas amplos do `TEMAS_AMPLOS.md`, vídeo longo + Shorts). O projeto TikTok (podcast, jogos e cortes de streamers) vive no repositório `TIKTOK`, com ponte e radar próprios. Pauta de corte de streamer/podcast não entra aqui; pauta deste canal não entra lá. Não misturar conteúdo, calendário nem métricas entre os dois.
- **Preserve a base.** Melhorias entram como upgrade sobre o pipeline existente. Não reconstrua e não duplique módulo que já existe sem justificar. O tema do canal é amplo (`TEMAS_AMPLOS.md`); o que não muda são as travas de monetização abaixo.
- **Monetização é trava, não preferência.** Nunca produzir conteúdo que tire ou ameace a monetização: nada de conteúdo em massa no mesmo molde (política de conteúdo inautêntico), nada de reutilizar vídeo/áudio/gameplay/música de terceiros como base, nada de notícia falsa ou demonstração inventada de IA apresentada como fato, nada de deepfake enganoso, nada de promessa de ganho fácil, nada de clickbait que o vídeo não entrega. Tendência do Instagram é sinal de pauta e formato, nunca fonte nem material para copiar. Na dúvida entre viralizar e monetizar, monetizar ganha.
- **Originalidade e monetização:** tendência e estrutura de vídeos de referência inspiram pauta e molde; tese, roteiro, pesquisa e visual são criação própria. Nada de copiar, traduzir ou parafrasear de perto conteúdo alheio, e nada de conteúdo em massa no mesmo molde (gate anti-template em `src/gates.py`).
- **Gate GTA/Rockstar:** a política da Rockstar/Take-Two só tolera vídeo de fã não comercial sem spoilers; monetizar footage de GTA não é autorizado por escrito. Portanto: proibido gameplay cru, footage vazado ou de terceiros, cutscene isolada/final, TV/comédia dentro do jogo sozinha, cheat/glitch de dinheiro, mod/port não oficial e música licenciada do jogo (Content ID). GTA entra como negócio, fact-check de boatos, ângulo Brasil e também segredos, easter eggs e missões (liberados pelo Matheus em 26/12/2026), sempre com narração/análise e visual próprios (gráficos, mapas esquemáticos, tabelas) e material promocional oficial em trechos mínimos comentados. Cortar violência gráfica nos primeiros 7 segundos e nudez.
- **Tudo em português do Brasil (padrão), inglês só pelo `INTERNACIONAL.md`:** o público é brasileiro, e toda peça nasce e é publicada em pt-BR. Outro idioma nunca substitui o português: entra depois, como versão a mais da mesma peça (legenda revisada, título e descrição traduzidos, faixa de áudio), só em tema que viaja (`config.yaml`, `internacional.temas`) e em peça com retenção provada. Em caso de dúvida entre as duas regras, vale o pt-BR. Título, descrição, capa, narração, legenda e tudo o que aparece escrito na tela saem em pt-BR, com preço em reais quando ele existir. Interface, documento ou site em inglês entra traduzido, com o nome do site e a data na tela; que a tradução é nossa vai só na descrição (pedido do Matheus, 29/12/2026). Nome de produto, empresa e jogo fica no original. Comentário no canal também é respondido em pt-BR.
- **Fact-check:** cada número do roteiro aponta para uma fonte no dossiê. Sem fonte, fora do roteiro. Não é recomendação de investimento.
- **Sem inventar dado:** decisão sem número e link não vale. Se faltar credencial ou a API falhar, pare o módulo, registre e diga exatamente o que falta — nunca finja que publicou.
- **Segredos:** chaves só em `.env`/Secrets do GitHub. Custos registrados, respeitar o teto em `config.yaml` e as cotas das APIs oficiais.
- **Testes:** rode a suíte em `tests/` após mudanças e mostre o resultado. Mudança sem teste rodado não está pronta.

## Monetização: lei do canal (prevalece sobre tudo)

Leia e siga o `MONETIZACAO.md` deste repositório antes de produzir ou publicar qualquer vídeo. Resumo: nada de conteúdo reutilizado sem valor original significativo, nada de molde genérico/produzido em massa, roteiro e visual originais com fontes verificadas, IA realista declarada, sem persona especialista em tema sensível. Instrução anterior em conflito com isso está revogada.

## Auditoria de vídeos estourados (referência de forma)

Antes de criar formatos/templates, leia o `AUDITORIA_VIDEOS.md`: auditoria de vídeos reais em alta do tema (formato, edição, imagem, texto, áudio), o que copiar da forma, o que está fora da lei de monetização e os templates traduzidos para o canal. Copiar forma, nunca material de terceiros.

## Banco de 30 dias e cadência padrão

Cadência de hoje: **3 Shorts/dia, e longo só com ordem do Matheus**. A cadência padrão de antes, que volta quando ele mandar: **1 vídeo longo/dia + 3 Shorts/dia (30 longos + 90 Shorts)**. O publicador segura o que passar disso (`publicacao.longos_por_dia`); lote maior só com ordem nova do Matheus anotada em `publicacao.lote_extra`, com o dia e as palavras dele. O banco de pautas dos próximos 30 dias está em `BANCO_30_DIAS.md`, com regras de fura-fila por tema quente e de tema compartilhado com o outro projeto (mesmo assunto, peça diferente, nunca o mesmo material). Siga o banco, marque itens feitos e registre métricas conforme o arquivo.

**Vídeo longo só com ordem do Matheus (30/12/2026):** "video longo aguarde minha ordem para criar". Até lá saem Shorts sozinhos, com o mesmo selo das travas
(`pipeline.shorts_avulsos`, `a09_publicador.avulso`): 3 por dia, e nunca mais de 9 no ar no mesmo dia, nem com lote autorizado (`publicacao.shorts_entregues`; do 10º em diante o canal teve zero visualização).

**Sem agendamento (pedido do Matheus, 30/12/2026):** "O que ainda não foram postados deixe como pendente postagem, não agendamento, isso vira regra, por enquanto não vamos trabalhar
com agendamento". Nenhum vídeo recebe hora marcada (`publicacao.agendamento: false`; o publicador recusa). O que está pronto fica `pendente postagem` até ele mandar postar, e aí sai na hora.
O que já estava no canal fica privado e sai por `a09_publicador.publicar_pendente`. Não ofereça horário nem data: pergunte só se pode postar. Volta só com ordem nova dele.

**Ordem das pautas (30/12/2026):** "Respeite a ordem de novidades que o muse passa todo dia". Radar mais novo do `MESTRE.md` primeiro, na numeração dele.

## Realidade visual: mostrar o real (obrigatório)

Leia e siga o `REALIDADE_VISUAL.md` antes de produzir: evidência real primeiro
(gameplay/sessão/tela/documento reais, captura própria sempre que possível),
ilustração própria só para conectar e resumir. Em GTA, o real entra apenas como
evidência curta, comentada e transformada dentro do gate GTA/Rockstar — nunca
gameplay/guia/cutscene como produto; vídeo com imagem da Rockstar fica sem anúncio.
Vale para todo vídeo e Short, de qualquer tema (pedido do Matheus, 26/12/2026): a
trava `realidade` reprova menos de 60% de imagem real ou abertura com animação.
**3D próprio (30/12/2026, `INTRO_3D.md`):** o objeto do assunto em 3D pode abrir e conta nos 60%, desde que ao menos 20% da fala mostre a coisa de verdade ou a página que prova.
Imagem oficial baixada fica em `data/oficial/` (fora do Git) e entra como `oficial:nome`. Em IA, mostrar a sessão real escrevendo e
o resultado sendo testado, sem simulação.

**Máximo de realidade (pedido do Matheus, 27/12/2026):** o público hoje quer ver o máximo de
realidade e o vídeo real do que é apresentado. Tudo o que o roteiro apresenta aparece de
verdade na tela, e em vídeo sempre que ele existir com direito de uso; foto só quando não
há vídeo, gráfico nosso só para explicar. 60% é piso, não meta. Exemplo dele: vídeo de
GTA VI mostra gameplay real de GTA VI, dentro do gate GTA/Rockstar (trecho curto e
comentado, oficial ou captura nossa, nunca de outro canal, vídeo sem anúncio).

**Vídeo real só com liberação da fonte (pedido do Matheus, 27/12/2026):** vale para tudo o
que o canal cria, não só para a Rockstar. O máximo de vídeo real do assunto entra quando a
dona do material liberou o uso sem quebrar a monetização. Antes de cada material, conferir
sempre: tem? está disponível no endereço oficial? está liberado para vídeo com anúncio?
Registrar o endereço da regra e a data da leitura. Disponível não é o mesmo que liberado:
sem liberação para anúncio, o material não entra em vídeo com anúncio (exceção só por
decisão registrada do Matheus, com o vídeo sem anúncio). Detalhe em `REALIDADE_VISUAL.md`.
Decisão registrada para a Rockstar (Matheus, 27/12/2026: "Manter, sem anúncio"): vídeo de
GTA VI leva trecho oficial curto e comentado e sai com os anúncios desligados.

## Fila prioritária GTA VI

A fila de 10 conteúdos só de GTA VI está em `GTA_VI_10_CONTEUDOS.md`. Situação em 28/12/2026: dias 1, 2, 3 e 6 completos neste canal; dias 4, 5 e 10 saíram no Pixel Aceso e não se repetem aqui (peça distinta por conta); dias 7, 8 e 9 sem o longo. **Proporção aprovada pelo Matheus em 29/12/2026 ("Aprovo 20% de GTA"):** no máximo 1 vídeo de GTA VI (tema sem anúncio) em cada 5; os outros 4 são de tema que pode ter anúncio. Está em `estrategia.sem_receita` no `config.yaml` e o a03 cobra. Os longos dos dias 7, 8 e 9 entram um por vez, dentro dessa proporção.

## Thumbnail e foto do vídeo (obrigatório)

Leia e siga o `THUMBNAIL.md`: a capa mostra o assunto real do vídeo,
reconhecível em 1 segundo em miniatura — GTA VI com imagem de GTA VI, IA com a
tela real, streamer com o rosto real. Foto genérica ou sem relação com o tema
está proibida; nenhum vídeo publica sem passar no teste de miniatura.

## Voz de narração (obrigatório)

Leia e siga o `VOZES_IA.md`: uma voz fixa por canal, com licença que permite
uso comercial; edge-tts só rascunho, nunca em vídeo monetizado; registrar motor,
voz e licença no pacote do vídeo (`peca.json` e `roteiro.md`). Kokoro-82M e
Azure Speech ficam como reserva aprovada, sem uso hoje.

Voz padrão de narração decidida pelo Matheus em 2026-12-28: **Piper
`pt_BR-faber-medium`** nos dois projetos. Toda narração nova usa esta voz;
troca só com decisão nova dele registrada no `MESTRE.md`. Em uso desde 28/12/2026
(`config.yaml`, `voz.provedor: piper`). Licença da voz: CC0, anotada em `LICENCAS.md`.
Versão em inglês: Piper `en_US-joe-medium` (CC0). Voz sem licença registrada em
`a07_voz.LICENCAS` não narra.

## Internacionalização (obrigatório)

Leia e siga o `INTERNACIONAL.md`: legenda revisada e áudio em inglês (depois
espanhol) nos temas que viajam, com título/descrição/thumbnail traduzidos,
voz com licença comercial e medição por idioma. Sem promessa de multiplicador:
o dado do YouTube é +25% do tempo de exibição fora do idioma principal, em média.

**Legenda em inglês em todo vídeo (pedido do Matheus, 29/12/2026):** todo longo e todo Short sai com legenda em
inglês como faixa opcional do YouTube, de qualquer tema, sem esperar retenção e sem nada gravado na imagem
(`internacional.legenda_em_todos`; `python main.py internacional --so-legenda`). Dublagem, título e capa em inglês
continuam só em tema que viaja.

## Comentário em todo Short (obrigatório, pedido do Matheus em 30/12/2026)

"Fixe o comentário em todo shorts que postar, postou, cria comentario". Todo Short leva no `05_roteiro.json` o campo `comentario`: uma pergunta sobre o assunto,
até 200 letras, sem link, sem pedido e sem número que o vídeo não disse (trava `comentario`). No Short da planilha vale o comentário do `produto`.
Sem agendamento, o comentário sai junto com a postagem; a rotina das 20h pega o que escapar (`python main.py comentar --ate HORAS` só se o agendamento voltar). A API não fixa: fixar é na tela do YouTube,
pelo Chrome do Matheus ("Faça pelo chrome, esta logado", 30/12/2026, só para fixar comentário), depois de conferir que a conta aberta é a do Império em Jogo.
Enquanto não fixar, fica como pendência.

## CTA de inscrição/seguidor (obrigatório)

Leia e siga o `CTA_INSCRICAO.md`: um pedido só por vídeo, com motivo concreto
ligado ao próximo conteúdo, depois de entregar valor, falado e na tela; nunca
no começo, nunca genérico. Medir inscritos/100 views e retenção no ponto do CTA.

## Produto do Matheus nos vídeos (obrigatório, pedido dele em 30/12/2026)

O produto é a planilha Organização Financeira 2027 (`produto` no `config.yaml`). Trava: `produto`.

- **Tela dividida com o produto só em Short**, nunca em vídeo longo, e só quando o conteúdo é financeiro.
- **O produto é só visual, sem fala.** A voz comenta apenas o assunto do vídeo do canal, do começo ao fim. Nome, preço, o que vem no kit e como comprar aparecem
  só escritos e em movimento, na metade de baixo, como uma propaganda muda.
- **A tela já começa dividida**, no primeiro segundo, sem capa nem banner de abertura.
- **A metade de baixo mostra que o link está no perfil do canal e no comentário fixado.** Sem urgência, sem promessa de ganho, sem conselho financeiro.
- **Todo vídeo com a propaganda do produto leva o comentário automático com o link, sem exceção** (pedido dele, 30/12/2026). O publicador escreve; se o Short estava
  agendado, `python main.py analisar` (rotina das 20h) escreve depois que ele entra no ar. Fixar é feito na tela do YouTube e fica como pendência até alguém fixar.
- **A descrição desse Short diz que o link está no perfil**, logo depois da primeira linha (`produto.descricao`).
  Link em comentário de Short não abre com toque; o do perfil abre.
- **Nada de "publicidade • números de exemplo"** nem linha parecida no anúncio (pedido dele, 30/12/2026). A trava `produto` reprova.
- **Formato aprovado por ele em 30/12/2026 e feito pelo sistema** (`src/anuncio.py`, telas em `assets/produto/`). Com o link conferido no perfil, todo Short financeiro
  deste canal sai dividido sozinho; para forçar, `"divisao": "metade"` no Short do `05_roteiro.json`. Sem o link no perfil, o Short sai normal e o forçado é reprovado.
- **`python main.py produto`** confere o link no perfil público e guarda a tela real que aparece no anúncio. Rode depois de pôr ou mudar o link.

## Correções da auditoria de 2026-12-28 (obrigatório)

Leia e execute o `AUDITORIA_CORRECOES.md` item a item, verificando cada
correção com prova registrada no `MESTRE.md`. Métricas antes de lote novo,
cadência aprovada, tema principal, voz única, peça distinta por conta.

Travas e registros que nasceram dela (28/12/2026): `pronuncia` (palavra estrangeira só passa se estiver em
`pronuncia.yaml`), `tela` (frase na tela precisa de fato), `cta`, `formula` (título em molde repetido), `contas`
(mesma peça em outra conta), `movimento` (foto e vídeo real contados em separado), cadência e verificação do
YouTube no publicador, e `python main.py registro`, que grava `REGISTRO_PECAS.md` com cada peça no ar. Antes de
lote novo, rode o registro e leia a tabela.

## Temas amplos, sem regra de nicho (decisão do Matheus, 2026-12-29)

Leia e siga o `TEMAS_AMPLOS.md`: as regras de nicho caíram nos dois projetos;
vale tudo que tenha público grande (figuras públicas com fato, futebol,
streamers/podcast, jogos, IA, negócios, famosos, Brasil, ciência, debate com
dados), com peça própria em cada projeto. Continuam valendo lei de
monetização, direitos, fact-check e proibição de boato/difamação. Onde este
arquivo ou outro manual limitar tema por nicho, esta decisão prevalece.

## Plano de melhoria sem perder monetização (obrigatório)

Leia e siga o `MELHORIA_SISTEMA.md`: métricas antes de lote novo, identidade
pelo formato, trava de monetização por peça, cadência aprovada, tema amplo com
filtro, internacionalização onde viaja, uma frente de cada vez.

## O que diferencia quem bate milhões (obrigatório)

Leia e siga o `MILHOES.md`: demanda provada, embalagem antes do roteiro,
gancho que confirma a promessa, formatos fixos reconhecíveis, satisfação,
reembalagem do catálogo e leitura de outlier.

## Estudo aprofundado de melhorias (plano mestre, obrigatório)

Leia e siga o `ESTUDO_MELHORIAS.md`: pauta/embalagem, roteiro, imagem/
animação, áudio, edição, publicação/leitura e trava de monetização, na ordem
de implantação dele.

## Nunca estático (obrigatório)

Leia e siga o `NUNCA_ESTATICO.md`: nenhuma cena parada, movimento com função
em todo o vídeo, desenho demonstrativo e 3D quando não há imagem real.

## Faltas e correções (obrigatório)

Leia e siga o `FALTAS_E_CORRECOES.md`: as 12 faltas comparadas aos vídeos de
IA mais estourados, cada uma com a correção, provadas item a item.

## Travas da auditoria de 29/12/2026 (obrigatório)

`docs/auditoria-2026-12-29.md` diz o que virou trava e o que ainda falta. Vale também para peça escrita na sessão, sem o roteirista automático:

- **Foto de coisa parecida é proibida** em tela cheia, de fundo ou como reserva. Só entra foto do próprio assunto, com nome próprio, no instante
  em que a voz diz esse nome (`mostrar.nomes`), e depois de vista numa prancha: `python main.py fotos --termos "A|B"`, depois `--escolher "1|2,1"`.
- Página se grava com `src/core/gravador.py`, e o `telas.json` guarda a frase grifada entre aspas: ela precisa provar o que a voz diz ali.
- `05_roteiro.json` leva `formato` (um dos `formatos` do `config.yaml`) e `embalagem` (título, capa, promessa e demanda com link, visualizações
  e média do canal) decididos antes do texto. `src/criacao.py` confere o resto.
- **Aviso de bastidor não acompanha o vídeo** (pedido do Matheus, 29/12/2026): nada de "tradução nossa", "cena em inglês", "imagem ilustrativa" ou
  "dados fictícios" na imagem, na capa nem na fala. Na barra da página entram só o site e a data; o resto vai na descrição. Trava `avisos`.
- **Tudo centralizado ao meio** (mesmo pedido): frase, escrita e imagem, no longo, no Short e na capa. Cena nova entra em `test_tudo_centralizado`.
- **Ritmo:** página gravada até 22 palavras no ar, gráfico até 30, nenhuma cena de Short acima de 18; a mesma página no máximo 2 vezes no longo e 1 no
  Short; no máximo 5 páginas seguidas e 25% da fala sobre páginas do mesmo site (`direcao.repeticao`).
- **Título, capa e foto da capa** publicados são os da `embalagem`, e a foto é do próprio assunto (`gates.capa_do_assunto`). A demanda citada é lida no YouTube.
- **Publicar só pela pipeline.** `a09_publicador.executar` recusa peça sem o selo das travas ou mudada depois dele. Nunca envie vídeo por outro caminho.
- Antes de publicar outro longo: `python main.py analisar` e `python main.py registro` (o registro mede também os Shorts e vale 48 horas).

## Correção de pauta (obrigatório)

Leia e siga o `PAUTA_DESEJO.md`: mistério, curiosidade e novidade de verdade;
teste do dedo de dois segundos; tema pequeno e pergunta boba proibidos.

## Estudo top 50 (obrigatório na pauta)

Leia e siga o `ESTUDO_TOP50.md`: padrões dos 50 vídeos estourados; título sem
mistério, segredo, número absurdo, perigo, dilema ou "e se" não é pauta.

Trava `desejo` (`src/desejo.py`): todo Short, e a `embalagem` do longo, leva `desejo: {motivo, para}`. No máximo 1 dos 3 Shorts do dia é de dinheiro, sempre com
número absurdo (aprovado pelo Matheus em 30/12/2026). A fila está em `fila_shorts.yaml`, legível em `FILA_DESEJO.md`; item `proposta` só é produzido com o sim dele, e item `pendente postagem` está pronto e só vai ao ar quando ele manda. O `dia` da fila é a ordem de produção, não hora de postar.
Radar do dia que passe no filtro entra na frente da fila.

## Padrão dos Shorts: base rígida (obrigatório, pedido do Matheus em 30/12/2026)

Leia e siga o `PADRAO_SHORTS.md` antes de escrever qualquer Short: "Os 3 videos ficaram perfeitos, utilize como base rigida para seguir esse padrão, intro que da curiosidade
ganha o usuario". Gancho de até 10 palavras que deixa uma pergunta na cabeça, objeto do assunto em 3D no primeiro quadro, virada na frase seguinte, página real que prova e final que
volta ao começo. Trava `padrao` (`src/padrao.py`). A forma é fixa; assunto, objeto, planos e palavras são novos em cada peça.

## Intro e 3D (gate obrigatório)

Leia e siga o `INTRO_3D.md`: frame 1 em movimento, primeira palavra até 0,5s
no curto, promessa até 15s no longo; peça que falha no checklist não publica.

Trava `intro` (`src/intro.py`): o Short abre com o assunto em movimento (vídeo real, 3D ou foto do próprio assunto) e 1 a 6 palavras grandes; gancho de uma frase com
pergunta, segredo ou absurdo até 3 s; virada na frase seguinte; fonte, data e quem calculou só da terceira frase em diante. Cena 3D: `{"tipo": "3d", "broll": "3d:janela_aviao",
"acao": "furo", "texto": "Um furo?"}`; objeto novo entra em `assets/tres/objetos/` com seus planos. Antes de lote novo, leia "Na abertura" no `REGISTRO_PECAS.md`.

## Nicho de curiosidades (obrigatório)

Leia e siga o `CURIOSIDADES.md`: curiosidade é o formato/filtro principal;
tema que não vira mistério/segredo/número absurdo fica fora.
