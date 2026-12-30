// Montanha de jogos lançados: caixas com capas desenhadas aqui (formas e cores, sem marca nem jogo real) e uma caixa dourada, a do jogo novo.
import { prog, suave, chega, mola, misto, sorte, lim, solido, placa } from "../palco.js";

const N = 1500, V = 6;   // caixas na montanha e capas diferentes

export function montar({ T, cena, cam, p, alto }) {
  const mat = (cor, r = 0.5, m = 0) => new T.MeshStandardMaterial({ color: cor, roughness: r, metalness: m });
  const capa = (n, ouro) => { const c = document.createElement("canvas"); c.width = 256; c.height = 344; const x = c.getContext("2d"), h = [205, 340, 145, 268, 24, 180][n % 6], g = x.createLinearGradient(0, 0, 60, 344);
    g.addColorStop(0, ouro ? "#fff0a8" : `hsl(${h} 82% 62%)`); g.addColorStop(1, ouro ? "#ff9d00" : `hsl(${(h + 45) % 360} 78% 26%)`); x.fillStyle = g; x.fillRect(0, 0, 256, 344); x.fillStyle = "rgba(255,255,255,.85)";
    if (ouro) { x.fillStyle = "#7a3f00"; x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 40 : 96; x.lineTo(128 + Math.cos(a) * r, 160 + Math.sin(a) * r); } x.fill(); }
    else if (n % 3 === 0) { x.beginPath(); x.arc(170, 96, 44, 0, 7); x.fill(); x.fillStyle = "rgba(0,0,0,.45)"; x.beginPath(); x.moveTo(0, 300); x.lineTo(80, 150); x.lineTo(140, 240); x.lineTo(190, 180); x.lineTo(256, 290); x.lineTo(256, 344); x.lineTo(0, 344); x.fill(); }
    else if (n % 3 === 1) { x.beginPath(); x.moveTo(128, 50); x.lineTo(196, 230); x.lineTo(60, 230); x.fill(); x.fillStyle = "rgba(0,0,0,.4)"; x.beginPath(); x.arc(128, 178, 30, 0, 7); x.fill(); }
    else { x.lineWidth = 20; x.strokeStyle = "rgba(255,255,255,.85)"; for (const r of [34, 74]) { x.beginPath(); x.arc(128, 150, r, 0, 7); x.stroke(); } }
    x.fillStyle = "rgba(255,255,255,.92)"; x.fillRect(38, 268, 180, 18); x.fillStyle = "rgba(255,255,255,.55)"; x.fillRect(66, 298, 124, 11); const m = new T.CanvasTexture(c); m.colorSpace = T.SRGBColorSpace; m.anisotropy = 8; return m; };
  const L = 0.74, A = 1.0, E = 0.11, geo = new T.BoxGeometry(L, A, E);
  const pele = (n, ouro) => { const f = new T.MeshPhysicalMaterial({ map: capa(n, ouro), roughness: ouro ? 0.75 : 0.34, clearcoat: ouro ? 0 : 0.7, envMapIntensity: ouro ? 0.5 : 1, emissive: ouro ? "#ff9d00" : "#000000", emissiveIntensity: ouro ? 0.38 : 0 }), l = ouro ? mat("#ffb52e", 0.3, 0.5) : mat(`hsl(${[205, 340, 145, 268, 24, 180][n % 6]}, 45%, 38%)`, 0.45); return [l, l, l, l, f, f]; };
  const lotes = [...Array(V)].map((_, n) => { const m = new T.InstancedMesh(geo, pele(n), Math.ceil(N / V)); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m; });
  const ouro = new T.Mesh(geo, pele(0, true)); ouro.castShadow = true; const brilho = new T.PointLight("#ffb52e", 0, 5, 1.6);
  const chao = new T.Mesh(new T.PlaneGeometry(90, 90), new T.ShadowMaterial({ opacity: 0.45 })); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true;
  const M = new T.Matrix4(), q0 = new T.Quaternion(), eu = new T.Euler(), pos = new T.Vector3(), tam = new T.Vector3();
  const poe = (i, x, y, z, a, b, c, s = 1) => { q0.setFromEuler(eu.set(a, b, c)); pos.set(x, y, z); tam.setScalar(s); M.compose(pos, q0, tam); lotes[i % V].setMatrixAt(Math.floor(i / V), M); };
  const pronto = () => lotes.forEach((m) => { m.instanceMatrix.needsUpdate = true; });
  const RAIO = 4.3, ALTO = 4.0, casa = [...Array(N)].map((_, i) => { const r = RAIO * Math.sqrt(sorte(i + 0.2)), g = sorte(i + 0.6) * 6.283, topo = ALTO * Math.pow(1 - r / RAIO, 1.15), y = Math.max(0.06, topo - 0.75 * sorte(i + 0.9) * Math.min(1, topo)); return { x: Math.cos(g) * r, y, z: Math.sin(g) * r, a: -Math.PI / 2 + 0.75 * (sorte(i + 3) - 0.5) + 0.35 * Math.sin(g), b: 0.7 * (sorte(i + 5) - 0.5) - 0.35 * Math.cos(g), c: sorte(i + 7) * 6.283, o: y / ALTO }; });
  // a montanha: "x" vai de 0 (vazia) a 1 (cheia), de baixo para cima; "chove" são as últimas caixas, que caem sem parar
  const monte = (x, t, chove = 0, base = 0) => { for (let i = 0; i < N; i++) { const k = casa[i]; if (i < chove) { const y = (t * 0.55 + sorte(i + 21)) % 1, q = 9.5 * (1 - y); poe(i, k.x * 0.8, k.y + q, k.z * 0.8, k.a + q * 0.9, k.b + q * 0.7, k.c + q, 1); continue; }
      const f = x >= 1 || k.o < base ? 1 : chega(lim(x * 3.2 - 1.5 * k.o - 0.7 * sorte(i + 31))); poe(i, k.x, k.y + 7 * (1 - f), k.z, k.a + 5 * (1 - f), k.b + 3 * (1 - f), k.c, f > 0 ? 1 : 0.0001); } pronto(); };
  const guarda = {}, limpa = () => { Object.values(guarda).forEach((s) => (s.material.opacity = 0)); [relogios, esteira, maquina].forEach((g) => (g.visible = false)); lotes.forEach((m) => { m.visible = true; cena.add(m); }); ouro.visible = false; brilho.intensity = 0; cena.add(ouro, brilho, chao); };
  const etiqueta = (texto, x, y, z, alt, a = 1, fundo = "#0b5c8a") => { const s = (guarda[texto] ||= placa(texto, { altura: alt, fundo })); cena.add(s); s.material.opacity = lim(a); s.position.set(x, y, z); };
  const dourada = (x, y, z, a, b, c, s = 1) => { ouro.visible = true; ouro.position.set(x, y, z); ouro.rotation.set(a, b, c); ouro.scale.setScalar(s); brilho.position.set(x, y + 0.9, z + 1.6); brilho.intensity = 3; };
  const olhar = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const roda = (g, dist, alt, ax, ay, az) => olhar(ax + Math.sin(g) * dist, ay + alt, az + Math.cos(g) * dist, ax, ay, az), perto = alto ? 1 : 0.76;

  // dez relógios: nove de jogo antigo e um de jogo novo
  const relogios = new T.Group(), faces = [...Array(10)].map((_, i) => { const g = new T.Group(), novo = i === 9, aro = new T.Mesh(new T.TorusGeometry(0.62, 0.09, 20, 70), novo ? mat("#ffb52e", 0.25, 0.7) : mat("#5b6b80", 0.35, 0.6)), disco = new T.Mesh(new T.CylinderGeometry(0.62, 0.62, 0.12, 70), new T.MeshStandardMaterial({ color: novo ? "#ffe9b0" : "#c5cedb", roughness: 0.5, emissive: novo ? "#ff9d00" : "#000000", emissiveIntensity: 0 })); disco.rotation.x = Math.PI / 2; aro.castShadow = true; g.add(aro, disco);
    for (let k = 0; k < 12; k++) { const m = new T.Mesh(new T.BoxGeometry(0.035, k % 3 ? 0.07 : 0.13, 0.03), mat("#1b2430")); m.position.set(Math.sin((k * Math.PI) / 6) * 0.49, Math.cos((k * Math.PI) / 6) * 0.49, 0.075); m.rotation.z = (-k * Math.PI) / 6; g.add(m); }
    const ponteiro = (l, e, cor) => { const o = new T.Group(), m = new T.Mesh(new T.BoxGeometry(e, l, 0.03), mat(cor)); m.position.y = l / 2 - 0.04; o.add(m); o.position.z = 0.1; g.add(o); return o; }; g.userData = { min: ponteiro(0.46, 0.045, "#1b2430"), hora: ponteiro(0.3, 0.06, novo ? "#b34700" : "#1b2430"), disco, novo };
    if (alto) g.position.set(novo ? 0 : ((i % 3) - 1) * 1.55, (1.5 - Math.floor(i / 3)) * 1.52 - (novo ? 0.12 : 0), 0); else g.position.set(((i % 5) - 2) * 1.6, (0.5 - Math.floor(i / 5)) * 1.52, 0); relogios.add(g); return g; }); cena.add(relogios);
  // esteira da semana
  const esteira = new T.Group(), cinta = new T.Mesh(new T.BoxGeometry(2.0, 0.16, 26), mat("#252d3a", 0.7)); cinta.receiveShadow = true; cinta.position.set(0, -0.1, -6); esteira.add(cinta); for (const s of [-1, 1]) { const b = new T.Mesh(new T.BoxGeometry(0.14, 0.42, 26), mat(p.destaque, 0.35, 0.4)); b.position.set(1.07 * s, 0, -6); b.castShadow = true; esteira.add(b); } cena.add(esteira);
  const ripas = [...Array(26)].map(() => { const r = new T.Mesh(new T.BoxGeometry(1.98, 0.03, 0.09), mat("#3b4657", 0.6)); esteira.add(r); return r; });
  // máquina: entra a moeda, sai mais uma caixa
  const maquina = new T.Group(), corpo = new T.Mesh(solido(new T.Shape([[-1.25, -1.5], [1.25, -1.5], [1.25, 1.5], [-1.25, 1.5]].map((q) => new T.Vector2(...q))), 1.5, 0.1), new T.MeshPhysicalMaterial({ color: "#23466e", roughness: 0.35, clearcoat: 0.7 })); corpo.castShadow = corpo.receiveShadow = true; corpo.position.y = 1.6; maquina.add(corpo);
  const fenda = new T.Mesh(new T.BoxGeometry(0.12, 0.72, 0.06), mat("#05080c")), moldura = new T.Mesh(new T.BoxGeometry(0.4, 0.98, 0.05), mat("#f2c04c", 0.3, 0.7)); fenda.position.set(0, 2.45, 0.89); moldura.position.set(0, 2.45, 0.86); const boca = new T.Mesh(new T.BoxGeometry(1.5, 0.42, 0.06), mat("#05080c")); boca.position.set(0, 0.95, 0.88); maquina.add(fenda, moldura, boca);
  const moeda = new T.Group(), disco = new T.Mesh(new T.CylinderGeometry(0.5, 0.5, 0.09, 70), new T.MeshPhysicalMaterial({ color: "#ffc53a", roughness: 0.22, metalness: 0.75, clearcoat: 0.7, emissive: "#a86400", emissiveIntensity: 0.35 })); disco.rotation.z = Math.PI / 2; disco.castShadow = true; const anel = new T.Mesh(new T.TorusGeometry(0.4, 0.03, 12, 60), mat("#a86400", 0.4, 0.5)); anel.rotation.y = Math.PI / 2; anel.scale.set(1, 1, 3.4); moeda.add(disco, anel); maquina.add(moeda); cena.add(maquina);
  const foraDaMontanha = (de) => { for (let i = de; i < N; i++) poe(i, 0, -50, 0, 0, 0, 0, 0.0001); };

  return { planos: {
    // a montanha inteira e as caixas caindo sem parar
    chuva(t, d) { limpa(); monte(1, t, 90); const x = chega(prog(t, 0, d)); roda(misto(-0.55, 0.15, x), misto(21.5, 17.6, x) * perto, misto(5.0, 3.0, x), 0, 2.2, 0); },
    // a caixa dourada fica de pé no meio e as outras caem por cima
    soterra(t, d) { limpa(); monte(prog(t, 0.55, d - 0.75), t, 0, 0.09); const x = prog(t, 0, d); dourada(0, 1.15, 0.9, -0.1, 0.35 * Math.sin(t * 2.4 - 0.4), 0, 1.7); roda(misto(0.3, -0.15, x), misto(7.6, 17.0, suave(x)) * perto, misto(1.7, 3.2, x), 0, misto(1.2, 2.1, suave(x)), 0); etiqueta("jogo novo", 0, 2.35, 1.2, 0.42, prog(t, 0.05, 0.2) * (1 - prog(t, d * 0.55, 0.25)), "#8a4b00"); },
    // de cada dez horas, uma
    horas(t, d) { limpa(); lotes.forEach((m) => (m.visible = false)); chao.removeFromParent(); relogios.visible = true; const u = prog(t, d * 0.45, 0.35); faces.forEach((g, i) => { const y = misto(0.55, 1, mola(prog(t, 0.04 * i, 0.5))); g.scale.setScalar(Math.max(0.001, y * (g.userData.novo ? 1 + 0.22 * suave(u) : 1 - 0.12 * suave(u)))); g.userData.min.rotation.z = -t * 5.2 - i; g.userData.hora.rotation.z = -t * 0.9 - i * 0.7; g.rotation.y = 0.35 * Math.sin(t * 1.3 + i * 0.6); g.userData.disco.material.emissiveIntensity = g.userData.novo ? 0.75 * u : 0; if (!g.userData.novo) g.userData.disco.material.color.set("#c5cedb").lerp(new T.Color("#5f6b7c"), u); });
      const x = prog(t, 0, d), n = faces[9].position; roda(misto(-0.42, 0.28, x), misto(17, 16, x) * (alto ? 1 : 0.62), misto(1.0, 0.1, x), 0, alto ? -1.17 : -0.25, 0); etiqueta("1 hora: jogo novo", alto ? 0 : n.x * 0.6, n.y - 1.2, 0, 0.52, prog(t, d * 0.55, 0.25), "#8a4b00"); },
    // uma semana de lançamentos passando na esteira
    semana(t, d) { limpa(); esteira.visible = true; const v = t * 5.2; ripas.forEach((r, i) => r.position.set(0, 0, ((i + v) % 26) - 19)); const n = 66; for (let i = 0; i < n; i++) { const z = (((i * 0.42 + v) % 27.7) + 27.7) % 27.7 - 20; poe(i, 0.42 * (sorte(i) - 0.5), 0.52, z, -0.12, 0.5 * (sorte(i + 4) - 0.5), 0.05 * (sorte(i + 9) - 0.5)); } foraDaMontanha(n); pronto(); const x = prog(t, 0, d); olhar(misto(3.2, 1.5, x), misto(4.0, 3.0, x), misto(9.6, 8.6, x), misto(0.5, 0.15, x), 0.95, 0); etiqueta(`${Math.round(20 * suave(prog(t, 0.05, d * 0.72))) * 36} jogos`, misto(0.8, 0.32, x), 2.75, 1.2, 0.62, 1, "#0b5c8a"); },
    // cem dólares entram e mais uma caixa sai
    taxa(t, d) { limpa(); maquina.visible = true; const q = prog(t, 0, 0.84); moeda.visible = q < 1; moeda.position.set(0, 2.45, misto(2.9, 0.75, suave(q))); moeda.rotation.x = 7 * (1 - q); const y = chega(prog(t, 0.85, 0.7)); foraDaMontanha(1); poe(0, 0, misto(0.95, 0.72, y), misto(0.2, 1.75, y), misto(-1.57, -0.35, y), 0, 0, misto(0.9, 1.35, y)); if (y <= 0) poe(0, 0, -50, 0, 0, 0, 0, 0.0001); pronto(); maquina.rotation.y = 0; const x = prog(t, 0, d); roda(misto(0.75, 0.2, x), misto(11, 9.6, x) * perto, misto(1.8, 0.9, x), 0, 1.3, 0.4); etiqueta("US$ 100", 0, 3.72, 0.4, 0.5, prog(t, 0.05, 0.2), "#0e7a43"); },
    // do fundo da pilha até a montanha inteira: emenda com o primeiro plano
    volta(t, d) { limpa(); monte(1, t, 90); const x = suave(prog(t, 0.25, d - 0.25)); dourada(-0.7, 0.5, 4.5, -0.2, -0.25, 0.3 + 0.05 * Math.sin(t * 3), 1.1); roda(misto(-0.25, -0.56, x), misto(4.9, 21.3, x) * perto, misto(1.0, 4.9, x), misto(-0.7, 0, x), misto(0.8, 2.2, x), misto(3.7, 0, x)); etiqueta("jogo novo", -0.7, 1.35, 4.6, 0.3, prog(t, 0.05, 0.2) * (1 - prog(t, d * 0.5, 0.3)), "#8a4b00"); },
  } };
}
