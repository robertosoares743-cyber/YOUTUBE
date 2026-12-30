# Império em Jogo

Sistema que pesquisa, escreve, narra, edita e publica vídeos sobre o que está em alta em inteligência artificial, jogos e tecnologia. Empresas continuam na pauta quando o público procura por elas.

## Instalação (Windows)

Use uma pasta de caminho curto, como `C:\imperio`. Caminhos longos passam do limite de 260 caracteres do Windows e a instalação falha.

```powershell
winget install Python.Python.3.12 Gyan.FFmpeg
```

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
Copy-Item .env.example .env
```

## Comandos

| Comando | O que faz |
|---|---|
| `python main.py radar` | mostra as 10 pautas mais fortes e a escolhida |
| `python main.py espionar` | passo 1: o que funciona, o que morreu e o que falta nos canais concorrentes |
| `python main.py ideias` | passo 2: ideias com nota, conta e link; a vencedora vem destacada |
| `python main.py anatomia` | passo 3: moldes de retenção tirados de vídeos virais (`--video ID` escolhe o vídeo) |
| `python main.py titulos` | passo 4: combinações de título e capa publicadas, a hipótese de cada uma e o CTR |
| `python main.py calendario` | passo 5: próximas pautas com data, molde, título e capa previstos |
| `python main.py dry-run` | ciclo completo, sem publicar |
| `python main.py run` | ciclo completo e publica sozinho |
| `python main.py run --retomar ID` | continua uma execução que parou |
| `python main.py analisar` | coleta métricas e guarda as notícias do dia |
| `python main.py auth` | login no YouTube; `--conta NOME` liga outra conta, com arquivos próprios em `secrets/NOME/` |
| `python main.py conta` | confere o canal ligado ao login, sem publicar; aceita `--conta NOME` |
| `python main.py chaves` | abre a janela para guardar as chaves |
| `python main.py status` | credenciais, custos e últimos vídeos |

Use o Python do ambiente: `.\.venv\Scripts\python.exe main.py ...`.

## Planejamento em 5 passos

`calendario` roda os passos 1, 2, 3 e 5 em sequência; `ideias` e `anatomia` param no próprio passo. Cada um grava um JSON em `output/ID/`, e o relatório sai em `reports/metodo-ID.md`. O ciclo completo (`dry-run` e `run`) faz o mesmo antes de escolher a pauta. Se um desses passos parar por falta de chave ou de cota, o aviso aparece no relatório e o ciclo segue.

1. **Espionagem** (`12_espionagem.json`). Lê os envios recentes dos canais em `espionagem.canais`, no `config.yaml`, e compara cada vídeo com a mediana do próprio canal. Repete a coleta a cada `intervalo_dias` e guarda o resumo para mostrar o que mudou. Os dados de cada vídeo são apagados após 30 dias, como pedem os termos da API.
2. **Ideias** (`13_ideias.json`). A nota soma cinco partes: clique, história, concorrência, fontes e risco. Os pesos ficam em `ideias.pesos`. Ideia sem link ou sem medição de público (na busca ou nos canais concorrentes) não entra, nem assunto que o canal já fez. O que nunca entra fica em `ideias.barrar`: promessa de ganho fácil e conteúdo de terceiros em qualquer assunto e, nos jogos da Rockstar, vazamento, trapaça, mod, música e final da história. São pautas que ameaçam a monetização. Segredos, easter eggs e missões estão liberados em todos os jogos.
3. **Anatomia** (`14_anatomia.json`, `03_molde.json`). Transforma um vídeo viral em molde: quando abre e fecha cada curiosidade, quando lembra a promessa, quantas palavras tem cada bloco. O texto do vídeo não é guardado nem mostrado ao roteirista.
4. **Título e capa** (`06_titulo.json`, `thumbnail_A.png` a `thumbnail_D.png`). São 4 pares, cada um com uma hipótese. O par publicado fica no banco, e o CTR diz se a hipótese se confirmou.
5. **Calendário** (`15_calendario.json`). Distribui as ideias conforme `estrategia.rotacao` e nunca repete em seguida o mesmo trio de pilar, gancho e molde. O status passa de "ideia" para "em produção" e "publicado" sozinho. Pauta que falha volta para a fila com data nova, depois das outras; se o motivo foi falta de chave ou teto de custo, ela guarda o lugar. Dia sem ideia que respeite as regras fica vazio, com aviso.

### Sugerir um título

Escreva o título em `pautas.yaml`, com a notícia que o sustenta. Ele recebe nota pela mesma conta das outras ideias e passa pelas mesmas travas: só entra no calendário com notícia de até 30 dias e público medido. Em `fatos` ficam os links já conferidos. Título descartado leva `fora`, com o motivo. Título que o dono já aprovou leva `aprovada: AAAA-MM-DD`: ocupa esse dia mesmo sem público medido, mas continua sujeito às travas de monetização e ao prazo da notícia.

### Regras de monetização

A lei do canal está em `MONETIZACAO.md`. Regras conferidas em 26/12/2026 na Ajuda do YouTube. O roteiro, o título e a capa que quebram uma delas são reprovados antes de publicar.

| Regra do YouTube | Como o sistema cumpre |
|---|---|
| [Nada produzido em massa ou só lido de notícias](https://support.google.com/youtube/answer/1311392?hl=pt-BR) | pilar, gancho e molde mudam a cada vídeo; 15 palavras seguidas iguais às de uma fonte reprovam o roteiro |
| [Conteúdo adequado para anúncios](https://support.google.com/youtube/answer/6162278?hl=pt-BR) | barra palavrão, violência explícita, instrução de invasão ou trapaça e conselho de saúde |
| [Uso mínimo de imagens de jogo sem licença](https://support.google.com/youtube/answer/138161?hl=pt-BR) | o sistema não usa cenas de jogo: só fotos de licença livre, mapas e desenhos próprios |
| [Aviso de uso de IA](https://support.google.com/youtube/answer/14328491?hl=pt-BR) | `marcar_sintetico: true` marca todo envio, e a descrição avisa que a voz é gerada |
| [Sem isca enganosa nem troca de comentário](https://support.google.com/youtube/answer/2801973?hl=pt-BR) | título e capa precisam bater com o assunto e com os números das fontes |

A [política da Rockstar](https://support.rockstargames.com/articles/200153756) trata de uso não comercial. Por isso, vídeo de GTA traz explicação própria e nenhuma cena do jogo. Passar nas travas não garante a aprovação: quem decide é o YouTube.

### O que vai para o GitHub

`planejamento/` guarda só a ideia do que fazer: ideias com nota, títulos, capas em texto, moldes e calendário, um arquivo por dia. `python main.py calendario` escreve os arquivos; depois é preciso fazer o commit. Vídeos, Shorts, banco, chaves e os números brutos de cada canal ficam fora.

### Legendas para a anatomia

A API do YouTube só entrega a legenda ao dono do vídeo, e o sistema não raspa a página. Para criar um molde novo:

1. Abra o vídeo, clique em **Mostrar transcrição** e copie o texto com os tempos.
2. Salve em `data/legendas/ID.txt`, em que `ID` é o código do vídeo. Também valem `.srt`, `.vtt` e `.json`.
3. Rode `python main.py anatomia --video ID`.

O projeto já vem com 4 moldes, em `src/moldes.json`: jogos, IA, tecnologia e negócios.

### Sem a chave do Claude

O passo 2 dá as notas, mas não escreve pergunta e título; o passo 3 usa só os moldes prontos. Uma sessão do Claude pode escrever essas partes à mão: `output/ID/13_formulacao.json` para as ideias e `data/legendas/ID.anatomia.json` para a estrutura. O sistema confere os dois antes de usar.

### Cota do YouTube

Cada busca custa 100 unidades e cada leitura, 1. O uso do dia fica no banco e aparece em `python main.py status`. Ao chegar a `cota.teto_diario`, o sistema para de consultar até a virada do dia na Califórnia.

## Chaves

No computador, elas ficam no arquivo `.env`, que não entra no Git. Rode `python main.py chaves` para abrir a janela e colar. Na nuvem, ficam nos **Secrets** do GitHub.

Use em tudo a conta Google dona do canal.

### YouTube: envio de vídeos (OAuth)

1. Abra <https://console.cloud.google.com/auth/overview/personal>. O modo "Personal" serve para quem usa o próprio app: não expira em 7 dias nem mostra o aviso de app não verificado. A escolha vale para sempre naquele projeto.
2. Crie um projeto novo, escolha **Desktop app** e clique em **Continue**.
3. Clique em **Download JSON** antes de fechar a janela, pois o segredo não aparece de novo. Salve como `secrets/client_secret.json`.
4. Rode `python main.py auth` e autorize no navegador com a mesma conta que criou o projeto. O modo "Personal" recusa qualquer outra conta Google: a segunda conta cria o próprio projeto e salva o arquivo em `secrets/NOME/`.
5. Verifique o canal por telefone em <https://www.youtube.com/verify>, para usar thumbnail própria.

Se o modo "Personal" não funcionar com o seu canal, crie outro projeto como **External** e clique em **Publish app**. Em "Testing", o login expira em 7 dias.

### YouTube: chave de leitura (`YOUTUBE_API_KEY`)

1. No mesmo projeto, ative **YouTube Data API v3** e **YouTube Analytics API** em <https://console.cloud.google.com/apis/library>.
2. Em <https://console.cloud.google.com/apis/credentials>, crie uma **API key** restrita à YouTube Data API v3.

### Claude (`ANTHROPIC_API_KEY`)

Crie a chave em <https://platform.claude.com/keys/api-keys>. Ela aparece uma única vez. A cobrança é por uso, separada da assinatura do Claude. O sistema para antes de passar de `custos.teto_mensal_usd`.

O modelo padrão, Claude Opus 5.6, exige retenção de dados por 30 dias na Anthropic. Se o modelo recusar um pedido por segurança, a API tenta outro modelo da Anthropic automaticamente.

### Opcionais

- `PEXELS_API_KEY`: gratuita, em <https://www.pexels.com/api>. Com ela, algumas cenas usam vídeo filmado; sem ela, usam fotos reais do Wikimedia Commons.
- `GOOGLE_TTS_API_KEY`: só para trocar a voz local pela do Google (`voz.provedor: google`). Exige faturamento ativo.

## Na nuvem (GitHub Actions)

O fluxo **Império em Jogo** roda numa máquina do GitHub, com o computador desligado.

1. Em **Settings > Secrets and variables > Actions > Secrets**, crie:

   | Secret | Conteúdo |
   |---|---|
   | `ANTHROPIC_API_KEY` | chave do Claude |
   | `YOUTUBE_API_KEY` | chave de leitura do YouTube |
   | `YOUTUBE_TOKEN` | conteúdo do arquivo `secrets/token.json`, criado por `python main.py auth` |
   | `PEXELS_API_KEY` | opcional |

2. Em **Actions > Império em Jogo > Run workflow**, rode `dry-run` para testar sem publicar.
3. Para ligar o horário automático, crie a **Variable** `ATIVO` com o valor `sim`. Para desligar, apague-a.

Com o horário ligado, o vídeo é produzido e publicado todo dia: a produção começa às 8h, o vídeo entra no ar às 19h, os 3 Shorts dele saem no dia seguinte (8h, 12h e 16h) e as métricas são lidas às 20h. O GitHub pode atrasar alguns minutos e, em repositório público, desliga o horário automático após 60 dias sem alterações no código.

A memória do sistema (custos, métricas e notícias) fica no cache do GitHub, que expira após 7 dias sem uso. Os vídeos já publicados são relidos do próprio canal. Se o cache se perder, a soma de custos do mês recomeça do zero: defina também um limite de gasto no Claude Console.

Não use a nuvem e um agendamento local ao mesmo tempo.

## Voz

A narração é gerada na própria máquina, sem chave nem custo, com a voz `pt_BR-faber-medium` do Piper (voz padrão decidida pelo Matheus em 28/12/2026; licença CC0, em `LICENCAS.md`). A voz (cerca de 60 MB) é baixada uma vez para `data/vozes/`. Números são escritos por extenso antes da leitura, e palavra estrangeira é lida pela grafia conferida em `pronuncia.yaml`; a que não estiver lá reprova o roteiro. A Supertonic F2 (`voz.provedor: local`) continua instalável, mas saiu de uso.

### Comandos que entraram em 28/12/2026

| Comando | O que faz |
|---|---|
| `python main.py registro` | Lê o canal e grava `REGISTRO_PECAS.md` e `.json`: cada peça no ar com conta, formato, duração, tema, verificação do YouTube e métricas, mais o resumo por formato e a distância da monetização. Rode antes de lote novo. |
| `python main.py internacional --retomar ID --peca short3` | Gera legenda e narração em inglês de uma peça pronta, a partir da tradução revisada (`INTERNACIONAL.md`). Com `--enviar ID_DO_YOUTUBE`, envia a legenda e o título/descrição traduzidos. |

Travas novas no caminho de todo vídeo: `pronuncia`, `tela`, `cta`, `formula`, `contas` e `movimento`. O publicador confere a cadência (1 longo por dia), espera a verificação do YouTube antes de enviar os Shorts e confere a página pública depois.


## Imagem

A base de cada vídeo é imagem real: fotos, gravações de tela e documentos. Gráficos, mapa, logos e objetos animados entram por cima. Foto só entra quando é do próprio assunto e a voz diz o nome dele. Tudo é desenhado quadro a quadro em `src/animacao.py` e muda na palavra exata em que a voz fala do assunto.

- O roteiro pede as cenas. `src/direcao.py` reprova tela parada, cena repetida, texto longo, excesso de ícones e foto de gente em fala de acusação.
- As fotos vêm do Wikimedia Commons, só com licença livre, a partir de um índice que já vem no projeto. O crédito vai para a descrição do vídeo. O que o índice não tem é procurado pelas categorias e pelo nome do arquivo, o que ajuda com prédios, órgãos e cidades.
- Uma gravação de tela pode mostrar um documento oficial. A barra da janela diz a origem (campo `unidade` da cena); sem origem, ela avisa que os dados são fictícios.
- Os logos seguem a mesma regra. Sem logo livre, a cena mostra o nome da marca.
- Efeitos sonoros e música são sintetizados pelo sistema.
- As técnicas e suas fontes estão em [docs/tecnicas-de-video.md](docs/tecnicas-de-video.md) e a estrutura dos vídeos, em [docs/analise-dos-grandes-canais.md](docs/analise-dos-grandes-canais.md).
- Licenças de terceiros: [LICENCAS.md](LICENCAS.md).

- `src/cenas_proprias.py` tem as animações do canal: cidade em movimento, código digitado, celular pagando, mapa de gente ligada e outras. No roteiro: `"broll": "animação:retro|foto de reserva"`. Cada uma é gravada uma vez em `data/animacoes/`.
- Pelo menos metade do vídeo, e de cada Short, tem de ser imagem nossa (`video.imagem_propria_min`); `direcao.autoria` reprova o que ficar abaixo. Vídeo de jogo não usa gameplay, trailer nem captura: a Rockstar só tolera uso não comercial.
- `gates.direitos` reprova licença que não serve para vídeo monetizado e qualquer cena que peça gameplay, trailer ou captura de jogo.
- Numa comparação, cada empresa tem sempre a mesma cor (`LADOS`, em `src/animacao.py`).
- A marca do canal (coroa sobre um controle) é desenhada em `src/marca.py` e aparece na abertura, na capa e no perfil.
- Objetos que soltam moedas só entram em cena que fala de dinheiro; `src/direcao.py` barra o resto.

## Tema: um vídeo, um assunto

1. O estrategista mede no YouTube quanta gente viu vídeos sobre cada assunto em alta. Abaixo de `estrategia.publico_min`, o assunto sai.
2. Dentro do assunto, uma única manchete, com link, vira o vídeo. Aviso de serviço, promoção e propaganda não servem.
3. O roteiro começa por `historia`: assunto, uma pergunta e uma resposta. O começo traz a notícia e a pergunta, o meio caminha até a resposta e o fim responde.
4. `gates.historia` reprova título, bloco ou Short que não fale do assunto, e um revisor de IA aponta trecho que conta outra história.

A medição usa os vídeos mais vistos da busca. Serve para comparar assuntos, não para prever a audiência do canal.

- A narração fala só do assunto. Contar como o tema foi pesquisado, testado ou gravado reprova o roteiro (`gates.linguagem`); as fontes vão para a descrição.
- Todo vídeo sai com 3 Shorts sobre o mesmo tema (`shorts.por_video`).
- Vídeo refeito: `escolhida.substitui` em `03_estrategia.json` lista os IDs antigos, que saem da comparação de repetição.

## Roteiro: história primeiro, tela depois

1. **Contexto inteiro.** O roteirista recebe o resumo do dossiê, as manchetes da pauta, o que aconteceu (o quê, quando, quem, os dois lados e como está agora), a linha do tempo dos fatos e a pergunta já decidida. A montagem está em `a05_roteirista.contexto`.
2. **Duas passadas.** A primeira escreve só o texto. A segunda lê a narração aprovada e devolve só as cenas, sem campo para mexer na fala.
3. **Revisor que corrige.** Ele aponta o trecho que perde o fio, e o checador aponta a frase que os fatos citados não sustentam. Só o bloco ou Short apontado é reescrito, até 3 vezes. O roteiro inteiro só volta ao começo se a história estiver errada.
4. **Registro.** Cada desvio e cada correção ficam em `revisao`, com uma assinatura da narração. A trava `revisao` reprova roteiro sem revisão ou com fala alterada depois dela.
5. **Roteiro guardado.** Vídeo que passa nas travas grava `roteiros/<id>/` com roteiro, fatos, travas e um `roteiro.md` para ler. Vídeo, áudio, banco e logs ficam de fora. Na rotina da nuvem, essa pasta ainda não é enviada sozinha ao GitHub.

## Busca e métricas

- **Busca (`a16_busca`):** depois do título, escolhe a busca principal e as secundárias entre as tags que o roteiro responde. A conta usa os vídeos que o Radar e o espião já leram e as buscas que já trouxeram público ao canal. Termo sem medição sai como "não verificado". Tag que o vídeo não responde é retirada. Se o título, o começo da descrição ou os capítulos não trouxerem a busca principal, o título é refeito uma vez ou o aviso vai para o relatório. O resultado fica em `06_busca.json`.
- **Métricas (`a10_analista`):** em 24h, 72h e 7 dias, guarda visualizações, minutos, retenção, CTR, origem do público e o que as pessoas digitaram na busca.
- **De volta à criação:** as buscas e o CTR entram no pedido de título; a retenção por pilar muda a nota das ideias em até 8 pontos; o molde que mais segurou o público ganha uma vez a mais no rodízio. Tudo isso só começa com dois vídeos medidos em cada grupo.
- **Número que a API não entrega:** copie do YouTube Studio para `data/metricas_manuais.csv` e rode `python main.py analisar`. Campo vazio não apaga nada:

```
youtube_id;janela;views;minutos;retencao;ctr
ID_DO_VIDEO;7d;;;;4,8
```

## Demonstrações de IA

Cada pasta em `demos/` guarda um sistema que a IA construiu, os pedidos feitos a ela, os dados fictícios, a medição contra um gabarito e a gravação da tela. Uma demonstração só vira vídeo quando o `demo.yaml` traz `noticia` (titulo, url, data de até 30 dias) ligada a ela: estar pronta não é motivo.

- `demo.yaml` traz o título, o setor, as telas e os fatos medidos. Só esses fatos dispensam uma página que os comprove.
- `gravar.py` abre o sistema num navegador invisível (Chrome ou Edge instalado) e grava a tela de novo a cada vídeo.
- `medir.py` refaz a medição. Se um número mudar, corrija o `demo.yaml` antes de publicar.

Para criar outra, copie a estrutura de `demos/notas`.

## Como funciona

| Etapa | Módulo em `src/agents` | Saída em `output/ID/` |
|---|---|---|
| Analista | `a10_analista` | `00_analista.json` |
| Radar | `a01_radar` | `01_radar.json` |
| Engenharia reversa | `a02_engenharia` | `02_engenharia.json` |
| Espionagem | `a12_espiao` | `12_espionagem.json` |
| Ideias | `a13_ideias` | `13_ideias.json` |
| Anatomia | `a14_anatomia` | `14_anatomia.json`, `03_molde.json` |
| Calendário | `a15_calendario` | `15_calendario.json`, `03_combo.json` |
| Estrategista | `a03_estrategista` | `03_estrategia.json` |
| Pesquisa e checagem | `a04_pesquisador` | `04_bruto.json`, `04_dossie.json` |
| Roteiro | `a05_roteirista`, `pacote` | `05_roteiro.json`, `roteiros/<id>/` |
| Título e thumbnail | `a06_titulo_thumb` | `06_titulo.json`, `thumbnail.png`, `thumbnail_A.png` a `thumbnail_D.png` |
| Busca | `a16_busca` | `06_busca.json` |
| Voz | `a07_voz` | `07_voz.json`, `narracao.wav` |
| Edição | `a08_editor` | `longo.mp4`, `longo.srt` |
| Shorts e carrossel | `a11_reaproveitador` | `short1.mp4` a `short3.mp4`, `short1_capa.jpg` a `short3_capa.jpg`, `carrossel.md` |
| Publicação | `a09_publicador` | `09_metadados.json`, `11_publicacao.json` |

Para refazer uma etapa, apague o JSON dela e os seguintes, depois use `--retomar ID`. Roteiros de versões antigas precisam ser refeitos: as cenas mudaram de formato.

### Checagens antes de publicar

- **Fatos:** todo número falado ou desenhado precisa casar com um fato do dossiê. Cada fato tem o trecho procurado na página de origem; o que não for encontrado é descartado.
- **Revisão:** o roteiro passou pela revisão de contexto e a narração não mudou depois dela.
- **Direção visual:** ritmo, variedade, proporção de imagem real, tamanho do texto e sincronia das cenas com a fala.
- **Linguagem:** barra recomendação de investimento, promessa de ganho e acusação sem fato documentado.
- **Variação:** pelo menos 3 de 5 dimensões mudam entre vídeos seguidos, e o trio pilar, gancho e molde nunca se repete em seguida.
- **Molde de retenção:** confere a quantidade e o tamanho dos blocos e exige curiosidade que atravesse de um bloco para outro.
- **Cópia:** compara o roteiro com a legenda do vídeo de referência, se ela estiver na máquina, e reprova 8 palavras seguidas iguais.
- **Título e capa:** as 4 combinações citam o assunto, usam números do dossiê e não apelam para isca enganosa.
- **Capa dos Shorts:** cada Short tem capa própria de 1080x1920, com até 4 palavras (`texto_capa` e `destaque_capa` no roteiro) sobre a imagem da primeira cena. O publicador envia a capa junto; a que for recusada aparece em `pendente`.
- **Similaridade:** compara com títulos do nicho e com roteiros anteriores do canal.
- **Técnico:** resolução, duração, áudio, thumbnail e metadados.

Vídeo reprovado não é publicado, e o motivo aparece em `reports/AAAA-MM-DD.md`.

### Limites conhecidos

- A checagem confirma que o número e o trecho existem na fonte. Ela não garante que a interpretação esteja certa.
- O CTR pode não vir pela API logo após a publicação.
- Não há garantia de monetização: a decisão é do YouTube, e o canal precisa cumprir os requisitos do programa de parcerias.

## Testes

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Para incluir a voz real no teste, defina antes `$env:VOZ_REAL = "1"`.
