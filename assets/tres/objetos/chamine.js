// Cabana abandonada na mata com a chaminé de pedra: por fora, em corte, por dentro e na demolição. Sem corpo nem encenação: só o lugar e o caminho.
import { prog, suave, chega, mola, misto, sorte, lim, placa } from "../palco.js";

export function montar({ T, cena, cam, alto }) {
  const mat = (cor, r = 0.8, m = 0, mais = {}) => new T.MeshStandardMaterial({ color: cor, roughness: r, metalness: m, ...mais });
  const olho = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const roda = (g, dist, alt, ax, ay, az) => olho(ax + Math.sin(g) * dist, ay + alt, az + Math.cos(g) * dist, ax, ay, az);
  const longe = alto ? 1 : 0.74, CX = 2.5, H = 4.5, L = 0.56, v3 = new T.Vector3(), M = new T.Matrix4(), Q = new T.Quaternion(), E3 = new T.Euler(), tam = new T.Vector3();
  const malha = (geo, m, x, y, z, pai, rx = 0, ry = 0, rz = 0) => { const o = new T.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; pai.add(o); return o; };
  const guarda = {}, limpa = () => Object.values(guarda).forEach((s) => (s.material.opacity = 0));
  const etiqueta = (texto, x, y, z, alt, a = 1, fundo = "#4a2f9e") => { const s = (guarda[texto] ||= placa(texto, { altura: alt, fundo })); cena.add(s); s.material.opacity = lim(a); s.position.set(x, y, z); };
  const naTela = (texto, px, py, dist, alt, a, fundo) => { cam.updateMatrixWorld(); v3.set(px, py, -dist).applyMatrix4(cam.matrixWorld); etiqueta(texto, v3.x, v3.y, v3.z, alt, a, fundo); };
  const madeira = ["#7a5230", "#6b4728", "#875c37", "#5f3f24"].map((c) => mat(c, 0.88)), telha = mat("#4a3b46", 0.9), folha = ["#1f4a35", "#28573d", "#183d2c", "#306445"].map((c) => mat(c, 0.95, 0, { flatShading: true }));

  // mata em volta
  const fora = new T.Group(); cena.add(fora);
  const chao = malha(new T.CircleGeometry(40, 60), mat("#3b4a35", 1), 0, 0, 0, fora, -Math.PI / 2); chao.castShadow = false;
  const pinheiro = (x, z, h, i, pai) => { const g = new T.Group(); g.position.set(x, 0, z); malha(new T.CylinderGeometry(0.07 * h, 0.1 * h, h * 0.4, 8), madeira[3], 0, h * 0.2, 0, g); for (let k = 0; k < 4; k++) malha(new T.ConeGeometry(h * (0.3 - 0.055 * k), h * 0.36, 9), folha[(i + k) % 4], 0, h * (0.36 + 0.2 * k), 0, g, 0, k + i); pai.add(g); return g; };
  for (let i = 0; i < 64; i++) { const a = sorte(i) * 6.283, r = 5.2 + 12 * sorte(i + 70), x = Math.cos(a) * r, z = Math.sin(a) * r; if (z > 2.5 && Math.abs(x - 1) < 6) continue; pinheiro(x, z, 2.6 + 2.4 * sorte(i + 30), i, fora); }
  for (let i = 0; i < 9; i++) malha(new T.ConeGeometry(7 + 3 * sorte(i), 7 + 5 * sorte(i + 4), 6), mat("#2b2547", 1, 0, { flatShading: true }), -26 + i * 6.5, 2, -24 - 4 * sorte(i + 8), fora).castShadow = false;
  for (let i = 0; i < 40; i++) malha(new T.DodecahedronGeometry(0.07 + 0.12 * sorte(i), 0), mat("#6d6a72", 1), (sorte(i + 3) - 0.5) * 9, 0.04, 1.8 + 3.5 * sorte(i + 9), fora);

  // cabana de troncos; cada peça guarda como cai na demolição
  const cabana = new T.Group(), soltas = []; cena.add(cabana);
  const peca = (o, ordem) => { o.userData.casa = { p: o.position.clone(), r: o.rotation.clone(), i: soltas.length, ordem }; soltas.push(o); return o; };
  const tronco = (comp, x, y, z, vira, i) => peca(malha(new T.CylinderGeometry(0.105, 0.105, comp, 12), madeira[i % 4], x, y, z, cabana, vira ? Math.PI / 2 : 0, 0, vira ? 0 : Math.PI / 2), 1 - y / 3);
  for (let k = 0; k < 10; k++) { const y = 0.11 + k * 0.2, j = k > 1 && k < 8;
    tronco(4.3, 0, y, -1.4, false, k);
    if (k < 7) { tronco(1.15, -1.5, y, 1.4, false, k + 1); if (j) { tronco(0.75, 0.28, y, 1.4, false, k + 2); tronco(0.4, 1.9, y, 1.4, false, k); } else tronco(2.1, 1.05, y, 1.4, false, k + 2); } else tronco(4.3, 0, y, 1.4, false, k + 1);
    tronco(3.1, -2.0, y, 0, true, k + 3); tronco(3.1, 1.98, y, 0, true, k + 2); }
  for (const s of [-1, 1]) for (let k = 0; k < 5; k++) tronco(2.5 - k * 0.54, s * 2.0, 2.11 + k * 0.2, 0, true, k);
  for (const s of [-1, 1]) for (let k = 0; k < 6; k++) { const o = peca(malha(new T.BoxGeometry(0.76, 0.07, 2.05), telha, -1.97 + k * 0.79, 2.58, s * 0.86, cabana, s * 0.6), 0.1 + 0.03 * k); o.userData.casa.teto = true; }
  const escuro = mat("#08070c", 1), porta = peca(malha(new T.BoxGeometry(0.82, 1.38, 0.07), mat("#4b3320", 0.9), -0.5, 0.7, 1.36, cabana), 0.5); peca(malha(new T.BoxGeometry(0.98, 1.16, 0.05), escuro, 1.18, 1.0, 1.32, cabana), 0.5);
  for (const e of [-0.3, 0.3]) peca(malha(new T.BoxGeometry(1.15, 0.14, 0.05), madeira[2], 1.18, 1.0 + e, 1.48, cabana, 0, 0, e * 0.5), 0.45);

  // chaminé de pedra, oca: a frente sai para mostrar o vão
  const torre = new T.Group(); torre.position.x = CX; cena.add(torre);
  const tons = ["#8f8a86", "#77716f", "#a39c94", "#686468", "#958a7d"].map((c) => new T.Color(c));
  const parede = (lado, n) => { const filas = Math.round(H / 0.2), m = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1, 1, 1, 1), mat("#ffffff", 0.95, 0, { flatShading: true }), filas * n); let c = 0; const la = L / 2 + 0.13;
    for (let f = 0; f < filas; f++) for (let k = 0; k < n; k++) { const w = (L + 0.5) / n, u = -(L + 0.5) / 2 + w * (k + 0.5) + (f % 2 ? 0.05 : -0.05), s = f * 31 + k * 7 + lado * 13, y = 0.1 + f * 0.2; E3.set(0.07 * (sorte(s) - 0.5), 0.1 * (sorte(s + 1) - 0.5), 0.07 * (sorte(s + 2) - 0.5)); Q.setFromEuler(E3);
      const fundo = 0.22 + 0.09 * sorte(s + 3); if (lado < 2) { v3.set(u, y, (lado ? -1 : 1) * la); tam.set(w * 0.95, 0.19, fundo); } else { v3.set((lado === 2 ? 1 : -1) * la, y, u); tam.set(fundo, 0.19, w * 0.95); } M.compose(v3, Q, tam); m.setMatrixAt(c, M); m.setColorAt(c++, tons[Math.floor(sorte(s + 5) * 5)]); }
    m.castShadow = m.receiveShadow = true; torre.add(m); return m; };
  const frente = parede(0, 4); parede(1, 4); parede(2, 4); parede(3, 4);
  const fuligem = mat("#2a2230", 1, 0, { side: T.DoubleSide }), forro = new T.Group(); torre.add(forro);
  malha(new T.PlaneGeometry(L, H), fuligem, 0, H / 2, -L / 2, forro); for (const s of [-1, 1]) malha(new T.PlaneGeometry(L, H), fuligem, s * L / 2, H / 2, 0, forro, 0, -s * Math.PI / 2); const forroF = malha(new T.PlaneGeometry(L, H), fuligem, 0, H / 2, L / 2, forro, 0, Math.PI);
  const fundoP = malha(new T.PlaneGeometry(L, L), escuro, 0, 0.02, 0, torre, -Math.PI / 2), capa = new T.Group(); torre.add(capa);
  for (const [x, z, w, d] of [[0, L / 2 + 0.16, L + 0.72, 0.34], [0, -L / 2 - 0.16, L + 0.72, 0.34], [L / 2 + 0.16, 0, 0.34, L], [-L / 2 - 0.16, 0, 0.34, L]]) malha(new T.BoxGeometry(w, 0.15, d), mat("#a9a29a", 0.9), x, H + 0.06, z, capa);
  const capaF = capa.children[0];
  // o fogão de ferro encaixado na lareira, que fecha o caminho embaixo
  const fogao = new T.Group(); fogao.position.set(0, 0, 0.02); torre.add(fogao); const ferro = mat("#3d4048", 0.45, 0.75);
  malha(new T.BoxGeometry(L * 0.98, 0.62, L * 0.9), ferro, 0, 0.36, 0, fogao); malha(new T.BoxGeometry(L * 0.7, 0.34, 0.03), mat("#120b08", 0.3, 0.2), 0, 0.38, L * 0.46, fogao); malha(new T.BoxGeometry(L * 1.0, 0.06, L * 0.95), ferro, 0, 0.7, 0, fogao); for (let i = 0; i < 4; i++) malha(new T.CylinderGeometry(0.012, 0.012, 0.3, 8), ferro, -0.13 + i * 0.087, 0.38, L * 0.48, fogao);
  const luzV = new T.PointLight("#ffcf8a", 0, 5, 1.3), luzF = new T.PointLight("#ff6a3a", 0, 3, 1.4); torre.add(luzV, luzF); luzF.position.set(0, 1.0, 0.25);
  const lua = new T.PointLight("#b8c4ff", 0, 26, 1.1); lua.position.set(-3, 7, 6); cena.add(lua);
  const pontos = [...Array(11)].map((_, i) => { const o = malha(new T.SphereGeometry(0.06, 16, 12), mat("#ffd23f", 0.4, 0, { emissive: "#ffb300", emissiveIntensity: 1.3 }), 0, H + 0.7 - i * 0.4, 0.05, torre); o.castShadow = false; return o; });
  const trava = new T.Group(); torre.add(trava); const verm = mat("#ff3b30", 0.4, 0, { emissive: "#ff2a1a", emissiveIntensity: 1.1 }); for (const g of [-1, 1]) malha(new T.BoxGeometry(0.07, 0.44, 0.05), verm, 0, 0, 0, trava, 0, 0, g * 0.785).castShadow = false;
  const anel = malha(new T.TorusGeometry(0.72, 0.045, 14, 60), mat("#ffd23f", 0.4, 0, { emissive: "#ffb300", emissiveIntensity: 1.2 }), 0, H + 0.16, 0, torre, Math.PI / 2); anel.castShadow = false;

  // por dentro: a lareira e o móvel que tampa
  const sala = new T.Group(); cena.add(sala);
  for (let k = 0; k < 17; k++) malha(new T.CylinderGeometry(0.13, 0.13, 9, 12), madeira[k % 4], 0, 0.12 + k * 0.25, -0.35, sala, 0, 0, Math.PI / 2);
  for (let k = 0; k < 16; k++) malha(new T.BoxGeometry(0.55, 0.06, 7), madeira[(k * 3) % 4], -4.3 + k * 0.57, -0.03, 2.6, sala);
  for (let i = 0; i < 90; i++) { const c = i % 9, f = Math.floor(i / 9), x = -1.06 + c * 0.265, y = 0.13 + f * 0.27; if (Math.abs(x) < 0.52 && y < 1.15) continue; if (y > 1.7 && Math.abs(x) > 0.75) continue; malha(new T.BoxGeometry(0.255, 0.255, 0.5 + 0.08 * sorte(i)), mat(["#8f8a86", "#77716f", "#a39c94", "#6d686c"][Math.floor(sorte(i + 2) * 4)], 0.95), x, y, 0.02, sala, 0.04 * (sorte(i) - 0.5), 0.05 * (sorte(i + 1) - 0.5), 0.04 * (sorte(i + 6) - 0.5)); }
  for (let k = 0; k < 8; k++) for (const x of [-0.4, -0.13, 0.13, 0.4]) malha(new T.BoxGeometry(0.255, 0.255, 0.46), mat(["#8f8a86", "#77716f", "#a39c94"][(k + Math.round(x * 9) + 9) % 3], 0.95), x, 2.7 + k * 0.265, 0, sala);
  malha(new T.BoxGeometry(2.5, 0.14, 0.7), madeira[2], 0, 1.62, 0.12, sala); malha(new T.BoxGeometry(1.06, 1.2, 0.1), escuro, 0, 0.55, -0.1, sala); malha(new T.BoxGeometry(0.9, 0.06, 0.4), ferro, 0, 0.12, 0.1, sala);
  const movel = new T.Group(); sala.add(movel); const nogal = mat("#8a4f2a", 0.5), claro = mat("#a8683a", 0.5);
  malha(new T.BoxGeometry(2.0, 2.5, 0.62), nogal, 0, 1.36, 0, movel); malha(new T.BoxGeometry(2.2, 0.12, 0.74), claro, 0, 2.66, 0, movel); malha(new T.BoxGeometry(2.1, 0.14, 0.7), claro, 0, 0.1, 0, movel);
  for (const s of [-1, 1]) { malha(new T.BoxGeometry(0.9, 1.6, 0.05), claro, s * 0.48, 1.68, 0.32, movel); malha(new T.BoxGeometry(0.64, 1.3, 0.04), nogal, s * 0.48, 1.68, 0.35, movel); malha(new T.SphereGeometry(0.045, 14, 10), mat("#d8b45a", 0.3, 0.9), s * 0.1, 1.6, 0.39, movel); malha(new T.BoxGeometry(0.9, 0.46, 0.05), claro, s * 0.48, 0.5, 0.32, movel); malha(new T.SphereGeometry(0.045, 14, 10), mat("#d8b45a", 0.3, 0.9), s * 0.48, 0.5, 0.39, movel); }
  const lamp = new T.PointLight("#ffd6a0", 0, 12, 1.2); lamp.position.set(-1.6, 3.2, 3.2); sala.add(lamp);

  // mapa: as duas casas e o caminho na mata
  const mapa = new T.Group(); cena.add(mapa); const gramado = malha(new T.CylinderGeometry(4.6, 4.6, 0.3, 80), mat("#3f5f3d", 1), 0, -0.15, 0, mapa); gramado.castShadow = false;
  const casinha = (x, z, cor, acesa, ch) => { const g = new T.Group(); g.position.set(x, 0, z); malha(new T.BoxGeometry(1.1, 0.62, 0.8), mat(cor, 0.8), 0, 0.31, 0, g); const t = new T.Shape(); t.moveTo(-0.56, 0); t.lineTo(0.56, 0); t.lineTo(0, 0.48); t.closePath(); const q = new T.ExtrudeGeometry(t, { depth: 1.3, bevelEnabled: false }); malha(q, telha, -0.65, 0.6, 0, g, 0, Math.PI / 2); for (const s of [-0.28, 0.28]) malha(new T.BoxGeometry(0.24, 0.24, 0.03), acesa ? mat("#ffd98a", 0.5, 0, { emissive: "#ffb648", emissiveIntensity: 1.6 }) : escuro, s, 0.34, 0.41, g); if (ch) malha(new T.BoxGeometry(0.24, 1.35, 0.24), mat("#a39c94", 0.95), 0.66, 0.66, 0, g); mapa.add(g); return g; };
  const casaA = casinha(-0.95, 2.35, "#e9e2d2", true), casaB = casinha(0.75, -2.3, "#6b4728", false, true); casaA.rotation.y = 0.25; casaB.rotation.y = -0.2;
  for (let i = 0; i < 90; i++) { const a = sorte(i + 11) * 6.283, r = 4.3 * Math.sqrt(sorte(i + 51)), x = Math.cos(a) * r, z = Math.sin(a) * r, cx = -0.95 + 1.7 * (2.35 - z) / 4.65; if (Math.abs(x - cx) < 0.55 || Math.hypot(x + 0.95, z - 2.35) < 1.15 || Math.hypot(x - 0.75, z + 2.3) < 1.15) continue; pinheiro(x, z, 0.75 + 0.5 * sorte(i), i, mapa); }
  const trilha = [...Array(15)].map((_, i) => { const o = malha(new T.CylinderGeometry(0.085, 0.085, 0.05, 20), mat("#ffd23f", 0.4, 0, { emissive: "#ffb300", emissiveIntensity: 1.2 }), misto(-0.75, 0.6, i / 14) + 0.25 * Math.sin((i / 14) * 3.14), 0.04, misto(1.7, -1.65, i / 14), mapa); return o; });

  const po = new T.InstancedMesh(new T.IcosahedronGeometry(0.22, 1), new T.MeshStandardMaterial({ color: "#b7a88f", roughness: 1, transparent: true, opacity: 0.16, depthWrite: false }), 70); po.frustumCulled = false; cena.add(po);
  const base = (q) => { limpa(); fora.visible = cabana.visible = torre.visible = q === "fora"; sala.visible = q === "sala"; mapa.visible = q === "mapa"; po.visible = false; frente.visible = forroF.visible = capaF.visible = true; pontos.forEach((o) => (o.visible = false)); trava.visible = anel.visible = false; luzV.intensity = luzF.intensity = 0; lamp.intensity = 0; lua.intensity = q === "fora" ? 30 : 0; soltas.forEach((o) => { o.visible = true; o.position.copy(o.userData.casa.p); o.rotation.copy(o.userData.casa.r); }); };
  const corte = () => { frente.visible = forroF.visible = capaF.visible = false; };
  const mergulha = (x) => { const s = suave(x), g = misto(-0.5, 0.1, s); // do alto da mata até a boca da chaminé
    const ax = misto(1.0, CX, chega(x)), ay = misto(2.1, 2.6, s), dist = misto(11.5, 1.1, s) * longe, a = misto(3.2, 4.9, Math.sin(Math.min(1, x * 1.15) * 1.57)); olho(ax + Math.sin(g) * dist, misto(ay + a, H + 2.5, s), Math.cos(g) * dist, ax, misto(ay, H - 1.2, s), 0); };
  return { planos: {
    // a câmera sai da cabana e sobe até olhar para dentro da chaminé
    boca(t, d) { base("fora"); const x = prog(t, 0, d * 0.92); mergulha(x); anel.visible = true; anel.scale.setScalar(1 + 0.07 * Math.sin(t * 7)); naTela("?", 0, misto(-0.28, -0.1, x), 4, 0.8 * (0.6 + 0.4 * mola(prog(t, d * 0.66, 0.5))), prog(t, d * 0.66, 0.15), "#b3261e"); },
    // em corte: a câmera desce pelo vão escuro
    corte(t, d) { base("fora"); corte(); const x = prog(t, 0, d), y = misto(H + 0.5, 1.5, suave(x)); luzV.position.set(0, y - 0.3, 0.5); luzV.intensity = 7; roda(misto(-0.3, 0.28, x), 4.6 * longe, misto(1.5, 0.3, x), CX, y, 0); etiqueta("?", CX, y - 0.55, 0.3, 0.62 * (0.7 + 0.3 * mola(prog(t, d * 0.35, 0.5))), prog(t, d * 0.35, 0.15), "#b3261e"); },
    // o mapa: da casa até a cabana
    perto(t, d) { base("mapa"); const x = prog(t, 0, d); roda(misto(-0.55, 0.3, x), misto(10.6, 8.8, suave(x)) * longe, misto(8.4, 7.2, x), -0.05, 0.1, 0.1); const n = prog(t, 0.15, d * 0.55) * 15; trilha.forEach((o, i) => { const s = mola(lim(n - i)); o.visible = s > 0; o.scale.set(Math.max(0.01, s), 1, Math.max(0.01, s)); }); casaB.scale.setScalar(1 + 0.16 * Math.sin(prog(t, d * 0.6, 0.5) * Math.PI)); etiqueta("casa", -0.95, 1.6, 2.35, 0.5, prog(t, 0.1, 0.2)); etiqueta("cabana", 0.75, 1.95, -2.3, 0.5, prog(t, d * 0.45, 0.2), "#7a3b12"); naTela("menos de 2 km", 0.14, 0.12, 4, 0.19, prog(t, d * 0.62, 0.25), "#b3261e"); },
    // por dentro: o armário na frente da lareira
    movel(t, d) { base("sala"); const x = prog(t, 0, d), e = suave(prog(t, 0.25, d * 0.5)); lamp.intensity = 42; movel.position.set(misto(-3.4, 0, e), 0.02 * Math.abs(Math.sin(t * 16)) * (e < 1 ? 1 : 0), 0.85); roda(misto(0.42, -0.2, x), misto(8.6, 7.4, x) * longe, misto(1.2, 0.5, x), 0, 1.75, 0.3); etiqueta("lareira", 0, 3.3, 0.9, 0.46, prog(t, 0.08, 0.15) * (1 - prog(t, d * 0.42, 0.2))); etiqueta("tampada", 0, 3.3, 1.3, 0.5, prog(t, d * 0.58, 0.2), "#b3261e"); },
    // a demolição: as paredes caem e a chaminé fica em pé
    demole(t, d) { base("fora"); const x = prog(t, 0, d); soltas.forEach((o) => { const c = o.userData.casa, a = Math.max(0, t - 0.2 - c.ordem * 0.9 - 0.25 * sorte(c.i)), s = sorte(c.i + 40) - 0.5, piso = 0.12 + 0.3 * sorte(c.i + 9); const y = c.p.y + 0.5 * a - 4.9 * a * a, q = Math.min(a, 0.9); o.position.set(c.p.x + s * 1.6 * q - 0.5 * q, Math.max(piso, y), c.p.z + (sorte(c.i + 20) - 0.35) * 2.4 * q); o.rotation.set(c.r.x + s * 2.2 * q, c.r.y + (sorte(c.i + 3) - 0.5) * 2 * q, c.r.z + s * 1.1 * q); });
      po.visible = true; for (let i = 0; i < 70; i++) { const a = prog(t, 0.45 + 0.8 * sorte(i), 1.9); v3.set((sorte(i + 1) - 0.5) * 4.6 * (1 + 0.5 * a), 0.3 + a * (0.5 + 1.5 * sorte(i + 2)), (sorte(i + 3) - 0.4) * 3.4 * (1 + 0.4 * a)); tam.setScalar(a <= 0 ? 0.001 : (1 + 3.4 * a) * Math.sin(Math.PI * Math.min(0.98, a))); Q.identity(); M.compose(v3, Q, tam); po.setMatrixAt(i, M); } po.instanceMatrix.needsUpdate = true;
      roda(misto(-0.45, 0.22, x), misto(12.6, 11.4, x) * longe, misto(2.4, 1.6, x), 1.0, 2.1, 0); naTela("2015", -0.12, 0.98, 4, 0.34, prog(t, 0.1, 0.2)); },
    // o caminho provável: desce pelo vão e para no fogão de ferro
    preso(t, d) { base("fora"); corte(); cabana.visible = true; const x = prog(t, 0, d), n = prog(t, 0.2, d * 0.5) * 11; pontos.forEach((o, i) => { const s = mola(lim(n - i)); o.visible = s > 0; o.scale.setScalar(Math.max(0.01, s)); }); const tr = mola(prog(t, d * 0.56, 0.45)); trava.visible = tr > 0; trava.position.set(0, 0.95, 0.34); trava.scale.setScalar(Math.max(0.01, tr * 1.15)); luzF.intensity = 3.5 * tr; luzV.position.set(0, misto(3.6, 1.6, x), 0.6); luzV.intensity = 7; roda(misto(0.42, -0.12, x), misto(8.6, 7.0, suave(x)) * longe, misto(0.9, 0.5, x), CX - 0.1, misto(2.7, 1.35, suave(prog(t, 0, d * 0.6))), 0); naTela("fogão de ferro", 0, 0.98, 4, 0.27, prog(t, d * 0.6, 0.2), "#b3261e"); },
    // de dentro para fora: emenda com o primeiro plano
    volta(t, d) { base("fora"); mergulha(1 - prog(t, 0, d)); anel.visible = true; anel.scale.setScalar(1 + 0.07 * Math.sin(t * 7)); naTela("7 anos", 0, -0.05, 4, 0.62, prog(t, 0.1, 0.15) * (1 - prog(t, d * 0.55, 0.3)), "#b3261e"); },
  } };
}
