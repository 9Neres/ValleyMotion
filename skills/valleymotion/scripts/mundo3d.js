// Mundo 3D sem Blender: three.js no navegador, fotografado quadro a quadro pelo tres.py.
// A página define window.quadro=t=>{...} (função pura do tempo; pode devolver marcas {nome:[x,y,tamanho]}) e, no fim, window.pronto=true.
import * as T from 'three';
import { SVGLoader } from 'three/addons/loaders/SVGLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export { T };
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, k) => a + (b - a) * k;
export const rnd = (i) => {
  const s = Math.sin(i * 127.1 + 11.7) * 43758.5453;
  return s - Math.floor(s);
};
export const suave = (k) => (k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2);
export const P = (t, at, dur, ease = suave) => ease(clamp((t - at) / dur));
// assenta: passa do ponto e volta, como cartolina que acabou de ser dobrada
export const assenta = (k, forca = 1.5) => (k >= 1 ? 1 : 1 + (forca + 1) * (k - 1) ** 3 + forca * (k - 1) ** 2);

// Uma luz por mundo. elev/azim em graus; sombra nunca é preta: recebe a cor do céu.
export const LUZ = {
  'hora-dourada': { elev: 24, azim: -52, sol: '#ffc98a', forca: 3.4, ceu: '#f6d9c0', chao: '#b98a78', cheia: 1.5, nevoa: [16, 60], exp: 1 },
  manha: { elev: 42, azim: -38, sol: '#fff0d2', forca: 3, ceu: '#cfe6f2', chao: '#b9c49a', cheia: 1.7, nevoa: [20, 80], exp: 1 },
  nublado: { elev: 65, azim: -20, sol: '#eef2f6', forca: 1.3, ceu: '#dfe4e8', chao: '#a9a7a2', cheia: 2.6, nevoa: [12, 46], exp: 1 },
  noite: { elev: 38, azim: 40, sol: '#a9c1ff', forca: 1.7, ceu: '#172244', chao: '#2b2440', cheia: 1, nevoa: [12, 48], exp: 1.1 },
  estudio: { elev: 48, azim: -35, sol: '#ffffff', forca: 2.6, ceu: '#f4f2ee', chao: '#d8d3ca', cheia: 1.9, nevoa: null, exp: 1 },
};

let fibraTex;
function fibra() {
  if (fibraTex) return fibraTex;
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const x = c.getContext('2d'),
    d = x.createImageData(256, 256);
  for (let i = 0; i < 65536; i++) d.data.set([...Array(3).fill(232 + rnd(i) * 23), 255], i * 4);
  x.putImageData(d, 0, 0);
  for (let i = 0; i < 260; i++) {
    x.strokeStyle = rnd(i) > 0.5 ? '#ffffff66' : '#00000012';
    x.beginPath();
    x.moveTo(rnd(i + 0.1) * 256, rnd(i + 0.2) * 256);
    x.lineTo(rnd(i + 0.1) * 256 + rnd(i + 0.3) * 24 - 12, rnd(i + 0.2) * 256 + rnd(i + 0.4) * 24 - 12);
    x.stroke();
  }
  fibraTex = new T.CanvasTexture(c);
  fibraTex.wrapS = fibraTex.wrapT = T.RepeatWrapping;
  fibraTex.colorSpace = T.SRGBColorSpace;
  return fibraTex;
}
const guardados = {};
// papel(cor): cartolina fosca com fibra. aceso: a cor sai chapada, sem luz (sol, janela acesa).
export function papel(cor, { aceso = false, rep = 0.5 } = {}) {
  const k = cor + aceso + rep;
  if (guardados[k]) return guardados[k];
  if (aceso) return (guardados[k] = new T.MeshBasicMaterial({ color: cor, side: T.DoubleSide, fog: false, toneMapped: false }));
  const m = fibra().clone();
  m.repeat.set(rep, rep);
  return (guardados[k] = new T.MeshStandardMaterial({ color: cor, map: m, bumpMap: m, bumpScale: 0.6, roughness: 1, side: T.DoubleSide }));
}

// mundo: cena, câmera, uma luz principal com sombra e o preenchimento do céu.
export function mundo({ w = 1080, h = 1920, luz = 'hora-dourada', fov = 32, alcance = 16 } = {}) {
  const L = typeof luz === 'string' ? LUZ[luz] : luz,
    r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
  r.setPixelRatio(1);
  r.setSize(w, h);
  r.shadowMap.enabled = true;
  r.shadowMap.type = T.PCFSoftShadowMap;
  r.toneMapping = T.NoToneMapping;
  document.body.style.margin = 0;
  document.body.append(r.domElement);
  const cena = new T.Scene();
  cena.background = new T.Color(L.ceu);
  if (L.nevoa) cena.fog = new T.Fog(L.ceu, ...L.nevoa);
  const sol = new T.DirectionalLight(L.sol, L.forca * 0.8 * L.exp),
    e = (L.elev * Math.PI) / 180,
    a = (L.azim * Math.PI) / 180,
    dir = new T.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
  sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -alcance, right: alcance, top: alcance, bottom: -alcance, near: 1, far: 90 });
  sol.shadow.radius = 5;
  sol.shadow.bias = -0.0006;
  sol.shadow.normalBias = 0.03;
  cena.add(sol, sol.target, new T.HemisphereLight(L.ceu, L.chao, L.cheia * L.exp));
  const camera = new T.PerspectiveCamera(fov, w / h, 0.1, 300),
    v = new T.Vector3();
  const M = {
    cena, camera, sol, r, w, h,
    // foco: a sombra acompanha o trecho do mundo que está em quadro
    foco(x = 0, y = 0, z = 0) {
      sol.target.position.set(x, y, z);
      sol.position.set(x, y, z).addScaledVector(dir, 40);
    },
    olha(px, py, pz, ax, ay, az) {
      camera.position.set(px, py, pz);
      // olhando quase a pino, o topo do quadro aponta para o fundo da cena; sem isso a imagem gira sozinha
      const v0 = Math.abs(py - ay),
        h0 = Math.hypot(px - ax, pz - az);
      camera.up.set(0, 1, -4 * Math.max(0, (v0 - h0) / (v0 + h0 + 1e-9)));
      camera.lookAt(ax, ay, az);
      camera.updateMatrixWorld();
    },
    // marca: onde um ponto do mundo cai na tela, para o 2D pousar em cima
    marca(o, raio = 0) {
      o.isVector3 ? v.copy(o) : o.getWorldPosition(v);
      const p = v.clone().applyMatrix4(camera.matrixWorldInverse),
        q = v.clone().project(camera);
      return [(q.x * 0.5 + 0.5) * w, (0.5 - q.y * 0.5) * h, (raio / -p.z / Math.tan((camera.fov * Math.PI) / 360)) * (h / 2), p.z < 0 ? 1 : 0];
    },
    pinta() {
      r.render(cena, camera);
    },
  };
  M.foco();
  return M;
}

const sombreia = (m) => ((m.castShadow = m.receiveShadow = true), m);
// recorte: caminho SVG vira cartolina com espessura. Desenhe com a base em y=0 e a altura em y negativo; esc: unidades do mundo por px.
// camadas: [{d,cor,z}] cola uma folha sobre a outra.
export function recorte(camadas, { esc = 0.01, esp = 0.05, vao = 0.05 } = {}) {
  const g = new T.Group();
  (Array.isArray(camadas) ? camadas : [camadas]).forEach(({ d, cor, z, aceso }, i) => {
    const F = SVGLoader.createShapes(new SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${d}"/></svg>`).paths[0]),
      e = aceso ? 0.01 : esp,
      geo = new T.ExtrudeGeometry(F, { depth: e / esc, bevelEnabled: false, curveSegments: 14 });
    geo.scale(esc, -esc, esc);
    const ix = geo.index,
      pos = geo.attributes.position;
    // virar o eixo y inverte as faces: troca dois vértices de cada triângulo
    if (!ix) for (const at of [pos, geo.attributes.uv]) for (let k = 0; k < at.count; k += 3) for (let c = 0; c < at.itemSize; c++) { const a = (k + 1) * at.itemSize + c, b = (k + 2) * at.itemSize + c, tmp = at.array[a]; at.array[a] = at.array[b]; at.array[b] = tmp; }
    const uv = geo.attributes.uv;
    for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) * esc, uv.getY(k) * esc);
    geo.computeVertexNormals();
    const borda = '#' + new T.Color(cor).multiplyScalar(0.72).getHexString(),
      m = sombreia(new T.Mesh(geo, [papel(cor, { aceso }), papel(borda, { aceso })]));
    if (aceso) m.castShadow = m.receiveShadow = false;
    m.position.z = z ?? i * vao;
    g.add(m);
  });
  return g;
}
// folha: painel reto w×h com a dobra embaixo
export const folha = (w, h, cor, o) => recorte({ d: `M${-w * 50} 0V${-h * 100}H${w * 50}V0Z`, cor }, o);
// empe: prende qualquer peça num vinco no chão. k=0 deitada (desenho na mesa), 1 em pé.
export function empe(peca, x = 0, z = 0, giro = 0) {
  const g = new T.Group(),
    v = new T.Group();
  v.add(peca);
  g.add(v);
  g.position.set(x, 0.02, z);
  g.rotation.y = giro;
  g.abre = (k) => ((v.rotation.x = (-(1 - k) * Math.PI) / 2), g);
  return g.abre(0);
}
// arvore: duas cartas cruzadas; a segunda gira em torno do tronco enquanto a primeira sobe
export function arvore({ h = 3, copa = '#5f8f6b', tronco = '#7a5236', tipo = 'redonda' } = {}) {
  const H = h * 100,
    C = tipo === 'pinheiro' ? [0.18, 0.42, 0.66].map((y, i) => `M${-H * (0.3 - i * 0.07)} ${-H * y}L0 ${-H * (y + 0.36)}L${H * (0.3 - i * 0.07)} ${-H * y}Z`) : [`M0 ${-H}C${H * 0.24} ${-H} ${H * 0.34} ${-H * 0.8} ${H * 0.3} ${-H * 0.62}C${H * 0.34} ${-H * 0.42} ${H * 0.16} ${-H * 0.3} 0 ${-H * 0.32}C${-H * 0.16} ${-H * 0.3} ${-H * 0.34} ${-H * 0.42} ${-H * 0.3} ${-H * 0.62}C${-H * 0.34} ${-H * 0.8} ${-H * 0.24} ${-H} 0 ${-H}Z`],
    carta = () => recorte([{ d: `M${-H * 0.035} 0L${-H * 0.025} ${-H * 0.5}H${H * 0.025}L${H * 0.035} 0Z`, cor: tronco }, ...C.map((d) => ({ d, cor: copa }))], { vao: 0.02 }),
    g = new T.Group(),
    a = carta(),
    b = carta();
  g.add(a, b);
  g.cruza = (k) => ((b.rotation.y = (k * Math.PI) / 2), g);
  return g.cruza(1);
}
// casa: planta aberta no chão que se fecha em caixa. abre(k): paredes até 0.6, telhado depois.
export function casa({ w = 2.4, h = 1.6, p = 2, parede = '#fbf4ea', telhado = '#a52a44', porta = '#7a3b2c', janela = '#ffd98a' } = {}) {
  const g = new T.Group(),
    pico = w * 0.42,
    X = w * 50,
    H = h * 100,
    frente = recorte([{ d: `M${-X} 0V${-H}L0 ${-H - pico * 100}L${X} ${-H}V0Z`, cor: parede }, { d: `M${-X * 0.24} 0V${-H * 0.56}H${X * 0.24}V0Z`, cor: porta }, ...[-1, 1].map((s) => ({ d: `M${s * X * 0.62 - 17} ${-H * 0.42}h34v-40h-34z`, cor: janela, aceso: true, z: 0.056 }))]),
    tras = recorte({ d: `M${-X} 0V${-H}L0 ${-H - pico * 100}L${X} ${-H}V0Z`, cor: parede }),
    F = new T.Group(),
    B = new T.Group(),
    lados = [-1, 1].map((s) => {
      const l = new T.Group(),
        m = folha(p, h, parede),
        t = new T.Group(),
        ag = Math.hypot(w / 2, pico),
        tt = folha(p + 0.4, ag + 0.28, telhado);
      m.rotation.y = tt.rotation.y = (s * Math.PI) / 2;
      t.position.y = h;
      t.add(tt);
      l.add(m, t);
      l.position.set((s * w) / 2, 0, -p / 2);
      g.add(l);
      return { l, t, s };
    });
  F.add(frente);
  B.add(tras);
  B.position.z = -p;
  g.add(F, B);
  const giro = Math.atan2(w / 2, pico);
  g.abre = (k) => {
    const a = assenta(clamp(k / 0.65)),
      b = assenta(clamp((k - 0.5) / 0.5), 1.1);
    F.rotation.x = ((1 - a) * Math.PI) / 2;
    B.rotation.x = (-(1 - a) * Math.PI) / 2;
    lados.forEach(({ l, t, s }) => {
      l.rotation.z = (-s * (1 - a) * Math.PI) / 2;
      t.rotation.z = s * giro * b;
    });
    return g;
  };
  return g.abre(1);
}
// serra: silhueta de montanha em papel rasgado, para as camadas do fundo
export function serra(w, h, cor, s = 1, picos = 5) {
  const n = picos * 6;
  let d = `M${-w * 50} 0`;
  for (let i = 0; i <= n; i++) {
    const u = (i / n) * picos,
      k = Math.abs((u % 1) - 0.5) * 2,
      topo = lerp(0.55, 1, rnd(Math.round(u) + s * 9)) * (1 - k * 0) * lerp(0.42, 1, 1 - Math.abs(((u + rnd(s)) % 1) - 0.5) * 2);
    d += `L${lerp(-w * 50, w * 50, i / n).toFixed(1)} ${(-h * 100 * (topo + (rnd(i + s * 31) - 0.5) * 0.06)).toFixed(1)}`;
  }
  return recorte({ d: d + `L${w * 50} 0Z`, cor });
}

// ===== Maquete de blocos: plástico, tijolos, mesa de madeira e luz de estúdio =====
const plast = {};
export function plastico(cor, { brilho = 0.32, luz = 0 } = {}) {
  const k = cor + brilho + luz;
  return (plast[k] ??= new T.MeshStandardMaterial({ color: cor, roughness: brilho, emissive: luz ? cor : '#000000', emissiveIntensity: luz }));
}
export const bloco = (w, h, d, cor, { r = 0.04, ...o } = {}) => sombreia(new T.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01)), cor.isMaterial ? cor : plastico(cor, o)));
export const cil = (r, h, cor, { r2 = r, n = 36, ...o } = {}) => sombreia(new T.Mesh(new T.CylinderGeometry(r2, r, h, n), cor.isMaterial ? cor : plastico(cor, o)));
export const bola = (r, cor, o) => sombreia(new T.Mesh(new T.SphereGeometry(r, 32, 24), cor.isMaterial ? cor : plastico(cor, o)));
// tijolo: nx por nz pinos, base em y=0
export function tijolo(nx, nz, cor, { u = 0.2, h = 0.24, ...o } = {}) {
  const g = new T.Group(),
    b = bloco(nx * u - 0.008, h - 0.006, nz * u - 0.008, cor, { r: 0.014, ...o });
  b.position.y = h / 2;
  g.add(b);
  const m = new T.InstancedMesh(new T.CylinderGeometry(u * 0.3, u * 0.3, u * 0.2, 20), plastico(cor, o), nx * nz),
    M4 = new T.Matrix4();
  for (let i = 0; i < nx * nz; i++) m.setMatrixAt(i, M4.makeTranslation(((i % nx) - (nx - 1) / 2) * u, h + u * 0.08, (Math.floor(i / nx) - (nz - 1) / 2) * u));
  g.add(sombreia(m));
  return g;
}
// madeira: tábuas com veio, sem arquivo de imagem
export function madeira(clara = '#a8703f', escura = '#6d4222', { tabuas = 5, rep = [1, 1] } = {}) {
  const c = document.createElement('canvas');
  c.width = c.height = 1024;
  const x = c.getContext('2d'),
    a = new T.Color(clara),
    b = new T.Color(escura);
  for (let p = 0; p < tabuas; p++) {
    const y0 = (p * 1024) / tabuas,
      H = 1024 / tabuas,
      base = a.clone().lerp(b, rnd(p + 3) * 0.35);
    x.fillStyle = '#' + base.getHexString();
    x.fillRect(0, y0, 1024, H);
    for (let i = 0; i < 90; i++) {
      const y = y0 + rnd(i + p * 100) * H,
        f = 3 + rnd(i + 0.3) * 9;
      x.strokeStyle = `rgba(${[b.r, b.g, b.b].map((v) => Math.round(v * 200)).join()},${0.05 + rnd(i + 0.7) * 0.16})`;
      x.lineWidth = 0.6 + rnd(i + 0.9) * 2.4;
      x.beginPath();
      for (let q = 0; q <= 1024; q += 32) x.lineTo(q, clamp(y + Math.sin(q / 170 + p * 2 + i * 0.05) * f, y0, y0 + H));
      x.stroke();
    }
    x.fillStyle = 'rgba(20,10,4,.55)';
    x.fillRect(0, y0, 1024, 3);
  }
  const t = new T.CanvasTexture(c);
  t.colorSpace = T.SRGBColorSpace;
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.repeat.set(...rep);
  t.anisotropy = 8;
  return new T.MeshStandardMaterial({ map: t, bumpMap: t, bumpScale: 0.8, roughness: 0.44 });
}
// mesa: tampo com quina arredondada e quatro pés; o tampo fica em y=0
export function mesa({ w = 7, d = 4.4, h = 0.28, pe = 3.4, mat = madeira() } = {}) {
  const g = new T.Group(),
    t = bloco(w, h, d, mat, { r: 0.09 });
  t.position.y = -h / 2;
  g.add(t);
  for (const x of [-1, 1])
    for (const z of [-1, 1]) {
      const p = cil(0.13, pe, mat, { r2: 0.2 });
      p.position.set(x * (w / 2 - 0.4), -h - pe / 2, z * (d / 2 - 0.4));
      g.add(p);
    }
  return g;
}
// contato: escurecido suave onde um objeto encosta na mesa; sem ele, tudo parece flutuar. Baixe .material.opacity quando ele sai do chão.
export function contato(w, d, forca = 0.5) {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const x = c.getContext('2d'),
    g = x.createRadialGradient(64, 64, 6, 64, 64, 64);
  g.addColorStop(0, '#000');
  g.addColorStop(0.45, '#0009');
  g.addColorStop(1, '#0000');
  x.fillStyle = g;
  x.fillRect(0, 0, 128, 128);
  const m = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, opacity: forca, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  m.position.y = 0.006;
  return m;
}
// foto: cartão com moldura; url precisa estar na pasta do filme. Devolve o grupo e .pronta (promessa)
export function foto(url, { w = 1.2, prop = 1.5, borda = 0.05 } = {}) {
  const g = new T.Group(),
    h = w / prop,
    m = new T.MeshStandardMaterial({ roughness: 0.5 }),
    p = new T.Mesh(new T.PlaneGeometry(w, h), m);
  g.add(bloco(w + borda * 2, h + borda * 2, 0.025, '#ffffff', { r: 0.012, brilho: 0.6 }));
  p.position.z = 0.0145;
  p.receiveShadow = true;
  g.add(p);
  g.pronta = new T.TextureLoader().loadAsync(url).then((t) => {
    t.colorSpace = T.SRGBColorSpace;
    t.anisotropy = 8;
    m.map = t;
    m.needsUpdate = true;
  });
  g.w = w;
  g.h = h;
  return g;
}
// estudio: liga reflexo de estúdio e a foto por camadas. M.foto({n,foco,abertura,area}) soma n exposições com luz e lente deslocadas:
// sombra macia de verdade, desfoque de lente e borda lisa. n=1 para conferir, 6 a 10 no final.
export function estudio(M, { reflexo = 0.55, exposicao = 1.05 } = {}) {
  const r = M.r,
    pm = new T.PMREMGenerator(r);
  M.cena.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture;
  M.cena.environmentIntensity = reflexo;
  r.shadowMap.type = T.PCFShadowMap;
  r.toneMapping = T.ACESFilmicToneMapping;
  r.toneMappingExposure = exposicao;
  const op = { type: T.HalfFloatType, depthBuffer: true },
    A = new T.WebGLRenderTarget(M.w, M.h, { ...op, depthTexture: new T.DepthTexture(M.w, M.h) }),
    S = new T.WebGLRenderTarget(M.w, M.h, { ...op, depthBuffer: false }),
    cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1),
    quad = (frag, extra) => {
      const m = new T.ShaderMaterial({ uniforms: { a: { value: null }, k: { value: 1 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: frag, depthTest: false, depthWrite: false, ...extra }),
        c = new T.Scene();
      c.add(new T.Mesh(new T.PlaneGeometry(2, 2), m));
      return { m, c };
    },
    // cada exposição ganha um borrão curto conforme a distância do foco: preenche o vão entre as lentes e some o fantasma
    soma = quad(`uniform sampler2D a,z;uniform float k,foco,lente,perto,longe,ang;uniform vec2 px;varying vec2 u;
float dist(vec2 p){float d=texture2D(z,p).r;return perto*longe/(longe-d*(longe-perto));}
void main(){float d=dist(u),c=min(lente*abs(d-foco)/d,26.);vec3 s=min(texture2D(a,u).rgb,vec3(12.));float t=1.;
if(c>.7)for(int i=0;i<10;i++){float f=float(i),g=f*2.39996+ang,q=sqrt((f+.5)/10.)*c;vec2 p=u+vec2(cos(g),sin(g))*q*px;float e=step(d-.6,dist(p));s+=min(texture2D(a,p).rgb,vec3(12.))*e;t+=e;}
gl_FragColor=vec4(s/t*k,1.);}`, { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, toneMapped: false }),
    fim = quad('uniform sampler2D a;uniform float k;varying vec2 u;void main(){vec3 c=texture2D(a,u).rgb;vec2 q=u-.5;c*=1.-dot(q,q)*k;gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}');
  M.foto = ({ n = 8, foco = 8, abertura = 0.05, area = 5, vinheta = 0.7 } = {}) => {
    const c = M.camera,
      P0 = c.position.clone(),
      Q0 = c.quaternion.clone(),
      L0 = M.sol.position.clone(),
      dir = new T.Vector3(0, 0, -1).applyQuaternion(Q0),
      dx = new T.Vector3(1, 0, 0).applyQuaternion(Q0),
      dy = new T.Vector3(0, 1, 0).applyQuaternion(Q0),
      alvo = P0.clone().addScaledVector(dir, foco);
    r.setRenderTarget(S);
    r.setClearColor(0, 0);
    r.clear();
    r.autoClear = true;
    for (let i = 0; i < n; i++) {
      const a = i * 2.39996,
        q = Math.sqrt((i + 0.5) / n),
        ox = n > 1 ? Math.cos(a) * q : 0,
        oy = n > 1 ? Math.sin(a) * q : 0,
        lx = n > 1 ? Math.cos(a * 1.7 + 1) * Math.sqrt((((i * 3) % n) + 0.5) / n) : 0,
        lz = n > 1 ? Math.sin(a * 1.7 + 1) * Math.sqrt((((i * 3) % n) + 0.5) / n) : 0;
      c.position.copy(P0).addScaledVector(dx, ox * abertura).addScaledVector(dy, oy * abertura);
      c.lookAt(alvo);
      c.setViewOffset(M.w, M.h, ((i * 0.618) % 1) - 0.5, ((i * 0.382 + 0.25) % 1) - 0.5, M.w, M.h);
      M.sol.position.set(L0.x + lx * area, L0.y, L0.z + lz * area);
      r.setRenderTarget(A);
      r.render(M.cena, c);
      soma.m.uniforms.a.value = A.texture;
      const U = soma.m.uniforms;
      U.k.value = 1 / n;
      U.z = { value: A.depthTexture };
      U.foco = { value: foco };
      U.perto = { value: c.near };
      U.longe = { value: c.far };
      U.ang = { value: a };
      U.px = { value: new T.Vector2(1 / M.w, 1 / M.h) };
      U.lente = { value: n > 1 ? ((abertura / foco / Math.tan((c.fov * Math.PI) / 360)) * M.h) / 2 / Math.sqrt(n) * 1.25 : 0 };
      r.autoClear = false;
      r.setRenderTarget(S);
      r.render(soma.c, cam);
      r.autoClear = true;
    }
    r.setRenderTarget(null);
    fim.m.uniforms.a.value = S.texture;
    fim.m.uniforms.k.value = vinheta;
    r.render(fim.c, cam);
    c.clearViewOffset();
    c.position.copy(P0);
    c.quaternion.copy(Q0);
    c.updateMatrixWorld();
    M.sol.position.copy(L0);
  };
  return M;
}
