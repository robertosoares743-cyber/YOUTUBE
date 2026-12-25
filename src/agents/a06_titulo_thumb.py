"""Agente 6: título e capa na técnica dos canais grandes, com foto livre e texto próprio."""
from .. import animacao
from ..core import fotos, llm
from ..core.erros import ErroModulo

ESQUEMA = llm.obj(titulos=llm.lista(llm.TXT), escolhido=llm.TXT, motivo=llm.TXT, texto_thumbnail=llm.TXT,
                  destaque_thumbnail=llm.TXT, foto_thumbnail=llm.TXT, abertura_descricao=llm.TXT, hashtags=llm.lista(llm.TXT), tags=llm.lista(llm.TXT))
SISTEMA = """Você escreve título, capa e descrição de vídeos do YouTube em português brasileiro sobre empresas, tecnologia e IA.
Curiosidade honesta: o vídeo precisa entregar o que o título promete.
- Título, capa e descrição tratam do assunto único do vídeo e despertam a pergunta que ele responde. O título cita o assunto pelo nome.
  Não use caso lateral nem número solto. Quem não é da área precisa entender e querer saber.
- Título: de 30 a 60 letras, de 5 a 10 palavras, com sujeito concreto (a empresa, a IA usada, o objeto) e uma tensão: um número,
  uma pergunta ou um resultado inesperado. Nada de "tudo vai mudar", "você não vai acreditar" ou caixa alta no título inteiro.
- "texto_thumbnail" tem de 1 a 4 palavras, completa o título sem repeti-lo e se lê num celular.
- "destaque_thumbnail" é um número curto que aparece no roteiro (ex.: "R$ 20 bi"), ou vazio. As duas partes somam até 5 palavras.
- "foto_thumbnail" diz em inglês o objeto único da capa, em 1 a 3 palavras concretas, com alternativas separadas por "|".
- "abertura_descricao": 2 a 4 frases curtas que contam a história e param antes da resposta. A primeira tem até 120 letras e
  funciona sozinha, porque é o que aparece antes de "mostrar mais". Fale com quem assiste; sem "neste vídeo você vai aprender".
- "hashtags": 3, sem #. "tags": de 8 a 12 buscas reais que levariam a este vídeo."""


def executar(ctx, entrada):
    r = entrada["roteiro"]
    pronto = ctx.ler("06_titulo")
    if not pronto:
        eng = entrada["engenharia"]
        pronto = llm.gerar_json(
            ctx, SISTEMA,
            f"Empresa: {entrada['pauta']['empresa']}\nAssunto único: {r['historia']['assunto']}\nTermos: {', '.join(r['historia']['termos'])}\nPergunta: {r['historia']['pergunta']}\nTese: {r['tese']}\nGancho: {r['gancho']}\n"
            f"Padrões estatísticos do nicho: {eng}\nEscreva 10 títulos e escolha 1.",
            ESQUEMA, rotulo="a06_titulo")
        if pronto["escolhido"] not in pronto["titulos"]:
            pronto["titulos"].append(pronto["escolhido"])
    if not (ctx.pasta / "thumbnail.png").exists():
        foto = next((f for t in pronto["foto_thumbnail"].split("|") if (f := fotos.buscar(ctx, t.strip()))), None)
        if not foto:
            raise ErroModulo(f"nenhuma foto livre para a capa: '{pronto['foto_thumbnail']}'")
        animacao.capa(ctx.pasta / "thumbnail.png", entrada["combo"]["paleta"], pronto["texto_thumbnail"], pronto["destaque_thumbnail"],
                      foto["arquivo"], layout=len(ctx.db.enviados()) % 2)
        pronto["credito_capa"] = {k: v for k, v in foto.items() if k != "arquivo"}
    return pronto
