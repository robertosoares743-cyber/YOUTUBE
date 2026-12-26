# CLAUDE.md — Império em Jogo

Sistema automático de canal de YouTube em pt-BR: documentários curtos e originais sobre como empresas que atuam no Brasil ganham dinheiro, cresceram, quase quebraram ou mudaram um mercado. Pipeline de agentes em `src/agents/` (a01 radar → a11 reaproveitador), entrada por `python main.py` (`radar`, `dry-run`, `run`, `analisar`, `status`), configuração em `config.yaml`, segredos só em `.env` (nunca no Git).

## Ponte com o Mestre — LEIA EM TODA SESSÃO

Este repositório tem uma ponte com o **Mestre**, o agente pessoal do Matheus, que acompanha o projeto de fora e registra dicas, ideias que o Matheus viu e mandou para ele, e análises no arquivo **`MESTRE.md`** na raiz deste repositório.

Protocolo obrigatório no início de **toda** sessão do Claude Code neste projeto:

1. Rode `git pull` (ou avise o Matheus se houver conflito/alterações locais que impeçam) para enxergar a versão mais recente do `MESTRE.md`.
2. Leia o `MESTRE.md` inteiro e identifique os itens com status `novo` ou `pendente`.
3. Antes de qualquer outra tarefa, mostre ao Matheus um resumo curto do que há de novo/pendente na ponte, em ordem de prioridade.
4. Para cada item: se o Matheus aprovar (ou se o item estiver marcado como `executar`), implemente seguindo os critérios de aceite do próprio item. Se ele não aprovar agora, deixe o status como está — não apague nem ignore silenciosamente.
5. Ao concluir um item, atualize o status dele no `MESTRE.md` para `feito`, com data, o que foi feito e o commit/PR correspondente, e faça commit dessa atualização junto com o trabalho. Se travar, marque `bloqueado` e escreva exatamente o que falta (credencial, decisão do Matheus, erro).
6. Nunca apague entradas do `MESTRE.md`. Histórico é parte da ponte: o Mestre lê o que você marcou para saber o que já foi feito sem o Matheus precisar repetir.

## Regras do projeto (não negociáveis)

- **Preserve a base.** Melhorias entram como upgrade sobre o pipeline existente. Não reconstrua, não troque o nicho, não duplique módulo que já existe sem justificar.
- **Originalidade e monetização:** tendência e estrutura de vídeos de referência inspiram pauta e molde; tese, roteiro, pesquisa e visual são criação própria. Nada de copiar, traduzir ou parafrasear de perto conteúdo alheio, e nada de conteúdo em massa no mesmo molde (gate anti-template em `src/gates.py`).
- **Fact-check:** cada número do roteiro aponta para uma fonte no dossiê. Sem fonte, fora do roteiro. Não é recomendação de investimento.
- **Sem inventar dado:** decisão sem número e link não vale. Se faltar credencial ou a API falhar, pare o módulo, registre e diga exatamente o que falta — nunca finja que publicou.
- **Segredos:** chaves só em `.env`/Secrets do GitHub. Custos registrados, respeitar o teto em `config.yaml` e as cotas das APIs oficiais.
- **Testes:** rode a suíte em `tests/` após mudanças e mostre o resultado. Mudança sem teste rodado não está pronta.
