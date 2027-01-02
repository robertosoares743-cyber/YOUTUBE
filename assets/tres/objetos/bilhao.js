// 1 milhão ao lado de 1 bilhão em escala de verdade: um cubo dourado e mil cubos iguais (10 x 10 x 10). Os contadores seguem a conta, não o relógio.
import { prog, suave, chega, misto, sorte, lim, placa } from "../palco.js";

const L = 0.6, V = 0.66, N = 1000;   // lado do cubo, passo entre cubos, cubos de 1 milhão em 1 bilhão

export function montar({ T, cena, cam, p, alto }) {
  const ouro = () => new T.MeshPhysicalMaterial({ color: "#ffc53a", roughness: 0.22, metalness: 0.72, clearcoat: 0.7, envMapIntensity: 2.6, emissive: "#a86400", emissiveIntensity: 0.34 });
  const chanfrado = (lado) => { const r = lado * 0.07, a = lado / 2 - r, f = new T.Shape([[-a, -a], [a, -a], [a, a], [-a, a]].map((q) => new T.Vector2(...q))), g = new T.ExtrudeGeometry(f, { depth: 2 * a, bevelEnabled: true, bevelSize: r, bevelThickness: r, bevelSegments: 3 }); g.translate(0, 0, -a); return g; };
  const um = new T.Mesh(chanfrado(L), ouro()); um.castShadow = true;
  const chao = new T.Mesh(new T.PlaneGeometry(90, 90), new T.ShadowMaterial({ opacity: 0.42 })); chao.rotation.x = -Math.PI / 2; chao.position.y = -L / 2; chao.receiveShadow = true; cena.add(chao);
  const mil = new T.InstancedMesh(chanfrado(L), ouro(), N), M = new T.Matrix4(), q0 = new T.Quaternion(), e1 = new T.Vector3(); mil.castShadow = mil.receiveShadow = true; mil.frustumCulled = false;
  const lugar = (i) => [((i % 10) - 4.5) * V, Math.floor(i / 100) * V, (Math.floor((i % 100) / 10) - 4.5) * V];
  const cor = new T.Color(); for (let i = 0; i < N; i++) mil.setColorAt(i, cor.setHSL(0.105 + 0.012 * sorte(i), 0.95, 0.74 + 0.2 * sorte(i + 77)));
  // os cubos chegam de cima, camada por camada; "resta" tira de cima para baixo
  const pilha = (x, resta = 1) => { for (let i = 0; i < N; i++) { const [a, b, c] = lugar(i), f = chega(lim(x * 13 - Math.floor(i / 100) - 0.9 * sorte(i))), vivo = i < resta * N ? 1 : 0.0001; e1.setScalar(Math.max(0.0001, Math.min(1, f * 4) * vivo)); M.compose(new T.Vector3(a, b + 5 * (1 - f), c), q0, e1); mil.setMatrixAt(i, M); } mil.instanceMatrix.needsUpdate = true; };
  const NM = 160, moedas = new T.InstancedMesh(new T.CylinderGeometry(0.1, 0.1, 0.026, 36), ouro(), NM); moedas.castShadow = true; moedas.frustumCulled = false;
  const guarda = {}, etiqueta = (chave, texto, x, y, z, alt, a = 1, op = {}) => { const s = (guarda[chave + texto] ||= placa(texto, { altura: alt, ...op })); cena.add(s); s.material.opacity = lim(a); s.position.set(x, y, z); };
  const limpa = () => Object.values(guarda).forEach((s) => (s.material.opacity = 0));
  const olhar = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const roda = (g, dist, alt, ax, ay, az) => olhar(ax + Math.sin(g) * dist, ay + alt, az + Math.cos(g) * dist, ax, ay, az);
  const meio = (V * 9) / 2, longe = alto ? 27 : 17.5, claro = { fundo: "#0e7a43" }, forte = { fundo: "#b34700" };
  const PX = alto ? 0 : -5.4, PZ = alto ? 5.6 : 2.2;                      // onde fica o cubo de 1 milhão, ao lado da pilha

  return { planos: {
    // um cubo só, girando de perto: 1 milhão
    pergunta(t, d) { limpa(); cena.add(um); um.position.set(0, 0, 0); const x = chega(prog(t, 0, d)); roda(misto(-1.1, 0.75, x), misto(4.4, 2.7, x) * (alto ? 1 : 0.92), misto(1.9, 0.9, x), 0, alto ? 0.05 : 0.12, 0); etiqueta("a", "1 milhão", 0, 0.47, 0, 0.17); },
    // a câmera foge e mil cubos iguais caem ao lado do primeiro; fora do quadro em pé, a placa cresce com a fuga e não cobre o título
    revela(t, d) { limpa(); cena.add(um, mil); um.position.set(PX, 0, PZ); const y = suave(prog(t, 0, Math.min(1.5, d * 0.55))); pilha(prog(t, 0.1, Math.max(1.1, d * 0.6))); const g = misto(0.2, 0.62, prog(t, 0, d));
      roda(g, misto(4, longe, y), misto(1, longe * 0.32, y), misto(PX, 0, y), misto(0, meio * 0.9, y), misto(PZ, 0, y)); etiqueta("b", "1 bilhão", 0, meio, meio, alto ? 1.5 : 1.2, prog(t, d * 0.55, 0.25), forte); const f = alto ? 1 : suave(lim(y / 0.4)), s = alto ? 1 : misto(0.34, 0.8, f); etiqueta("c", "1 milhão", PX, misto(0.63, 1, f), PZ, s, prog(t, 0.05, 0.2), claro); const c = guarda["c1 milhão"]; c.scale.set(s * c.userData.r, s, 1); },
    // o milhão se desfaz em moedas: mil dias a mil reais por dia
    gasta(t, d) { limpa(); cena.add(um, moedas); const x = prog(t, 0.15, Math.max(1, d - 0.7)), h = Math.max(0.02, 1 - x); um.position.set(0, (-L / 2) * (1 - h), 0); um.scale.set(1, h, 1); um.visible = x < 0.995;
      for (let i = 0; i < NM; i++) { const n = x * NM - i, y = Math.max(0, n / NM) * (d - 0.7), a = sorte(i) * 6.283, v = 0.5 + 0.7 * sorte(i + 40), alt = Math.max(-L / 2 + 0.014 + 0.05 * sorte(i + 5), L * (1 - i / NM) - L / 2 + 1.5 * y - 4.2 * y * y), r = L * 0.45 + v * Math.min(y, 0.75), c = alt < -L / 2 + 0.07; q0.setFromEuler(new T.Euler(c ? 0.12 * sorte(i) : y * 9 * v, a, c ? 0.1 * sorte(i + 3) : y * 7)); e1.setScalar(n > 0 ? 1 : 0.0001); M.compose(new T.Vector3(Math.cos(a) * r, alt, Math.sin(a) * r), q0, e1); moedas.setMatrixAt(i, M); }
      q0.identity(); moedas.instanceMatrix.needsUpdate = true; roda(misto(0.5, 1.1, prog(t, 0, d)), alto ? 4.3 : 3.3, 1.5, 0, alto ? 0.1 : 0.2, 0); etiqueta("d", `dia ${(Math.round(x * 100) * 10).toLocaleString("pt-BR")}`, 0, 0.98, 0, 0.3, 1, forte); },
    // a pilha de 1 bilhão no mesmo ritmo: 2.740 anos
    anos(t, d) { limpa(); cena.add(mil); const x = suave(prog(t, 0.05, Math.max(1, d - 0.55))); pilha(1, 1 - x); roda(misto(0.35, 0.95, prog(t, 0, d)), longe * misto(0.92, 0.84, x), longe * 0.3, 0, meio, 0); etiqueta("e", `ano ${(Math.round(x * 137) * 20).toLocaleString("pt-BR")}`, 0, V * 10 + (alto ? 0.9 : -0.1), 0, alto ? 1.6 : 1.2, 1, forte); },
    // da pilha de volta ao cubo: emenda com o primeiro plano
    volta(t, d) { limpa(); cena.add(um, mil); um.position.set(PX, 0, PZ); pilha(1); const x = suave(prog(t, 0.1, d - 0.1)); mil.visible = true; roda(misto(0.62, 0.05, x), misto(longe, 4.4, x), misto(longe * 0.32, 1.5, x), misto(0, PX, x), misto(meio * 0.9, 0.1, x), misto(0, PZ, x));
      etiqueta("b", "1 bilhão", 0, meio, meio, alto ? 1.5 : 1.2, 1 - prog(t, d * 0.35, 0.3), forte); etiqueta("a", "1 milhão", PX, 0.47, PZ, 0.17, prog(t, d * 0.6, 0.3)); },
  } };
}
