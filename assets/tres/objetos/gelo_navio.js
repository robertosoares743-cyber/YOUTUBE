// O gelo que virou sorvete no Rio em 1834: taça, veleiro genérico da época, lago congelado, porão em corte e o bloco na serragem. Nada aqui copia navio ou marca real.
import { prog, suave, chega, mola, misto, sorte, lim, solido, placa } from "../palco.js";

export function montar({ T, cena, cam, p, alto }) {
  const gelo = (op = 0.86) => new T.MeshPhysicalMaterial({ color: "#a9dcf7", roughness: 0.16, metalness: 0.05, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 2.2, transparent: op < 1, opacity: op, emissive: "#2b7fb0", emissiveIntensity: 0.22 });
  const mat = (cor, r = 0.6, m = 0) => new T.MeshStandardMaterial({ color: cor, roughness: r, metalness: m });
  const caixa = (a, b, c, m) => { const o = new T.Mesh(new T.BoxGeometry(a, b, c), m); o.castShadow = o.receiveShadow = true; return o; };
  const bloco = (l, m = gelo()) => { const o = new T.Mesh(solido(new T.Shape([[-l / 2, -l / 2], [l / 2, -l / 2], [l / 2, l / 2], [-l / 2, l / 2]].map((q) => new T.Vector2(...q))), l, l * 0.05), m); o.castShadow = true; return o; };
  const grupos = {}, usa = (...n) => Object.entries(grupos).forEach(([k, g]) => { g.visible = n.includes(k); if (g.visible) cena.add(g); });
  const guarda = {}, limpa = () => Object.values(guarda).forEach((s) => (s.material.opacity = 0));
  const etiqueta = (texto, x, y, z, alt, a = 1, fundo = "#0b5c8a") => { const s = (guarda[texto] ||= placa(texto, { altura: alt, fundo })); cena.add(s); s.material.opacity = lim(a); s.position.set(x, y, z); };
  const olhar = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const roda = (g, dist, alt, ax, ay, az) => olhar(ax + Math.sin(g) * dist, ay + alt, az + Math.cos(g) * dist, ax, ay, az);
  const longe = alto ? 1 : 0.74, M = new T.Matrix4(), q0 = new T.Quaternion(), pos = new T.Vector3(), tam = new T.Vector3();

  // taça com duas bolas: limão e baunilha
  const taca = (grupos.taca = new T.Group()), vidro = new T.MeshPhysicalMaterial({ color: "#e8f6ff", roughness: 0.04, transparent: true, opacity: 0.34, clearcoat: 1, side: T.DoubleSide, envMapIntensity: 3 });
  const curva = [[0, -1.42], [0.62, -1.42], [0.6, -1.34], [0.12, -1.24], [0.09, -0.85], [0.16, -0.68], [0.6, -0.5], [0.92, -0.08], [1.05, 0.34], [1.0, 0.34], [0.86, -0.04], [0.55, -0.42], [0, -0.56]].map((q) => new T.Vector2(...q));
  taca.add(new T.Mesh(new T.LatheGeometry(curva, 80), vidro));
  const aro = new T.Mesh(new T.TorusGeometry(1.03, 0.028, 16, 90), mat("#f2c04c", 0.25, 0.85)); aro.rotation.x = Math.PI / 2; aro.position.y = 0.34; taca.add(aro);
  const bola = (cor, x, y, z, r, n) => { const g = new T.SphereGeometry(r, 96, 72), a = g.attributes.position, v = new T.Vector3(); for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); const u = v.clone().normalize(), k = 1 + 0.022 * Math.sin(u.y * 26 + 3 * Math.sin(u.x * 6 + n)) + 0.018 * Math.sin(u.x * 17 + n) * Math.sin(u.z * 15) + (u.y < -0.35 ? 0.1 * Math.abs(Math.sin(Math.atan2(u.z, u.x) * 5 + n)) : 0); a.setXYZ(i, v.x * k, v.y * k, v.z * k); } g.computeVertexNormals();
    const o = new T.Mesh(g, new T.MeshPhysicalMaterial({ color: cor, roughness: 0.55, clearcoat: 0.35, clearcoatRoughness: 0.5, sheen: 0.4 })); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; taca.add(o); return o; };
  const bolas = [bola("#fff0b8", -0.42, 0.42, 0.12, 0.62, 1), bola("#c9e86a", 0.46, 0.4, 0.02, 0.6, 4), bola("#fff7dc", 0.02, 1.08, -0.02, 0.56, 7)];
  const casca = new T.Group(); [[0.42, 0.09, "#f2cf1f"], [0.38, 0.1, "#fffbe0"], [0.34, 0.11, "#f8e65a"]].forEach(([r, h, c]) => { const o = new T.Mesh(new T.CylinderGeometry(r, r, h, 60), mat(c, 0.35)); o.castShadow = true; casca.add(o); });   // rodela de limão na borda
  for (let i = 0; i < 4; i++) { const g = caixa(0.68, 0.115, 0.022, mat("#fffbe0", 0.5)); g.rotation.y = (i * Math.PI) / 4; casca.add(g); } casca.position.set(-0.8, 0.88, 0.62); casca.rotation.set(1.25, 0, 0.55); taca.add(casca);
  const mesa = new T.Mesh(new T.CylinderGeometry(2.3, 2.3, 0.12, 90), new T.MeshPhysicalMaterial({ color: "#5a2f18", roughness: 0.35, clearcoat: 0.6 })); mesa.position.y = -1.49; mesa.receiveShadow = true; taca.add(mesa);

  // mar com ondas de verdade (malha que se mexe) e o veleiro
  const mar = (grupos.mar = new T.Group()), agua = new T.Mesh(new T.PlaneGeometry(60, 60, 150, 150), new T.MeshPhysicalMaterial({ color: "#0f5f86", roughness: 0.42, metalness: 0.1, clearcoat: 0.35, envMapIntensity: 1.5, flatShading: true })); agua.rotation.x = -Math.PI / 2; agua.receiveShadow = true; mar.add(agua);
  const onda = (x, z, t) => 0.13 * Math.sin(x * 0.9 + t * 1.9) + 0.1 * Math.sin(z * 1.3 - t * 1.5 + x * 0.4) + 0.05 * Math.sin((x + z) * 2.3 + t * 2.7), mexe = (t) => { const a = agua.geometry.attributes.position; for (let i = 0; i < a.count; i++) a.setZ(i, onda(a.getX(i), -a.getY(i), t)); a.needsUpdate = true; };
  const navio = (grupos.navio = new T.Group()), casco = new T.Shape(); casco.moveTo(-2.3, 0.75); casco.lineTo(2.5, 0.8); casco.quadraticCurveTo(2.15, -0.35, 1.35, -0.55); casco.lineTo(-1.8, -0.55); casco.quadraticCurveTo(-2.25, -0.2, -2.3, 0.75);
  const madeira = new T.MeshPhysicalMaterial({ color: "#7b4422", roughness: 0.5, clearcoat: 0.3 }), clara = mat("#c98d4f", 0.6), pano = new T.MeshStandardMaterial({ color: "#f6ecd6", roughness: 0.85, side: T.DoubleSide });
  const lado = new T.Mesh(solido(casco, 0.95, 0.12), madeira); lado.castShadow = true; navio.add(lado); const friso = caixa(4.7, 0.09, 1.24, mat("#f2c04c", 0.4, 0.4)); friso.position.set(0.05, 0.62, 0); navio.add(friso);
  const pau = (x, y, z, r, h, rx = 0, rz = 0) => { const o = new T.Mesh(new T.CylinderGeometry(r * 0.75, r, h, 18), clara); o.position.set(x, y, z); o.rotation.set(rx, 0, rz); o.castShadow = true; navio.add(o); };
  const vela = (x, y, l, h) => { const g = new T.PlaneGeometry(l, h, 14, 10), a = g.attributes.position; for (let i = 0; i < a.count; i++) a.setZ(i, 0.34 * Math.cos((a.getX(i) / l) * Math.PI) * Math.cos((a.getY(i) / h) * 2.2)); g.computeVertexNormals(); const o = new T.Mesh(g, pano); o.rotation.y = Math.PI / 2; o.position.set(x, y, 0); o.castShadow = true; navio.add(o); };
  [[-1.25, 3.0], [0.15, 3.5], [1.4, 2.9]].forEach(([x, h]) => { pau(x, 0.7 + h / 2, 0, 0.065, h); [[0.3, 1.75, 0.95], [0.6, 1.4, 0.75], [0.85, 1.0, 0.55]].forEach(([f, l, a]) => { vela(x + 0.08, 0.75 + h * f, l, a); pau(x + 0.02, 0.75 + h * f + a / 2, 0, 0.03, l + 0.1, Math.PI / 2); }); }); pau(2.75, 1.05, 0, 0.05, 1.3, 0, -1.2);
  for (const [i, x] of [-1.7, -0.75, 0.75, 1.95].entries()) { const b = bloco(0.42); b.position.set(x, 1.02, i % 2 ? 0.22 : -0.18); b.rotation.y = i; navio.add(b); }
  const flutua = (t, x = 0) => { navio.position.set(x, 0.42 + onda(x, 0, t) * 0.8, 0); navio.rotation.set(0.05 * Math.sin(t * 1.4), 0, 0.045 * Math.sin(t * 1.7 + 0.6)); };

  // lago congelado, serra e a grade de blocos já cortados
  const lago = (grupos.lago = new T.Group()), piso = caixa(70, 0.7, 40, new T.MeshPhysicalMaterial({ color: "#d8f0fb", roughness: 0.24, clearcoat: 0.8, envMapIntensity: 1.5 })); piso.position.set(0, -0.36, -20.6); lago.add(piso); for (const s of [-1, 1]) { const l = caixa(30, 0.7, 40, piso.material); l.position.set(16.2 * s, -0.36, 19.4); lago.add(l); }
  const fundo = new T.Mesh(new T.PlaneGeometry(40, 40), new T.MeshPhysicalMaterial({ color: "#0b3f5c", roughness: 0.15, clearcoat: 1 })); fundo.rotation.x = -Math.PI / 2; fundo.position.y = -0.3; lago.add(fundo);
  const cortes = [...Array(6)].map((_, i) => { const b = bloco(1.05); b.userData.casa = [((i % 2) - 0.5) * 1.18, -0.4, 0.1 + Math.floor(i / 2) * 1.18]; lago.add(b); return b; });
  const dente = new T.Shape(); dente.moveTo(0, 0); for (let i = 0; i < 16; i++) { dente.lineTo(-0.13, i * 0.13 + 0.065); dente.lineTo(0, i * 0.13 + 0.13); } dente.lineTo(0.34, 2.08); dente.lineTo(0.26, 0); const serra = new T.Group(), lamina = new T.Mesh(solido(dente, 0.03, 0.005), mat("#cfd8e2", 0.25, 0.9)); lamina.castShadow = true; serra.add(lamina); const cabo = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 0.95, 20), clara); cabo.rotation.x = Math.PI / 2; cabo.position.set(0.18, 2.2, 0); serra.add(cabo); lago.add(serra);
  const NL = 90, lascas = new T.InstancedMesh(new T.IcosahedronGeometry(0.035, 0), gelo(1), NL); lascas.frustumCulled = false; lago.add(lascas);
  for (let i = 0; i < 16; i++) { const h = 1.1 + sorte(i) * 1.1, a = new T.Mesh(new T.ConeGeometry(0.5 + 0.2 * sorte(i + 9), h, 9), mat(i % 2 ? "#1f5a45" : "#2a6d55", 0.8)); a.position.set(-3.4 + i * 1.05, h / 2, -5.0 - 3 * sorte(i + 3)); a.castShadow = true; const n = new T.Mesh(new T.ConeGeometry(0.33, h * 0.5, 9), mat("#f4fbff", 0.7)); n.position.set(a.position.x, h * 0.8, a.position.z); lago.add(a, n); }

  // porão em corte: as pilhas de blocos sobem com o contador
  const porao = (grupos.porao = new T.Group()), pl = 5, pa = 6, pf = 4, NP = pl * pa * pf, pilha = new T.InstancedMesh(bloco(0.5).geometry, gelo(1), NP); pilha.castShadow = pilha.receiveShadow = true; pilha.frustumCulled = false; porao.add(pilha);
  const casa = caixa(3.6, 0.14, 2.9, madeira); casa.position.y = -0.36; const costa = caixa(3.6, 4.0, 0.14, madeira); costa.position.set(0, 1.6, -1.45); const e1 = caixa(0.14, 4.0, 2.9, madeira), e2 = e1.clone(); e1.position.set(-1.8, 1.6, 0); e2.position.set(1.8, 1.6, 0); porao.add(casa, costa, e1, e2);
  for (let i = 0; i < 7; i++) { const v = caixa(0.09, 4.0, 0.1, clara); v.position.set(-1.62 + i * 0.54, 1.6, -1.34); porao.add(v); }

  // o bloco que a serragem cobre
  const so = (grupos.so = new T.Group()), miolo = bloco(1.6, gelo(0.94)); so.add(miolo); const NS = 5200, serragem = new T.InstancedMesh(new T.BoxGeometry(0.085, 0.022, 0.05), new T.MeshStandardMaterial({ color: "#ffffff", roughness: 0.9 }), NS), cor = new T.Color(); serragem.castShadow = serragem.receiveShadow = true; serragem.frustumCulled = false; for (let i = 0; i < NS; i++) serragem.setColorAt(i, cor.setHSL(0.09 + 0.02 * sorte(i), 0.55 + 0.2 * sorte(i + 3), 0.5 + 0.22 * sorte(i + 8))); so.add(serragem);
  const alvo = [...Array(NS)].map((_, i) => { const a = sorte(i + 0.1), b = sorte(i + 0.3) - 0.5, c = sorte(i + 0.7) - 0.5, l = 1.66, f = Math.floor(a * 6.4), e = 0.02 + 0.07 * sorte(i + 0.9);
    if (f === 0) return [b * l, l / 2 + e, c * l]; if (f === 1) return [b * l, c * l, l / 2 + e]; if (f === 2) return [l / 2 + e, b * l, c * l]; if (f === 3) return [-l / 2 - e, b * l, c * l]; const g = sorte(i + 5) * 6.283, r = 0.95 + 1.35 * Math.pow(sorte(i + 6), 1.6); return [Math.cos(g) * r, -0.86 + Math.max(0, 0.42 * (1.5 - r)) * sorte(i + 7), Math.sin(g) * r]; });
  const solo = new T.Mesh(new T.CylinderGeometry(3.1, 3.1, 0.12, 90), madeira); solo.position.y = -0.94; solo.receiveShadow = true; so.add(solo);

  const solto = bloco(0.8);
  const vetaca = (g, d, a, y = 0.18) => roda(g, d * longe, a, 0, y, 0);
  return { planos: {
    // a taça girando de perto: o que ninguém espera antes da geladeira
    taca(t, d) { limpa(); usa("taca"); const x = chega(prog(t, 0, d)); taca.rotation.y = misto(-0.9, 0.55, x); taca.scale.setScalar(1); bolas.forEach((b, i) => b.scale.setScalar(0.86 + 0.14 * mola(prog(t, 0.04 * i, 0.5)))); vetaca(misto(-0.25, 0.2, x), misto(9.2, 7.9, x), misto(3.0, 1.35, x), 0.42); etiqueta("1834", 0, -0.42, 0, 0.46, prog(t, 0.12, 0.2) * (1 - prog(t, d * 0.72, d * 0.12)), "#8a4b00"); },
    // o veleiro corta as ondas com o gelo no convés
    navio(t, d) { limpa(); usa("mar", "navio"); mexe(t); const x = prog(t, 0, d); flutua(t, misto(-1.6, 1.3, x)); roda(misto(0.75, -0.35, suave(x)), misto(16.5, 14.2, x) * (alto ? 1 : 0.74), misto(4.0, 2.4, x), misto(-1.4, 1.35, x), 2.1, 0); etiqueta("gelo a bordo", misto(-1.45, 1.4, x), 5.0, 0, 0.62, prog(t, 0.5, 0.25)); },
    // a serra entra no lago e os blocos saem da água um a um
    corte(t, d) { limpa(); usa("lago"); const n = cortes.length; cortes.forEach((b, i) => { const [x, y, z] = b.userData.casa, s = mola(prog(t, 0.45 + ((n - 1 - i) * (d - 1.3)) / n, 0.75)); b.position.set(x, y + 1.25 * s * (0.55 + 0.45 * ((i * 7) % 3) / 2), z); b.rotation.set(0.12 * s * (sorte(i) - 0.5), 0.5 * s * (sorte(i + 4) - 0.5), 0.12 * s * (sorte(i + 8) - 0.5)); });
      const v = Math.sin(t * 9.5), z = misto(2.9, 0.1, prog(t, 0, d * 0.95)); serra.position.set(1.42, -1.0 + 0.42 * v, z); serra.rotation.set(0, Math.PI / 2, 0.1); for (let i = 0; i < NL; i++) { const y = (t * 1.6 + sorte(i)) % 1, a = sorte(i + 2) * 6.283; pos.set(1.42 + Math.cos(a) * y * 0.75, 0.02 + 1.5 * y - 2.0 * y * y, z + Math.sin(a) * y * 0.75); tam.setScalar(1.3 * (1 - y) + 0.01); M.compose(pos, q0, tam); lascas.setMatrixAt(i, M); } lascas.instanceMatrix.needsUpdate = true;
      const x = prog(t, 0, d); roda(misto(-1.05, -0.5, x), misto(11.4, 9.8, x) * (alto ? 1 : 0.74), misto(5.4, 3.9, x), 0.35, 0.7, 1.0); },
    // o porão enche de baixo para cima até 217 toneladas
    porao(t, d) { limpa(); usa("porao"); const x = prog(t, 0.1, d - 1.1); for (let i = 0; i < NP; i++) { const c = i % pl, f = Math.floor(i / pl) % pf, a = Math.floor(i / (pl * pf)), y = chega(lim(x * (pa + 1.2) - a - 0.8 * sorte(i))); pos.set((c - 2) * 0.62, a * 0.57 + 4.2 * (1 - y), (f - 1.5) * 0.62); tam.setScalar(y > 0 ? 1 : 0.0001); M.compose(pos, q0, tam); pilha.setMatrixAt(i, M); } pilha.instanceMatrix.needsUpdate = true;
      const g = prog(t, 0, d); roda(misto(-0.5, 0.42, g), misto(12.4, 11.0, g) * (alto ? 1 : 0.8), misto(3.4, 1.7, g), 0, 2.05, 0); const u = Math.round(31 * suave(x)) * 7; etiqueta(`${u} toneladas`, 0, 4.15, 0.4, 0.66); },
    // a serragem cai e fecha o bloco: o calor fica do lado de fora
    serragem(t, d) { limpa(); usa("so"); const x = prog(t, 0, d * 0.82); for (let i = 0; i < NS; i++) { const [a, b, c] = alvo[i], y = chega(lim(x * 3.1 - 2.1 * sorte(i + 11))); pos.set(a * (1 + 0.25 * (1 - y)), b + 3.6 * (1 - y), c * (1 + 0.25 * (1 - y))); q0.setFromEuler(new T.Euler(sorte(i) * 6 + 5 * (1 - y), sorte(i + 1) * 6, sorte(i + 2) * 6)); tam.setScalar(y > 0 ? 1.15 : 0.0001); M.compose(pos, q0, tam); serragem.setMatrixAt(i, M); } q0.identity(); serragem.instanceMatrix.needsUpdate = true;
      const g = prog(t, 0, d); roda(misto(-0.2, 0.85, g), misto(7.4, 6.4, g) * longe, misto(2.6, 1.7, g), 0, 0.05, 0); etiqueta("serragem", 0, 1.42, 0, 0.4, prog(t, 0.7, 0.25), "#8a4b00"); },
    // o último bloco cai na taça e vira sorvete: emenda com o primeiro plano
    volta(t, d) { limpa(); usa("taca"); cena.add(solto); const q = prog(t, 0, 0.55), v = q >= 1; solto.visible = !v; solto.position.set(0, misto(2.7, 0.35, q * q), 0); solto.rotation.set(1.4 * q, 2.2 * q, 0.5); taca.scale.setScalar(1); bolas.forEach((b, i) => b.scale.setScalar(Math.max(0.001, mola(prog(t, 0.5 + 0.12 * i, 0.55))))); casca.visible = t > 0.85; const x = suave(prog(t, 0, d)); taca.rotation.y = misto(-2.3, -0.95, x); vetaca(misto(0.35, -0.24, x), misto(7.0, 9.1, x), misto(1.2, 2.9, x), 0.42); etiqueta("1834", 0, -0.42, 0, 0.46, prog(t, 0.6, 0.25) * (1 - prog(t, d * 0.72, d * 0.12)), "#8a4b00"); },
  } };
}
