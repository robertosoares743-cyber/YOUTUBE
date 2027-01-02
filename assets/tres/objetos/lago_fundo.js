// Lagoa de caverna alagada, em corte: a borda com a mata, o poço de rocha que some no escuro, o mergulhador e o Cristo como régua. 1 unidade = 10 metros; o mergulhador é maior que o real, para aparecer.
import { prog, suave, chega, mola, misto, sorte, lim, placa } from "../palco.js";

export function montar({ T, cena, cam, alto }) {
  const mat = (cor, r = 0.6, m = 0, mais = {}) => new T.MeshStandardMaterial({ color: cor, roughness: r, metalness: m, ...mais });
  const olho = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const roda = (g, dist, alt, ax, ay, az) => olho(ax + Math.sin(g) * dist, ay + alt, az + Math.cos(g) * dist, ax, ay, az);
  const longe = alto ? 1 : 0.72, FIM = -42, raio = (y) => 1.75 + 0.28 * Math.sin(y * 1.1 + 0.6) + 0.16 * Math.sin(y * 2.7 + 2) + 0.07 * Math.sin(y * 6.1) + (y > -1.4 ? 0.55 * lim((y + 1.4) / 1.4) : 0) + (y > 0 ? 0.42 * y : 0);
  const some = (y) => Math.pow(lim(1 + y / 20), 1.5);                                             // quanto de luz chega a cada profundidade
  const guarda = {}, limpa = () => Object.values(guarda).forEach((s) => (s.material.opacity = 0));
  const etiqueta = (texto, x, y, z, alt, a = 1, fundo = "#0a5a86") => { const s = (guarda[texto] ||= placa(texto, { altura: alt, fundo })); cena.add(s); s.material.opacity = lim(a); s.position.set(x, y, z); };

  // meia parede do poço, com pedra irregular e a luz morrendo
  const NY = 420, NA = 90, g = new T.PlaneGeometry(1, 1, NA, NY), a = g.attributes.position, cor = new Float32Array(a.count * 3), c1 = new T.Color(), azul = new T.Color("#1c9fd0"), fundo = new T.Color("#010409"), seca = new T.Color("#a98458");
  for (let i = 0; i < a.count; i++) {
    const u = a.getX(i) + 0.5, y = misto(FIM, 2.6, a.getY(i) + 0.5), an = Math.PI * (1 + u), q = 0.13 * Math.sin(u * 23 + y * 2.3) + 0.09 * Math.sin(u * 41 - y * 4.7) + 0.06 * Math.sin(u * 13 + y * 9.1), r = raio(y) + q * Math.sin(Math.PI * u);
    a.setXYZ(i, Math.cos(an) * r, y, Math.sin(an) * r);
    if (y > 0.02) c1.copy(seca).multiplyScalar(0.75 + q * 2.2); else c1.copy(fundo).lerp(azul, some(y) * (0.8 + q * 1.4));
    cor.set([c1.r, c1.g, c1.b], i * 3);
  }
  g.setAttribute("color", new T.BufferAttribute(cor, 3)); g.computeVertexNormals();
  const parede = new T.Mesh(g, new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, side: T.DoubleSide, flatShading: true, emissive: "#ffffff", emissiveIntensity: 0 })); 
  // a rocha cortada dos dois lados, em camadas
  const rocha = (s) => { const f = new T.Shape(); f.moveTo(s * 14, 2.6); f.lineTo(s * raio(2.6), 2.6); for (let i = 0; i <= 160; i++) { const y = misto(2.6, FIM, i / 160); f.lineTo(s * raio(y), y); } f.lineTo(s * 14, FIM); const h = new T.ShapeGeometry(f), b = h.attributes.position, k = new Float32Array(b.count * 3);
    for (let i = 0; i < b.count; i++) k.set([1, 1, 1], i * 3); return new T.Mesh(h, new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: "varying vec3 q;void main(){q=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
      fragmentShader: `varying vec3 q;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
        void main(){float w=q.y+.5*n(q.xy*.5)+.18*n(q.xy*2.);float s=fract(w*.62);vec3 c=mix(vec3(.30,.20,.13),vec3(.47,.34,.22),smoothstep(.2,.8,s));c*=.72+.5*n(q.xy*5.)*n(q.xy*17.+3.);c=mix(c,vec3(.10,.24,.09),smoothstep(2.25,2.5,q.y+.12*n(q.xy*7.)));
        c*=mix(.16,1.,clamp(1.+q.y/24.,0.,1.));gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
        }` })); };
  const terra = new T.Group(); terra.add(parede, rocha(1), rocha(-1));
  const chao = new T.Mesh(new T.RingGeometry(raio(2.6) * 0.98, 16, 90, 1, 0, Math.PI), mat("#2f6b2d", 0.95)); chao.rotation.x = -Math.PI / 2; chao.position.y = 2.6; chao.receiveShadow = true; terra.add(chao);
  for (let i = 0; i < 46; i++) { const an = Math.PI * (0.03 + 0.94 * sorte(i)), r = 3.3 + 5.5 * Math.pow(sorte(i + 60), 1.4), h = 0.6 + 0.8 * sorte(i + 20), t = new T.Group(), tr = new T.Mesh(new T.CylinderGeometry(0.05, 0.08, h, 8), mat("#5b3d24", 0.9)); tr.position.y = h / 2; t.add(tr);
    for (let j = 0; j < 4; j++) { const o = new T.Mesh(new T.IcosahedronGeometry(0.34 + 0.24 * sorte(i * 4 + j), 1), mat(["#2f7d32", "#3f9a3c", "#256b2c", "#56a944"][(i + j) % 4], 0.9, 0, { flatShading: true })); o.position.set(0.34 * (sorte(i + j * 9) - 0.5) * 2, h + 0.3 * sorte(i + j), 0.34 * (sorte(i + j * 5) - 0.5) * 2); o.castShadow = true; t.add(o); } t.position.set(Math.cos(an) * r, 2.6, -Math.sin(an) * r); terra.add(t); }
  // água: a superfície que ondula e o véu azul da frente do corte
  const sup = new T.Mesh(new T.CircleGeometry(1, 70, Math.PI, Math.PI), new T.MeshPhysicalMaterial({ color: "#19b4dc", roughness: 0.08, clearcoat: 1, envMapIntensity: 2.4, transparent: true, opacity: 0.82, side: T.DoubleSide })); sup.scale.setScalar(raio(0)); sup.rotation.x = Math.PI / 2; sup.scale.y = raio(0);
  const veu = new T.Mesh(new T.PlaneGeometry(9, -FIM), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 } }, vertexShader: "varying vec3 q;void main(){vec4 w=modelMatrix*vec4(position,1.);q=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}",
    fragmentShader: `varying vec3 q;uniform float t;float R(float y){return 1.75+.28*sin(y*1.1+.6)+.16*sin(y*2.7+2.)+.07*sin(y*6.1)+(y>-1.4?.55*clamp((y+1.4)/1.4,0.,1.):0.);}
      void main(){if(abs(q.x)>R(q.y))discard;float f=clamp(-q.y/20.,0.,1.);float raio=.5+.5*sin(q.x*5.+q.y*.5+t*.8)*sin(q.x*2.3-t*.5);vec3 c=mix(vec3(.05,.55,.78),vec3(.0,.01,.035),pow(f,.75));c+=vec3(.25,.6,.7)*raio*.22*pow(1.-f,5.);gl_FragColor=vec4(c,mix(.20,.80,pow(f,1.1)));
      #include <colorspace_fragment>
      }` })); veu.position.set(0, FIM / 2, 0.02); veu.renderOrder = 8;
  terra.add(sup, veu); cena.add(terra);

  const boca = new T.Group(), frente = parede.clone(); frente.scale.z = -1; boca.add(frente); terra.children.filter((o) => o.isGroup).forEach((o) => { const c = o.clone(); c.position.z *= -1; boca.add(c); });
  for (let i = 0; i < 34; i++) { const an = (i / 34) * 6.283, r = 2.75 + 0.75 * sorte(i + 7), o = new T.Mesh(new T.IcosahedronGeometry(0.5 + 0.4 * sorte(i + 3), 1), mat(["#2f7d32", "#48a043", "#1f5f27"][i % 3], 0.9, 0, { flatShading: true, emissive: "#1c5a22", emissiveIntensity: 0.35 })); o.position.set(Math.cos(an) * r, 3.4 + 0.7 * sorte(i + 12), Math.sin(an) * r); boca.add(o); }
  const ceu = new T.Mesh(new T.CircleGeometry(16, 60), new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: "varying vec2 v;void main(){v=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "varying vec2 v;void main(){vec3 c=mix(vec3(.62,.86,1.),vec3(.25,.60,.95),smoothstep(.0,.22,length(v)));c+=vec3(1.,.95,.75)*exp(-42.*length(v-vec2(.035,.03)));gl_FragColor=vec4(c*1.25,1.);\n#include <colorspace_fragment>\n}" })); ceu.rotation.x = Math.PI / 2; ceu.position.y = 13; boca.add(ceu);
  const lente = new T.Mesh(new T.CircleGeometry(raio(0), 80), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { t: { value: 0 } }, vertexShader: "varying vec2 q;void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "varying vec2 q;uniform float t;void main(){float w=sin(q.x*7.+t*2.+sin(q.y*5.+t))*sin(q.y*8.-t*1.7+sin(q.x*4.));gl_FragColor=vec4(vec3(.10,.62,.86)+.35*smoothstep(.55,1.,w),.30+.25*smoothstep(.5,1.,w)+.25*smoothstep(1.2,2.4,length(q)));}" })); lente.rotation.x = Math.PI / 2; lente.position.y = -0.02; lente.renderOrder = 7; boca.add(lente); boca.visible = false; cena.add(boca);

  // mergulhador: roupa, cilindro, nadadeiras que batem e a lanterna
  const gente = new T.Group(), preto = mat("#15181d", 0.55), amarelo = mat("#ffb300", 0.35, 0.1, { emissive: "#ff9a00", emissiveIntensity: 0.35 }), pele = mat("#d79a6e", 0.6);
  const parte = (geo, m, x, y, z, rx = 0, rz = 0, pai = gente) => { const o = new T.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, 0, rz); o.castShadow = true; pai.add(o); return o; };
  parte(new T.CapsuleGeometry(0.15, 0.42, 8, 20), preto, 0, 0, 0); parte(new T.SphereGeometry(0.135, 24, 18), preto, 0, -0.45, 0); parte(new T.CapsuleGeometry(0.055, 0.1, 6, 12), mat("#7fe3ff", 0.1, 0.2, { emissive: "#2bb8e6", emissiveIntensity: 0.8 }), 0, -0.49, 0.1, 0, Math.PI / 2);
  parte(new T.CapsuleGeometry(0.095, 0.44, 8, 20), amarelo, 0, 0.05, -0.23); parte(new T.CylinderGeometry(0.03, 0.03, 0.1, 10), mat("#cfd6dd", 0.3, 0.9), 0, -0.26, -0.23);
  for (const s of [-1, 1]) { parte(new T.CapsuleGeometry(0.05, 0.36, 6, 12), preto, 0.17 * s, -0.42, 0.13, -0.5, 0.25 * s); parte(new T.SphereGeometry(0.052, 12, 10), pele, 0.12 * s, -0.63, 0.24); }
  const pernas = [-1, 1].map((s) => { const p = new T.Group(); p.position.set(0.085 * s, 0.32, 0); parte(new T.CapsuleGeometry(0.066, 0.44, 6, 12), preto, 0, 0.26, 0, 0, 0, p); const n = parte(new T.BoxGeometry(0.17, 0.42, 0.025), amarelo, 0, 0.7, -0.05, -0.35, 0, p); n.geometry.translate(0, 0.08, 0); gente.add(p); return p; });
  const facho = new T.Mesh(new T.ConeGeometry(0.75, 2.6, 40, 1, true), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "varying vec2 v;void main(){gl_FragColor=vec4(1.,.93,.7,.5*pow(v.y,2.2));}" })); facho.position.set(0, -1.95, 0.24); facho.renderOrder = 9; gente.add(facho);
  const luz = new T.PointLight("#ffe2a8", 0, 6, 1.4); luz.position.set(0, -1.1, 0.6); gente.add(luz); const perto = new T.PointLight("#bfeaff", 0, 4, 1.6); perto.position.set(0.5, 0.5, 1.4); gente.add(perto); cena.add(gente);
  const nada = (t, x, y, z, s = 1, sobe = false) => { gente.visible = true; gente.scale.setScalar(s); gente.position.set(x + 0.07 * Math.sin(t * 1.7), y, z); gente.rotation.set(sobe ? Math.PI + 0.15 : 0.12 * Math.sin(t * 1.3), 0.5 * Math.sin(t * 0.7) + (sobe ? Math.PI : 0), 0.1 * Math.sin(t * 1.1)); pernas.forEach((p, i) => (p.rotation.x = 0.42 * Math.sin(t * 7 + i * Math.PI))); luz.intensity = 14; perto.intensity = 5; facho.visible = !sobe; };
  const NB = 70, bolhas = new T.InstancedMesh(new T.SphereGeometry(0.035, 10, 8), new T.MeshPhysicalMaterial({ color: "#dff8ff", roughness: 0.05, transparent: true, opacity: 0.75, emissive: "#7fd8f5", emissiveIntensity: 0.5 }), NB), M = new T.Matrix4(), q0 = new T.Quaternion(), v3 = new T.Vector3(), tam = new T.Vector3(); bolhas.frustumCulled = false; bolhas.renderOrder = 9; cena.add(bolhas);
  const solta = (t, x, y, z, alt = 3.2, s = 1) => { bolhas.visible = true; for (let i = 0; i < NB; i++) { const f = (t * 0.55 + sorte(i)) % 1; v3.set(x + 0.22 * Math.sin(f * 9 + i) + 0.12 * (sorte(i + 5) - 0.5), y + f * alt, z + 0.2 * Math.cos(f * 8 + i)); tam.setScalar(v3.y > -0.05 ? 0.0001 : s * (0.4 + 1.2 * sorte(i + 2)) * (0.4 + f)); M.compose(v3, q0, tam); bolhas.setMatrixAt(i, M); } bolhas.instanceMatrix.needsUpdate = true; };

  // Cristo Redentor de 38 metros com o pedestal, simplificado: só serve de régua
  const pedra = mat("#efe9dc", 0.7), cristo = () => { const k = new T.Group(), b = (geo, x, y, z, rx = 0, rz = 0) => parte(geo, pedra, x, y, z, rx, rz, k);
    b(new T.BoxGeometry(0.62, 0.8, 0.62), 0, 0.4, 0); b(new T.LatheGeometry([[0.36, 0.8], [0.34, 1.1], [0.27, 1.9], [0.27, 2.5], [0.31, 2.95], [0.2, 3.18], [0.09, 3.26], [0, 3.27]].map((e) => new T.Vector2(...e)), 40), 0, 0, 0); b(new T.SphereGeometry(0.155, 28, 20), 0, 3.5, 0.02).scale.set(0.9, 1.2, 1); b(new T.SphereGeometry(0.165, 24, 18), 0, 3.52, -0.05).scale.set(1.02, 1.12, 0.9);
    for (const s of [-1, 1]) { b(new T.CapsuleGeometry(0.13, 0.95, 8, 18), 0.72 * s, 2.92, 0, 0, Math.PI / 2); const m = b(new T.BoxGeometry(0.72, 0.4, 0.16), 0.66 * s, 2.72, 0); m.scale.y = 0.9; b(new T.SphereGeometry(0.085, 14, 10), 1.36 * s, 2.92, 0.02).scale.set(1.7, 0.8, 0.6); }
    for (let i = 0; i < 5; i++) { const d = b(new T.CylinderGeometry(0.018, 0.03, 1.7, 8), -0.2 + i * 0.1, 1.75, 0.28 - 0.04 * Math.abs(i - 2)); d.rotation.x = -0.03; } k.visible = false; cena.add(k); return k; }, torre = [...Array(6)].map(cristo);
  const vara = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, 1, 12), mat("#ffd23f", 0.4, 0.1, { emissive: "#ffb300", emissiveIntensity: 0.9 })); cena.add(vara);
  const base = (t) => { limpa(); torre.forEach((c) => (c.visible = false)); boca.visible = vara.visible = bolhas.visible = gente.visible = false; luz.intensity = perto.intensity = 0; veu.material.uniforms.t.value = t; sup.position.y = 0.03 * Math.sin(t * 2); sup.visible = true; };
  return { planos: {
    // a câmera passa pela borda e despenca no poço até a luz acabar
    fundo(t, d) { base(t); const x = prog(t, 0, d * 0.96), y = misto(1.6, -19.5, Math.pow(x, 1.35)); solta(t, 0.3, y - 2.6, 0.5, 5, 1.6); roda(misto(-0.42, 0.12, x), misto(12.5, 7.4, suave(x)) * longe, misto(5.2, 1.3, chega(x)), 0, y, 0); etiqueta("?", 0, y - 0.4, 1.0, 1.7 * (0.6 + 0.4 * mola(prog(t, d * 0.6, 0.5))), prog(t, d * 0.6, 0.15), "#b3261e"); },
    // o mergulhador desce com o contador até 220 metros
    desce(t, d) { base(t); const x = prog(t, 0, d - 0.55), y = misto(-0.7, -22, suave(x) * 0.75 + x * 0.25); nada(t, 0, y, 0.75, 1.5); solta(t, 0.1, y + 0.6, 0.7, 3.4, 1.4); roda(misto(-0.35, 0.3, prog(t, 0, d)), 10.8 * longe, 1.5, 0, y - 0.05, 0.4); etiqueta(`${Math.min(220, Math.round(-y) * 10)} metros`, 0, y + 1.95, 1.0, 0.62); },
    // seis Cristos empilhados: o último fica cortado na marca de 220 metros; a placa cresce com a distância e cabe no quadro
    cristos(t, d) { base(t); torre.forEach((c, i) => { const s = mola(prog(t, 0.12 + i * (d - 1.5) / 6, 0.55)); c.visible = s > 0; c.position.set(0, -22 + i * 3.8 + 2.4 * (1 - s), 1.0); c.scale.setScalar(Math.max(0.001, s)); c.rotation.y = 0.35 * Math.sin(t * 0.5 + i); }); vara.visible = true; vara.position.set(2.1, -11, 1.0); vara.scale.y = 22 * Math.max(0.01, chega(prog(t, 0, d * 0.7))); const x = prog(t, 0, d), z = suave(prog(t, 0, d * 0.78)); roda(misto(-0.5, 0.12, x), misto(15, 47, z) * (alto ? 1 : 0.8), misto(-1, 3.0, x), 0, misto(-19.5, -13.2, z), 0.6); const h = alto ? misto(0.2, 1.68, z) : 1.8; etiqueta("220 metros", alto ? 1.98 + h * 1.9 : 5.4, -9.5, 1.6, 1.8, prog(t, d * 0.45, 0.3)); const s = guarda["220 metros"]; s.scale.set(h * s.userData.r, h, 1); },
    // a subida lenta, com as horas passando
    horas(t, d) { base(t); const x = prog(t, 0, d), y = misto(-16.5, -5.2, x); nada(t * 0.7, 0.1, y, 0.75, 1.55, true); solta(t, 0, y + 0.5, 0.7, 4.2, 1.5); vara.visible = true; vara.position.set(0.75, -10, 0.7); vara.scale.y = 26; roda(misto(0.5, -0.3, x), 10.6 * longe, misto(-1.6, 1.2, x), 0, y + 0.2, 0.4); etiqueta(`${Math.max(1, Math.min(8, Math.ceil(8 * prog(t, 0, d * 0.72))))} h`, 0, y + 2.0, 1.2, 0.85); },
    // de 40 metros de fundo, olhando para cima: a boca do lago e as árvores em volta
    copa(t, d) { base(t); const x = prog(t, 0, d); sup.visible = veu.visible = false; boca.visible = true; lente.material.uniforms.t.value = t; cam.fov = 64; parede.material.color.set("#2f6f92"); nada(t, misto(-0.5, 0.25, x), -1.5, misto(0.35, -0.1, x), 0.62); gente.rotation.set(1.35, 0.25 * Math.sin(t), misto(0.9, 0.4, x)); facho.visible = false; perto.intensity = 1.5; solta(t, 0.55, -3.4, 0.2, 3.6, 0.7); cam.up.set(Math.sin(0.35 * x), 0, -Math.cos(0.35 * x)); olho(misto(0.35, -0.1, x), misto(-4.6, -3.9, suave(x)), misto(0.3, 0.1, x), 0, 3, 0); cam.updateMatrixWorld(); v3.set(0, 1.02, -2.6).applyMatrix4(cam.matrixWorld); etiqueta("40 metros", v3.x, v3.y, v3.z, 0.36, prog(t, 0.35, 0.25)); },
    // do escuro de volta para a boca do lago: emenda com o primeiro plano
    volta(t, d) { base(t); const x = prog(t, 0, d), y = misto(-19.5, 1.4, suave(x)); nada(t, 0, misto(-20.4, -22.6, x), 0.7, 1.3); solta(t, 0.2, y - 2.5, 0.5, 5, 1.6); roda(misto(0.15, -0.42, x), misto(7.4, 12.5, suave(x)) * longe, misto(1.3, 5.2, x * x), 0, y, 0); etiqueta("?", 0, y - (alto ? 0.2 : 0.14), 1.0, alto ? 1.3 : 1.15, 1 - prog(t, d * 0.28, 0.25), "#b3261e"); },
  } };
}
