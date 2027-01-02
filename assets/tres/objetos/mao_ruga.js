// A mão que enruga na água: a polpa lisa e a enrugada são a mesma malha, com o sulco crescendo; por dentro, o nervo e os vasos. Sem sangue e sem ferida.
import { prog, suave, chega, mola, misto, sorte, lim, placa } from "../palco.js";

export function montar({ T, cena, cam, alto, dita }) {
  const mat = (cor, r = 0.6, m = 0, mais = {}) => new T.MeshStandardMaterial({ color: cor, roughness: r, metalness: m, ...mais });
  const olho = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const roda = (g, dist, alt, ax, ay, az) => olho(ax + Math.sin(g) * dist, ay + alt, az + Math.cos(g) * dist, ax, ay, az);
  const longe = alto ? 1 : 0.74, V = (x, y, z) => new T.Vector3(x, y, z), v3 = V(0, 0, 0), M = new T.Matrix4(), Q = new T.Quaternion(), tam = V(1, 1, 1);
  const malha = (g, m, x, y, z, pai, rx = 0, ry = 0, rz = 0) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; pai.add(o); return o; };
  const guarda = {}, limpa = () => Object.values(guarda).forEach((s) => (s.material.opacity = 0));
  const VERDE = "#1c7a43", VERMELHO = "#b3261e";
  const etiqueta = (texto, x, y, z, alt, a = 1, fundo = "#0b0f16") => { const s = (guarda[texto] ||= placa(texto, { altura: alt, fundo })), k = 0.7 + 0.3 * mola(lim(a)); cena.add(s); s.material.opacity = lim(a * 3); s.scale.set(alt * s.userData.r * k, alt * k, 1); s.position.set(x, y, z); };
  const naTela = (texto, px, py, dist, alt, a, fundo) => { cam.updateMatrixWorld(); v3.set(px, Math.min(py, 0.77), -dist).applyMatrix4(cam.matrixWorld); etiqueta(texto, v3.x, v3.y, v3.z, alt, a, fundo); };
  const passo = (a, b, x) => { const q = lim((x - a) / (b - a)); return q * q * (3 - 2 * q); }, sino = (x, c, l) => Math.exp(-(((x - c) / l) ** 2));

  // o dedo: ponta para cima, polpa para a frente, duas dobras nas juntas; cada dedo tem o próprio desenho de sulcos (s) e a própria curva (ang)
  const NT = 210, NB = 12, NC = 74, NP = 36, TOPO = 0.95, BASE = -3.1, PONTA = 0.66;
  const fase = (u, y, s = 0) => u * 11 + 0.95 * Math.sin(y * 2.1 + u * 1.5 + s * 2.3) + 0.5 * Math.sin(y * 4.3 + 1.3 - u * 1.8 + s * 4.1) + 0.12 * Math.sin(y * 9 + u * 4 + s);
  const sulco = (th, r, y, s) => { const u = th * 0.58 * Math.min(1, r / 0.42), frente = passo(-0.05, 0.5, Math.cos(th)), faixa = passo(-0.02, 0.42, y + 0.12 * Math.sin(u * 9 + s)) * (1 - passo(1.44, 1.58, y)), g = Math.pow(1.06 - Math.sqrt(Math.sin(fase(u, y, s)) ** 2 + 0.0036), 2), v = 0.72 + 0.28 * Math.sin(y * 3.3 + u * 5 + s * 1.9); return (0.145 * g * v + 0.02) * frente * faixa * passo(0.05, 0.3, r); };
  const raio = (y) => 0.5 + 0.045 * sino(y, 0.5, 0.55) + 0.03 * sino(y, -0.15, 0.3) + 0.05 * sino(y, -1.3, 0.5) + 0.07 * passo(-1.3, -3, y);
  const raioEm = (y) => (y <= TOPO ? raio(y) : raio(TOPO) * Math.sqrt(Math.max(0, 1 - ((y - TOPO) / PONTA) ** 2)));
  const dobras = (th, y) => { const e = y - 0.03 * Math.cos(th * 2), q = passo(0, 0.6, Math.cos(th)); return q * (0.05 * sino(e, -0.12, 0.03) + 0.05 * sino(e, -1.24, 0.03) + 0.035 * sino(e, -1.4, 0.022)); };
  const torto = (v, ang) => { if (!ang || v.y < BASE) return v; const R = (TOPO - BASE) / ang, a = (v.y - BASE) / R; return v.set(v.x, BASE + Math.sin(a) * (R - v.z), R - Math.cos(a) * (R - v.z)); };
  const ponto = (th, y, k, o, ang = 0, s = 0, fora = 0) => { const r0 = raioEm(y), c = Math.cos(th), r = r0 - (dobras(th, y) + k * sulco(th, r0, y, s)) + fora; return torto(o.set(Math.sin(th) * r, y, c * r * (c > 0 ? 0.94 + 0.1 * sino(y, 0.65, 0.6) : 0.84)), ang); };
  const linhas = [...Array(NB)].map((_, i) => misto(BASE, -1.6, i / NB)).concat([...Array(NC + 1)].map((_, i) => misto(-1.6, TOPO, i / NC))).concat([...Array(NP)].map((_, i) => TOPO + PONTA * Math.sin(((i + 1) / NP) * 1.5708)));
  const casca = (k, ang, s) => {
    const pos = [], cor = [], idx = [], n = linhas.length;
    for (let i = 0; i < n; i++) for (let j = 0; j <= NT; j++) {
      const th = (j / NT) * 6.28318 - 3.14159, y = linhas[i], f = passo(-0.2, 0.6, Math.cos(th)), e = 1 - 5 * dobras(th, y) - k * 1.7 * Math.max(0, sulco(th, raioEm(y), y, s) - 0.02), rosa = f * (0.5 * sino(y, 0.9, 0.7) + 0.2 * sino(y, -0.8, 0.5));
      ponto(th, y, k, v3, ang, s); pos.push(v3.x, v3.y, v3.z); cor.push(e, e ** 1.5 * (1 - 0.14 * rosa), e ** 1.4 * (1 - 0.16 * rosa));   // fundo de sulco mais escuro e mais vermelho, ponta mais rosada
    }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < NT; j++) { const a = i * (NT + 1) + j, b = a + NT + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new T.Float32BufferAttribute(cor, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
  };
  const pele = () => new T.MeshPhysicalMaterial({ color: "#cf8a66", roughness: 0.5, vertexColors: true, clearcoat: 0.22, clearcoatRoughness: 0.38, sheen: 0.6, sheenColor: "#ff9a7a", sheenRoughness: 0.5 });
  // a unha acompanha as costas do dedo: um remendo de cantos redondos da própria malha, um tico para fora
  const unhaG = (ang) => { const g = new T.CircleGeometry(1, 48, 0), p = [], idx = [], A = 48, B = 10; for (let i = 0; i <= B; i++) for (let j = 0; j <= A; j++) { const a = (j / A) * 6.28318, q = i / B, e = q * Math.pow(Math.abs(Math.cos(a)) ** 4 + Math.abs(Math.sin(a)) ** 4, -0.25); ponto(Math.PI + 0.8 * e * Math.cos(a), 0.84 + 0.5 * e * Math.sin(a), 0, v3, ang, 0, 0.045 * (1 - q ** 8) - 0.01); p.push(v3.x, v3.y, v3.z); } for (let i = 0; i < B; i++) for (let j = 0; j < A; j++) { const a = i * (A + 1) + j, b = a + A + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); } g.dispose(); const u = new T.BufferGeometry(); u.setAttribute("position", new T.Float32BufferAttribute(p, 3)); u.setIndex(idx); u.computeVertexNormals(); return u; };
  const fazDedo = (ang = 0, s = 0) => { const g = new T.Group(), lisa = casca(0, ang, s), funda = casca(1, ang, s); lisa.morphAttributes.position = [funda.attributes.position]; lisa.morphAttributes.normal = [funda.attributes.normal]; lisa.morphAttributes.color = [funda.attributes.color]; const p = malha(lisa, pele(), 0, 0, 0, g); p.morphTargetInfluences = [0]; p.frustumCulled = false; malha(unhaG(ang), new T.MeshPhysicalMaterial({ color: "#e6ab94", roughness: 0.3, clearcoat: 0.7, side: T.DoubleSide }), 0, 0, 0, g); g.userData = { p, ang, s, ruga: (k) => (p.morphTargetInfluences[0] = k) }; return g; };

  const raiz = (g, n = 4) => { const c = malha(new T.CylinderGeometry(raio(BASE), raio(BASE) + 0.06, n, 60, 1, true), pele(), 0, BASE - n / 2 + 0.01, 0, g); c.material.vertexColors = false; c.scale.z = 0.89; return g; };

  // a mão: quatro dedos e o polegar; palma, pulso e antebraço são uma superfície só, somada com emenda macia (sem encontro de peças)
  const H = new T.Group(), LUGAR = [[-1.8, -0.38, 0.97, 0.09], [-0.6, 0, 1, 0.02], [0.6, -0.26, 0.97, -0.05], [1.78, -1.05, 0.84, -0.15], [-3.15, -3.25, 0.95, 0.66]]; cena.add(H);
  const poe = (g, i) => { const [x, y, e, rz] = LUGAR[i]; g.position.set(x, y, i === 4 ? 0.3 : 0); g.scale.setScalar(e); g.rotation.set(0.04, i === 4 ? 0.75 : 0, rz); H.add(g); g.updateMatrix(); return g; };
  let F = [];
  const fazMao = (curvas = [0.22, 0.16, 0.2, 0.3, 0.3]) => {
    F = curvas.map((a, i) => poe(fazDedo(a, i), i));
    const junto = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
    const cap = (x, y, z, [a, b, ra, rb]) => { const ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, px = x - a.x, py = y - a.y, pz = z - a.z, h = lim((px * ux + py * uy + pz * uz) / (ux * ux + uy * uy + uz * uz)); return Math.hypot(px - ux * h, py - uy * h, pz - uz * h) - ra - (rb - ra) * h; };
    const em = (i, y, z = 0) => V(0, y, z).applyMatrix4(F[i].matrix), carpo = [-0.72, -0.25, 0.25, 0.72];
    const ossos = [0, 1, 2, 3].map((i) => [V(carpo[i], -7, 0), em(i, -2.95), 0.72, [0.66, 0.66, 0.65, 0.58][i]]), tocos = [0, 1, 2, 3].map((i) => [em(i, -3.3), em(i, -1.9), 0.68 * LUGAR[i][2], 0.45 * LUGAR[i][2]]);
    const tenar = [V(-0.75, -6.6, 0.22), em(4, -2.7), 0.82, 0.66], dedao = [em(4, -2.9), em(4, -1.9), 0.64, 0.5], hipo = [V(0.95, -6.5, 0.2), V(1.38, -4.6, 0.22), 0.72, 0.66], teia = [em(4, -2.2), em(0, -3.1), 0.3, 0.36], braco = [V(0, -7.6, 0), V(0, -16, 0), 1.2, 1.5];
    const traco = (d, l = 0.1) => Math.exp(-((d / l) ** 2));
    const linhasPalma = (x, y) => 0.07 * (traco(y + 3.98 - 0.13 * (x + 0.1) ** 2 * (x < -0.1 ? 1 : 0.35)) * passo(-1.25, -0.7, x) * (1 - passo(1.95, 2.2, x)) + traco(y + 4.45 + 0.2 * (x + 1) + 0.05 * (x + 1) ** 2) * passo(-1.9, -1.5, x) * (1 - passo(1.1, 1.6, x)) + traco((Math.hypot((x + 1.75) / 1.3, (y + 5.55) / 1.65) - 1) * 1.4, 0.12) * passo(-1.75, -1.1, x) * passo(-7, -6.4, y));
    const campo = (x, y, z) => {
      let d = 9; for (const o of ossos) d = junto(d, cap(x, y, z, o), 0.55);
      d = junto(d, cap(x, y, z / 0.68, braco), 0.9); d = junto(d, cap(x, y, z, tenar), 0.6); d = junto(d, cap(x, y, z, hipo), 0.6); d = junto(d, cap(x, y, z, teia), 0.7); d = junto(d, cap(x, y, z, dedao), 0.25);
      for (const o of tocos) d = junto(d, cap(x, y, z, o), 0.3);
      return z > 0 ? d + linhasPalma(x, y) * passo(0, 0.3, z) : d;
    };
    // superfície por "surface nets": um vértice por célula cortada, na média dos cruzamentos
    const h = 0.078, o0 = [-3.7, -11.5, -1.5], n = [85, 128, 40], [nx, ny, nz] = n, val = new Float32Array(nx * ny * nz), I = (i, j, k) => i + nx * (j + ny * k);
    for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) val[I(i, j, k)] = campo(o0[0] + i * h, o0[1] + j * h, o0[2] + k * h);
    const de = new Int32Array(val.length).fill(-1), pos = [], nor = [], cor = [], idx = [], AR = []; for (let a = 0; a < 8; a++) for (const b of [1, 2, 4]) if (!(a & b)) AR.push([a, a | b]);
    for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
      const c = (q) => val[I(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))]; let m = 0, x = 0, y = 0, z = 0;
      for (const [a, b] of AR) { const va = c(a), vb = c(b); if (va < 0 === vb < 0) continue; const f = va / (va - vb); m++; x += misto(a & 1, b & 1, f); y += misto((a >> 1) & 1, (b >> 1) & 1, f); z += misto(a >> 2, b >> 2, f); }
      if (!m) continue; x = o0[0] + (i + x / m) * h; y = o0[1] + (j + y / m) * h; z = o0[2] + (k + z / m) * h; de[I(i, j, k)] = pos.length / 3;
      const e = 0.018, v = V(campo(x + e, y, z) - campo(x - e, y, z), campo(x, y + e, z) - campo(x, y - e, z), campo(x, y, z + e) - campo(x, y, z - e)).normalize(), l = (z > 0 ? 1 - 3 * linhasPalma(x, y) : 1) * (1 - 0.13 * passo(0.3, 0, Math.min(...tocos.map((o) => cap(x, y, z, o))))), rosa = z > 0 ? 0.8 * sino(x, -1.3, 0.8) * sino(y, -5.6, 1.1) + 0.7 * sino(x, 1.3, 0.6) * sino(y, -5.2, 1.3) + 0.6 * sino(y, -3.1, 0.5) : 0;
      pos.push(x, y, z); nor.push(v.x, v.y, v.z); cor.push(l, l ** 1.5 * (1 - 0.13 * rosa), l ** 1.4 * (1 - 0.15 * rosa));
    }
    for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
      const a = val[I(i, j, k)] < 0, quad = (p, q, r, s, f) => (f ? idx.push(p, q, r, p, r, s) : idx.push(p, r, q, p, s, r));
      if (a !== val[I(i + 1, j, k)] < 0) quad(de[I(i, j - 1, k - 1)], de[I(i, j, k - 1)], de[I(i, j, k)], de[I(i, j - 1, k)], a);
      if (a !== val[I(i, j + 1, k)] < 0) quad(de[I(i - 1, j, k - 1)], de[I(i - 1, j, k)], de[I(i, j, k)], de[I(i, j, k - 1)], a);
      if (a !== val[I(i, j, k + 1)] < 0) quad(de[I(i - 1, j - 1, k)], de[I(i, j - 1, k)], de[I(i, j, k)], de[I(i - 1, j, k)], a);
    }
    const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(nor, 3)); g.setAttribute("color", new T.Float32BufferAttribute(cor, 3)); g.setIndex(idx);
    H.userData.carne = malha(g, pele(), 0, 0, 0, H).material;
  };
  const ruga = (k) => F.forEach((f, i) => f.userData.ruga(typeof k === "function" ? k(i) : k));

  // o que é de dentro aparece por cima da pele, como num raio X: brilho que não some atrás do dedo
  const brilho = (cor, a = 1) => new T.MeshBasicMaterial({ color: cor, toneMapped: false, transparent: true, opacity: a, depthTest: false, depthWrite: false }), fio = (pts, r, m, pai, ordem = 20) => { const o = malha(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 90, r, 10), m, 0, 0, 0, pai); o.castShadow = o.receiveShadow = false; o.renderOrder = ordem; o.frustumCulled = false; return o; };
  const noDedo = (f, x, y, z = 0.1) => torto(V(x, y, z), f.userData.ang).applyMatrix4(f.matrix);
  const fazNervo = (f, pai, antes = [], corte = null) => {
    const ms = [brilho("#ff9d00", 0.35), brilho("#ffe07a"), brilho("#ff9d00", 0.35), brilho("#ffe07a")], g = new T.Group(); pai.add(g);
    const tronco = [...antes, noDedo(f, 0, BASE + 0.3), noDedo(f, 0, -2), noDedo(f, 0, -0.9), noDedo(f, 0, 0), noDedo(f, 0, 0.6)], curva = new T.CatmullRomCurve3(tronco), par = (pts, de, r) => { fio(pts, r * 2.6, ms[de], g, 20); fio(pts, r, ms[de + 1], g, 21); };
    if (corte == null) par(tronco, 0, 0.05); else { par([...antes, noDedo(f, 0, BASE + 0.3), noDedo(f, 0, (BASE + corte) / 2), noDedo(f, 0, corte)], 0, 0.05); par([noDedo(f, 0, corte), noDedo(f, 0, (corte + 0.6) / 2), noDedo(f, 0, 0.6)], 2, 0.05); }
    for (const e of [-1, 1]) par([noDedo(f, 0, -0.75), noDedo(f, e * 0.14, -0.3), noDedo(f, e * 0.26, 0.1), noDedo(f, e * 0.25, 0.55)], corte == null ? 0 : 2, 0.032);
    const luzes = [...Array(6)].map(() => { const o = malha(new T.SphereGeometry(0.11, 18, 14), brilho("#ffffff"), 0, 0, 0, g); o.renderOrder = 23; o.castShadow = false; const h = malha(new T.SphereGeometry(0.24, 18, 14), brilho("#ffb300", 0.4), 0, 0, 0, o); h.renderOrder = 22; h.castShadow = false; return o; });
    return { g, ms, luzes, alfa: (a) => { ms[0].opacity = ms[2].opacity = 0.35 * a; ms[1].opacity = ms[3].opacity = a; luzes.forEach((o) => { o.material.opacity = a; o.children[0].material.opacity = 0.4 * a; }); g.visible = a > 0.01; }, anda: (t, vel = 0.6, fim = 1, n = 6) => luzes.forEach((o, k) => { const q = (t * vel + k / n) % 1; o.visible = k < n && q < fim; curva.getPointAt(q, o.position); }) };
  };
  const cruz = (pai) => { const g = new T.Group(); pai.add(g); for (const l of [-1, 1]) for (const [r, c, o] of [[0.15, "#ffffff", 30], [0.095, "#ff2a1f", 31]]) { const m = malha(new T.CapsuleGeometry(r, 0.78, 8, 16), brilho(c), 0, 0, 0, g, 0, 0, l * 0.785); m.castShadow = false; m.renderOrder = o; } return g; };

  // água: disco com ondas que partem do centro e um anel claro em volta de cada coisa que a fura (x, z, raio em x, raio em z)
  const furos = [...Array(5)].map(() => new T.Vector4(0, 0, 0, 1)), agua = new T.Mesh(new T.CircleGeometry(30, 90), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, f: { value: furos } }, vertexShader: "varying vec2 q;void main(){vec4 w=modelMatrix*vec4(position,1.);q=w.xz;gl_Position=projectionMatrix*viewMatrix*w;}", fragmentShader: "varying vec2 q;uniform float t;uniform vec4 f[5];void main(){float w=length(q/vec2(1.5,1.));float s=sin(w*6.-t*6.)*exp(-w*.28)*.5;s+=.25*sin(q.x*2.3+t*1.4+sin(q.y*1.7-t))*.6;float anel=0.;for(int i=0;i<5;i++)if(f[i].z>.01){float d=(length((q-f[i].xy)/f[i].zw)-1.)*min(f[i].z,f[i].w);anel=max(anel,smoothstep(.1,.0,abs(d-.02))*.75+.3*smoothstep(.07,.0,abs(d-.2-.06*sin(t*5.))));}vec3 k=mix(vec3(.05,.30,.62),vec3(.42,.80,1.),smoothstep(-.4,.9,s));k+=vec3(1.)*smoothstep(.55,.9,s)*.5;gl_FragColor=vec4(mix(k,vec3(.9,.98,1.),anel),mix(.72,.95,anel)*(1.-smoothstep(18.,30.,length(q))));\n#include <colorspace_fragment>\n}" })); agua.rotation.x = -Math.PI / 2; agua.renderOrder = 3; cena.add(agua);
  const fura = (...l) => furos.forEach((f, i) => (l[i] ? f.set(...l[i]) : f.set(0, 0, 0, 1)));
  // gotas achatadas na pele, escorrendo pela polpa dos dedos que receber
  const ND = 46, gotas = new T.InstancedMesh(new T.SphereGeometry(0.05, 18, 14), new T.MeshPhysicalMaterial({ color: "#dff4ff", roughness: 0.03, transparent: true, opacity: 0.42, clearcoat: 1, envMapIntensity: 2.6 }), ND); gotas.frustumCulled = false; gotas.castShadow = false; gotas.renderOrder = 4; cena.add(gotas);
  const pinga = (t, dedos, pai = H) => { gotas.visible = true; pai.updateMatrixWorld(true); for (let i = 0; i < ND; i++) { const f = dedos[i % dedos.length], th = (sorte(i) - 0.5) * 2.2, q = (sorte(i + 40) + t * (0.05 + 0.22 * sorte(i + 7) ** 2)) % 1, y = misto(1.1, -2.6, q), e = 0.45 + 0.75 * sorte(i + 5); ponto(th, y, 0.5, v3, f.userData.ang, f.userData.s); v3.applyMatrix4(f.matrixWorld); tam.set(0.8, 1 + 0.5 * sorte(i + 3), 0.5).multiplyScalar(e * Math.min(1, 8 * q, 8 * (1 - q))); f.getWorldQuaternion(Q); M.compose(v3, Q, tam); gotas.setMatrixAt(i, M); } gotas.instanceMatrix.needsUpdate = true; };
  const luz = new T.PointLight("#ffd9b0", 0, 16, 1.1), luzB = new T.PointLight("#6fb4ff", 0, 16, 1.1); cena.add(luz, luzB);
  // só o que o plano usa é montado: cada montar() desenha um plano, e a malha da pele é pesada
  const feito = {}, uma = (nome, faz) => (feito[nome] ||= faz());

  // lesao: um copo de água com dois dedos dentro; o nervo de um deles é interrompido
  const copo = () => uma("copo", () => {
    const g = new T.Group(); cena.add(g); const vidro = (a) => new T.MeshPhysicalMaterial({ color: "#dff2ff", roughness: 0.05, transparent: true, opacity: a, clearcoat: 1, envMapIntensity: 2.2, depthWrite: false, side: T.DoubleSide }), pe = (o, n) => { o.castShadow = o.receiveShadow = false; o.renderOrder = n; return o; };
    pe(malha(new T.CylinderGeometry(1.86, 1.72, 3.75, 80, 1, true), vidro(0.05), 0, -1.075, 0, g), 12); pe(malha(new T.TorusGeometry(1.86, 0.05, 14, 90), vidro(0.75), 0, 0.8, 0, g, Math.PI / 2), 13); pe(malha(new T.CylinderGeometry(1.72, 1.68, 0.2, 80), vidro(0.34), 0, -2.95, 0, g), 2);
    for (const [lado, a] of [[T.BackSide, 0.5], [T.FrontSide, 0.09]]) pe(malha(new T.CylinderGeometry(1.8, 1.7, 2.95, 80, 1, true), new T.MeshBasicMaterial({ color: "#2a86de", transparent: true, opacity: a, depthWrite: false, side: lado }), 0, -1.375, 0, g), 10);   // o azul forte fica atrás dos dedos: na frente ele apagaria as rugas
    const topo = pe(malha(new T.CircleGeometry(1.8, 80), agua.material, 0, 0.1, 0, g, -Math.PI / 2), 9);
    const bolhas = [...Array(16)].map((_, i) => pe(malha(new T.SphereGeometry(0.035 + 0.04 * sorte(i), 14, 10), vidro(0.6), 0, 0, 0, g), 11));
    return { g, topo, ferve: (t) => bolhas.forEach((b, i) => { const q = (sorte(i + 9) + t * (0.22 + 0.2 * sorte(i + 3))) % 1, a = sorte(i + 21) * 6.283; b.position.set(Math.cos(a) * 1.4 + 0.05 * Math.sin(t * 5 + i), misto(-2.8, 0.05, q), Math.sin(a) * 1.2); }) };
  });
  const doisDedos = () => uma("dois", () => { fazMao([0.1, 0.08, 2.7, 2.7, 0.5]); const n = [0, 1].map((i) => fazNervo(F[i], H, [V(i ? -0.1 : -0.4, -8, 0), V(i ? -0.3 : -0.9, -5, 0.1)], i ? null : -1.55)), x = cruz(H); x.position.copy(noDedo(F[0], 0, -1.55, 0.7)); return { n, x }; });

  // ordem: um nervo por dedo, do braço à ponta
  const rede = () => uma("rede", () => F.map((f, i) => fazNervo(f, H, [V((i === 4 ? -0.5 : (i - 1.5) * 0.22), -12, 0), V((i === 4 ? -0.5 : (i - 1.5) * 0.2), -7.6, 0), ...(i === 4 ? [V(-1, -6.3, 0.2)] : [V((i - 1.5) * 0.62, -5, 0)])])));

  // vasos: o dedo deitado, aberto na ponta como uma tampa; o vaso estreita e só então a pele dobra
  const NA = 280, fatia = () => uma("fatia", () => {
    const fora = new T.Group(), g = new T.Group(), E = 0.5; cena.add(fora); fora.add(g); g.rotation.z = 0.55;   // rolado de lado, para a unha aparecer
    const perfil = (a, z, k) => { const s = Math.sin(a), cima = passo(-0.1, 0.5, s), perto = passo(-2.9, -1.3, z); return 1.5 - 0.05 * cima * sino(z, -3.3, 0.1) - k * perto * cima * (0.05 + 0.27 * Math.pow(0.5 + 0.5 * Math.cos(a * 15 + 1.1 * Math.sin(a * 3) + 0.5 * Math.sin(z * 2.4 + a * 2)), 2.2)) + (z < -3.3 ? 0.06 * passo(-3.3, -5, z) : 0); };
    const folha = (n, f, m, a0 = 0, a1 = 6.28318) => { const faz = (k) => { const p = [], c = [], idx = []; for (let i = 0; i <= NA; i++) for (let j = 0; j < n; j++) { const a = misto(a0, a1, i / NA), [r, z, e = [1, 1, 1]] = f(j, a, k); p.push(Math.cos(a) * r, Math.sin(a) * r * 0.94, z); c.push(...e); } for (let i = 0; i < NA; i++) for (let j = 0; j < n - 1; j++) { const a = i * n + j, b = a + n; idx.push(a, b, a + 1, b, b + 1, a + 1); } const q = new T.BufferGeometry(); q.setAttribute("position", new T.Float32BufferAttribute(p, 3)); q.setAttribute("color", new T.Float32BufferAttribute(c, 3)); q.setIndex(idx); q.computeVertexNormals(); return q; }, lisa = faz(0), dobra = faz(1); lisa.morphAttributes = { position: [dobra.attributes.position], normal: [dobra.attributes.normal], color: [dobra.attributes.color] }; const o = malha(lisa, m, 0, 0, 0, g); o.morphTargetInfluences = [0]; o.frustumCulled = false; return o; };
    const couro = pele(); couro.side = T.DoubleSide; const tom = (a, z, k) => { const e = 1 - 1.5 * Math.max(0, 1.44 - perfil(a, z, k)) * (z > -2.9 ? 1 : 0); return [e, e ** 1.5, e ** 1.4]; };
    const NZ = 54, corpo = folha(NZ + 1, (j, a, k) => { const z = E - 0.05 - 9 * (j / NZ) ** 1.5; return [perfil(a, z, k), z, tom(a, z, k)]; }, couro);
    const beira = folha(4, (j, a, k) => { const r = perfil(a, E, k); return [[r, E - 0.05], [r - 0.03, E], [r - 0.15, E], [r - 0.17, E - 0.03]][j]; }, Object.assign(pele(), { color: new T.Color("#b9694a"), side: T.DoubleSide }));
    const polpa = folha(14, (j, a, k) => { const q = j / 13, r = (perfil(a, E, k) - 0.16) * (1 - q), n = 0.94 + 0.06 * Math.sin(a * 23 + 6 * q + Math.sin(q * 30)) * Math.sin(q * 19 + a * 4); return [r, E - 0.02, [n, n * 0.98, n * 0.95]]; }, mat("#eda894", 0.62, 0, { vertexColors: true, side: T.DoubleSide }));
    const unha = folha(4, (j, a) => { const b = 1 - ((a + 1.5708) / 0.95) ** 6; return [[1.5, E - 0.02], [1.5 + 0.1 * b, E + 0.02], [1.5 + 0.1 * b, -1.6], [1.47, -1.75]][j]; }, new T.MeshPhysicalMaterial({ color: "#efb9a5", roughness: 0.22, clearcoat: 0.9, vertexColors: true, side: T.DoubleSide }), -2.5, -0.64);
    malha(new T.CylinderGeometry(0.44, 0.44, 0.1, 60), mat("#f8efdc", 0.5), 0, -0.55, E, g, Math.PI / 2); malha(new T.TorusGeometry(0.44, 0.05, 14, 70), mat("#e2d2b0", 0.5), 0, -0.55, E + 0.05, g);
    const sangue = mat("#ff3340", 0.3, 0, { emissive: "#c3121f", emissiveIntensity: 0.55 }), parede = mat("#a81422", 0.35), aro = [];
    const canos = [0, 1, 2, 3].map((i) => { const c = new T.Group(), a = misto(0.5, 2.64, i / 3); c.position.set(Math.cos(a) * 0.93, Math.sin(a) * 0.86, E); g.add(c); const v = new T.Group(); c.add(v); malha(new T.CylinderGeometry(0.245, 0.245, 0.22, 40, 1, true), parede, 0, 0, 0.1, v, Math.PI / 2); malha(new T.TorusGeometry(0.215, 0.05, 14, 44), parede, 0, 0, 0.21, v); malha(new T.CircleGeometry(0.21, 40), sangue, 0, 0, 0.17, v); const r = malha(new T.TorusGeometry(0.4, 0.035, 12, 50), new T.MeshBasicMaterial({ color: "#ffffff", transparent: true, toneMapped: false }), 0, 0, 0.24, c); r.castShadow = false; aro.push(r); return v; });
    const ponta = new T.Group(); g.add(ponta); const tampa = malha(new T.SphereGeometry(1.5, 90, 60, 0, 6.2832, 0, Math.PI / 2), pele(), 0, 0, E, ponta, Math.PI / 2); tampa.scale.set(1, 1.25, 0.94); tampa.material.vertexColors = false; tampa.material.side = T.DoubleSide; const u2 = malha(new T.SphereGeometry(1.58, 50, 30, Math.PI / 2 - 0.9, 1.8, 0.5, Math.PI / 2 - 0.5), new T.MeshPhysicalMaterial({ color: "#efb9a5", roughness: 0.22, clearcoat: 0.9, side: T.DoubleSide }), 0, 0, E, ponta, Math.PI / 2); u2.scale.set(1, 1.25, 0.95);
    return { g: fora, canos, aro, ponta, polpa: polpa.material, dobra: (k) => [corpo, beira, polpa].forEach((o) => (o.morphTargetInfluences[0] = k)) };
  });

  // segura: duas pinças, uma lisa e uma enrugada, cada uma com a sua bolinha de gude molhada; nenhuma ganha
  const RB = 0.5, pincas = () => uma("pincas", () => {
    const c = document.createElement("canvas"); c.width = 1024; c.height = 512; const x = c.getContext("2d"); x.fillStyle = "#1f7fe0"; x.fillRect(0, 0, 1024, 512); [["#ffffff", 74], ["#0b3f9e", 46], ["#ffd23e", 30]].forEach(([cor, l], i) => { x.strokeStyle = cor; x.lineWidth = l; for (let r = -1; r < 4; r++) { x.beginPath(); for (let y = 0; y <= 512; y += 16) { const u = r * 341 + i * 105 + 150 * Math.sin(y / 120 + i * 0.3); y ? x.lineTo(u, y) : x.moveTo(u, y); } x.stroke(); } });
    const tinta = new T.CanvasTexture(c); tinta.colorSpace = T.SRGBColorSpace; tinta.wrapS = T.RepeatWrapping;
    return [1, -1].map((lado) => { const g = new T.Group(); cena.add(g); const A = 0.3, giro = 1.0, sai = ((TOPO - BASE) / A) * (1 - Math.cos((0.62 - BASE) / ((TOPO - BASE) / A))) + 0.5 + RB; const dedos = [1, -1].map((cima) => { const f = fazDedo(A, cima > 0 ? 1 : 3), e = cima > 0 ? 1 : 1.12; f.rotation.set(0, giro * cima * lado, 0); const b = new T.Group(); b.add(raiz(f)); b.scale.setScalar(e); b.rotation.z = (-lado * Math.PI) / 2; b.position.set(-lado * 0.62 * e, cima * (sai - 0.5 - RB + (0.5 * e + RB)) * Math.sin(giro), 0); g.add(b); return f; });
      const b = malha(new T.SphereGeometry(RB, 60, 44), new T.MeshPhysicalMaterial({ map: tinta, roughness: 0.06, clearcoat: 1, envMapIntensity: 1.8 }), 0, 0, sai * Math.cos(giro), g); return { g, dedos, b }; });
  });

  // igual: o mesmo dedo em dois dias; o desenho do primeiro dia desliza e cai em cima do segundo
  const gemeos = () => uma("gemeos", () => {
    const g = [-1, 1].map((e) => { const f = fazDedo(0.16, 1); f.position.x = e * 1.06; f.rotation.y = -e * 0.12; cena.add(raiz(f)); f.userData.ruga(1); return f; });
    const marca = new T.MeshBasicMaterial({ color: "#ffd21f", toneMapped: false }), linha = (n) => { const pts = []; for (let i = 0; i <= 44; i++) { const y = misto(0.28, 1.24, i / 44); let u = (n * Math.PI) / 11; for (let c = 0; c < 30; c++) u -= (fase(u, y, 1) - n * Math.PI) / 14; const r = raioEm(y); pts.push(ponto(u / (0.58 * Math.min(1, r / 0.42)), y, 1, V(0, 0, 0), 0.16, 1, 0.035)); } return new T.TubeGeometry(new T.CatmullRomCurve3(pts), 80, 0.03, 10); };
    const grupo = () => { const q = new T.Group(); [-2, -1, 0, 1, 2].forEach((n) => { const o = malha(linha(n), marca, 0, 0, 0, q); o.castShadow = o.receiveShadow = false; }); cena.add(q); return q; }, a = grupo(), b = grupo();
    const lupa = new T.Group(); cena.add(lupa); const aro = mat("#20242e", 0.25, 0.7); malha(new T.TorusGeometry(0.86, 0.085, 18, 90), aro, 0, 0, 0, lupa); malha(new T.TorusGeometry(0.86, 0.03, 12, 90), mat("#f4f7fb", 0.2, 0.9), 0, 0, 0.08, lupa); malha(new T.CapsuleGeometry(0.13, 0.68, 10, 24), aro, -0.91, -0.91, 0, lupa, 0, 0, -0.785);
    const lente = malha(new T.CircleGeometry(0.8, 60), new T.MeshPhysicalMaterial({ color: "#dff1ff", roughness: 0.02, transparent: true, opacity: 0.07, clearcoat: 1, envMapIntensity: 2, depthWrite: false }), 0, 0, 0, lupa); lente.castShadow = false; lente.renderOrder = 25;
    return { g, a, b, marca, lupa };
  });

  const base = (t) => { limpa(); gotas.visible = false; agua.visible = true; agua.position.y = -3.9; agua.material.uniforms.t.value = t; fura(); luz.position.set(4.5, 3, 6); luz.intensity = 26; luzB.position.set(-5.5, 0.5, 4); luzB.intensity = 38; };
  const mao = (t) => { if (!F.length) fazMao(); base(t); H.position.set(0, 0, 0); H.rotation.set(0, 0, 0); ruga(0); };
  const perto = (x) => { const s = suave(x); roda(misto(-0.42, -0.1, s), misto(16.2, 12.4, s) * longe, misto(2.6, 0.7, s), misto(-0.5, -0.1, s), misto(-0.78, -0.22, s), 0); };
  const noAr = (t) => { H.position.y = 0.07 * Math.sin(t * 2.2) - 1.1 * (1 - chega(prog(t, -0.12, 0.55))); fura([0, 0, 2.3, 0.75]); };   // a mão sobe da água; na volta, desce: o fim emenda no começo
  const tons = (e) => [...F.map((f) => f.userData.p.material), H.userData.carne].forEach((m) => m.color.set("#cf8a66").lerp(new T.Color("#7d4a3c"), e));
  return { passadas: { vasos: 24, igual: 24 }, planos: {
    // da mão que sai da água até a polpa dos dedos, com os sulcos afundando
    ruga(t, d) { mao(t); noAr(t); ruga(0.55 + 0.5 * suave(prog(t, 0, d * 0.7))); pinga(t, F.slice(0, 4)); perto(prog(t, 0, d)); },
    // dois dedos no mesmo copo: o nervo de um é interrompido, e só o outro enruga
    lesao(t, d) { const { n, x } = doisDedos(), c = copo(); base(t); agua.visible = false; c.ferve(t); const q = prog(t, 0, d), corta = dita("machuc", d * 0.45), fim = dita("nem", d * 0.68), s = mola(prog(t, corta, 0.4)), k = suave(prog(t, d * 0.06, Math.max(0.6, fim - d * 0.06))), z = prog(t, corta, 0.25); H.rotation.set(0, 0, Math.PI); H.position.set(-1.2, -0.2 + 0.05 * Math.sin(t * 2.4), 0); fura([-0.6, 0, 0.55, 0.5], [0.64, 0, 0.53, 0.48]); ruga((i) => (i === 1 ? k * 1.05 : 0)); n.forEach((m, i) => { m.alfa(1); m.anda(t, 0.55, !i && t > corta ? 0.55 : 1); }); n[0].ms[2].opacity = 0.35 * (1 - z); n[0].ms[3].color.set("#ffe07a").lerp(new T.Color("#59606e"), z); x.visible = s > 0; x.scale.setScalar(Math.max(0.01, s * (0.8 + 0.06 * Math.sin(t * 8)))); roda(misto(-0.2, 0.14, q), misto(14.4, 12.9, suave(q)) * longe, misto(1.5, 0.9, q), 0, misto(-0.4, -0.52, q), 0); etiqueta("enruga", -0.94, -2.02, 1.2, 0.42, prog(t, misto(d * 0.06, fim, 0.55), 0.3), VERDE); etiqueta("não enruga", 0.78, -2.02, 1.2, 0.42, prog(t, fim, 0.3), VERMELHO); },
    // o sinal sobe do braço, chega na ponta, e a ponta enruga
    ordem(t, d) { mao(t); agua.visible = false; const x = prog(t, 0, d), n = rede(), sem = dita("sem", d * 0.66), k = suave(prog(t, d * 0.3, d * 0.5)); tons(misto(0.55, 0.12, k)); n.forEach((m) => { m.alfa(misto(1, 0.75, k)); m.anda(t + 0.5, 0.5); }); ruga((i) => 1.05 * suave(prog(t, d * (0.14 + 0.05 * ((i + 1) % 5)), d * 0.5))); roda(misto(0.4, -0.25, x), misto(18.6, 15.4, suave(x)) * longe, misto(1.4, 0.4, x), misto(-0.6, -0.4, x), misto(-1.2, -0.45, x), 0); naTela("sistema nervoso", 0, 0.77, 4, 0.2, prog(t, dita("sistema", d * 0.34), 0.3) * (1 - prog(t, sem - 0.1, 0.1))); naTela("sem você pedir", 0, 0.77, 4, 0.2, prog(t, sem, 0.3)); },
    // o dedo abre como uma tampa: o vaso estreita, e a pele afunda atrás dele
    vasos(t, d) { base(t); agua.visible = false; const f = fatia(), x = prog(t, 0, d), pele0 = dita("pele", d * 0.6), k = suave(prog(t, d * 0.16, Math.max(0.5, pele0 - d * 0.16))), p = suave(prog(t, pele0 - 0.15, Math.min(0.8, d - pele0))); f.g.rotation.set(0.12, misto(-0.66, -0.42, x), 0); f.g.position.set(0.25, -0.1, 0); f.ponta.position.z = 12 * prog(t, 0.08, 0.5) ** 2; f.ponta.visible = t < 0.58; f.dobra(p); f.polpa.color.set("#ee9f8a").lerp(new T.Color("#f2bfae"), k); f.canos.forEach((c, i) => c.scale.set(...Array(2).fill(misto(1.05, 0.38, k) * (1 + 0.05 * Math.sin(t * 9 + i))), misto(1, 0.6, k))); f.aro.forEach((r) => { r.scale.setScalar(misto(0.9, 0.42, k)); r.material.opacity = prog(t, d * 0.14, 0.2) * (1 - prog(t, pele0, 0.3)); }); roda(misto(-0.1, 0.12, x), misto(11.4, 10, suave(x)) * longe, misto(1.6, 1.1, x), 0, 0, 0); naTela("vasos de sangue", 0, 0.77, 4, 0.2, prog(t, dita("vasos", d * 0.26), 0.3) * (1 - prog(t, dita("dobra", d * 0.74) - 0.1, 0.1)), VERMELHO); naTela("a pele dobra", 0, 0.77, 4, 0.22, prog(t, dita("dobra", d * 0.74), 0.3)); },
    // as duas pinças levantam a bolinha juntas e ficam balançando: nenhuma vence
    segura(t, d) { base(t); agua.visible = false; const q = pincas(), x = prog(t, 0, d), nao = dita("nao", d * 0.24), du = dita("duvida", d * 0.66), s = prog(t, du, 0.3); q.forEach((m, i) => { const e = i ? -1 : 1; m.g.scale.setScalar(0.8); m.g.position.set(e * (0.5 - 0.7 * (1 - chega(prog(t, -0.1, 0.5)))), (i ? -1.8 : 1.8) + 0.12 + 0.13 * Math.sin(t * 2.6) * misto(1, e, s), 0); m.g.rotation.z = 0.045 * Math.sin(t * 2.6 + 0.6) * misto(1, e, s); m.b.rotation.set(0.5 + 0.25 * Math.sin(t * 2), t * 0.7, 0.4); m.dedos.forEach((f) => f.userData.ruga(i * 1.1)); }); pinga(t, q.flatMap((m) => m.dedos), cena); roda(misto(-0.12, 0.12, x), misto(14.4, 13.6, suave(x)) * longe, 0.3, 0, 0, 0.4); etiqueta("sem ruga", 1.76, 1.92, 1, 0.4, prog(t, 0.1, 0.3)); etiqueta("com ruga", -1.72, q[1].g.position.y + 0.16, 1, 0.4, prog(t, 0.2, 0.3)); etiqueta("não confirmou", 0, 0.12, 1.6, 0.5, prog(t, nao, 0.3) * (1 - prog(t, du - 0.1, 0.1)), VERMELHO); etiqueta("?", 0, 0.12, 1.6, 0.95 + 0.05 * Math.sin(t * 7), s, VERMELHO); },
    // o mesmo dedo nos dois dias: as rugas do primeiro caem em cima das do segundo, linha por linha; a lupa é a polícia
    igual(t, d) { base(t); const o = gemeos(), x = prog(t, 0, d), me = dita("mesmo", d * 0.3), po = dita("polic", d * 0.74), c = chega(prog(t, po - 0.25, 0.45)); agua.position.y = -2.1; o.g[0].position.y = 0.05 * Math.sin(t * 2.3); o.g[1].position.y = 0.05 * Math.sin(t * 2.3 + 1) - 3 * (1 - chega(prog(t + 0.12, 0, Math.max(0.5, me)))); fura([-1.06, 0, 0.56, 0.5], [1.06, 0, 0.56, 0.5]); pinga(t, o.g, cena); for (const q of [o.a, o.b]) { q.position.copy(o.g[0].position); q.rotation.copy(o.g[0].rotation); } const k = suave(prog(t, me, 0.55)); o.b.visible = k > 0; o.b.position.lerp(o.g[1].position, k); o.b.position.z += 0.9 * Math.sin(Math.PI * k); o.b.rotation.y = misto(0.12, -0.12, k); o.a.children.forEach((l, i) => l.geometry.setDrawRange(0, Math.floor((l.geometry.index.count * prog(t, 0.04 * i - 0.1, 0.35)) / 60) * 60)); o.lupa.visible = c > 0; o.lupa.position.set(1.0 + 0.09 * Math.sin(t * 3), misto(-4.5, 0.72, c) + 0.08 * Math.cos(t * 3), 1.3); roda(misto(-0.1, 0.08, x), misto(11.8, 11, suave(x)) * longe, misto(1.5, 1.1, x), 0.1 * c, 0.15, 0); etiqueta("1º dia", -1.06, -0.95, 1, 0.42, prog(t, -0.3, 0.3)); etiqueta("2º dia", 1.06, -0.95, 1, 0.42, prog(t, me - 0.35, 0.3)); naTela("mesmo desenho", 0, 0.77, 4, 0.2, prog(t, me + 0.4, 0.3) * (1 - prog(t, po - 0.1, 0.1)), VERDE); naTela("pista para a polícia?", 0, 0.77, 4, 0.18, prog(t, po, 0.3)); },
    // da polpa de volta à mão que entra na água, com o nervo acendendo na palavra: emenda com o primeiro plano
    volta(t, d) { mao(t); noAr(d - t); const n = rede(), v = Math.min(dita("nervo", d * 0.6), d - 0.9), a = suave(prog(t, v - 0.1, 0.2)) * (1 - suave(prog(t, d - 0.3, 0.26))); n.forEach((m) => { m.alfa(a); if (a > 0.01) m.anda(t, 0.9); }); tons(0.45 * a); ruga(1.05 - 0.5 * suave(prog(t, d * 0.4, d * 0.6))); pinga(d - t, F.slice(0, 4)); perto(1 - prog(t, 0, d)); },
  } };
}
