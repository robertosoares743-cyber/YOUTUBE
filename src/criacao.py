"""O que faz um roteiro prender, conferido por máquina: MILHOES.md, ESTUDO_MELHORIAS.md e FALTAS_E_CORRECOES.md viram trava aqui.

O pedido à IA não basta: muita peça é escrita à mão, na sessão, e só o que está aqui segura a regra. Vale para o vídeo longo e para cada Short.
"""
import re

from . import desejo, intro
from .direcao import _pecas, assuntos, completar, falas, localizar, palavras

FRASE_MAX, FRASE_MEDIA = 25, 14
VAGO = re.compile(r"\b(?:milhares|dezenas|centenas|milh[õo]es|bilh[õo]es) de\b|\b(?:muit[oa]s?|v[áa]ri[oa]s|divers[oa]s|in[úu]mer[oa]s|enorme quantidade de) (?:pessoas|empresas|clientes|usu[áa]rios|vezes|anos|d[óo]lares|reais)\b", re.I)
SAUDACAO = re.compile(r"\b(?:ol[áa]|oi|fala,? (?:galera|pessoal)|bem[- ]vind[oa]s?|bom dia|boa (?:tarde|noite)|neste v[íi]deo|hoje (?:eu |a gente |n[óo]s )?(?:vou|vai|vamos) (?:falar|mostrar|contar))\b", re.I)
VIRADA = re.compile(r"(?:^|[.!?]\s+)(?:mas|s[óo] que|por[ée]m|acontece que|a[íi] veio)\b", re.I)
PALAVRAS_POR_S = 2.5
EXTENSO = dict(zip("um uma dois duas tres quatro cinco seis sete oito nove dez".split(), "1 1 2 2 3 4 5 6 7 8 9 10".split()))
VIEWS_MIN = 10000


def _frases(t):
    return [f for f in re.split(r"(?<=[.!?…])\s+", t.strip()) if f]


def embalagem(r, formatos):
    """A promessa vem antes do roteiro: formato da casa, título e capa como uma coisa só, e a prova de que o tema tem público."""
    e, em = [], r.get("embalagem") or {}
    if r.get("formato") not in formatos:
        e.append(f"embalagem: escolha um formato da casa ({', '.join(formatos)}) antes de escrever")
    if not all(em.get(k) for k in ("titulo", "capa", "promessa")):
        return e + ["embalagem: título, texto da capa e promessa são decididos antes do roteiro"]
    if len(em["capa"].split()) > 4:
        e.append("embalagem: a capa tem uma ideia só, em até 4 palavras")
    provas = [d for d in em.get("demanda", []) if str(d.get("url", "")).startswith("http") and d.get("views", 0) > 0 and d.get("media_canal", 0) > 0]
    if not provas:
        e.append("embalagem: falta a prova de demanda: um vídeo de outro canal sobre o tema, com link, visualizações e a média daquele canal")
    elif not any(d["views"] >= VIEWS_MIN and d["views"] >= 1.5 * d["media_canal"] for d in provas):
        e.append(f"embalagem: o tema não provou demanda: nenhum vídeo citado passou de {VIEWS_MIN} visualizações e de 1,5 vez a média do próprio canal")
    abertura = " ".join([r["gancho"], *r["blocos"][0]["narracao"].split()[:75]])
    if not assuntos(f"{em['titulo']} {em['capa']}", r["historia"]["termos"]) & assuntos(abertura):
        e.append("embalagem: os primeiros 30 segundos não confirmam o que o título e a capa prometem")
    return e


def demanda_real(r, ler, nosso=""):
    """A prova de demanda é lida no YouTube, não digitada: o vídeo existe, é de outro canal e tem mesmo as visualizações citadas.
    `ler(id)` devolve {"views", "canal"} ou None quando o vídeo não existe."""
    e = []
    for d in (r.get("embalagem") or {}).get("demanda", []):
        m = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", str(d.get("url", "")))
        v = m and ler(m[1])
        if not v:
            e.append(f"demanda: '{d.get('url')}' não é um vídeo que exista no YouTube")
        elif nosso and v["canal"] == nosso:
            e.append(f"demanda: {d['url']} é do nosso canal; a prova precisa vir de fora")
        elif v["views"] < d.get("views", 0) * .95:
            e.append(f"demanda: {d['url']} tem {v['views']} visualizações, e a embalagem diz {d['views']}")
    return e


def texto(r):
    """Gancho, virada, frase curta e número exato no longo; fecho que chama o começo no Short."""
    e, blocos = [], r["blocos"]
    if len(_frases(r["gancho"])) > 2:
        e.append("gancho: até duas frases")
    if SAUDACAO.search(r["gancho"]):
        e.append("gancho: abre com a frase mais forte do roteiro, sem saudação nem 'neste vídeo'")
    if len(blocos) >= 4 and not any(VIRADA.search(b["narracao"]) for b in blocos[len(blocos) // 3:-1]):
        e.append("falta a virada no meio: um 'só que' com dado novo")
    for onde, partes in _pecas(r):
        fs = [f for _, fala in partes for f in _frases(fala)]
        e += [f"{onde[2:]}: frase com {len(f.split())} palavras; o limite é {FRASE_MAX}: '{f[:50]}'" for f in fs if len(f.split()) > FRASE_MAX]
        if fs and (m := sum(len(f.split()) for f in fs) / len(fs)) > FRASE_MEDIA:
            e.append(f"{onde[2:]}: frases longas demais, {m:.0f} palavras em média; fale curto")
        e += [f"{onde[2:]}: quantidade vaga em '{f[:60]}': diga o número" for f in fs if VAGO.search(f) and not re.search(r"\d", f)]
    for n, s in enumerate(r["shorts"], 1):
        fim = _frases(s["narracao"])[-1]
        if not assuntos(fim) & assuntos(_frases(s["gancho"])[0]):
            e.append(f"short {n}: a última frase não chama a primeira ('{fim[:50]}'): sem isso o vídeo não emenda em outra volta")
    return e


def sincronia(r):
    """O que aparece escrito é o que a voz diz naquele instante: número na tela é número falado, item da lista é item citado."""
    e = []
    for onde, partes in _pecas(r):
        for visuais, fala in partes:
            vis, fala = [completar(v) for v in visuais], palavras(fala)
            pos = [p or 0 for p in localizar(fala, [v["trecho"] for v in vis])]
            for v, a, z in zip(vis, pos, pos[1:] + [len(fala)]):
                dito, nome = {y for p in fala[a:z] for y in (p, EXTENSO.get(p, p))}, f"{onde[2:]}, cena '{v['trecho'][:30]}'"
                if v["tipo"] == "numero" and (ns := [p for p in palavras(v["texto"]) if p.isdigit()]) and not set(ns) & dito:
                    e.append(f"{nome}: a tela mostra {v['texto']} e a voz não diz esse número ali")
                if v["acao"] in ("desenha", "lista", "fluxo") and v["rotulos"]:
                    fracas = [x for x in v["rotulos"] if not {p[:5] for p in palavras(x) if len(p) > 3} & {p[:5] for p in dito}]
                    if len(fracas) > len(v["rotulos"]) / 2:
                        e.append(f"{nome}: a voz não cita {', '.join(fracas)}: o item aparece na palavra que o nomeia")
    return e


def reengajamento(r, minutos=(3, 6)):
    """Perto dos 3 e dos 6 minutos entra uma revelação visual: número, gráfico ou comparação."""
    fortes, t, instantes = ("numero", "barras", "barras_h", "linha", "grade", "linha_tempo"), 0, []
    for b, fala in zip(r["blocos"], falas(r)):
        fala, vis = palavras(fala), [completar(v) for v in b["visuais"]]
        instantes += [(t + p) / PALAVRAS_POR_S for v, p in zip(vis, localizar(fala, [v["trecho"] for v in vis])) if p is not None and (v["tipo"] in fortes or v["acao"] in ("comparacao", "balanca"))]
        t += len(fala)
    fim = t / PALAVRAS_POR_S
    return [f"sem revelação visual perto dos {m} minutos: ponha ali um número, gráfico ou comparação" for m in minutos if m * 60 < fim - 45 and not any(abs(i - m * 60) <= 45 for i in instantes)]


def conferir(r, formatos):
    return embalagem(r, formatos) + desejo.pecas(r) + intro.texto(r) + intro.imagem(r) + texto(r) + sincronia(r) + reengajamento(r)
