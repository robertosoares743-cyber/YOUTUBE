"""Grava páginas reais em movimento: abre o endereço, rola até o trecho citado e marca a frase enquanto a voz lê.

Depois de marcada a frase, a gravação para e a edição segue com aproximação lenta. A gravação vira uma pasta de quadros em output/<vídeo>/telas/<nome>/, que a cena "tela" toca como vídeo.
Só página pública. Se o site pedir verificação de robô, a gravação para com erro: a verificação nunca é contornada.
"""
from .erros import ErroModulo

QPS = 15  # o mesmo ritmo de animacao.QPS_TELA
TELA = {"width": 1600, "height": 900}
VERIFICACAO = ("um momento", "just a moment", "attention required", "access denied")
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


def suave(p):
    p = min(1, max(0, p))
    return p * p * (3 - 2 * p)


def gravar(url, destino, frase="", segundos=2.6, zoom=1.35, largura=900, em_pe=False, meia=False):
    """Devolve quantos quadros gravou. `frase` é copiada da página, letra por letra: se ela não estiver lá, a gravação falha.
    `em_pe` abre a página como num celular, para o texto ficar grande no Short; `meia`, na medida da metade de cima da tela dividida."""
    ecra = {"width": 640, "height": 446} if meia else {"width": 560, "height": 640} if em_pe else TELA
    em_pe = em_pe or meia
    from playwright.sync_api import sync_playwright
    destino.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome", headless=True)
        try:
            pag = nav.new_context(viewport=ecra, locale="pt-BR", timezone_id="America/Sao_Paulo", device_scale_factor=2 if em_pe else 1.6).new_page()
            pag.add_init_script("{ const a = Element.prototype.attachShadow; Element.prototype.attachShadow = function (o) { return a.call(this, {...o, mode: 'open'}); }; }")  # caixa fechada de aviso: aberta, o ABRIR enxerga e esconde
            r = pag.goto(url, timeout=45000, wait_until="domcontentloaded")
            pag.wait_for_timeout(5000)  # algumas páginas trocam de endereço sozinhas depois de abrir
            if not r or r.status >= 400 or pag.title().lower().startswith(VERIFICACAO):
                raise ErroModulo(f"{url} recusou a gravação ({r and r.status}, {pag.title()[:40]}): use outra página, sem contornar a verificação")
            for _ in range(10 if frase else 0):  # página que busca o texto depois de abrir, como a de normas do Banco Central
                if pag.evaluate("f => document.body.innerText.replace(/\\s/g, ' ').includes(f)", frase):
                    break
                pag.evaluate(CONTINUAR)
                pag.wait_for_timeout(1500)
            pag.evaluate("z => { document.body.style.zoom = z }", zoom)
            alvo = pag.evaluate(MARCAR, frase) if frase else None
            pag.evaluate(LIMPAR)
            pag.evaluate(ABRIR)
            pag.wait_for_timeout(500)
            alvo = pag.evaluate(MEDIR) if alvo else None
            if alvo and em_pe and alvo["x"] + alvo["l"] > ecra["width"]:  # página que não se ajusta ao celular: diminui até a linha inteira caber
                pag.evaluate("z => { document.body.style.zoom = z }", zoom * ecra["width"] / (alvo["x"] + alvo["l"] + 12))
                pag.wait_for_timeout(300)
                alvo = pag.evaluate(MEDIR)
            if frase and not alvo:
                raise ErroModulo(f"a frase '{frase[:50]}' não está em {url}")
            fim = max(0, alvo["topo"] - ecra["height"] * .36) if alvo else pag.evaluate("Math.min(700, document.body.scrollHeight - innerHeight)")
            de = max(0, fim - 420)
            janela = {"x": 0, "y": 0, **ecra}
            if alvo:
                if not em_pe:  # só a coluna do texto, sem a sobra da página
                    larg = min(TELA["width"], max(largura, alvo["l"] + 140))
                    janela = {"x": min(max(0, alvo["x"] - 70), TELA["width"] - larg), "y": 0, "width": larg, "height": larg * 9 / 16}
                fim = max(0, alvo["topo"] + alvo["a"] / 2 - janela["height"] * .45)
                de = max(0, fim - 420)
            total = round(segundos * QPS)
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
            if alvo and not pag.evaluate(VISTA):
                raise ErroModulo(f"a frase '{frase[:50]}' ficou coberta ou fora da tela em {url}")
            return total
        finally:
            nav.close()
