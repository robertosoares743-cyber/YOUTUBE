# Padrão dos Shorts: a base aprovada

Matheus, 30/12/2026, depois de ver os três: "Os 3 videos ficaram perfeitos, utilize como base rigida para seguir esse padrão, intro que da curiosidade ganha o usuario".

Vale para todo Short avulso do Império em Jogo. Onde outro manual permitir abertura diferente (vídeo ou foto no primeiro quadro, gancho de até 14 palavras), vale este.
Trava: `padrao` (`src/padrao.py`), junto com as outras em `pipeline.shorts_avulsos`. Short que falha não ganha selo, e sem selo não publica.

## As três peças de referência

| | Janela do avião | 21 OVNIs | 1 bilhão |
|---|---|---|---|
| Projeto | `20261230-1200` | `20261230-1201` | `20261230-1202` |
| Gancho | Por que a janela do avião tem um furo? | Caças do Brasil seguiram 21 OVNIs que ninguém explicou. | 1 milhão de segundos são 11 dias, e 1 bilhão? |
| Palavras do gancho | 9 | 9 | 10 |
| Gancho termina em | 1,8 s | 3,1 s | 2,4 s |
| Virada termina em | 5,0 s | 6,2 s | 4,9 s |
| Duração | 24 s | 31 s | 20 s |
| Palavras de fala | 89 | 89 | 65 |
| Cenas | 8 | 8 | 6 |
| Cena mais longa | 4,0 s | 5,8 s | 4,5 s |
| Parte em 3D | 73% | 64% | 78% |

## A forma, na ordem

1. **Curiosidade (0 a 3 s).** Uma frase de até 10 palavras que deixa uma pergunta na cabeça. Teste: quem ouve só ela consegue responder? Se consegue, reescreva. Número grande sozinho não basta.
2. **Primeiro quadro.** O objeto do assunto em 3D, com a câmera já andando, e até 3 palavras grandes ("Um furo?", "21 OVNIs", "E 1 bilhão?").
3. **Virada (até 6,5 s).** A frase seguinte contraria o que a pessoa pensou e deixa outra pergunta aberta. Pode dar uma pista, mas não fecha o assunto: a explicação
   completa vem depois da metade. Se ela já responde o gancho, precisa trazer um espanto maior que a pergunta, como em 1 bilhão.
4. **Explicação.** Cada cena mostra o objeto de um jeito novo; nenhum plano se repete e nenhuma cena passa de 6 s. O 3D ocupa ao menos 60% do vídeo.
   Perto do meio, renove a curiosidade: uma pergunta curta que a frase seguinte responde ("E se a de fora quebrar?") ou um fato que espanta mais que o anterior.
5. **Prova.** Ao menos uma página real no meio, com a frase grifada. Os 20% de imagem real da trava `realidade` continuam valendo.
   Entre a virada e os 10 s, prefira 3D em ação; página ali só em português e por até 3,5 s. Página em inglês entra com o trecho traduzido na própria página, sem aviso de tradução na tela.
6. **Volta.** A última frase repete a palavra ou o número do gancho, e a última cena volta ao objeto da abertura, para o vídeo emendar em outra volta.
7. **Título e capa.** O melhor título do canal é a própria pergunta do gancho. Título que só dá nome à coisa ou que conta a resposta não serve, e a capa não entrega a virada.

Duração de 18 a 35 s, com 60 a 95 palavras. Voz, volume, legenda, planilha nos financeiros, comentário fixado e legenda em inglês seguem as regras que já existiam.

## Acabamento (auditoria de 01/01/2027)

- **3D:** texto sempre nítido, por cima da imagem; placa, gesto e som entram na palavra dita (`dita()` em `assets/tres/palco.js`). Placa não encosta no selo da fonte, no título nem na borda: a montagem mede e para. Nenhum plano começa nem termina parado.
- **Som:** todas as frases na mesma altura, música própria por formato, e efeito só onde algo acontece na tela, sempre na virada e na última cena (`src/som.py`).
- **Legenda e selo:** linhas equilibradas, sem palavra sozinha, e o selo da fonte acima da legenda.
- **Caso real com família:** sem corpo, sem desenho no lugar dele, sem nome na voz nem na página, e a conclusão oficial dita como conclusão oficial.

## O que não é fixo

A forma é fixa; o conteúdo nunca. Cada Short tem assunto, objeto em 3D, planos, palavras e página próprios. Trocar só o nome num vídeo igual é conteúdo em massa, que o YouTube
não monetiza (`MONETIZACAO.md`). As viradas também variam: nem todas começam com "Não é". Assunto sem objeto em 3D na biblioteca espera o objeto ser feito em `assets/tres/objetos/`.

## O que ainda não se sabe

O padrão é a escolha do Matheus, ainda sem prova de audiência: em 30/12/2026 só o dos OVNIs estava no ar, como 10º do dia. Ler "Na abertura" no `REGISTRO_PECAS.md` quando os três
tiverem alguns dias no ar. Shorts que saem de um vídeo longo recebem a mesma orientação no roteiro, mas a trava ainda não cobra deles; resolver antes do próximo longo.
