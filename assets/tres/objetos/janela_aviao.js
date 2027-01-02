// Janela de avião de passageiros: painel da cabine, três camadas e o furo na do meio. Proporções aproximadas; o furo real tem poucos milímetros.
import { prog, suave, chega, mola, misto, sorte, lim, borda, contorno, circulo, solido, placa } from "../palco.js";

const A = 1.1, B = 1.55, FURO = [0, -1.12], R = 0.05;   // meia largura e meia altura do vidro; centro e raio do furo

export function montar({ T, cena, cam, p, alto, k }) {
  const vidro = (cor, op) => new T.MeshPhysicalMaterial({ color: cor, transparent: true, opacity: op, roughness: 0.06, metalness: 0, clearcoat: 1, envMapIntensity: 1.5, side: T.DoubleSide, depthWrite: false });
  const aro = (a, b, cor, esp = 0.016) => {
    const c = new T.CatmullRomCurve3(contorno(a, b).getPoints(120).slice(0, -1).map((q) => new T.Vector3(q.x, q.y, 0)), true);
    return new T.Mesh(new T.TubeGeometry(c, 260, esp, 10, true), new T.MeshStandardMaterial({ color: cor, emissive: cor, emissiveIntensity: 0.35, roughness: 0.3 }));
  };
  const brilho = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, vertexShader: "varying vec2 q;void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: "varying vec2 q;void main(){float d=q.x*.8+q.y*.6;float a=smoothstep(.0,.05,d-.25)*smoothstep(.62,.5,d)+.7*smoothstep(.0,.04,d-.72)*smoothstep(.86,.8,d);gl_FragColor=vec4(1.,1.,1.,a*.13*smoothstep(-1.5,1.4,q.y));}" });
  const camada = (cor, op, furo) => {
    const f = contorno(A, B); if (furo) f.holes.push(circulo(...FURO, R));
    const g = new T.Group(); g.add(new T.Mesh(solido(f, 0.05, 0.008), vidro(cor, op)), aro(A, B, cor));
    const b = new T.Mesh(new T.ShapeGeometry(contorno(A - 0.03, B - 0.03), 40), brilho); b.position.z = 0.04; b.renderOrder = 5; g.add(b); return g;
  };
  // céu com nuvens correndo, visto da cadeira
  const ceu = new T.Mesh(new T.PlaneGeometry(60, 60), new T.ShaderMaterial({
    uniforms: { t: { value: 0 } }, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `varying vec2 v;uniform float t;
      float h(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
      void main(){float y=(v.y-.5)*6.;vec3 c=mix(vec3(.50,.76,.97),vec3(.05,.27,.72),smoothstep(-.2,2.2,y));
        float z=1./max(.06,.42-y*.55);vec2 q=vec2((v.x-.5)*9.*z*.55+t*.35,z*2.2);
        float m=smoothstep(.36,.62,fb(q*1.6+40.))*smoothstep(.45,-.35,y);vec3 nv=mix(vec3(.66,.74,.86),vec3(1.),smoothstep(.45,.85,fb(q*1.6+vec2(40.25,40.12))));
        c=mix(c,nv,m);c+=vec3(1.,.8,.5)*.28*exp(-3.*length(vec2((v.x-.5)*6.+.9,y-.9)));gl_FragColor=vec4(pow(c,vec3(2.0))*1.12,1.);
        #include <colorspace_fragment>
      }` }));
  ceu.position.z = -26;
  const asa = new T.Group(), metal = new T.MeshStandardMaterial({ color: "#c9d0d8", roughness: 0.35, metalness: 0.55 });
  const perfil = new T.Shape([[0, 0], [7.2, 1.5], [7.5, 1.5], [7.35, 1.1], [3.4, -0.9], [0, -2.6]].map((q) => new T.Vector2(...q)));
  const chapa = new T.Mesh(solido(perfil, 0.12, 0.04), metal); chapa.rotation.x = -1.32; asa.add(chapa);
  const ponta = new T.Mesh(solido(new T.Shape([[0, 0], [0.75, 0], [1.05, 1.15], [0.78, 1.15]].map((q) => new T.Vector2(...q))), 0.05, 0.02), new T.MeshStandardMaterial({ color: p.destaque, roughness: 0.4 }));
  ponta.position.set(6.85, 0.3, -1.4); asa.add(ponta); asa.position.set(-4.6, -2.3, -9); asa.rotation.y = 0.12;

  // painel da cabine com a moldura funda
  const plast = (c) => new T.MeshPhysicalMaterial({ color: c, roughness: 0.62, clearcoat: 0.15, clearcoatRoughness: 0.5 });
  const cabine = new T.Group(), parede = new T.Shape([[-9, -12], [9, -12], [9, 12], [-9, 12]].map((q) => new T.Vector2(...q)));
  parede.holes.push(contorno(A + 0.42, B + 0.46, 3.6, 120, T.Path));
  const par = new T.Mesh(solido(parede, 0.2, 0.1, 6), plast("#cfccc6")); par.position.z = 0.35; par.receiveShadow = par.castShadow = true;
  const bacia = [];                                                                       // funil entre a parede e o vidro
  for (let i = 0; i <= 10; i++) { const x = i / 10, e = Math.pow(x, 0.6); bacia.push([misto(A + 0.46, A - 0.05, x), misto(B + 0.5, B - 0.05, x), misto(0.36, -0.12, e)]); }
  const vs = [], ix = [], N = 160;
  bacia.forEach(([a, b, z]) => { for (let j = 0; j < N; j++) { const g = (j / N) * Math.PI * 2, q = borda(g, a, b, 3.8); vs.push(Math.cos(g) * q, Math.sin(g) * q, z); } });
  for (let i = 0; i < bacia.length - 1; i++) for (let j = 0; j < N; j++) { const a = i * N + j, b = i * N + ((j + 1) % N); ix.push(a, b, a + N, b, b + N, a + N); }
  const gb = new T.BufferGeometry(); gb.setAttribute("position", new T.Float32BufferAttribute(vs, 3)); gb.setIndex(ix); gb.computeVertexNormals();
  const funil = new T.Mesh(gb, plast("#e2dfd9")); funil.material.side = T.DoubleSide; funil.receiveShadow = true;
  cabine.add(par, funil);

  const dentro = camada("#dfeaf2", 0.1), meio = camada("#7fd4ff", 0.13, true), fora = camada("#8fb4d8", 0.15);
  const anel = new T.Mesh(new T.TorusGeometry(R + 0.014, 0.014, 14, 48), new T.MeshStandardMaterial({ color: "#ffffff", metalness: 0.6, roughness: 0.25 }));
  anel.position.set(...FURO, 0.03); meio.add(anel);
  const fundo = new T.Mesh(new T.CircleGeometry(R, 32), new T.MeshBasicMaterial({ color: "#101722", transparent: true, opacity: 0.55 })); fundo.position.set(...FURO, -0.03); meio.add(fundo);
  const alvo = new T.Mesh(new T.TorusGeometry(0.2, 0.022, 16, 80), new T.MeshBasicMaterial({ color: "#ff2d2d", transparent: true, toneMapped: false })); alvo.renderOrder = 40;
  const tudo = new T.Group(); tudo.add(dentro, meio, fora, alvo); cena.add(tudo);

  const neblina = new T.Mesh(new T.ShapeGeometry(contorno(A, B), 40), new T.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { raio: { value: 0 }, forca: { value: 0 } }, vertexShader: "varying vec2 q;void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `varying vec2 q;uniform float raio,forca;float h(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){float d=length(q-vec2(0.,-1.12))+.22*(n(q*5.)-.5)+.08*(n(q*19.)-.5);float a=smoothstep(raio-.12,raio+.3,d);
        float g=.86+.05*n(q*26.)+.09*n(q*7.);gl_FragColor=vec4(vec3(g*.93,g*.96,g),a*forca*(.80+.16*n(q*3.)));}` }));
  neblina.position.z = -0.2; neblina.renderOrder = 20;

  // ar: bolinhas que atravessam o furo; setas da pressão no vidro de fora
  const NP = 90, ar = new T.InstancedMesh(new T.SphereGeometry(0.03, 12, 10), new T.MeshStandardMaterial({ color: "#ffc93c", emissive: "#ffb000", emissiveIntensity: 0.7, roughness: 0.3 }), NP), M = new T.Matrix4();
  const setas = new T.Group();
  [[-0.55, 0.85], [0.55, 0.85], [0, 0.3], [-0.55, -0.35], [0.55, -0.35]].forEach(([x, y]) => {
    const g = new T.Group(), m = new T.MeshStandardMaterial({ color: "#ff8a1f", emissive: "#ff6a00", emissiveIntensity: 0.5, roughness: 0.35 });
    const h = new T.Mesh(new T.CylinderGeometry(0.055, 0.055, 0.5, 18), m), c = new T.Mesh(new T.ConeGeometry(0.15, 0.26, 24), m); c.position.y = 0.36; g.add(h, c); g.rotation.x = -Math.PI / 2; g.position.set(x, y, 0); setas.add(g);
  });
  // estilhaços do vidro de fora
  const cacos = new T.Group(), aneis = [0, 0.16, 0.4, 0.7, 1], S = 16, centro = [0.15, 0.3];
  const ponto = (i, j) => { const g = ((j + (i < 4 ? 0.5 * sorte(i * 31 + (j % S)) : 0)) / S) * Math.PI * 2, e = borda(g, A, B), q = aneis[i] * (i > 0 && i < 4 ? 0.85 + 0.3 * sorte(i * 7 + (j % S) * 3) : 1), d = 1 - aneis[i]; return new T.Vector2(Math.cos(g) * e * q + centro[0] * d, Math.sin(g) * e * q + centro[1] * d); };
  for (let i = 0; i < 4; i++) for (let j = 0; j < S; j++) {
    const v = i ? [ponto(i, j), ponto(i + 1, j), ponto(i + 1, j + 1), ponto(i, j + 1)] : [ponto(0, 0), ponto(1, j), ponto(1, j + 1)], m = v.reduce((a, b) => a.clone().add(b)).divideScalar(v.length);
    const c = new T.Mesh(solido(new T.Shape(v.map((q) => q.clone().sub(m).multiplyScalar(0.985))), 0.045, 0.004, 1), vidro("#a9cdf0", 0.34)); c.position.set(m.x, m.y, 0); c.userData = { m, s: i * S + j }; cacos.add(c);
  }
  const rot = { fora: placa("de fora"), meio: placa("do meio", { fundo: "#0b6fa8" }), dentro: placa("você toca") };
  const seguro = placa("a reserva segura", { fundo: "#0e7a43", altura: 0.34 }), carga = placa("a pressão fica aqui", { fundo: "#b34700", altura: 0.32 });

  const olhar = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const naCabine = (t) => { cena.add(ceu, asa, cabine); ceu.material.uniforms.t.value = t + 3; dentro.position.z = -0.12; meio.position.z = -0.26; fora.position.z = -0.36; asa.position.y = -2.3 + 0.05 * Math.sin(t * 2.1); [dentro, meio, fora].forEach((c) => (c.children[1].visible = false)); alvo.position.set(...FURO, -0.2); [dentro, meio, fora].forEach((c) => { c.children[0].material.opacity = 0.03; }); };
  const solto = () => { [ceu, asa, cabine].forEach((c) => c.removeFromParent()); alvo.visible = false; };
  const abre = (x) => { dentro.position.z = 1.55 * x; meio.position.z = 0; fora.position.z = -1.55 * x; };
  const lado = (t, d, a0, a1, dist = 10.6, zc = 0) => { const g = misto(a0, a1, suave(prog(t, 0, d))) + 0.0; olhar(Math.sin(g) * dist * k, 0.9, zc + Math.cos(g) * dist * k, 0, -0.05, zc); };
  const etiqueta = (s, x, y, z, a) => { cena.add(s); s.material.opacity = lim(a); s.position.set(x, y, z); };
  const pulsa = (t) => { alvo.visible = true; alvo.scale.setScalar(1 + 0.13 * Math.sin(t * 7)); };

  return { planos: {
    // a janela inteira, e a câmera mergulha no furo
    furo(t, d) { naCabine(t); pulsa(t); const x = chega(prog(t, 0, Math.min(d, 3.4))); olhar(misto(-1.7, -0.2, x) * k, misto(0.5, -0.72, x), misto(8.4, 2.5, x) * k, 0, misto(-0.05, -1.02, x), 0); },
    // as três camadas se separam
    camadas(t, d) { solto(); abre(mola(prog(t, 0.05, 1.1))); lado(t, d, 0.45, 1.12);
      etiqueta(rot.fora, 0, B + 0.34, fora.position.z, prog(t, 0.7, 0.25)); etiqueta(rot.meio, 0, 0.02 - B, 0, prog(t, 1.0, 0.25)); etiqueta(rot.dentro, alto ? 0.25 : 0, B + (alto ? 0.72 : 0.34), dentro.position.z, prog(t, 1.3, 0.25)); },
    // o ar passa pelo furo e a pressão vai toda para o vidro de fora
    pressao(t, d) { solto(); abre(1); lado(t, d, 1.12, 0.86, 9.2, -0.78); dentro.visible = false; cena.add(ar, setas);
      for (let i = 0; i < NP; i++) { const c = (t * 0.55 + i / NP) % 1, a = sorte(i) * 6.283, q = Math.sqrt(sorte(i + 50)), z = misto(1.2, -1.2, c), f = Math.pow(Math.abs(z) / 1.2, 0.8), e = R * 0.5 * (1 - f) + f * (z > 0 ? 0.55 : 0.95);
        M.makeTranslation(FURO[0] + Math.cos(a) * q * e, misto(FURO[1], z > 0 ? -0.75 : -0.1, f) + Math.sin(a) * q * e * (z > 0 ? 0.6 : 1.25), z); ar.setMatrixAt(i, M); }
      ar.instanceMatrix.needsUpdate = true; const f = suave(prog(t, 0.6, 0.6)); setas.position.z = fora.position.z + 0.6 + 0.07 * Math.sin(t * 8); setas.scale.setScalar(Math.max(0.001, f));
      fora.children[0].material.color.set("#8fb4d8").lerp(new T.Color("#ff8a1f"), f * (0.75 + 0.25 * Math.sin(t * 8))); fora.children[0].material.opacity = 0.15 + 0.3 * f; etiqueta(carga, 0, B + 0.34, fora.position.z, prog(t, 0.9, 0.25)); },
    // o de fora quebra e o do meio assume
    reserva(t, d) { solto(); abre(1); lado(t, d, 0.75, 1.0, 9.6, -0.78); dentro.visible = false; const x = t - 0.55; fora.visible = x < 0; if (x >= 0) { cena.add(cacos); cacos.position.z = fora.position.z; }
      cacos.children.forEach((c) => { const { m, s } = c.userData, y = Math.max(0, x), v = 0.5 + 1.3 * sorte(s); c.position.set(m.x * (1 + y * 0.55 * v), m.y * (1 + y * 0.4 * v) - 0.9 * y * y, -y * 1.9 * v); c.rotation.set(y * 3 * (sorte(s + 9) - 0.5), y * 3 * (sorte(s + 19) - 0.5), y * 2 * (sorte(s + 29) - 0.5)); });
      if (x < 0) fora.position.x = 0.02 * Math.sin(t * 90); const g = suave(prog(t, 1.0, 0.4)); meio.children[0].material.color.set("#7fd4ff").lerp(new T.Color("#26d07c"), g); meio.children[0].material.opacity = 0.13 + 0.3 * g; meio.scale.setScalar(1 + 0.05 * Math.sin(Math.PI * prog(t, 1.0, 0.5)));
      etiqueta(seguro, 0, B + 0.36, 0, prog(t, 1.1, 0.25)); },
    // a janela embaçada limpa a partir do furo
    umidade(t, d) { naCabine(t); alvo.visible = false; cena.add(neblina); neblina.material.uniforms.forca.value = 1; neblina.material.uniforms.raio.value = misto(0.02, 3.4, suave(prog(t, 0.35, Math.max(1.6, d - 0.6)))); const x = suave(prog(t, 0, d)); olhar(misto(-0.9, -0.2, x) * k, misto(-0.5, 0.1, x), misto(5.6, 6.6, x) * k, 0, misto(-0.35, -0.05, x), 0); },
    // do furo de volta à janela inteira: emenda com o primeiro plano
    volta(t, d) { naCabine(t); pulsa(t); const x = suave(prog(t, 0, d)); olhar(misto(-0.2, -1.7, x) * k, misto(-0.72, 0.5, x), misto(2.5, 8.4, x) * k, 0, misto(-1.02, -0.05, x), 0); },
  } };
}
