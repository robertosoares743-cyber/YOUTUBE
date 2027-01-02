"""O padrão dos Shorts do Império em Jogo (PADRAO_SHORTS.md): a forma dos três que o Matheus aprovou em 30/12/2026.

"Os 3 videos ficaram perfeitos, utilize como base rigida para seguir esse padrão, intro que da curiosidade ganha o usuario."
As medidas vieram dessas três peças: janela do avião, 21 OVNIs e 1 bilhão. A forma é fixa; assunto, objeto em 3D, planos e palavras mudam sempre.
Soma-se à trava `intro`, que vale para todos os canais e é mais larga.
"""
import re
import statistics

from .direcao import completar, palavras
from .intro import ABRE, VIRA, curiosidade

GANCHO, TELA, FALA = 10, 3, (60, 95)     # palavras: do gancho, da primeira cena e da fala inteira
DURACAO, VIRADA, CENA = (18, 35), 6.5, 6  # segundos
TRES_D, PROVA = .6, 1                     # parte do vídeo em 3D; páginas que provam
VAZIAS = {"para", "pelo", "pela", "quem", "qual", "quando", "como", "onde", "esse", "essa", "este", "esta", "isso", "aquele", "aquela", "aqueles", "aquelas", "mais", "mesmo",
          "você", "ninguém", "nunca", "hoje", "agora", "está", "estão", "eles", "elas", "dele", "dela", "porque", "foram", "tinha", "sobre", "ainda", "todo", "toda", "tudo", "dentro"}


def _palavras(t):
    return {p[:5] if p.isalpha() else p for p in re.findall(r"\d[\d.,]*\d|\w+", t.lower()) if p not in VAZIAS and (len(p) > 3 or p[0].isdigit())}


def roteiro(r, com_tela=True):
    """O que dá para conferir antes de gastar com voz, 3D e montagem. Sem `com_tela`, só o texto: o roteirista escreve a fala antes das cenas."""
    e = []
    for n, s in enumerate(r["shorts"], 1):
        g, frases = s["gancho"].strip(), [f for f in re.split(r"(?<=[.!?…])\s+", s["narracao"].strip()) if f]
        diz = lambda t: e.append(f"short {n}, fora do padrão aprovado: {t}")
        if len(g.split()) > GANCHO:
            diz(f"gancho com {len(g.split())} palavras; o limite é {GANCHO}")
        if not (ABRE.search(g) or curiosidade(s)[0]):
            diz(f"o gancho não deixa curiosidade ('{g[:60]}'): quem ouve só ele precisa ficar com uma pergunta na cabeça; número grande sozinho não basta")
        if not (frases and VIRA.search(frases[0])):
            diz("a virada vem logo na primeira frase depois do gancho")
        if not FALA[0] <= (t := len(f"{g} {s['narracao']}".split())) <= FALA[1]:
            diz(f"{t} palavras de fala; o padrão vai de {FALA[0]} a {FALA[1]}")
        ditas = [" ".join(palavras(f)) for f in (g, *frases)]
        if dobro := next((f for f, d in zip((g, *frases), ditas) if ditas.count(d) > 1), None):
            diz(f"frase repetida na fala: '{dobro}'")
        c = [len(f.split()) for f in (g, *frases)]
        if len(c) > 5 and statistics.pstdev(c) < 1.5:  # os aprovados ficam entre 2,6 e 3,4; frases todas do mesmo tamanho soam como lista lida
            diz(f"ritmo monótono {c}: misture frase curta com frase de 12 palavras ou mais")
        if re.search(r"\bsob\b", s["narracao"], re.I):
            diz("'sob' se confunde com 'sobre' na voz: use 'debaixo de'")
        if frases and not _palavras(g) & _palavras(frases[-1]):
            diz("a última frase não volta ao gancho: repita a palavra ou o número dele, para o vídeo emendar em outra volta")
        if not com_tela:
            continue
        cenas = [completar(v) for v in s["visuais"]]
        if not cenas:
            diz("sem cenas")
            continue
        a, z = cenas[0], cenas[-1]
        if a["tipo"] != "3d":
            diz(f"abre com '{a['tipo']}'; o padrão abre com o objeto do assunto em 3D")
        if not 1 <= len(f"{a['titulo']} {a['texto']}".split()) <= TELA:
            diz(f"a primeira cena leva de 1 a {TELA} palavras grandes")
        if z["tipo"] != "3d" or z["broll"] != a["broll"]:
            diz("a última cena volta ao mesmo objeto em 3D da abertura")
        planos = [(v["broll"], v["acao"]) for v in cenas if v["tipo"] == "3d"]
        if len(set(planos)) < len(planos):
            diz("plano 3D repetido: cada cena mostra o objeto de um jeito novo")
        if sum(v["tipo"] == "tela" for v in cenas) < PROVA:
            diz("falta a página real que prova o que a voz diz: grave a página antes da voz")
    return e


def pronto(r, feitos, vozes):
    """O que só se sabe com o vídeo montado."""
    e = []
    for n, (s, x, v) in enumerate(zip(r["shorts"], feitos, vozes), 1):
        diz = lambda t: e.append(f"short {n}, fora do padrão aprovado: {t}")
        total, cortes = x["duracao"], x.get("cortes") or []
        if not DURACAO[0] <= total <= DURACAO[1]:
            diz(f"{total:.0f} s; o padrão vai de {DURACAO[0]} a {DURACAO[1]} s")
        if len(v["frases"]) < 2 or v["frases"][1]["fim"] > VIRADA:
            diz(f"a virada precisa terminar até {VIRADA} s")
        if len(cortes) != len(s["visuais"]):
            diz(f"{len(cortes)} cortes para {len(s['visuais'])} cenas: monte de novo")
            continue
        partes = [b - a for a, b in zip(cortes, [*cortes[1:], total])]
        if max(partes) > CENA:
            diz(f"cena de {max(partes):.1f} s; nenhuma passa de {CENA} s")
        if (p := sum(t for t, c in zip(partes, s["visuais"]) if c["tipo"] == "3d") / total) < TRES_D:
            diz(f"{p:.0%} do vídeo em 3D; o mínimo é {TRES_D:.0%}")
    return e
