# Império em Jogo

Sistema que pesquisa, escreve, narra, edita e publica documentários curtos sobre empresas que atuam no Brasil.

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
| `python main.py dry-run` | ciclo completo, sem publicar |
| `python main.py run` | ciclo completo e publica sozinho |
| `python main.py run --retomar ID` | continua uma execução que parou |
| `python main.py analisar` | coleta métricas e guarda as notícias do dia |
| `python main.py auth` | login no YouTube |
| `python main.py chaves` | abre a janela para guardar as chaves |
| `python main.py status` | credenciais, custos e últimos vídeos |

Use o Python do ambiente: `.\.venv\Scripts\python.exe main.py ...`.

## Chaves

No computador, elas ficam no arquivo `.env`, que não entra no Git. Rode `python main.py chaves` para abrir a janela e colar. Na nuvem, ficam nos **Secrets** do GitHub.

Use em tudo a conta Google dona do canal.

### YouTube: envio de vídeos (OAuth)

1. Abra <https://console.cloud.google.com/auth/overview/personal>. O modo "Personal" serve para quem usa o próprio app: não expira em 7 dias nem mostra o aviso de app não verificado. A escolha vale para sempre naquele projeto.
2. Crie um projeto novo, escolha **Desktop app** e clique em **Continue**.
3. Clique em **Download JSON** antes de fechar a janela, pois o segredo não aparece de novo. Salve como `secrets/client_secret.json`.
4. Rode `python main.py auth` e autorize no navegador com a mesma conta que criou o projeto.
5. Verifique o canal por telefone em <https://www.youtube.com/verify>, para usar thumbnail própria.

Se o modo "Personal" não funcionar com o seu canal, crie outro projeto como **External** e clique em **Publish app**. Em "Testing", o login expira em 7 dias.

### YouTube: chave de leitura (`YOUTUBE_API_KEY`)

1. No mesmo projeto, ative **YouTube Data API v3** e **YouTube Analytics API** em <https://console.cloud.google.com/apis/library>.
2. Em <https://console.cloud.google.com/apis/credentials>, crie uma **API key** restrita à YouTube Data API v3.

### Claude (`ANTHROPIC_API_KEY`)

Crie a chave em <https://platform.claude.com/keys/api-keys>. Ela aparece uma única vez. A cobrança é por uso, separada da assinatura do Claude. O sistema para antes de passar de `custos.teto_mensal_usd`.

O modelo padrão, Claude Opus 5.6, exige retenção de dados por 30 dias na Anthropic. Se o modelo recusar um pedido por segurança, a API tenta outro modelo da Anthropic automaticamente.

### Opcionais

- `GOOGLE_TTS_API_KEY`: ative **Cloud Text-to-Speech API** no mesmo projeto. Exige faturamento ativo. Pode ser a mesma chave do YouTube, se as restrições dela incluírem as duas APIs; preencha os dois campos com ela. É obrigatória na nuvem; no Windows, sem ela, a narração usa a voz do sistema.
- `PEXELS_API_KEY`: crie em <https://www.pexels.com/api>. Sem ela, os vídeos usam só cartões e gráficos próprios.

## Na nuvem (GitHub Actions)

O fluxo **Império em Jogo** roda numa máquina do GitHub, com o computador desligado.

1. Em **Settings > Secrets and variables > Actions > Secrets**, crie:

   | Secret | Conteúdo |
   |---|---|
   | `ANTHROPIC_API_KEY` | chave do Claude |
   | `YOUTUBE_API_KEY` | chave de leitura do YouTube |
   | `GOOGLE_TTS_API_KEY` | chave da voz do Google |
   | `YOUTUBE_TOKEN` | conteúdo do arquivo `secrets/token.json`, criado por `python main.py auth` |
   | `PEXELS_API_KEY` | opcional |

2. Em **Actions > Império em Jogo > Run workflow**, rode `dry-run` para testar sem publicar.
3. Para ligar o horário automático, crie a **Variable** `ATIVO` com o valor `sim`. Para desligar, apague-a.

Com o horário ligado, o vídeo é produzido e publicado às segundas e quintas, às 8h, e as métricas são lidas todo dia às 9h. O GitHub pode atrasar alguns minutos e, em repositório público, desliga o horário automático após 60 dias sem alterações no código.

A memória do sistema (custos, métricas e notícias) fica no cache do GitHub, que expira após 7 dias sem uso. Os vídeos já publicados são relidos do próprio canal. Se o cache se perder, a soma de custos do mês recomeça do zero: defina também um limite de gasto no Claude Console.

Não use a nuvem e um agendamento local ao mesmo tempo.

## Como funciona

| Etapa | Módulo em `src/agents` | Saída em `output/ID/` |
|---|---|---|
| Analista | `a10_analista` | `00_analista.json` |
| Radar | `a01_radar` | `01_radar.json` |
| Engenharia reversa | `a02_engenharia` | `02_engenharia.json` |
| Estrategista | `a03_estrategista` | `03_estrategia.json` |
| Pesquisa e checagem | `a04_pesquisador` | `04_bruto.json`, `04_dossie.json` |
| Roteiro | `a05_roteirista` | `05_roteiro.json` |
| Título e thumbnail | `a06_titulo_thumb` | `06_titulo.json`, `thumbnail.png` |
| Voz | `a07_voz` | `07_voz.json`, `narracao.wav` |
| Edição | `a08_editor` | `longo.mp4`, `longo.srt` |
| Shorts e carrossel | `a11_reaproveitador` | `short1.mp4` a `short3.mp4`, `carrossel.md` |
| Publicação | `a09_publicador` | `09_metadados.json`, `11_publicacao.json` |

Para refazer uma etapa, apague o JSON dela e os seguintes, depois use `--retomar ID`.

### Checagens antes de publicar

- **Fatos:** todo número falado ou desenhado precisa casar com um fato do dossiê. Cada fato tem o trecho procurado na página de origem; o que não for encontrado é descartado.
- **Linguagem:** barra recomendação de investimento, promessa de ganho e acusação sem fato documentado.
- **Molde:** pelo menos 3 de 5 dimensões mudam entre vídeos seguidos.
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
