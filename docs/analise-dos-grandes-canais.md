# Como os grandes canais montam os vídeos, e o que muda no Império em Jogo

Medido em 25/12/2026 pela API do YouTube: até 100 envios mais recentes de 31 canais com mais de 100 mil inscritos.
A API mostra título, duração, capítulos e visualizações. Ela **não** mostra retenção nem cortes de outros canais.

## O que os números mostram

**1. Vídeo longo de negócios fica entre 16 e 25 minutos; demonstração de IA é mais curta.**

| Canal | Tipo | Duração mediana | Visualizações medianas |
|---|---|---|---|
| MagnatesMedia | negócios | 25 min | 1,2 milhão |
| ColdFusion | negócios e tecnologia | 19 min | 821 mil |
| How Money Works | negócios | 16 min | 1,0 milhão |
| PolyMatter | negócios | 17 min | 673 mil |
| WSJ | negócios | 8 min | 594 mil |
| Fireship | tecnologia e IA | 6 min | 1,3 milhão |
| Nate Herk | IA aplicada, com demonstração | 12 min | 99 mil |
| AI Explained | IA | 19 min | 111 mil |
| Ciência Todo Dia | Brasil, explicação | 14 min | 650 mil |
| Elementar | Brasil, explicação | 15 min | 153 mil |
| Código Fonte TV | Brasil, tecnologia | 18 min | 51 mil |

**2. A história é dividida em 4 a 16 capítulos, quase sempre de 1 a 3 minutos e meio.** O primeiro bloco costuma durar
de 30 a 100 segundos e já entrega o assunto: "The Cybertruck failure" (WSJ), "Adobe Loses 80%" (Logically Answered).

**3. Falar de IA ajuda, mas não basta.** Mediana de visualizações dos vídeos com IA no título, contra os demais do mesmo canal:

| Ajudou | Atrapalhou |
|---|---|
| Fireship 1,39x, ColdFusion 1,27x, Filipe Deschamps 1,23x, How Money Works 1,11x | CNBC 0,30x, Canaltech 0,63x, Logically Answered 0,67x |

São amostras pequenas (de 4 a 36 vídeos de IA por canal) e não provam causa.

**4. Aplicação real tem público no Brasil.** Entre os mais vistos em português desde março, nas buscas sobre IA e empresas:
"Criando um produto no Claude" (620 mil), "Claude: como usar na prática" (601 mil), "Agentes de IA em 18 minutos" (533 mil)
e o tutorial de Claude Code da Hotmart (407 mil). São os campeões da busca, não a média.
Já os títulos vagos, como "A IA vai mudar tudo", ficaram quase todos entre 3 mil e 12 mil.

**5. O título campeão promete uma coisa concreta.** Um caso ("Why Big Pizza Chains Are Struggling"), uma lista de usos
("15 Mind Blowing Ways to Use Claude") ou uma pergunta do dia a dia ("Por que o Brasil só faz casas quadradas?").

## Onde está o espaço

Os canais de negócios contam a história da empresa e raramente abrem o sistema. Os de IA mostram a ferramenta e raramente
mostram o dinheiro. O Império em Jogo junta os dois: **o que a tecnologia faz dentro da empresa, e quanto isso muda a conta.**

## Os formatos do canal

| Formato | O que o público vê | Frequência |
|---|---|---|
| **IA na prática** | Um sistema de verdade construído com IA, a tela funcionando, o teste e o resultado medido | 1 a cada 3 |
| **Por dentro do sistema** | Como uma empresa conhecida usa IA, app, dados ou robôs, peça por peça | 1 a cada 3 |
| **Negócio** | Como ganha dinheiro, a decisão, a disputa ou a virada, sempre com um bloco sobre o papel da tecnologia | 1 a cada 3 |

### Roteiro de "IA na prática"

1. **Resultado primeiro**: a tela funcionando e o número final, nos primeiros 20 segundos.
2. **O problema**: quanto essa tarefa custa ou trava uma empresa.
3. **O pedido**: o que foi escrito para a IA, na tela.
4. **A construção**: as peças do sistema, com o código real passando.
5. **O teste**: dados fictícios com erros plantados, para dar para medir acerto e falha.
6. **Onde ela errou** e como foi corrigido.
7. **O que muda na empresa**: tarefa, custo, risco e quem continua precisando conferir.

Regras: nada encenado. A tela é gravação do sistema rodando, o número sai do teste, dado inventado leva o aviso
"dados fictícios" e o erro aparece no vídeo.

### Roteiro de "Por dentro do sistema"

Gesto do cliente, o que acontece por trás, as peças do sistema, o resultado declarado, o que terceiros mediram,
o que pode dar errado, o que outra empresa pode copiar.

## Como o vídeo é montado na tela

Quadros assistidos em 25/12/2026, com contagem de cortes no primeiro minuto.

| Vídeo | Cortes por minuto | O que aparece | Vinheta |
|---|---|---|---|
| WSJ, Cybertruck (7 min) | 21 | filmagem real, número gigante sobre imagem escurecida, gráfico em fundo liso, manchetes | 0:40, depois do gancho |
| ColdFusion, Nvidia (26 min) | 15 | gráfico com número nos 10 primeiros segundos, fotos de gente e prédio, manchetes, documentos | 0:52 |
| Logically Answered, Adobe (17 min) | 23 | documento com trecho marcado, gráfico que cresce, foto e filme de rua | 0:46, em cartela de capítulo |
| Nate Herk, tutorial de IA (12 min) | 14 | apresentador e tela do sistema, quadros e textos marcados | sem |
| Elementar (14 min) | não medido | produto real na mão, reportagem rolando, muita filmagem de mercado | sem |

Regras que o sistema passou a seguir (`src/direcao.py` e `src/agents/a08_editor.py`):

1. Imagem real em pelo menos 60% da narração: foto, vídeo ou tela de sistema rodando. Só ícone, no máximo 15%.
2. Número aparece gigante sobre a foto escurecida. Gráfico e documento também ganham foto ao fundo.
3. Foto fica no máximo 16 palavras no ar, cerca de 6 segundos, sempre com a câmera andando.
4. Documento com o trecho principal marcado enquanto a voz lê.
5. Gancho primeiro, vinheta de 4 segundos depois, perto dos 25 segundos.

## Capas, títulos e descrições

48 vídeos entre os mais vistos dos canais medidos.

- **Capa:** um único objeto ou rosto real ocupa cerca de metade; de 0 a 4 palavras em letra muito pesada, branca com uma cor de
  destaque (amarelo ou vermelho); fundo escuro ou desfocado; marca pequena do canal no canto. O sistema usa foto livre, letra
  Anton, branco e amarelo, e a coroa no canto. A arte de ninguém é copiada.
- **Título:** 45 letras e 7 palavras e meia na mediana; 14 dos 48 têm número e 17 fazem pergunta. O sistema pede de 30 a 60 letras.
- **Descrição:** 1.500 letras na mediana. As duas primeiras linhas contam a história; 27 têm capítulos, 24 citam fontes e 23 usam
  hashtags. O sistema monta: abertura em 2 a 4 frases, pergunta para comentar, capítulos, fontes, créditos, avisos e 3 hashtags.

## Primeiros vídeos

Cada um rende 3 Shorts com gancho próprio.

| # | Formato | Vídeo | Situação |
|---|---|---|---|
| 1 | Por dentro do sistema | Por que o Pix incomoda os Estados Unidos? | tema escolhido, roteiro a escrever |
| - | IA na prática | A IA procurou dinheiro perdido em mil notas fiscais | descartado: ninguém procura esse assunto e o vídeo misturava temas |
| 2 | Por dentro do sistema | A vendedora do Magalu que não existe: como a Lu vende no WhatsApp | fontes lidas |
| 3 | Por dentro do sistema | O Nubank testou a IA com clientes que não existem | fontes lidas, falta ler o estudo original |
| 4 | Negócio, a decisão | A Klarna trocou atendentes por IA e voltou atrás | fontes lidas |
| 5 | IA na prática | Um painel de vendas feito por IA, do pedido à tela | a construir |
| 6 | Negócio, a disputa | ChatGPT contra Claude: quem ganha dinheiro com as empresas | números de 2026 divergem, falta conferir |
| 7 | IA na prática | Um atendente de IA para uma loja, e a tentativa de enganar ele | precisa da chave da Claude |
| 8 | Por dentro do sistema | Quanto custa um agente de IA depois das horas de conferência | fontes lidas |
| 9 | Negócio, a virada | Casas Bahia: por que vender muito não bastou | pronto, sai depois dos de IA |

Exemplo do cuidado com número: o Magalu declara conversão 3 vezes maior no WhatsApp; o BTG relatou 10% a mais em testes
preliminares de novembro de 2025. O vídeo mostra os dois e diz de quem é cada um.

## Transparência

O canal é produzido com o Claude, da Anthropic. Isso vai na descrição de cada vídeo, e comparações entre Claude, ChatGPT
e outros usam número de terceiros sempre que houver.

## Fontes

- [Magalu, caso na página da Meta](https://whatsappbusiness.com/pt-br/resources/success-stories/magalu/) e [na Bain](https://www.bain.com/pt-br/client-results/ai/magalu/) (declarado pela empresa)
- [BTG sobre o WhatsApp da Lu, no Seu Dinheiro](https://www.seudinheiro.com/2025/empresas/o-novo-trunfo-do-magazine-luiza-mglu3-por-que-o-btg-pactual-ve-alavanca-de-vendas-nesta-nova-ferramenta-da-empresa-bdap/)
- [Klarna, CX Dive](https://www.customerexperiencedive.com/news/klarna-reinvests-human-talent-customer-service-AI/747586/)
- [Nubank e clientes simulados, Paraíba Business](https://paraibabusiness.com.br/nubank-usa-clientes-simulados-para-testar-ia-e-eleva-autoatendimento-em-882-pontos/)
- [Uso de IA nas empresas brasileiras, Bain, 2026](https://www.bain.com/pt-br/insights/uso-de-ia-chega-a-95-das-empresas-no-brasil/)
- [Onde agentes de IA economizam, CIO](https://cio.com/article/4228524/where-ai-agents-are-showing-real-it-savings.html)
