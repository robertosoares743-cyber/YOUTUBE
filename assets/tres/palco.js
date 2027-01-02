// Estúdio 3D da casa: fundo liso, três luzes e uma câmera com um movimento por plano (INTRO_3D.md, "3D que funciona").
// O Python chama preparar(pedido) uma vez e quadro(t) para cada imagem: mesmo pedido, mesma imagem.
import * as T from "three";
import { RoomEnvironment } from "./RoomEnvironment.js";

export const lim = (x) => Math.min(1, Math.max(0, x));
export const prog = (t, ini, dur) => lim((t - ini) / dur);
export const suave = (x) => x * x * (3 - 2 * x);                    // sai e chega devagar
export const chega = (x) => 1 - Math.pow(1 - x, 3);                 // já sai correndo: primeiro quadro em movimento
export const mola = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : 1 + Math.pow(2, -9 * x) * Math.sin((x * 9 - 0.75) * 2.094));
export const misto = (a, b, x) => a + (b - a) * x;
export const sorte = (n) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };

// Contorno de cantos redondos (superelipse) e a malha dele, com ou sem furos
export const borda = (ang, a, b, n = 4) => Math.pow(Math.pow(Math.abs(Math.cos(ang) / a), n) + Math.pow(Math.abs(Math.sin(ang) / b), n), -1 / n);
export function contorno(a, b, n = 4, passos = 120, C = T.Shape) {
  const pts = [];
  for (let i = 0; i < passos; i++) { const g = (i / passos) * Math.PI * 2, r = borda(g, a, b, n); pts.push(new T.Vector2(Math.cos(g) * r, Math.sin(g) * r)); }
  return new C(pts);
}
export function circulo(x, y, r, passos = 40) { const c = new T.Path(); c.absarc(x, y, r, 0, Math.PI * 2, true); c.autoClose = true; return c; }
export function solido(forma, prof, chanfro = 0.02, seg = 3) {
  const g = new T.ExtrudeGeometry(forma, { depth: prof, bevelEnabled: chanfro > 0, bevelSize: chanfro, bevelThickness: chanfro, bevelSegments: seg, curveSegments: 40 });
  g.translate(0, 0, -prof / 2); return g;
}
// Placa com texto que sempre olha para a câmera; largura em unidades da cena
export function placa(texto, { cor = "#ffffff", fundo = "#0b0f16", altura = 0.3 } = {}) {
  const c = document.createElement("canvas"), x = c.getContext("2d"), px = 92, f = `700 ${px}px "Segoe UI", Arial, sans-serif`;
  x.font = f; c.width = Math.ceil(x.measureText(texto).width) + 76; c.height = 148;
  x.font = f; x.fillStyle = fundo; x.beginPath(); x.roundRect(4, 4, c.width - 8, c.height - 8, 40); x.fill();
  x.fillStyle = cor; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(texto, c.width / 2, c.height / 2 + 4);
  const m = new T.CanvasTexture(c); m.colorSpace = T.SRGBColorSpace; m.anisotropy = 8;
  const s = new T.Sprite(new T.SpriteMaterial({ map: m, transparent: true, depthTest: false, toneMapped: false }));
  s.scale.set((altura * c.width) / c.height, altura, 1); s.renderOrder = 50;
  s.layers.set(1); s.userData.r = c.width / c.height; s.name = texto; return s;   // camada 1: desenhada uma vez só, por cima das passadas somadas, e por isso nítida
}

// Passadas: cada quadro soma várias imagens com a câmera, a luz e o relógio um tico deslocados. Dá sombra macia, foco e borrão de movimento
// (técnica que a sessão do TikTok provou no motor dela em 30/12/2026). São 16, somadas em luz linear: com 8 o borrão virava cópias separadas.
// O objeto pode pedir mais num plano rápido com `passadas: { plano: 24 }` ao lado de `planos`.
const hal = (i, b) => { let f = 1, q = 0; while (i) { f /= b; q += f * (i % b); i = Math.floor(i / b); } return q; };
const semAcento = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
// Segundo da cena em que a voz diz a palavra (basta o começo dela); sem a fala, vale a reserva. A placa e o gesto entram na palavra, não num palpite.
const dita = (palavra, reserva) => { const a = semAcento(palavra), x = (p.ditas || []).find(([q]) => q.startsWith(a)); return x ? Math.max(0, x[1] - 0.1) : reserva; };
let r, cena, cam, obj, p, chave, soma, copia, tela, junta, mostra, onde = [];
window.preparar = async (pedido) => {
  p = pedido;
  r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  r.setSize(p.w, p.h); r.setPixelRatio(1); document.body.replaceChildren(r.domElement);
  r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap;
  cena = new T.Scene();
  const f = document.createElement("canvas"); f.width = 540; f.height = Math.round((540 * p.h) / p.w);              // fundo liso com um foco de luz atrás do assunto
  const x = f.getContext("2d"), g = x.createRadialGradient(270, f.height * 0.4, 20, 270, f.height * 0.4, f.height * 0.62), base = new T.Color(p.fundo);
  g.addColorStop(0, "#" + base.clone().lerp(new T.Color(p.destaque), 0.42).getHexString()); g.addColorStop(0.55, "#" + base.clone().lerp(new T.Color(p.destaque), 0.1).getHexString()); g.addColorStop(1, p.fundo);
  x.fillStyle = g; x.fillRect(0, 0, f.width, f.height);
  cena.background = new T.CanvasTexture(f); cena.background.colorSpace = T.SRGBColorSpace;
  cena.environment = new T.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture; cena.environmentIntensity = 0.38;
  chave = new T.DirectionalLight("#fff1dc", 2.1); chave.position.set(-5, 6, 7); chave.castShadow = true;   // chave a 45 graus
  chave.shadow.mapSize.set(2048, 2048); chave.shadow.radius = 6; chave.shadow.bias = -0.0004; Object.assign(chave.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 });
  const enche = new T.DirectionalLight("#cfe0ff", 0.5); enche.position.set(6, 1, 6);                               // enche: 25% da chave
  const recorte = new T.DirectionalLight(p.destaque, 1.6); recorte.position.set(3, 4, -7);                         // recorte separa do fundo
  cena.add(chave, enche, recorte);
  cam = new T.PerspectiveCamera(38, p.w / p.h, 0.05, 200);
  const alto = p.h > p.w * 1.3;
  cam.userData.sobe = alto ? 0.075 : 0;                                                 // sobe o assunto: a legenda fica embaixo
  const { montar } = await import(`./objetos/${p.objeto}.js`);
  obj = montar({ T, cena, cam, p, alto, k: alto ? 1 : 0.72, dita });
  if (!obj.planos[p.plano]) throw new Error(`o objeto ${p.objeto} não tem o plano ${p.plano}: use ${Object.keys(obj.planos).join(", ")}`);
  return Object.keys(obj.planos);
};
window.quadro = (t) => {
  const N = p.passadas || obj.passadas?.[p.plano] || 16, abre = 0.022, casa = new T.Vector3(-5, 6, 7), quina = new T.Vector3(), topo = new T.Vector3();
  if (!soma) {
    soma = new T.WebGLRenderTarget(p.w, p.h, { type: T.HalfFloatType, depthBuffer: false }); copia = new T.FramebufferTexture(p.w, p.h);
    const v = "varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}", f = (n) => `uniform sampler2D m;uniform float s;varying vec2 q;void main(){vec3 c=texture2D(m,q).rgb;${n}gl_FragColor=vec4(c,1.);}`;
    const mat = (m, n, mais) => new T.ShaderMaterial({ uniforms: { m: { value: m }, s: { value: 0 } }, vertexShader: v, fragmentShader: f(n), depthTest: false, depthWrite: false, toneMapped: false, ...mais });
    junta = mat(copia, "c=pow(c,vec3(2.2));", { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendEquation: T.AddEquation }); // volta da luz linear, escurece de leve os cantos e põe um grão que muda a cada quadro: sem ele o degradê do fundo mostra faixas
    mostra = mat(soma.texture, `c=pow(c/${N}.,vec3(1./2.2));vec2 z=q-.5;c*=1.-.09*smoothstep(.25,.95,length(z)*1.35);
      c+=(fract(sin(dot(floor(q*vec2(${p.w}.,${p.h}.)),vec2(12.9898,78.233))+s*1.7)*43758.5453)-.5)*.022;`);
    tela = new T.Mesh(new T.PlaneGeometry(2, 2), junta); tela.frustumCulled = false; r.autoClear = false;
  }
  r.setRenderTarget(soma); r.setClearColor(0, 0); r.clear();
  for (let k = 1; k <= N; k++) {
    obj.planos[p.plano](Math.max(0, t + (0.5 * (((k * 0.618034) % 1) - 0.5)) / p.fps), p.dur);
    const g = hal(k, 7) * 6.283, q = Math.sqrt(hal(k, 11)); cam.updateMatrixWorld(); cam.matrixWorld.extractBasis(quina, topo, new T.Vector3());
    if (cam.userData.foco) { cam.position.addScaledVector(quina, Math.cos(g) * q * abre).addScaledVector(topo, Math.sin(g) * q * abre); cam.lookAt(cam.userData.foco); }
    cam.setViewOffset(p.w, p.h, hal(k, 2) - 0.5, p.h * cam.userData.sobe + hal(k, 3) - 0.5, p.w, p.h);
    chave.position.copy(casa).add(new T.Vector3(Math.cos(g) * q * 0.9, Math.sin(g) * q * 0.9, 0));
    r.setRenderTarget(null); r.clear(); r.render(cena, cam); r.copyFramebufferToTexture(copia);
    tela.material = junta; r.setRenderTarget(soma); r.render(tela, cam);
  }
  tela.material = mostra; r.setRenderTarget(null); mostra.uniforms.s.value = Math.round(t * p.fps) % 61; r.clear(); r.render(tela, cam);
  obj.planos[p.plano](t, p.dur); if (cam.userData.foco) cam.lookAt(cam.userData.foco);                              // as placas, uma vez só e no instante exato
  cam.updateMatrixWorld(); cam.setViewOffset(p.w, p.h, 0, p.h * cam.userData.sobe, p.w, p.h);
  onde = [];                                                                                                       // a caixa de cada placa visível, em pixels: quem grava confere se ela encosta no selo, no título ou na borda
  cena.traverseVisible((s) => { if (!s.isSprite || !s.userData.r || s.material.opacity < 0.4) return;
    const a = s.getWorldPosition(new T.Vector3()).applyMatrix4(cam.matrixWorldInverse), [x0, y1, x1, y0] = [-0.5, 0.5].flatMap((l) => { const v = new T.Vector3(a.x + l * s.scale.x, a.y + l * s.scale.y, a.z).applyMatrix4(cam.projectionMatrix); return [(v.x + 1) / 2 * p.w, (1 - v.y) / 2 * p.h]; });
    if (a.z < 0) onde.push([s.name, Math.round(x0), Math.round(y0), Math.round(x1), Math.round(y1)]); });
  const fundo = cena.background; cena.background = null; r.shadowMap.autoUpdate = false; cam.layers.set(1); r.clearDepth(); r.render(cena, cam);
  cam.layers.set(0); r.shadowMap.autoUpdate = true; cena.background = fundo;
  return r.domElement.toDataURL("image/jpeg", 0.95).slice(23);
};
window.placas = () => onde;
window.pronto = true;
