"""Agente 5: roteiro com tese própria, preso aos fatos do dossiê."""
from .. import gates
from ..core import llm
from ..core.erros import GateReprovado
from ..ganchos import GANCHOS

VISUAL = llm.obj(
    tipo={"type": "string", "enum": ["cartao", "numero", "barras", "barras_h", "linha", "linha_tempo"]},
    titulo=llm.TXT, texto=llm.TXT, unidade=llm.TXT, rotulos=llm.lista(llm.TXT),
    series=llm.lista(llm.obj(nome=llm.TXT, valores=llm.lista(llm.NUM))),
    eventos=llm.lista(llm.TXT), fatos=llm.lista(llm.TXT), broll=llm.TXT)
BLOCO = llm.obj(titulo=llm.TXT, mini_gancho=llm.TXT, narracao=llm.TXT,
                fatos=llm.lista(llm.TXT), visuais=llm.lista(VISUAL))
SHORT = llm.obj(titulo=llm.TXT, gancho=llm.TXT, narracao=llm.TXT, fatos=llm.lista(llm.TXT), visual=VISUAL)
ESQUEMA = llm.obj(tese=llm.TXT, gancho=llm.TXT, blocos=llm.lista(BLOCO), cta=llm.TXT, shorts=llm.lista(SHORT))

SISTEMA = """Você escreve documentários curtos de negócios em português brasileiro, para adultos
de 25 a 44 anos. Tom de narrador curioso e preciso: nunca guru, nunca especialista financeiro.

Regras de conteúdo:
- Defenda uma tese própria, em uma frase, sustentada só pelos fatos fornecidos.
- Todo número falado ou desenhado vem de um fato, citado pelo id em "fatos".
- Escreva números em algarismos, no arredondamento do fato (R$ 3,2 bilhões).
- Ao comparar reais de anos diferentes, diga que os valores não descontam a inflação ou use o IPCA do dossiê.
- Opinião e interpretação aparecem como tal; não crie contexto que os fatos não sustentem.
- Empresa em recuperação judicial não faliu: use o termo exato.
- Liste os visuais de cada bloco na ordem em que a narração trata deles.
- Acusação só com a situação processual exata. Nada de recomendação de compra ou venda.
- Texto original: não reproduza frases das fontes.

Regras de formato:
- "gancho" cabe em 5 segundos de fala. Cada bloco termina com um mini-gancho para o próximo.
- Frases de até 25 palavras, ritmo de fala. "mini_gancho" repete a última frase da narração.
- De 3 a 5 visuais por bloco. Gráfico usa "rotulos" e "series" com valores na "unidade" informada
  (ex.: "R$ bilhões", "%"). "linha_tempo" usa "rotulos" (datas) e "eventos". "numero" traz o número em "texto".
- "broll" é um termo de busca em inglês para imagem genérica, sem marcas; vazio se não couber.
- Campo que não se aplica fica vazio."""


def executar(ctx, entrada):
    p, dossie, combo = entrada["pauta"], entrada["dossie"], entrada["combo"]
    v = ctx.cfg["video"]
    alvo = round((v["duracao_min_s"] + v["duracao_max_s"]) / 120 * v["palavras_por_minuto"])
    base = (f"Empresa: {p['empresa']}. Pilar: {p['pilar_nome']}.\nEstrutura dos blocos: {combo['ordem']}.\n"
            f"Gancho ({combo['gancho']}): {GANCHOS[combo['gancho']]}\nGráfico principal: {combo['grafico']}.\n"
            f"Tamanho: cerca de {alvo} palavras de narração, somando todos os blocos.\n"
            f"Shorts: {ctx.cfg['shorts']['por_video']}, de 70 a 110 palavras, cada um com gancho próprio.\n"
            "Aprendizados de vídeos anteriores:\n" + ("\n".join(f"- {a}" for a in ctx.db.aprendizados()) or "- nenhum") +
            "\n\nFatos verificados:\n" + "\n".join(f"[{f['id']}] {f['texto']} ({f['fonte']})" for f in dossie["fatos"]))
    pedido, motivos = base, []
    for _ in range(3):
        r = llm.gerar_json(ctx, SISTEMA, pedido, ESQUEMA, rotulo="a05_roteirista")
        motivos = gates.fatos(r, dossie) + gates.linguagem(r) + gates.tamanho(ctx.cfg, r)
        if not motivos:
            return r
        ctx.log("a05_roteirista").info("reprovado: %s", motivos)
        pedido = base + "\n\nA versão anterior foi reprovada. Escreva de novo corrigindo:\n- " + "\n- ".join(motivos[:25])
    raise GateReprovado(motivos)