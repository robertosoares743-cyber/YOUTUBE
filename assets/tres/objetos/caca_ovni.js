// Noite Oficial dos OVNIs, 19/05/1986: caça genérico de asa em delta, luzes sem forma (ninguém sabe o que eram) e a tela do radar.
import { prog, suave, chega, mola, misto, sorte, lim, solido, placa } from "../palco.js";

const N = 21, CORES = ["#ff5a3c", "#ffd23c", "#7dff9a", "#6fd0ff", "#ffffff", "#ff9a3c"];

export function montar({ T, cena, cam, p, k }) {
  const G = "varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}";
  const RUIDO = "float h(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}";
  // céu da noite: estrelas em cima, nuvens com o clarão das cidades embaixo
  const ceu = new T.Mesh(new T.PlaneGeometry(150, 150), new T.ShaderMaterial({ depthWrite: false, uniforms: { t: { value: 0 } }, vertexShader: G,
    fragmentShader: `varying vec2 v;uniform float t;${RUIDO}
      void main(){float y=(v.y-.5)*5.;vec3 c=mix(vec3(.10,.10,.26),vec3(.012,.014,.05),smoothstep(-.4,1.4,y));
        vec2 g=v*vec2(230.),i=floor(g),f=fract(g)-.5;float e=h(i);c+=step(.955,e)*smoothstep(.22,.0,length(f-.3*(vec2(h(i+3.),h(i+9.))-.5)))*(.35+.65*h(i+5.))*smoothstep(-.35,.2,y);
        float z=1./max(.05,.12-y*.55);vec2 q=vec2((v.x-.5)*10.*z*.5,z*2.4+t*.9);float m=smoothstep(.34,.66,fb(q*1.3))*smoothstep(.02,-.5,y);
        c=mix(c,mix(vec3(.10,.11,.24),vec3(.52,.40,.50),smoothstep(.4,.85,fb(q*1.3+.3))),m);c+=vec3(1.,.55,.22)*.30*exp(-9.*abs(y+.12))*(.6+.4*n(vec2(v.x*30.,1.)));
        gl_FragColor=vec4(pow(c,vec3(1.5)),1.);
        #include <colorspace_fragment>
      }` }));
  ceu.position.z = -60;

  // caça: nariz para -z
  const caca = new T.Group(), lata = new T.MeshPhysicalMaterial({ color: "#8b95a3", roughness: 0.42, metalness: 0.55, clearcoat: 0.3 }), escuro = new T.MeshStandardMaterial({ color: "#1b212b", roughness: 0.5, metalness: 0.6 });
  const perfil = [[0, -3.3], [0.05, -3.1], [0.16, -2.6], [0.29, -1.8], [0.38, -0.8], [0.42, 0.3], [0.42, 1.5], [0.36, 2.3], [0.3, 2.55]].map((q) => new T.Vector2(...q));
  const corpo = new T.Mesh(new T.LatheGeometry(perfil, 48), lata); corpo.rotation.x = Math.PI / 2; corpo.scale.set(1, 1, 0.92); caca.add(corpo);
  const chapa = (pts, esp, mat = lata) => new T.Mesh(solido(new T.Shape(pts.map((q) => new T.Vector2(...q))), esp, 0.02), mat);
  for (const s of [-1, 1]) {
    const asa = chapa([[0.25 * s, 0.9], [2.25 * s, -1.65], [2.3 * s, -1.95], [0.25 * s, -1.95]], 0.05); asa.rotation.x = -Math.PI / 2; asa.position.y = -0.1; caca.add(asa);
    const boca = new T.Mesh(new T.CylinderGeometry(0.2, 0.26, 1.7, 28), lata); boca.rotation.x = Math.PI / 2; boca.position.set(0.4 * s, -0.02, 0.1); boca.scale.set(0.8, 1, 1); caca.add(boca);
    const luz = new T.Mesh(new T.SphereGeometry(0.05, 14, 12), new T.MeshBasicMaterial({ color: s < 0 ? "#ff3030" : "#2dff6a", toneMapped: false })); luz.position.set(2.28 * s, -0.08, 1.8); caca.add(luz);
  }
  const leme = chapa([[-0.2, 0], [-1.7, 0], [-1.95, 1.25], [-1.55, 1.25]], 0.05); leme.rotation.y = Math.PI / 2; leme.position.set(0, 0.32, 0.5); caca.add(leme);
  const faixa = chapa([[-1.6, 1.0], [-1.92, 1.0], [-1.95, 1.2], [-1.6, 1.2]], 0.07, new T.MeshStandardMaterial({ color: p.destaque, roughness: 0.4 })); faixa.rotation.y = Math.PI / 2; faixa.position.copy(leme.position); caca.add(faixa);
  const vidro = new T.Mesh(new T.SphereGeometry(0.27, 32, 20), new T.MeshPhysicalMaterial({ color: "#0c1420", roughness: 0.05, metalness: 0.3, clearcoat: 1 })); vidro.scale.set(0.85, 0.85, 2.5); vidro.position.set(0, 0.27, -1.35); caca.add(vidro);
  const bocal = new T.Mesh(new T.CylinderGeometry(0.33, 0.3, 0.35, 36, 1, true), escuro); bocal.rotation.x = Math.PI / 2; bocal.position.z = 2.6; bocal.material.side = T.DoubleSide; caca.add(bocal);

  const halo = (() => { const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"), g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
    [[0, 1], [0.1, 0.95], [0.2, 0.45], [0.45, 0.13], [1, 0]].forEach(([a, o]) => g.addColorStop(a, `rgba(255,255,255,${o})`)); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new T.CanvasTexture(c); })();
  const brilho = (cor, tam) => { const s = new T.Sprite(new T.SpriteMaterial({ map: halo, color: cor, transparent: true, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); s.scale.setScalar(tam); return s; };
  const fogo = brilho("#ff8a2a", 1.9), miolo = brilho("#cfe4ff", 0.8); fogo.position.z = miolo.position.z = 2.85; caca.add(fogo, miolo);
  const luzes = new T.Group(); for (let i = 0; i < N; i++) { const g = new T.Group(); g.add(brilho(CORES[i % 6], 1), brilho("#ffffff", 0.42)); luzes.add(g); }
  const grande = new T.Group(); grande.add(brilho("#ffb03c", 5), brilho("#ffffff", 2.1));

  // radar: disco com grade, varredura e um ponto por objeto
  const pontos = [...Array(N)].map((_, i) => { const a = i * 2.39996 + 0.4, q = 0.22 + 0.66 * Math.sqrt((i + 0.5) / N); return new T.Vector2(Math.cos(a) * q, Math.sin(a) * q); });
  const tela = new T.Mesh(new T.CircleGeometry(2.3, 96), new T.ShaderMaterial({ transparent: true, uniforms: { g: { value: 0 }, vis: { value: 1 }, pts: { value: pontos }, so: { value: -1 }, forca: { value: 1 } }, vertexShader: G,
    fragmentShader: `varying vec2 v;uniform float g,vis,so,forca;uniform vec2 pts[${N}];
      void main(){vec2 q=(v-.5)*2.;float d=length(q),a=atan(q.y,q.x);vec3 c=vec3(.012,.07,.045)*(1.4-d);
        float l=0.;for(int i=1;i<5;i++)l+=smoothstep(.010,.0,abs(d-float(i)*.25+.01));l+=smoothstep(.007,.0,abs(q.x))+smoothstep(.007,.0,abs(q.y));c+=vec3(.10,.55,.32)*l*.55;
        float s=mod(g-a,6.28318)/6.28318;c+=vec3(.12,.95,.50)*pow(1.-s,7.)*.75*step(d,.985);
        for(int i=0;i<${N};i++){if(so>=0.&&float(i)!=so)continue;float r=length(q-pts[i]),w=mod(g-atan(pts[i].y,pts[i].x),6.28318)/6.28318,u=step(atan(pts[i].y,pts[i].x)+ (atan(pts[i].y,pts[i].x)<0.?6.28318:0.),g+.02);
          float o=(so>=0.?1.:u)*vis*(.45+.55*exp(-3.5*w));c+=(vec3(1.,.80,.25)*smoothstep(.040,.018,r)+vec3(1.,.55,.10)*.45*exp(-r*r*260.))*o;}
        gl_FragColor=vec4(pow(c,vec3(1.25))*1.6*forca,1.);
        #include <colorspace_fragment>
      }` }));
  const aro = new T.Mesh(new T.TorusGeometry(2.36, 0.13, 24, 120), new T.MeshPhysicalMaterial({ color: "#2a3240", roughness: 0.35, metalness: 0.7, clearcoat: 0.6 })), base = new T.Mesh(new T.CylinderGeometry(2.45, 2.6, 0.5, 90), escuro);
  base.rotation.x = Math.PI / 2; base.position.z = -0.32; const radar = new T.Group(); radar.add(tela, aro, base);

  const conta = placa("21 objetos", { fundo: "#7a4b00", altura: 0.46 }), sim = { fundo: "#0e7a43", altura: 0.42 }, nao = { fundo: "#a32020", altura: 0.42 };
  const rot = { ve: placa("o piloto vê", sim), cego: placa("o piloto não vê", nao), tem: placa("o radar mostra", sim), nada: placa("o radar não mostra", nao), sumiu: placa("sumiu", { fundo: "#a32020", altura: 0.5 }) };
  const etiqueta = (s, x, y, z, a) => { cena.add(s); s.material.opacity = lim(a); s.position.set(x, y, z); };
  const olhar = (x, y, z, ax, ay, az) => { cam.position.set(x, y, z); cam.lookAt(ax, ay, az); (cam.userData.foco ||= new T.Vector3()).set(ax, ay, az); };
  const largo = 1 / k;                                                        // tela deitada: abre para os lados
  const noite = (t) => { cena.add(ceu); ceu.material.uniforms.t.value = t; };
  const voa = (t, x, y, z, rola) => { cena.add(caca); caca.position.set(x, y + 0.05 * Math.sin(t * 5), z); caca.rotation.set(0.06, 0, rola + 0.03 * Math.sin(t * 3.1)); const f = 0.9 + 0.12 * Math.sin(t * 61) + 0.06 * Math.sin(t * 97); fogo.scale.setScalar(1.9 * f); miolo.scale.setScalar(0.8 * f); };
  const enxame = (t, y0) => { cena.add(luzes); luzes.children.forEach((g, i) => {
    const s = t * (0.7 + 0.5 * sorte(i)) + sorte(i + 7) * 9, passo = Math.floor(s), f = suave(lim((s - passo) * 2.2)), q = (n) => [(sorte(i * 13 + n * 5) - 0.5) * 1.5, (sorte(i * 17 + n * 3) - 0.5) * 1.1], a = q(passo), b = q(passo + 1);  // para e muda de rumo de repente
    g.position.set(((i % 5) - 2) * 1.55 * largo + misto(a[0], b[0], f), y0 + (Math.floor(i / 5) - 1.6) * 1.25 * k + misto(a[1], b[1], f), -13 - 4 * sorte(i + 3));
    const w = 1.5 + 0.7 * sorte(i + 11) + 0.25 * Math.sin(t * 9 + i); g.children[0].scale.setScalar(w); g.children[1].scale.setScalar(w * 0.42); g.children[0].material.color.set(CORES[(i + passo) % 6]); }); };

  return { planos: {
    // o caça de costas para nós, atrás das 21 luzes
    perseguicao(t, d) { noite(t); enxame(t, 3.1 * k); const x = chega(prog(t, 0, Math.max(2.6, d))); voa(t, misto(0.7, 0, x), misto(-1.0, -0.9, x), misto(-1.0, -4.4, x), misto(-0.55, 0.12, x)); olhar(misto(2.4, -0.5, x), misto(1.2, 1.0, x), 11.5, 0, misto(0.5, 0.9, x), -6); },
    // a varredura acende os 21 pontos
    radar(t, d) { cena.add(radar); tela.material.uniforms.g.value = 0.6 + 6.6 * suave(prog(t, 0, Math.max(1.8, d - 0.9))) + t * 0.5; const x = suave(prog(t, 0, d)); radar.rotation.set(misto(-0.85, -0.42, x), misto(-0.35, 0.18, x), 0); olhar(0, 0, misto(14.6, 13.4, x) * (k < 1 ? 0.7 : 1), 0, 0, 0); etiqueta(conta, 0, k < 1 ? 2.6 : 3.05, 0.6, prog(t, Math.max(1.1, d - 1.4), 0.25)); },
    // o caça chega perto e a luz salta para longe
    some(t, d) { noite(t); const s = Math.max(0.9, d * 0.5), x = suave(prog(t, 0, s)), f = chega(prog(t, s, 0.28)); cena.add(grande); grande.position.set(misto(0.2, 5.5 * largo, f), misto(1.5, 5.4, f), misto(-7, -38, f)); grande.scale.setScalar((1 + 0.08 * Math.sin(t * 23)) * misto(1, 0.7, f)); grande.children.forEach((c) => (c.material.opacity = 1 - prog(t, s + 0.2, 0.15)));
      voa(t, misto(-0.6, 0, x), misto(-1.5, -0.8, x), misto(0.6, -4.4, x), misto(0.3, -0.05, x) - 0.5 * suave(prog(t, s + 0.15, 0.7))); olhar(misto(-1.6, 1.3, suave(prog(t, 0, d))), 1.3, 11, 0, 0.7, -5); etiqueta(rot.sumiu, 0, 3.2, -3, prog(t, s + 0.3, 0.2)); },
    // o que o piloto via o radar não mostrava, e o contrário
    desencontro(t, d) { cena.add(radar, grande); const v = suave(prog(t, d * 0.5 - 0.12, 0.24)); radar.scale.setScalar(0.62); radar.position.set(0, -0.85, 0); radar.rotation.set(-0.5, 0.25 * Math.sin(t * 0.9), 0); Object.assign(tela.material.uniforms.so, { value: 4 }); tela.material.uniforms.g.value = 1 + t * 4.2; tela.material.uniforms.vis.value = v;
      grande.position.set(0.25 * Math.sin(t * 2.3), 1.75, 0.3); grande.scale.setScalar(0.42 * (1 + 0.1 * Math.sin(t * 19))); grande.children.forEach((c) => (c.material.opacity = 1 - v)); olhar(misto(-0.8, 0.8, suave(prog(t, 0, d))), 0.3, 10.4 * (k < 1 ? 0.85 : 1), 0, 0.1, 0);
      const a = prog(t, 0.1, 0.2) * lim(1 - 2 * v), b = lim(2 * v - 1); etiqueta(rot.ve, 0, 2.45, 0.6, a); etiqueta(rot.nada, 0, 0.9, 1.2, a); etiqueta(rot.cego, 0, 2.45, 0.6, b); etiqueta(rot.tem, 0, 0.9, 1.2, b); },
    // das luzes de volta ao caça: emenda com o primeiro plano
    volta(t, d) { noite(t); enxame(t + 5, 3.1 * k); const x = suave(prog(t, 0, d)); voa(t, misto(0, 0.7, x), misto(-0.9, -1.0, x), misto(-4.4, -1.0, x), misto(0.12, -0.55, x)); olhar(misto(-0.5, 2.4, x), misto(1.0, 1.2, x), 11.5, 0, misto(0.9, 0.5, x), -6); },
  } };
}
