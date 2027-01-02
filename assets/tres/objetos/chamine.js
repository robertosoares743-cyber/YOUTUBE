// Cabana abandonada na mata com a chaminé de pedra: por fora, em corte, por dentro e na demolição. O caso é real e a família está viva:
// sem corpo, sem silhueta e sem marca no lugar dele. Quem conta é a luz da lua, que entra na chaminé, desce e para.
import { prog, suave, chega, mola, misto, sorte, lim, placa } from "../palco.js";

export function montar({ T, cena, cam, p, alto, dita }) {
  const mat = (cor, r = 0.8, m = 0, mais = {}) => new T.MeshStandardMaterial({ color: cor, roughness: r, metalness: m, ...mais });
  const olho = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const roda = (g, dist, alt, ax, ay, az) => olho(ax + Math.sin(g) * dist, ay + alt, az + Math.cos(g) * dist, ax, ay, az);
  const longe = alto ? 1 : 0.74, CX = 2.78, H = 4.5, L = 0.56, v3 = new T.Vector3(), M = new T.Matrix4(), Q = new T.Quaternion(), E3 = new T.Euler(), tam = new T.Vector3(), cor = new T.Color();
  // o veio corre sempre no comprimento da tábua, na mesma escala
  const fibra = (geo, n) => { const { width: w, height: h, depth: d } = geo.parameters, u = geo.attributes.uv; [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]].forEach(([a, b], f) => { for (let i = f * 4; i < f * 4 + 4; i++) { const q = a > b ? [u.getY(i), u.getX(i)] : [u.getX(i), u.getY(i)]; u.setXY(i, q[0] * Math.min(1, Math.min(a, b)) + sorte(n), q[1] * Math.min(1, Math.max(a, b) / 2) + sorte(n + 1)); } }); };
  const malha = (geo, m, x, y, z, pai, rx = 0, ry = 0, rz = 0) => { if (m.map && geo.type === "BoxGeometry") fibra(geo, x * 7 + y * 3 + z); const o = new T.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; pai.add(o); return o; };
  // placas: entram com mola em `ini` e saem em `fim`
  const guarda = {}, limpa = () => Object.values(guarda).forEach((s) => (s.material.opacity = 0));
  const etiqueta = (texto, x, y, z, alt, t, ini, fim = 99, fundo = "#0b0f16") => { const s = (guarda[texto] ||= placa(texto, { fundo })), k = alt * (0.6 + 0.4 * mola(prog(t, ini, 0.45))); cena.add(s); s.material.opacity = prog(t, ini, 0.1) * (1 - prog(t, fim, 0.2)); s.scale.set(k * s.userData.r, k, 1); s.position.set(x, y, z); };
  const naTela = (texto, px, py, alt, t, ini, fim, fundo) => { cam.updateMatrixWorld(); v3.set(px, alto ? Math.min(py, 0.77) : py, -4).applyMatrix4(cam.matrixWorld); etiqueta(texto, v3.x, v3.y, v3.z, alt, t, ini, fim, fundo); };

  // veio da madeira, pintado uma vez; a cor vem do material
  const veio = (() => { const c = document.createElement("canvas"), x = c.getContext("2d"); c.width = 256; c.height = 512; x.fillStyle = "#e9e4de"; x.fillRect(0, 0, 256, 512);
    for (let i = 0; i < 150; i++) { const u = sorte(i) * 256, a = 0.05 + 0.22 * sorte(i + 9); x.strokeStyle = sorte(i + 5) > 0.35 ? `rgba(40,22,10,${a})` : `rgba(255,250,240,${a})`; x.lineWidth = 0.6 + 3 * sorte(i + 3); x.beginPath(); for (let y = 0; y <= 512; y += 32) x.lineTo(u + 5 * Math.sin(y * 0.0123 + i), y); x.stroke(); }
    for (let i = 0; i < 5; i++) { const u = sorte(i + 200) * 256, y = sorte(i + 210) * 512; for (let k = 4; k; k--) { x.strokeStyle = "rgba(40,22,10,.4)"; x.lineWidth = 2; x.beginPath(); x.ellipse(u, y, k * 3, k * 6, 0, 0, 6.3); x.stroke(); } }
    const m = new T.CanvasTexture(c); m.colorSpace = T.SRGBColorSpace; m.wrapS = m.wrapT = T.RepeatWrapping; m.anisotropy = 8; return m; })();
  const pau = (c, r = 0.88) => mat(c, r, 0, { map: veio }), madeira = ["#7d5735", "#6c4a2c", "#8a6240", "#5d4127"].map((c) => pau(c)), telha = ["#4b4050", "#3d3444", "#574a58"].map((c) => pau(c, 0.95)), escuro = mat("#07060b", 1), ferro = mat("#3d4048", 0.45, 0.75);

  // pedra de verdade: caixa de quinas quebradas, repetida com tamanho, giro e tom próprios
  const pedraG = (() => { const g = new T.BoxGeometry(1, 1, 1, 3, 3, 3), q = g.attributes.position; for (let i = 0; i < q.count; i++) { let v = [q.getX(i), q.getY(i), q.getZ(i)].map((c) => Math.sign(c) * (Math.abs(c) > 0.4 ? 0.5 : 0.4)); const n = v.filter((c) => Math.abs(c) === 0.5).length, h = v[0] * 91 + v[1] * 47 + v[2] * 23; if (n > 1) v = v.map((c) => (Math.abs(c) === 0.5 ? c * (n > 2 ? 0.86 : 0.91) : c)); q.setXYZ(i, ...v.map((c, k) => c + 0.05 * (sorte(h + k * 17) - 0.5))); } return g; })();
  const tons = ["#77716d", "#5f5b5c", "#877f76", "#55535a", "#7a6f62", "#64655c"].map((c) => new T.Color(c)), cru = mat("#ffffff", 0.95, 0, { flatShading: true });
  const pedras = (lista, pai, m = cru, geo = pedraG) => { const o = new T.InstancedMesh(geo, m, lista.length); lista.forEach(([x, y, z, w, h, d, s, tom = 1], i) => { Q.setFromEuler(E3.set(0.09 * (sorte(s) - 0.5), 0.1 * (sorte(s + 1) - 0.5), 0.07 * (sorte(s + 2) - 0.5))); o.setMatrixAt(i, M.compose(v3.set(x, y, z), Q, tam.set(w, h, d))); o.setColorAt(i, cor.copy(tons[Math.floor(sorte(s + 5) * 6)]).multiplyScalar(tom * (0.85 + 0.3 * sorte(s + 8)))); }); o.castShadow = o.receiveShadow = true; pai.add(o); return o; };

  // luz da lua que se vê no ar: cone macio nas bordas, com a poeira passando dentro; `fim` é até onde ela desce
  const raio = (r1, r2, h, pai) => { const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { t: { value: 0 }, fim: { value: 0 }, f: { value: 0 } },
    vertexShader: "varying vec3 n,e,q;varying float y;void main(){y=uv.y;q=position;vec4 w=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=w.xyz;gl_Position=projectionMatrix*w;}",
    fragmentShader: "varying vec3 n,e,q;varying float y;uniform float t,fim,f;void main(){float a=pow(abs(dot(normalize(n),normalize(e))),1.6)*smoothstep(fim-.02,fim+.16,y)*smoothstep(1.,.72,y);a*=.78+.22*sin(q.y*5.+t*1.3+q.x*9.)*sin(q.z*11.-t*.9+q.y*2.3);gl_FragColor=vec4(vec3(.66,.76,1.)*a*f,1.);}" });
    const o = new T.Mesh(new T.CylinderGeometry(r1, r2, h, 40, 1, true), m); o.renderOrder = 8; pai.add(o); return o; };
  const acende = (o, t, f, fim = 0.01) => { o.visible = f > 0; o.material.uniforms.t.value = t; o.material.uniforms.f.value = f; o.material.uniforms.fim.value = fim; };

  // floresta: cinco peças repetidas por árvore, que balançam com o vento
  const floresta = (lista, pai) => { const copa = mat("#ffffff", 0.95, 0, { flatShading: true }), n = lista.length, g = [new T.CylinderGeometry(0.07, 0.1, 0.4, 7), ...[0, 1, 2, 3].map((k) => new T.ConeGeometry(0.3 - 0.055 * k, 0.36, 9))];
    const ms = g.map((q, k) => { const o = new T.InstancedMesh(q, k ? copa : madeira[3], n); for (let i = 0; i < n; i++) o.setColorAt(i, cor.setScalar(k ? 0.72 + 0.1 * k + 0.25 * sorte(i * 5 + k) : 1)); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; pai.add(o); return o; });
    return { copa, venta: (t) => { ms.forEach((o, k) => { lista.forEach(([x, z, h], i) => { const a = (0.014 + 0.01 * k) * Math.sin(t * 1.7 + x * 0.8 + i); Q.setFromEuler(E3.set(0, k * 1.3 + i, a)); const y = k ? 0.36 + 0.2 * (k - 1) : 0.2; o.setMatrixAt(i, M.compose(v3.set(x - a * y * h, y * h, z), Q, tam.setScalar(h))); }); o.instanceMatrix.needsUpdate = true; }); } }; };

  // mata em volta
  const fora = new T.Group(); cena.add(fora); const ceu = new T.Color(p.fundo).lerp(new T.Color(p.destaque), 0.2), nevoa = new T.Fog(ceu, 12, 34);
  malha(new T.CircleGeometry(60, 60), mat("#37472f", 1), 0, 0, 0, fora, -Math.PI / 2).castShadow = false;
  const arv = []; for (let i = 0; i < 110; i++) { const a = sorte(i) * 6.283, r = 5 + 15 * sorte(i + 70), x = 1 + Math.cos(a) * r, z = Math.sin(a) * r; if (!(z > 0.5 && Math.abs(x - 1) < 8)) arv.push([x, z, 2.6 + 2.4 * sorte(i + 30)]); } const mata = floresta(arv, fora); mata.copa.color.set("#2c6045");
  for (let i = 0; i < 11; i++) malha(new T.ConeGeometry(7 + 3 * sorte(i), 7 + 5 * sorte(i + 4), 6), mat("#221c48", 1, 0, { flatShading: true, fog: false }), -32 + i * 6.5, 2, -26 - 4 * sorte(i + 8), fora).castShadow = false;
  pedras([...Array(34)].map((_, i) => { const e = 0.07 + 0.13 * sorte(i); return [(sorte(i + 3) - 0.5) * 11, e * 0.3, 2 + 4 * sorte(i + 9), e * 1.3, e * 0.75, e, i]; }), fora, cru, new T.DodecahedronGeometry(1, 0));
  const capim = new T.InstancedMesh(new T.ConeGeometry(0.035, 0.26, 4), mat("#46603a", 1), 420); for (let i = 0; i < 420; i++) { const x = (sorte(i + 3) - 0.5) * 12 + 1, z = 1.65 + 4.5 * sorte(i + 11) ** 1.5; Q.setFromEuler(E3.set(0.5 * (sorte(i) - 0.5), i, 0.5 * (sorte(i + 1) - 0.5))); capim.setMatrixAt(i, M.compose(v3.set(x, 0.1, z), Q, tam.setScalar(0.6 + 0.8 * sorte(i + 7)))); } capim.receiveShadow = true; fora.add(capim);

  // cabana de troncos; cada peça guarda como cai na demolição e se sai no corte
  const cabana = new T.Group(), soltas = []; cena.add(cabana);
  const peca = (o, ordem, some = false) => { o.userData.casa = { p: o.position.clone(), r: o.rotation.clone(), i: soltas.length, ordem, some }; soltas.push(o); return o; };
  const tronco = (comp, x, y, z, vira, i, some) => peca(malha(new T.CylinderGeometry(0.105, 0.105, comp, 14), madeira[i % 4], x, y, z, cabana, vira ? Math.PI / 2 : 0, 0, vira ? 0 : Math.PI / 2), 1 - y / 3, some);
  for (let k = 0; k < 10; k++) { const y = 0.11 + k * 0.2, j = k > 1 && k < 8;
    tronco(4.3, 0, y, -1.4, false, k);
    if (k < 7) { tronco(1.15, -1.5, y, 1.4, false, k + 1, true); if (j) { tronco(0.75, 0.28, y, 1.4, false, k + 2, true); tronco(0.4, 1.9, y, 1.4, false, k, true); } else tronco(2.1, 1.05, y, 1.4, false, k + 2, true); } else tronco(4.3, 0, y, 1.4, false, k + 1, true);
    tronco(3.1, -2.0, y, 0, true, k + 3, true); tronco(3.1, 1.98, y, 0, true, k + 2, true); }
  for (const s of [-1, 1]) for (let k = 0; k < 5; k++) tronco(2.5 - k * 0.54, s * 2.0, 2.11 + k * 0.2, 0, true, k, true);
  // telhado em tábuas sobrepostas, gasto: umas tortas e uma faltando atrás, por onde a lua entra
  for (const s of [-1, 1]) for (let j = 0; j < 4; j++) for (let k = 0; k < 8; k++) { if (s < 0 && j === 1 && (k === 2 || k === 3)) continue; const u = -0.78 + j * 0.5, n = j * 8 + k + (s + 1) * 40; peca(malha(new T.BoxGeometry(0.525, 0.045, 0.62), telha[Math.floor(sorte(n) * 3)], -1.98 + k * 0.535, 2.6 - u * 0.565 + 0.02 * sorte(n + 3), s * (0.84 + u * 0.825), cabana, s * 0.55, 0.07 * (sorte(n + 1) - 0.5), 0.05 * (sorte(n + 2) - 0.5)), 0.1 + 0.02 * k, s > 0); }
  peca(malha(new T.BoxGeometry(0.82, 1.38, 0.07), madeira[3], -0.5, 0.7, 1.36, cabana), 0.5, true); peca(malha(new T.BoxGeometry(0.98, 1.16, 0.05), escuro, 1.18, 1.0, 1.32, cabana), 0.5, true);
  for (const e of [-0.3, 0.3]) peca(malha(new T.BoxGeometry(1.15, 0.14, 0.05), madeira[2], 1.18, 1.0 + e, 1.48, cabana, 0, 0, e * 0.5), 0.45, true);

  // chaminé de pedra, oca e com a boca da lareira virada para a cabana: a frente sai para mostrar o vão
  const torre = new T.Group(); torre.position.x = CX; cena.add(torre); const filas = Math.round(H / 0.2), breu = { value: 0 };
  const lado = (q, a, y, r, w, h, e) => (q < 2 ? [a, y, (q ? -1 : 1) * r, w, h, e] : [(q === 2 ? 1 : -1) * r, y, a, e, h, w]), vazio = (q, a, y) => q === 3 && y < 0.95 && Math.abs(a) < 0.3;
  const massa = mat("#2f2b31", 1), forro = mat("#ffffff", 1, 0, { flatShading: true });
  forro.onBeforeCompile = (s) => { s.uniforms.breu = breu; s.vertexShader = s.vertexShader.replace("void main() {", "varying float vAlt;void main() {").replace("#include <project_vertex>", "#include <project_vertex>\nvAlt=(modelMatrix*instanceMatrix*vec4(transformed,1.)).y;"); s.fragmentShader = s.fragmentShader.replace("void main() {", "varying float vAlt;uniform float breu;void main() {").replace("#include <opaque_fragment>", `outgoingLight*=exp(-breu*max(0.,${H.toFixed(1)}-vAlt));\n#include <opaque_fragment>`); };   // quanto mais fundo, mais preto
  const paredes = [0, 1, 2, 3].map((q) => { const g = new T.Group(), fr = [], dn = []; torre.add(g);
    for (let f = 0; f < filas; f++) { const y = 0.1 + f * 0.2; let a = -(L / 2 + 0.29); for (let k = 0; k < 5; k++) { const s = f * 31 + k * 7 + q * 13, w = Math.min((0.19 + 0.13 * sorte(s + 6)) * (k ? 1 : f % 2 ? 0.6 : 1), L / 2 + 0.29 - a), m = a + w / 2; a += w; if (w < 0.05 || vazio(q, m, y)) continue; const e = 0.17 + 0.09 * sorte(s + 3); fr.push([...lado(q, m, y, L / 2 + 0.1 + e / 2, w * 0.96, 0.192, e), s]); }
      for (let k = 0; k < 3; k++) { const c = (L + 0.14) / 3, m = c * (k - 1) + (f % 2 ? 0.03 : -0.03), s = f * 17 + k * 5 + q * 29 + 400; if (!vazio(q, m, y)) dn.push([...lado(q, m, y, L / 2 + 0.04, c * 0.98, 0.197, 0.1), s, 0.62]); } }
    pedras(fr, g); pedras(dn, g, forro); for (const [a, w, y0] of q === 3 ? [[-0.43, 0.26, 0], [0.43, 0.26, 0], [0, 1.1, 0.95]] : [[0, 1.1, 0]]) { const [x, y, z, lx, ly, lz] = lado(q, a, (y0 + (y0 || q < 3 ? H : 0.95)) / 2, L / 2 + 0.13, w, (y0 || q < 3 ? H : 0.95) - y0, 0.16); malha(new T.BoxGeometry(lx, ly, lz), massa, x, y, z, g); } return g; });
  malha(new T.BoxGeometry(L + 0.5, 0.04, L + 0.5), escuro, 0, 0.02, 0, torre);
  const coroa = (q, pai) => pedras([...Array(5)].map((_, k) => { const a = -0.52 + k * 0.26, s = k * 9 + q * 23 + 900; return [...lado(q, a + (q < 2 ? 0 : 0.02), H + 0.07, L / 2 + 0.18, 0.27, 0.19 + 0.05 * sorte(s), 0.37 + 0.05 * sorte(s + 1)), s, 1.15]; }).filter((_, k) => q < 2 || (k > 0 && k < 4)), pai);
  paredes.forEach((g, q) => coroa(q, g));
  // a lua que entra pela boca: o raio de fora, o raio que desce no vão e a luz que ele deixa na pedra
  const feixe = raio(0.95, 0.22, 7, torre); feixe.position.set(-1.05, H + 3.3, -0.5); feixe.rotation.set(-0.15, 0, 0.31); const desce = raio(0.25, 0.25, H, torre); desce.position.y = H / 2;
  const luzV = new T.PointLight("#b9ccff", 0, 4, 1.4); torre.add(luzV); const lua = new T.PointLight("#b8c4ff", 0, 26, 1.1); lua.position.set(-3, 7, 6); cena.add(lua);

  // o armário, usado por dentro e no corte
  const armario = () => { const g = new T.Group(), nogal = pau("#6b4026", 0.6), claro = pau("#85552f", 0.6), lata = mat("#b99a55", 0.35, 0.9); malha(new T.BoxGeometry(2.0, 2.5, 0.62), nogal, 0, 1.36, 0, g); malha(new T.BoxGeometry(2.2, 0.12, 0.74), claro, 0, 2.66, 0, g); malha(new T.BoxGeometry(2.1, 0.14, 0.7), claro, 0, 0.1, 0, g);
    for (const s of [-1, 1]) { malha(new T.BoxGeometry(0.9, 1.6, 0.05), claro, s * 0.48, 1.68, 0.32, g); malha(new T.BoxGeometry(0.64, 1.3, 0.04), nogal, s * 0.48, 1.68, 0.35, g); malha(new T.SphereGeometry(0.045, 14, 10), lata, s * 0.1, 1.6, 0.39, g); malha(new T.BoxGeometry(0.9, 0.46, 0.05), claro, s * 0.48, 0.5, 0.32, g); malha(new T.SphereGeometry(0.045, 14, 10), lata, s * 0.48, 0.5, 0.39, g); } return g; };

  // o corte da cabana: meia casa aberta, com o armário na frente da lareira e o abandono dentro
  const meia = new T.Group(); cena.add(meia); const meio = (c, x, y, z, i) => malha(new T.CylinderGeometry(0.105, 0.105, c, 14), madeira[i % 4], x, y, z, meia, Math.PI / 2);
  for (let k = 0; k < 10; k++) { meio(1.5, -2.0, 0.11 + k * 0.2, -0.75, k + 3); meio(0.85, 1.98, 0.11 + k * 0.2, -1.05, k + 2); } malha(new T.CylinderGeometry(0.12, 0.12, 4.3, 14), madeira[1], 0, 2.1, -1.36, meia, 0, 0, Math.PI / 2); for (const s of [-1, 1]) for (let k = 0; k < 5; k++) { const c = 1.25 - k * 0.27; meio(c, s * 2.0, 2.11 + k * 0.2, -c / 2, k); }
  for (let k = 0; k < 9; k++) malha(new T.BoxGeometry(0.47, 0.07, 1.9), madeira[(k * 3) % 4], -1.9 + k * 0.478, 0.04, -0.42, meia);
  const arm = armario(); arm.scale.setScalar(0.56); arm.position.set(1.9, 0.07, 0); arm.rotation.y = -Math.PI / 2; meia.add(arm);
  const vidro = mat("#1d1a3a", 0.3, 0, { emissive: "#3a3270", emissiveIntensity: 0.35 }); malha(new T.BoxGeometry(0.8, 0.72, 0.03), vidro, 0.55, 1.3, -1.28, meia).castShadow = false; for (const [x, y, w, h] of [[0.55, 1.68, 0.94, 0.08], [0.55, 0.92, 0.94, 0.08], [0.13, 1.3, 0.08, 0.84], [0.97, 1.3, 0.08, 0.84], [0.55, 1.3, 0.05, 0.76], [0.55, 1.3, 0.8, 0.05]]) malha(new T.BoxGeometry(w, h, 0.07), madeira[3], x, y, -1.25, meia);
  const cadeira = new T.Group(); for (const [x, y, z, w, h, d] of [[0, 0.42, 0, 0.42, 0.05, 0.42], [0, 0.72, -0.19, 0.42, 0.1, 0.04], [0, 0.9, -0.19, 0.42, 0.1, 0.04], [-0.18, 0.48, -0.19, 0.05, 0.96, 0.05], [0.18, 0.48, -0.19, 0.05, 0.96, 0.05], [-0.18, 0.21, 0.18, 0.05, 0.42, 0.05], [0.18, 0.21, 0.18, 0.05, 0.42, 0.05]]) malha(new T.BoxGeometry(w, h, d), madeira[2], x, y, z, cadeira); cadeira.position.set(0.62, 0.27, -0.15); cadeira.rotation.set(0, 0.5, 1.45); meia.add(cadeira);
  for (const [x, y, z, w, h, d] of [[-0.75, 0.62, -0.6, 1.0, 0.06, 0.62], [-1.18, 0.33, -0.36, 0.07, 0.56, 0.07], [-0.32, 0.33, -0.36, 0.07, 0.56, 0.07], [-1.18, 0.33, -0.84, 0.07, 0.56, 0.07], [-0.32, 0.33, -0.84, 0.07, 0.56, 0.07]]) malha(new T.BoxGeometry(w, h, d), madeira[1], x, y, z, meia);
  // teia de aranha: linhas desenhadas em um canto
  const teiaT = (() => { const c = document.createElement("canvas"), x = c.getContext("2d"); c.width = c.height = 256; x.strokeStyle = "rgba(225,232,255,.75)"; x.lineWidth = 1.6; for (let i = 0; i < 7; i++) { const a = (i / 6) * 1.57; x.beginPath(); x.moveTo(0, 0); x.lineTo(Math.cos(a) * 250, Math.sin(a) * 250); x.stroke(); } for (let r = 40; r < 250; r += 32) { x.beginPath(); for (let i = 0; i < 7; i++) { const a = (i / 6) * 1.57, b = a - 0.13; if (i) x.quadraticCurveTo(Math.cos(b) * r * 0.86, Math.sin(b) * r * 0.86, Math.cos(a) * r, Math.sin(a) * r); else x.moveTo(r, 0); } x.stroke(); } return new T.CanvasTexture(c); })();
  const teia = (x, y, z, e, vira, pai) => { const o = new T.Mesh(new T.PlaneGeometry(e, e), new T.MeshBasicMaterial({ map: teiaT, transparent: true, opacity: 0.6, depthWrite: false, side: T.DoubleSide })); o.position.set(x + (vira * e) / 2, y - e / 2, z); o.scale.x = vira; pai.add(o); return o; };
  teia(-1.88, 2.1, -0.7, 0.95, 1, meia); teia(1.86, 2.1, -0.75, 0.8, -1, meia); teia(1.68, 1.0, 0.02, 0.5, -1, meia);
  const buraco = raio(0.24, 0.56, 2.9, meia); buraco.position.set(-0.3, 1.4, -0.62); buraco.rotation.z = 0.24;
  const folhas = new T.InstancedMesh(new T.CircleGeometry(0.055, 5), mat("#a06a35", 0.9, 0, { side: T.DoubleSide }), 90); folhas.frustumCulled = false; folhas.castShadow = true; meia.add(folhas);
  const caem = (t) => { for (let i = 0; i < 90; i++) { const ar = i < 16, c = ar ? (sorte(i + 60) + t * 0.28) % 1 : 1; v3.set(ar ? -0.75 + 0.9 * sorte(i) + 0.25 * Math.sin(t * 2 + i) + c * 0.5 : -1.8 + 3.3 * sorte(i), ar ? 2.5 - 2.38 * c : 0.1 + 0.02 * sorte(i + 4), -1.1 + 1.5 * sorte(i + 20)); Q.setFromEuler(ar ? E3.set(t * 2.4 + i, t * 1.7, i) : E3.set(-1.5 + 0.5 * sorte(i + 2), 0, i)); folhas.setMatrixAt(i, M.compose(v3, Q, tam.setScalar(0.7 + 0.8 * sorte(i + 8)))); } folhas.instanceMatrix.needsUpdate = true; };

  // por dentro: a lareira e o móvel que tampa
  const sala = new T.Group(); cena.add(sala);
  for (let k = 0; k < 19; k++) malha(new T.CylinderGeometry(0.13, 0.13, 9, 14), madeira[k % 4], 0, 0.12 + k * 0.25, -0.35, sala, 0, 0, Math.PI / 2);
  for (let k = 0; k < 20; k++) malha(new T.BoxGeometry(0.55, 0.06, 7), madeira[(k * 3) % 4], -5.4 + k * 0.57, -0.03, 2.6, sala);
  malha(new T.BoxGeometry(2.3, 1.66, 0.4), massa, 0, 0.83, -0.02, sala); malha(new T.BoxGeometry(1.1, 3.6, 0.4), massa, 0, 3.4, -0.02, sala);
  const face = []; for (let f = 0; f < 18; f++) { const y = 0.14 + f * 0.262, b = f < 6 ? 1.2 : f < 7 ? 0 : 0.6; let a = -b; for (let k = 0; a < b - 0.04 && k < 12; k++) { const s = f * 19 + k * 3 + 50, w = Math.min(0.2 + 0.24 * sorte(s), b - a), m = a + w / 2; a += w; if (y < 1.2 && m > -0.56 && m < 0.56) continue; face.push([m, y, 0.05, w * 0.97, 0.252, 0.46 + 0.12 * sorte(s + 1), s]); } } for (const s of [-1, 1]) for (let f = 0; f < 5; f++) face.push([s * 0.62, 0.14 + f * 0.262, 0.07, 0.26, 0.255, 0.56, f + 700 + s]); pedras(face, sala); pedras([...Array(5)].map((_, k) => [-0.48 + k * 0.24, 1.32, 0.1, 0.235, 0.3, 0.52, k + 800, 1.1]), sala);
  malha(new T.BoxGeometry(2.7, 0.15, 0.78), madeira[2], 0, 1.72, 0.12, sala); malha(new T.BoxGeometry(1.1, 1.2, 0.1), escuro, 0, 0.6, 0.19, sala); malha(new T.BoxGeometry(2.3, 0.1, 0.7), massa, 0, 0.03, 0.5, sala);
  for (let i = 0; i < 5; i++) malha(new T.CylinderGeometry(0.055, 0.06, 0.62, 10), madeira[3], -0.1 + 0.1 * i - 0.1, 0.14 + 0.07 * (i % 2), 0.34 + 0.04 * i, sala, 0, 0.3 * (i - 2), Math.PI / 2);
  teia(-0.55, 1.18, 0.33, 0.5, 1, sala); const movel = armario(); sala.add(movel); teia(-0.98, 2.58, 0.36, 0.7, 1, movel);
  const lamp = new T.PointLight("#ffcf9a", 0, 12, 1.2); lamp.position.set(-2.2, 3.4, 3.4); sala.add(lamp);

  // mapa: a casa acesa, a cabana escura e a mata entre as duas
  const mapa = new T.Group(); cena.add(mapa); const gramado = malha(new T.CircleGeometry(40, 60), mat("#ffffff", 1), 0, 0, 0, mapa, -Math.PI / 2); gramado.castShadow = false;
  const A = [-0.85, 1.6], B = [0.9, -2.1];
  const casinha = ([x, z], c, acesa) => { const g = new T.Group(); g.position.set(x, 0, z); const t = new T.Shape(); t.moveTo(-0.6, 0); t.lineTo(0.6, 0); t.lineTo(0, 0.52); t.closePath(); malha(new T.BoxGeometry(1.2, 0.66, 0.86), acesa ? mat(c, 0.8) : pau(c), 0, 0.33, 0, g); malha(new T.ExtrudeGeometry(t, { depth: 1.4, bevelEnabled: false }), telha[1], -0.7, 0.62, 0, g, 0, Math.PI / 2);
    for (const s of [-0.36, 0.36]) malha(new T.BoxGeometry(0.27, 0.27, 0.03), acesa ? mat("#ffd98a", 0.5, 0, { emissive: "#ffae3c", emissiveIntensity: 1.9 }) : escuro, s, 0.36, 0.44, g); malha(new T.BoxGeometry(0.2, 0.46, 0.03), madeira[3], 0, 0.23, 0.44, g); if (!acesa) pedras([...Array(18)].map((_, k) => [0.76 + (k % 2 ? 0.07 : -0.07), 0.09 + Math.floor(k / 2) * 0.185, 0, 0.17, 0.18, 0.32, k + 60, 1.35]), g); mapa.add(g); return g; };
  const casaA = casinha(A, "#e9e2d2", true), casaB = casinha(B, "#8a6240", false); casaA.rotation.y = 0.3; casaB.rotation.y = -0.15; const varanda = new T.PointLight("#ffb85c", 0, 3.4, 1.3); varanda.position.set(0.1, 0.6, 1.1); casaA.add(varanda);
  const ar2 = []; for (let i = 0; i < 330; i++) { const x = (sorte(i + 11) - 0.5) * 17, z = 5 - 19 * sorte(i + 51), cx = misto(A[0], B[0], lim((A[1] - z) / (A[1] - B[1]))); if (Math.abs(x - cx) < 0.9 && z < A[1] && z > B[1] || Math.hypot(x - A[0], z - A[1]) < 1.15 || Math.hypot(x - B[0], z - B[1]) < 1.15 || (Math.abs(x - B[0]) < 0.9 && z > B[1] && z < B[1] + 1.7) || (Math.abs(x - A[0]) < 1.1 && z > A[1])) continue; ar2.push([x, z, 0.8 + 0.5 * sorte(i)]); } const mata2 = floresta(ar2, mapa);
  const traco = [...Array(8)].map((_, i) => malha(new T.BoxGeometry(0.1, 0.04, 0.24), mat("#ffe08a", 0.4, 0, { emissive: "#ffb52e", emissiveIntensity: 1.1 }), misto(A[0] + 0.3, B[0] - 0.18, i / 7), 0.05, misto(A[1] - 0.75, B[1] + 0.75, i / 7), mapa, 0, Math.atan2(B[0] - A[0] - 0.48, B[1] - A[1] + 1.5)));
  const lanternas = [0, 1, 2].map(() => { const g = new T.Group(), l = new T.PointLight("#ffd48a", 0, 2.6, 1.1), o = malha(new T.SphereGeometry(0.05, 12, 10), mat("#fff0c0", 0.4, 0, { emissive: "#ffd27a", emissiveIntensity: 3 }), 0, 0, 0, g); o.castShadow = false; l.position.y = 0.25; g.add(l); g.userData.l = l; mapa.add(g); return g; });

  // braço da máquina que demole
  const braco = new T.Group(), tinta = mat("#d9981c", 0.5, 0.2), aco = mat("#4a4b52", 0.5, 0.7); cena.add(braco); malha(new T.BoxGeometry(0.3, 2.7, 0.3), tinta, -0.55, 1.45, 0, braco, 0, 0, 0.38); malha(new T.BoxGeometry(0.38, 3.6, 0.38), tinta, -2.5, 2.1, 0, braco, 0, 0, -1.05); malha(new T.CylinderGeometry(0.2, 0.2, 0.5, 20), aco, -1.03, 2.72, 0, braco, Math.PI / 2); malha(new T.CylinderGeometry(0.07, 0.07, 1.7, 14), aco, -0.95, 1.75, 0, braco, 0, 0, 0.5);
  malha(new T.CylinderGeometry(0.46, 0.46, 0.95, 26, 1, true, 0, Math.PI * 1.15), mat("#4a4b52", 0.5, 0.7, { side: T.DoubleSide }), 0.05, 0.05, 0, braco, Math.PI / 2, 0.5); for (const s of [-1, 1]) malha(new T.CylinderGeometry(0.46, 0.46, 0.04, 26, 1, false, 0, Math.PI * 1.15), aco, 0.05, 0.05, s * 0.46, braco, Math.PI / 2, 0.5); for (let i = 0; i < 5; i++) malha(new T.ConeGeometry(0.05, 0.22, 6), aco, 0.36, -0.36, -0.38 + i * 0.19, braco, 0, 0, 2.3);

  // poeira: manchas macias, sem contorno
  const fumo = (() => { const c = document.createElement("canvas"), x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); c.width = c.height = 128; for (const [q, a] of [[0, 0.5], [0.4, 0.26], [0.75, 0.06], [1, 0]]) g.addColorStop(q, `rgba(255,255,255,${a})`); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new T.CanvasTexture(c); })();
  const po = [...Array(60)].map(() => { const o = new T.Sprite(new T.SpriteMaterial({ map: fumo, color: "#b3a7a8", transparent: true, depthWrite: false })); cena.add(o); return o; });
  const sopra = (i, x, y, z, e, a) => { const o = po[i]; o.visible = a > 0.002; o.position.set(x, y, z); o.scale.setScalar(e); o.material.opacity = a; };

  const sol = cena.children.find((o) => o.isDirectionalLight && o.castShadow);   // a luz principal do palco vira luar
  const base = (q, t, c = "#c3d0ff", f = 1.5) => { limpa(); const f3 = q === "fora"; fora.visible = cabana.visible = torre.visible = f3; sala.visible = q === "sala"; mapa.visible = q === "mapa"; meia.visible = braco.visible = false; paredes[0].visible = true; breu.value = 1.5; cena.fog = nevoa; nevoa.near = 12; nevoa.far = 34; for (const o of [feixe, desce, buraco]) o.visible = false; po.forEach((o) => (o.visible = false)); luzV.intensity = lamp.intensity = varanda.intensity = 0; lua.intensity = f3 ? 9 : 0; sol.color.set(c); sol.intensity = f; if (f3) mata.venta(t);
    soltas.forEach((o) => { o.visible = true; o.position.copy(o.userData.casa.p); o.rotation.copy(o.userData.casa.r); }); };
  const corte = (t) => { paredes[0].visible = false; meia.visible = true; soltas.forEach((o) => (o.visible = !o.userData.casa.some)); caem(t); };
  // do alto da mata até a boca da chaminé, que fica sempre abaixo do título
  const mergulha = (x, t) => { const s = misto(x, suave(x), 0.7), g = misto(-0.48, -0.1, s), dist = misto(12.4, 3.85, Math.pow(s, 0.9)) * longe, az = -0.07 * s, e = misto(0.27, 1.16, s); const ax = misto(1.55, CX, chega(lim(s * 1.05))), ay = misto(3.12, H + 0.14, Math.pow(s, 0.8)); olho(ax + Math.sin(g) * Math.cos(e) * dist, ay + Math.sin(e) * dist, az + Math.cos(g) * Math.cos(e) * dist, ax, ay, az);
    acende(feixe, t, misto(0.34, 0.2, s)); luzV.position.set(-0.05, H + 0.35, 0.05); luzV.intensity = misto(3.2, 1.5, s); breu.value = 2.4; };
  return { planos: {
    // a câmera sai da cabana e sobe até olhar para dentro da chaminé, com a lua entrando nela
    boca(t, d) { base("fora", t); mergulha(prog(t, 0, d), t); },
    // o mapa: as lanternas procuram enquanto os invernos passam, e a cabana estava logo ali
    perto(t, d) { base("mapa", t, "#c3d0ff", 1.5); const x = prog(t, 0, d), ali = dita("perto", d * 0.68), q = prog(t, 0, ali - 0.1), neve = q < 1 ? Math.pow(Math.sin(q * Math.PI * 2) ** 2, 0.8) : 0, f = suave(prog(t, ali - 0.15, 0.5)); mata2.venta(t); mata2.copa.color.set("#2f6a4a").lerp(cor.set("#b4c0dc"), neve); gramado.material.color.set("#40603a").lerp(cor.set("#98a5c6"), neve); varanda.intensity = 5;
      lanternas.forEach((g, i) => { const a = t * (1.5 + 0.3 * i) + i * 2.1; g.position.set(-0.5 + 1.5 * (i - 1) + 0.7 * Math.sin(a), 0.32 + 0.03 * Math.sin(t * 9 + i), 0.1 + 0.9 * (i - 1) + 0.8 * Math.cos(a * 0.8)); g.userData.l.intensity = 3.2 * (1 - f); g.visible = f < 1; g.scale.setScalar(Math.max(0.01, 1 - f)); });
      traco.forEach((o, i) => { const s = mola(prog(t, ali - 0.1 + i * 0.045, 0.3)); o.visible = s > 0; o.scale.setScalar(Math.max(0.01, s)); }); casaB.scale.setScalar(1 + 0.12 * Math.sin(prog(t, ali + 0.3, 0.4) * Math.PI)); nevoa.near = 10; nevoa.far = 24; roda(misto(-0.34, 0.06, x), misto(9.6, 8.5, suave(x)) * longe, misto(5.6, 4.9, x), 0, 0.62, -0.3);
      etiqueta("casa", A[0], 1.5, A[1], 0.42, t, 0.1); etiqueta("cabana", B[0] - 1.25, 0.72, B[1] + 0.2, 0.42, t, dita("estava", d * 0.5)); naTela("menos de 2 km", 0, 0.77, 0.22, t, ali + 0.15, 99, "#b3261e"); },
    // por dentro: o armário na frente da lareira
    movel(t, d) { base("sala", t, "#d3dcff", 1.35); const x = prog(t, 0, d), vem = dita("movel", d * 0.36) - 0.25, para = Math.max(vem + 0.35, dita("tampava", d * 0.62)), e = suave(prog(t, vem, para - vem)), bate = t - para; lamp.intensity = 20;
      movel.position.set(misto(-3.1, 0, e), 0.02 * Math.abs(Math.sin(t * 16)) * (e > 0 && e < 1 ? 1 : 0), 0.85); const tr = bate > 0 ? 0.05 * Math.exp(-bate * 9) * Math.sin(bate * 46) : 0;
      for (let i = 0; i < 26; i++) { const a = prog(t, para - 0.05 + 0.15 * sorte(i), 1.3); sopra(i, (sorte(i + 1) - 0.5) * 2.6 * (1 + 0.5 * a), 0.1 + 0.5 * a * sorte(i + 2), 1.25 + 0.5 * a, 0.5 + 0.9 * a, 0.5 * Math.sin(Math.PI * a) * (a > 0 ? 1 : 0)); }
      roda(misto(0.34, -0.2, x), misto(8.5, 7.3, x) * longe, misto(1.2, 0.5, x), 0.1, 1.62 + tr, 0.3); naTela("lareira tampada", 0, 0.77, 0.2, t, para + 0.02, 99, "#b3261e"); },
    // em corte: o abandono dentro da cabana, e a câmera segue até o vão escuro da chaminé
    corte(t, d) { base("fora", t, "#c3d0ff", 1.15); corte(t); const x = prog(t, 0, d), s = misto(x, suave(x), 0.6); breu.value = 0.3; acende(buraco, t, 0.5); acende(feixe, t, 0.22 * s); acende(desce, t, 0.5 * s, 0.55); luzV.position.set(0, H - 0.7, 0.3); luzV.intensity = 2.5 * s;
      roda(misto(-0.38, -0.05, s), misto(8.4, 9.6, s) * longe, misto(1.1, 0.7, s), misto(0.25, 1.78, s), misto(1.55, 2.2, s), 0); naTela("mais de 10 anos", -0.3, 0.77, 0.15, t, dita("mais", d * 0.58)); },
    // a demolição: a máquina derruba as paredes e a chaminé fica em pé, com a lua nela
    demole(t, d) { base("fora", t, "#ffe3cf", 1.9); const x = prog(t, 0, d), hit = Math.max(0.3, dita("demoli", d * 0.36)), acha = Math.max(hit + 0.5, Math.min(dita("achado", d * 0.8) - 0.35, d - 0.8)), f = suave(prog(t, acha, 0.7)), cai = prog(t, hit, 0.55);
      soltas.forEach((o) => { const c = o.userData.casa, a = Math.max(0, t - hit - c.ordem * 0.35 - 0.1 * Math.abs(c.p.x + 0.3) - 0.12 * sorte(c.i)), s = sorte(c.i + 40) - 0.5, piso = 0.1 + 0.32 * sorte(c.i + 9), y = c.p.y + 0.3 * a - 6.5 * a * a, q = Math.min(a, 0.7); o.position.set(c.p.x + s * 1.5 * q - 0.5 * q, Math.max(Math.min(piso, c.p.y), y), c.p.z + (sorte(c.i + 20) - 0.35) * 2.2 * q); o.rotation.set(c.r.x + s * 2.2 * q, c.r.y + (sorte(c.i + 3) - 0.5) * 2 * q, c.r.z + s * 1.1 * q); });
      braco.visible = true; const sobe = suave(prog(t, hit + 0.6, 0.8)); braco.position.set(misto(misto(-0.75, -0.1, suave(prog(t, 0, hit))), 0.25, cai) - 2.6 * sobe, misto(misto(4.5, 3.0, prog(t, 0, hit) ** 2), 1.0, cai) + 2.2 * sobe, 0.5); braco.rotation.z = misto(0.25, -0.15, cai) + 0.3 * sobe;
      for (let i = 0; i < 60; i++) { const a = prog(t, hit + 0.1 + 0.6 * sorte(i), 2.2); sopra(i, 0.1 + (sorte(i + 1) - 0.5) * 4.4 * (1 + 0.5 * a), 0.2 + a * (0.4 + 1.6 * sorte(i + 2)), (sorte(i + 3) - 0.3) * 3 * (1 + 0.4 * a), 0.8 + 2.4 * a, a > 0 ? 0.42 * Math.sin(Math.PI * Math.min(1, Math.sqrt(a))) : 0); }
      acende(feixe, t, 0.5 * f); luzV.position.set(-0.9, H + 0.5, 1.7); luzV.intensity = 7 * f; roda(misto(-0.42, 0.06, x), misto(misto(12.2, 11.4, x), 10.7, f) * longe, misto(2.2, 1.4, x), misto(1.35, CX - 0.1, f), misto(2.2, 2.6, f), 0); naTela("2015", -0.14, 0.77, 0.24, t, dita("2015", d * 0.14), acha); },
    // o que o legista concluiu: a luz desce pelo vão estreito e para no meio, sem marcar lugar nenhum
    preso(t, d) { base("fora", t, "#c3d0ff", 0.95); corte(t); const x = prog(t, 0, d), ini = Math.min(dita("deve", d * 0.42), d * 0.7), fim = Math.max(ini + 0.5, dita("ficou", d * 0.72)), q = suave(prog(t, ini, fim - ini)), y = misto(H - 0.35, 1.9, q); breu.value = 0.22; acende(feixe, t, 0.42); acende(desce, t, 0.34, y / H - 0.07); luzV.position.set(0, y + 0.25, 0.22); luzV.intensity = 2.6 + 0.25 * Math.sin(t * 1.5); acende(buraco, t, 0.2);
      const v = suave(prog(t, 0, fim)); roda(misto(-0.3, 0.04, x), misto(9, 8.8, x) * longe, misto(1.2, 0.5, x), CX - 0.68, misto(3.2, 2.42, v), 0); naTela("ficou preso", -0.37, 0.77, 0.18, t, fim, 99, "#b3261e"); },
    // de dentro para fora: emenda com o primeiro plano
    volta(t, d) { base("fora", t); mergulha(1 - prog(t, 0, d), t); naTela("sem resposta", 0, -0.48, 0.22, t, dita("resposta", d * 0.5), d - 0.7); },
  } };
}
