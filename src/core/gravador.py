"""Grava páginas reais em movimento: abre o endereço, rola até o trecho citado e marca a frase enquanto a voz lê.

Depois de marcada a frase, a gravação para e a edição segue com aproximação lenta. A gravação vira uma pasta de quadros em output/<vídeo>/telas/<nome>/, que a cena "tela" toca como vídeo.
Cada pasta leva uma ficha.json (endereço, trecho, tradução, idioma e se sobrou inglês à vista), que as travas leem.
No Short, só o parágrafo citado fica na janela, com o título da matéria se ele estiver em português. Página em inglês entra traduzida (`traducoes`).
Só página pública. Se o site pedir verificação de robô, a gravação para com erro: a verificação nunca é contornada.
"""
import json
import re
import shutil

from .erros import ErroModulo

QPS = 15  # o mesmo ritmo de animacao.QPS_TELA
TELA = {"width": 1600, "height": 900}
VERIFICACAO = ("um momento", "just a moment", "attention required", "access denied")
INGLES = set("the of and with from this that your what how why when which are was were will have has had can not you they his her into about in is at by after who been he she it its to on".split())
PORTUGUES = set("de da do das dos que o os as um uma não com por para é e em no na nos nas ao à se foi são mais pelo pela ele ela eles sua seu".split())
PROMOVIDOS = '[id^="taboola"],.trc_related_container,.OUTBRAIN,.adsbygoogle,[id^="google_ads"],[id^="div-gpt-ad"]'  # "links promovidos" no meio da matéria
LIMPAR = """() => {
  for (const e of document.querySelectorAll('iframe,ins,video')) e.style.setProperty('visibility', 'hidden', 'important');
  for (const e of document.querySelectorAll('img,picture,figure')) if (e.getBoundingClientRect().width > 300) e.style.setProperty('display', 'none', 'important');  // foto da matéria tem dono
  for (const e of document.querySelectorAll('html > :not(head), html > :not(head) *')) {
    const p = getComputedStyle(e).position;
    if ((p === 'fixed' || p === 'sticky') && e !== document.body) e.style.setProperty('display', 'none', 'important');
  }
  for (const e of document.querySelectorAll('p,span,div,small')) if (/^(continua (após|depois d)\\s?a publicidade|publicidade)$/i.test(e.textContent.trim())) e.style.setProperty('visibility', 'hidden', 'important');
  document.documentElement.style.scrollBehavior = 'auto';
  new MutationObserver(l => { for (const m of l) for (const e of m.addedNodes) if (e.style) e.style.setProperty('display', 'none', 'important'); })
    .observe(document.documentElement, {childList: true, subtree: true});  // aviso e propaganda que chegam depois
}"""
MARCAR = """(frase) => {
  const limpo = s => s.replace(/\\s/g, ' ');
  for (const e of document.querySelectorAll('h1,h2,h3,p,li,td,tr,a,span,div')) {
    if (!e.getBoundingClientRect().width || getComputedStyle(e).visibility === 'hidden') continue;  // cópia escondida do mesmo título
    const anda = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let txt = '', nos = [], n;
    if (limpo(e.innerText || '').length > 1500 || !limpo(e.textContent).includes(frase)) continue;
    while (n = anda.nextNode()) { nos.push([txt.length, n]); txt += limpo(n.textContent); }
    const i = txt.indexOf(frase); if (i < 0) continue;
    const alvo = [];
    for (const [ini, no] of nos) {
      const a = Math.max(0, i - ini), b = Math.min(no.length, i + frase.length - ini);
      if (a < b) alvo.push([no, a, b]);
    }
    window.__marcas = alvo.map(([no, a, b]) => {
      const r = document.createRange(); r.setStart(no, a); r.setEnd(no, b);
      const m = document.createElement('span'); r.surroundContents(m);
      m.style.cssText = 'background:linear-gradient(#ffd84d,#ffd84d) no-repeat 0 0/0% 100%;color:#111!important;-webkit-text-fill-color:#111';
      return m;
    });
    window.__bloco = e;
    return true;
  }
  return null;
}"""
CONTINUAR = """() => {  // texto recolhido: aperta o mesmo botão que o leitor apertaria; link que leva a outra página fica quieto
  for (const e of [...document.querySelectorAll('button,a,div,span')].reverse()) {  // de dentro para fora: o botão costuma morar numa caixa com o mesmo texto
    if (!/^(continuar? lendo|(leia|ler|ver|mostrar) mais|ler (a )?matéria completa)$/i.test((e.innerText || '').trim()) || !e.getBoundingClientRect().width) continue;
    const h = e.closest('a')?.getAttribute('href');
    if (!h || h.startsWith('#') || h.startsWith('javascript')) return e.click();
  }
}"""
MEDIR = "() => { const c = __marcas[0].getBoundingClientRect(), b = __bloco.getBoundingClientRect(); return {topo: c.top + scrollY, x: b.left, l: b.width, a: __marcas.at(-1).getBoundingClientRect().bottom - c.top}; }"


ABRIR = """() => {  // o que flutua por cima do texto some, mesmo quando chega depois ou já estava na página escondido
  const m = window.__marcas || [];
  for (const e of document.querySelectorAll('PROMOVIDOS')) if (!m.some(x => e.contains(x))) e.style.setProperty('display', 'none', 'important');
  for (const e of document.querySelectorAll('html > :not(head), html > :not(head) *')) {
    const p = getComputedStyle(e).position;  // aviso de notificação costuma morar numa caixa fechada (shadowRoot)
    if ((p === 'fixed' || p === 'sticky' || e.shadowRoot || e.tagName === 'IFRAME') && !m.some(x => e.contains(x))) {
      e.style.setProperty('display', 'none', 'important');
      if (e.shadowRoot) e.shadowRoot.replaceChildren();  // o aviso do TNH1 desfazia o "display: none" sozinho
    }
  }
}""".replace("PROMOVIDOS", PROMOVIDOS)
VISTA = """() => __marcas.every(m => { const r = m.getClientRects()[0], e = r && document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  return e && (m.contains(e) || e.contains(m)) && r.left >= 0 && r.right <= innerWidth + 2 && getComputedStyle(m).visibility === 'visible'; })"""


TRADUZIR = """([original, traducao]) => {  // o parágrafo passa a ter só o trecho citado, já em português; que é tradução nossa, quem diz é a descrição (aviso de idioma na tela é proibido)
  const limpo = s => s.replace(/\\s/g, ' ');
  const tem = e => limpo(e.textContent).includes(original) && e.getBoundingClientRect().width && getComputedStyle(e).visibility !== 'hidden';
  const feitos = window.__traduzidos ||= [];
  let e = feitos.find(x => x.__txt.includes(original)) || [...document.querySelectorAll('p,li,td,blockquote,h1,h2,h3,h4,figcaption,div,section,article')].find(tem), d;  // dois trechos podem morar no mesmo parágrafo
  if (!e) return false;
  while (d = [...e.children].find(x => tem(x) && !getComputedStyle(x).display.startsWith('inline'))) e = d;  // desce até o parágrafo
  const txt = e.__txt ??= limpo(e.textContent), i = txt.indexOf(original);
  (e.__pares ||= []).push([i, i + original.length, traducao]);
  let sai = '', fim = 0;
  for (const [a, z, t] of e.__pares.sort((x, y) => x[0] - y[0])) { if (a < fim) continue; sai += (txt.slice(fim, a).trim() ? ' … ' : ' ') + t; fim = z; }  // reticências: há mais texto na matéria
  e.textContent = (sai + (txt.slice(fim).replace(/[.\\s]/g, '') ? ' …' : '')).trim();
  if (!feitos.includes(e)) feitos.push(e);
  return true;
}"""
ISOLAR = """pt => {  // no Short, a janela mostra só o parágrafo citado, o título em português e o logo: menu, anúncio, formulário e matéria alheia somem
  const poe = (e, o) => { for (const k in o) e.style.setProperty(k, o[k], 'important'); };
  const visivel = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
  let b = __marcas[0].parentElement;
  while (b.parentElement && (!__marcas.every(m => b.contains(m)) || getComputedStyle(b).display.startsWith('inline'))) b = b.parentElement;
  window.__bloco = b;
  const ficam = [b, ...(window.__traduzidos || [])];
  const h1 = [...document.querySelectorAll('h1')].find(e => visivel(e) && e.innerText.trim().split(/\\s+/).length > 3 && !e.contains(b) && e.compareDocumentPosition(b) & 4);
  if (pt && h1) { ficam.push(h1); poe(h1, {'font-size': 1.3 * parseFloat(getComputedStyle(__marcas[0]).fontSize) + 'px', 'line-height': '1.2', margin: '.5em 0 .7em', width: 'auto', 'max-width': 'none'}); }
  const logo = [...document.querySelectorAll('[class*=logo i] img,[class*=logo i] svg,[id*=logo i] img,[id*=logo i] svg,img[class*=logo i],svg[class*=logo i],img[alt*=logo i],a[href="/"] img,a[href="/"] svg')].find(e => {
    const r = e.getBoundingClientRect(); return visivel(e) && r.top < 260 && r.width > 46 && r.width < 320 && r.height > 12 && r.height < 110 && e.compareDocumentPosition(b) & 4; });
  if (logo) { ficam.push(logo); const r = logo.getBoundingClientRect(); poe(logo, {display: 'block', position: 'static', transform: 'none', margin: '14px 0', padding: '0', 'object-position': 'left', zoom: Math.min(1, 120 / r.width, 34 / r.height)}); }
  const poda = e => {
    for (const f of [...e.childNodes]) {
      if (f.nodeType === 3) f.data = '';  // texto solto ao lado do parágrafo
      if (f.nodeType !== 1 || ficam.includes(f)) continue;
      if (ficam.some(x => f.contains(x))) {
        poe(f, {display: 'block', position: 'static', float: 'none', transform: 'none', width: 'auto', 'max-width': 'none', height: 'auto', 'min-height': '0', 'max-height': 'none', margin: '0', padding: '0', border: '0', columns: 'auto', 'text-align': 'left', 'box-shadow': 'none', overflow: 'visible', 'mask-image': 'none', 'aspect-ratio': 'auto'});
        f.setAttribute('data-caminho', '');
        poda(f);
      } else poe(f, {display: 'none'});
    }
  };
  poda(document.body);
  const folha = document.createElement('style');  // esfumado do "continuar lendo", aspas e filetes que o site desenha em volta
  folha.textContent = 'body::before,body::after,[data-caminho]::before,[data-caminho]::after{content:none!important;display:none!important}';
  document.head.append(folha);
  for (const e of b.querySelectorAll('iframe,ins,form,button,aside,figure,script')) poe(e, {display: 'none'});
  for (const e of pt && h1 ? [h1, ...h1.querySelectorAll('*')] : []) poe(e, {'max-height': 'none', overflow: 'visible', 'mask-image': 'none', '-webkit-line-clamp': 'none', background: 'none', '-webkit-text-fill-color': 'currentcolor'});  // título que o site corta com um esfumado
  for (const e of ficam) if (e !== logo) poe(e, {height: 'auto', 'min-height': '0', 'text-align': 'left', 'list-style': 'none', position: 'static', float: 'none', 'padding-left': '0', 'padding-right': '0', 'margin-left': '0', 'margin-right': '0', 'max-width': 'none', width: 'auto'});
  poe(document.documentElement, {height: 'auto', padding: '0', margin: '0'});
  poe(document.body, {display: 'block', position: 'static', width: 'auto', 'min-width': '0', 'max-width': 'none', height: 'auto', margin: '0', padding: '0 16px 100vh', overflow: 'visible'});
  let fundo = logo && logo.parentElement;  // logo claro em faixa escura que também leva o texto: ele guarda a cor de trás dele
  while (fundo && getComputedStyle(fundo).backgroundColor === 'rgba(0, 0, 0, 0)') fundo = fundo.parentElement;
  const cor = fundo && ficam.some(x => x !== logo && fundo.contains(x)) && getComputedStyle(fundo).backgroundColor;
  for (const x of ficam) if (x !== logo) {  // a foto ou a camada que dava o fundo saiu: letra escura no branco, seja qual for a cor do site
    for (let e = x.parentElement; e; e = e.parentElement) poe(e, {background: '#fff'});
    for (const e of [x, ...x.querySelectorAll('*')]) poe(e, {...(__marcas.includes(e) ? {} : {background: 'none'}), color: '#111', '-webkit-text-fill-color': '#111', 'text-shadow': 'none'});
  }
  if (cor) poe(logo, {'background-color': cor});
  return [parseFloat(getComputedStyle(__marcas[0]).fontSize), b.innerText.length];
}"""
TEXTOS = """() => [...new Set([...document.querySelectorAll('h1,h2,h3,h4,p,li,a,td,span,div,button,label,blockquote')].filter(e => {
  const r = e.getBoundingClientRect(); return [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) && r.width && r.height && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth && getComputedStyle(e).visibility !== 'hidden';
}).map(e => e.innerText.trim()))]"""


def ingles(texto):
    """A frase está em inglês? Conta as palavrinhas de ligação de cada língua."""
    ps = re.findall(r"[a-zà-ú]+", texto.lower())
    return sum(p in INGLES for p in ps) > sum(p in PORTUGUES for p in ps)


def suave(p):
    p = min(1, max(0, p))
    return p * p * (3 - 2 * p)


def gravar(url, destino, frase="", segundos=2.6, zoom=1.35, largura=900, em_pe=False, meia=False, traducoes=()):
    """Devolve quantos quadros gravou. `frase` é copiada da página, letra por letra: se ela não estiver lá, a gravação falha.
    `em_pe` abre a página como num celular, para o texto ficar grande no Short; `meia`, na medida da metade de cima da tela dividida.
    `traducoes`, [(trecho original, tradução)], troca o parágrafo pela tradução antes do grifo; sem `frase`, o grifo vai na primeira.
    Par com os dois lados iguais é só recorte: o parágrafo fica com esses trechos, e o que foi pulado vira reticências (erro de português do site, por exemplo).
    Os quadros nascem numa pasta provisória: a gravação antiga só sai quando a nova deu certo."""
    pares = [(" ".join(o.split()), " ".join(t.split())) for o, t in traducoes]
    original = next((o for o, t in pares if frase in ("", o, t)), frase)  # o grifo
    frase = dict(pares).get(original, frase)
    novo_, velho = (destino.with_name(f".{destino.name}.{x}") for x in ("nova", "velha"))
    shutil.rmtree(novo_, ignore_errors=True)
    novo_.mkdir(parents=True)
    try:
        total, ficha = _filmar(url, novo_, original, frase, pares, segundos, zoom, largura, em_pe, meia)
        (novo_ / "ficha.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        shutil.rmtree(velho, ignore_errors=True)
        if destino.exists():
            destino.rename(velho)
        novo_.rename(destino)
        shutil.rmtree(velho, ignore_errors=True)
        return total
    finally:
        shutil.rmtree(novo_, ignore_errors=True)


def _filmar(url, destino, original, frase, pares, segundos, zoom, largura, em_pe, meia):
    ecra = {"width": 640, "height": 446} if meia else {"width": 400, "height": 358} if em_pe else TELA
    escala = 2 if meia else 2.8 if em_pe else 1.6  # janela pequena com muitos pontos: letra grande e nítida no Short
    em_pe = em_pe or meia
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome", headless=True)
        try:
            pag = nav.new_context(viewport=ecra, locale="pt-BR", timezone_id="America/Sao_Paulo", device_scale_factor=escala).new_page()
            pag.add_init_script("{ const a = Element.prototype.attachShadow; Element.prototype.attachShadow = function (o) { return a.call(this, {...o, mode: 'open'}); }; }")  # caixa fechada de aviso: aberta, o ABRIR enxerga e esconde
            r = pag.goto(url, timeout=45000, wait_until="domcontentloaded")
            pag.wait_for_timeout(5000)  # algumas páginas trocam de endereço sozinhas depois de abrir
            if not r or r.status >= 400 or pag.title().lower().startswith(VERIFICACAO):
                raise ErroModulo(f"{url} recusou a gravação ({r and r.status}, {pag.title()[:40]}): use outra página, sem contornar a verificação")
            procura = [o for o, _ in pares] + [original] * (original not in dict(pares)) if frase else []
            for _ in range(10 if frase else 0):  # página que busca o texto depois de abrir, como a de normas do Banco Central
                if pag.evaluate("l => { const t = document.body.innerText.replace(/\\s/g, ' '); return l.every(f => t.includes(f)) }", procura):
                    break
                pag.evaluate(CONTINUAR)
                pag.wait_for_timeout(1500)
            idioma = pag.evaluate("document.documentElement.lang || document.documentElement.getAttribute('xml:lang') || ''").strip().replace("_", "-")
            idioma = idioma or ("en" if ingles(pag.evaluate("document.body.innerText.slice(0, 20000)")) else "pt-BR")
            estrangeira = idioma.lower().startswith("en")  # título curto não tem palavrinha de ligação para contar
            for o, tr in pares:
                if not pag.evaluate(TRADUZIR, [o, tr]):
                    raise ErroModulo(f"o trecho original '{o[:50]}' não está em {url}")
            pag.evaluate("z => { document.body.style.zoom = z }", zoom)
            alvo = pag.evaluate(MARCAR, frase) if frase else None
            if alvo and (em_pe or pares):
                manchete = pag.evaluate("document.querySelector('h1')?.innerText || ''")
                letra, tamanho = pag.evaluate(ISOLAR, all(o == t for o, t in pares) and not estrangeira and not ingles(manchete))
                if em_pe and not meia:  # cada site tem uma letra: aqui todas chegam ao mesmo tamanho, e o trecho curto ganha mais corpo
                    zoom = (31 if tamanho <= 100 else 27 if tamanho <= 150 else 22) / letra
                    pag.evaluate("z => { document.body.style.zoom = z }", zoom)
            pag.evaluate(LIMPAR)
            pag.evaluate(ABRIR)
            pag.wait_for_timeout(500)
            alvo = pag.evaluate(MEDIR) if alvo else None
            if alvo and em_pe and alvo["x"] + alvo["l"] > ecra["width"]:  # página que não se ajusta ao celular: diminui até a linha inteira caber
                zoom *= ecra["width"] / (alvo["x"] + alvo["l"] + 12)
                pag.evaluate("z => { document.body.style.zoom = z }", zoom)
                pag.wait_for_timeout(300)
                alvo = pag.evaluate(MEDIR)
            if frase and not alvo:
                raise ErroModulo(f"a frase '{frase[:50]}' não está em {url}")
            if alvo and (em_pe or pares):  # a página ficou curta: desce o texto o bastante para a câmera ainda andar até ele
                falta = ecra["height"] * .45 + 90 - alvo["topo"] - alvo["a"] / 2
                if falta > 0:
                    pag.evaluate("y => document.body.style.setProperty('border-top', y + 'px solid transparent', 'important')", falta / zoom)
                    alvo = pag.evaluate(MEDIR)
            fim = max(0, alvo["topo"] - ecra["height"] * .36) if alvo else pag.evaluate("Math.min(700, document.body.scrollHeight - innerHeight)")
            de = max(0, fim - 420)
            janela = {"x": 0, "y": 0, **ecra}
            if alvo:
                if not em_pe:  # só a coluna do texto, sem a sobra da página
                    larg = min(TELA["width"], max(largura, alvo["l"] + 140))
                    janela = {"x": min(max(0, alvo["x"] - 70), TELA["width"] - larg), "y": 0, "width": larg, "height": larg * 9 / 16}
                fim = max(0, alvo["topo"] + alvo["a"] / 2 - janela["height"] * .45)
                de = max(0, fim - 420)
            total, vistos = round(segundos * QPS), set()
            for n in range(total):
                t = n / QPS
                if alvo and n % 3 == 0:
                    pag.evaluate(ABRIR)
                    novo = pag.evaluate(MEDIR)  # propaganda que abre ou fecha empurra o texto: a câmera vai atrás dele
                    anda = novo["topo"] - alvo["topo"]
                    fim, de, alvo = max(0, fim + anda), max(0, de + anda), novo
                pag.evaluate("""([y, m]) => { scrollTo(0, y); let k = (window.__marcas || []).reduce((s, e) => s + e.textContent.length, 0) * m;
                    for (const e of window.__marcas || []) { const q = Math.min(1, Math.max(0, k / e.textContent.length)); e.style.backgroundSize = q * 100 + '% 100%'; k -= e.textContent.length; } }""",
                             [de + (fim - de) * suave(t / (1.1 if alvo else segundos)), suave((t - 1.0) / 1.3) if alvo else 0])
                pag.screenshot(path=str(destino / f"{n:04d}.jpg"), type="jpeg", quality=88, clip=janela)
                if n % QPS == 0 or n == total - 1:
                    vistos.update(pag.evaluate(TEXTOS))
            if alvo and not pag.evaluate(VISTA):
                raise ErroModulo(f"a frase '{frase[:50]}' ficou coberta ou fora da tela em {url}")
            return total, {"url": url, "trecho": original, "traducao": "" if dict(pares).get(original) == original else dict(pares).get(original, ""), "idioma": idioma,
                           "em_ingles_visivel": any(map(ingles, vistos)) or (estrangeira and original not in {o for o, t in pares if o != t})}
        finally:
            nav.close()
