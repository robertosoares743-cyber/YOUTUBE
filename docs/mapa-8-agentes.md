# Mapa: os 8 agentes do post e o que o projeto já tem

Origem: entrada "Sistema de 8 agentes" do `MESTRE.md`, de 26/12/2026. A receita que o post mostra é declarada pelo autor, sem prova, e não foi usada aqui.

| Agente do post | No projeto | Situação |
|---|---|---|
| 1. Roteirista com fórmulas de gancho | `a05_roteirista`, `src/ganchos.py`, `a14_anatomia`, `src/moldes.json` | Já existia. São 25 fórmulas com nome, separadas por pilar em `src/variacao.py`, e o rodízio impede repetir em seguida. |
| 2. Título e capa | `a06_titulo_thumb` | Já existia: 4 pares, cada um com a hipótese de clique. |
| 3. Editor | `a08_editor`, `src/direcao.py` | Já existia. Segue a trava `realidade`. |
| 4. Planejador | `a03_estrategista`, `a15_calendario`, `BANCO_30_DIAS.md` | Já existia. |
| 5. Motor de viralização | `a01_radar`, `a02_engenharia`, `a12_espiao`, `a13_ideias` | Já existia. |
| 6. Otimizador de busca | `a16_busca` | **Faltava.** Antes, as tags eram sugeridas junto com o título, sem medição nem conferência. |
| 7. Métricas | `a10_analista` | **Existia em parte.** Já media visualizações, minutos, retenção e CTR. Faltavam a origem do público, os termos digitados na busca, a entrada manual e o efeito na nota das ideias e no rodízio de moldes. |
| 8. Reaproveitador | `a11_reaproveitador` | Já existia: 3 Shorts e um carrossel por vídeo. Cada Short leva o link do vídeo longo. As métricas de cada Short ainda não são guardadas em separado. |

## O que ainda depende de dado real

- O canal ainda não tem vídeos suficientes para comparar grupos. A retenção só muda nota e rodízio com dois vídeos medidos em cada grupo.
- A API do YouTube pode não entregar o CTR. Nesse caso, ele entra pelo arquivo `data/metricas_manuais.csv`.
- A consulta da origem do público foi testada com resposta simulada. Falta conferir com um vídeo do canal que já tenha público.
