// Motor determinístico: tudo é função de t (segundos). Nada de CSS animation, setTimeout ou Math.random.
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  lerp = (a, b, k) => a + (b - a) * k;
const E = {
  lin: (x) => x,
  outExpo: (x) => (x >= 1 ? 1 : 1 - 2 ** (-10 * x)),
  inExpo: (x) => (x <= 0 ? 0 : 2 ** (10 * x - 10)),
  inOut: (x) => (x < 0.5 ? 8 * x ** 4 : 1 - (-2 * x + 2) ** 4 / 2),
  outCubic: (x) => 1 - (1 - x) ** 3,
  inCubic: (x) => x ** 3,
  outBack: (x) => 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2,
  spring: (x) => (x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.exp(-6 * x) * Math.cos(11 * x) * (1 - x)),
};
const P = (t, start, dur, ease = E.outExpo) => ease(clamp((t - start) / dur));
const beat = (n, bpm = 120) => (n * 60) / bpm;
const rnd = (i) => {
  const s = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};
const $ = (s) => document.querySelector(s);
function show(el, t, a, b) {
  const on = t >= a && t < b;
  el.style.display = on ? '' : 'none';
  return on;
}
function put(el, { x = 0, y = 0, s = 1, sx = 1, sy = 1, r = 0, o = 1, blur = 0 } = {}) {
  el.style.transform = `translate(${x}px,${y}px) rotate(${r}deg) scale(${s * sx},${s * sy})`;
  el.style.opacity = o;
  el.style.filter = blur > 0.2 ? `blur(${blur}px)` : 'none';
}
// Blur direcional proporcional à velocidade. fn(t) devolve {x,y,s,r}.
let _f = 0;
function moveBlur(el, fn, t, shutter = 0.35, fps = 30) {
  const a = fn(t),
    b = fn(t - 1 / fps);
  put(el, a);
  const bx = Math.min(
      60,
      Math.abs((a.x || 0) - (b.x || 0)) * shutter + Math.abs((a.s ?? 1) - (b.s ?? 1)) * 120 * shutter,
    ),
    by = Math.min(60, Math.abs((a.y || 0) - (b.y || 0)) * shutter);
  if (bx + by < 1.5) {
    el.style.filter = 'none';
    return;
  }
  if (!el._fb) {
    const id = 'mb' + _f++;
    document.body.insertAdjacentHTML(
      'beforeend',
      `<svg width="0" height="0" style="position:absolute"><filter id="${id}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="0 0"/></filter></svg>`,
    );
    el._fb = $('#' + id + ' feGaussianBlur');
    el._id = id;
  }
  el._fb.setAttribute('stdDeviation', `${bx.toFixed(1)} ${by.toFixed(1)}`);
  el.style.filter = `url(#${el._id})`;
}
function split(el, by = 'char') {
  if (el._u) return el._u;
  const txt = el.textContent;
  el.textContent = '';
  el._u = [];
  const box = document.createElement('span');
  el.append(box); // o wrapper preserva os espaços quando el é flex

  txt.split(/(\s+)/).forEach((w) => {
    if (/^\s+$/.test(w)) {
      box.append(' ');
      return;
    }
    const ws = document.createElement('span');
    ws.style.cssText = 'display:inline-block;white-space:nowrap';
    box.append(ws);
    if (by === 'word') {
      ws.textContent = w;
      el._u.push(ws);
    } else
      [...w].forEach((c) => {
        const s = document.createElement('span');
        s.style.display = 'inline-block';
        s.textContent = c;
        ws.append(s);
        el._u.push(s);
      });
  });
  return el._u;
}
// Entrada: letra a letra, fade + blur + leve subida. Saída opcional na mesma direção.
function text(
  el,
  t,
  { at = 0, out = null, by = 'char', stagger = 0.025, dur = 0.28, y = 14, blur = 12, ease = E.outCubic } = {},
) {
  split(el, by).forEach((s, i) => {
    const k = P(t, at + i * stagger, dur, ease),
      q = out == null ? 0 : P(t, out + i * stagger * 0.5, 0.18, E.inCubic);
    put(s, { y: lerp(y, 0, k) - q * y, o: k * (1 - q), blur: lerp(blur, 0, k) + q * blur });
  });
}
function type(el, t, { at = 0, cps = 22, txt = el.dataset.txt || (el.dataset.txt = el.textContent) } = {}) {
  const n = clamp(Math.floor((t - at) * cps) + 1, 0, txt.length);
  const blink = n < txt.length || Math.floor(t * 2.5) % 2 === 0;
  el.innerHTML = '';
  el.append(txt.slice(0, t < at ? 0 : n));
  const c = document.createElement('i');
  c.className = 'caret';
  c.style.opacity = t >= at && blink ? 1 : 0;
  el.append(c);
}
// Dissolve em blocos (canvas cobre a tela). k 0→1 preenche; origem em fração da tela.
function pixels(cv, k, { color = '#000', size = 60, ox = 0.5, oy = 0.5, noise = 0.35 } = {}) {
  const c = cv.getContext('2d'),
    W = cv.width,
    H = cv.height;
  c.clearRect(0, 0, W, H);
  if (k <= 0) return;
  c.fillStyle = color;
  if (k >= 1) {
    c.fillRect(0, 0, W, H);
    return;
  }
  const nx = Math.ceil(W / size),
    ny = Math.ceil(H / size),
    D = Math.hypot(Math.max(ox, 1 - ox) * W, Math.max(oy, 1 - oy) * H);
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < nx; i++) {
      const d = Math.hypot((i + 0.5) * size - ox * W, (j + 0.5) * size - oy * H) / D;
      if (d * (1 - noise) + rnd(i * 57 + j * 131) * noise < k) c.fillRect(i * size, j * size, size, size);
    }
}
// Retícula: revela uma imagem/canvas como pontos que crescem até fechar.
function halftone(cv, src, k, { size = 16, color = null } = {}) {
  const c = cv.getContext('2d', { willReadFrequently: true }),
    W = cv.width,
    H = cv.height,
    nx = Math.ceil(W / size),
    ny = Math.ceil(H / size);
  const o = cv._o || (cv._o = document.createElement('canvas'));
  o.width = nx;
  o.height = ny;
  const g = o.getContext('2d');
  g.drawImage(src, 0, 0, nx, ny);
  const d = g.getImageData(0, 0, nx, ny).data;
  c.clearRect(0, 0, W, H);
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < nx; i++) {
      const q = (j * nx + i) * 4,
        lum = (d[q] * 0.3 + d[q + 1] * 0.59 + d[q + 2] * 0.11) / 255,
        w = clamp(k * 2 - Math.abs(j / ny - 0.5) - rnd(i + j * 91) * 0.3);
      if (w <= 0) continue;
      c.fillStyle = color || `rgb(${d[q]},${d[q + 1]},${d[q + 2]})`;
      c.beginPath();
      c.arc((i + 0.5) * size, (j + 0.5) * size, size * 0.72 * w * (color ? Math.sqrt(lum) : 1), 0, 7);
      c.fill();
    }
}
// ===== Física e câmera =====
E.anticipate = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : 2.7 * x ** 3 - 1.7 * x ** 2); // recua antes de partir
E.outElastic = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : 2 ** (-10 * x) * Math.sin(((x * 10 - 0.75) * 2 * Math.PI) / 3) + 1);
const spring =
  (z = 0.4, f = 3) =>
  (x) =>
    x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.exp(-z * f * 2 * Math.PI * x) * Math.cos(f * 2 * Math.PI * x) * (1 - x); // z: amortecimento, f: oscilações
const arc = (a, b, k, h = 120) => ({ x: lerp(a[0], b[0], k), y: lerp(a[1], b[1], k) - Math.sin(Math.PI * k) * h }); // trajetória em arco
const order =
  (n, from = 'center') =>
  (i) =>
    from === 'center' ? Math.abs(i - (n - 1) / 2) : from === 'end' ? n - 1 - i : from === 'random' ? rnd(i + 3) * n : i; // ordem do escalonamento
// Tremor de câmera para somar ao put(): começa no impacto e morre em dur.
function shake(t, at, { amp = 22, dur = 0.4, freq = 17 } = {}) {
  const k = (t - at) / dur;
  if (k < 0 || k >= 1) return { x: 0, y: 0, r: 0 };
  const a = amp * (1 - k) ** 2,
    w = (t - at) * freq * 2 * Math.PI;
  return { x: Math.sin(w + 1.3) * a, y: Math.cos(w * 0.83) * a * 0.8, r: Math.sin(w * 0.6) * a * 0.03 };
}
// Transformação 3D: rx/ry em graus, z em px. Dá volume a cartão, tela e frase.
function put3(el, { x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1, o = 1, blur = 0, p = 1400 } = {}) {
  el.style.transform = `perspective(${p}px) translate3d(${x}px,${y}px,${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg) scale(${s})`;
  el.style.opacity = o;
  el.style.filter = blur > 0.2 ? `blur(${blur}px)` : 'none';
}
// ===== Texto e dados =====
function count(
  el,
  t,
  { at = 0, dur = 1, from = 0, to = 100, ease = E.outExpo, fmt = (n) => Math.round(n).toLocaleString('pt-BR') } = {},
) {
  el.textContent = fmt(lerp(from, to, P(t, at, dur, ease)));
}
// Legenda por palavra: list=[[inicio,'palavra'],...]; mostra em grupos, com a palavra falada em destaque.
function captions(el, t, list, { group = 3, hold = 0.6, color = 'var(--ac)' } = {}) {
  let i = -1;
  list.forEach((w, j) => {
    if (t >= w[0]) i = j;
  });
  el.innerHTML = '';
  if (i < 0 || (i === list.length - 1 && t > list[i][0] + hold)) return;
  const g = Math.floor(i / group) * group;
  list.slice(g, g + group).forEach((w, j) => {
    const s = document.createElement('span'),
      on = g + j === i;
    s.textContent = w[1];
    s.style.cssText = `display:inline-block;margin:0 .13em;opacity:${g + j <= i ? 1 : 0};color:${on ? color : 'inherit'};transform:scale(${on ? lerp(0.8, 1, P(t, w[0], 0.16, E.outBack)) : 1})`;
    el.append(s);
  });
}
function draw(path, k) {
  const L = path._L || (path._L = path.getTotalLength());
  path.style.strokeDasharray = L;
  path.style.strokeDashoffset = L * (1 - clamp(k));
} // traço se desenha
// ===== Metamorfose: um objeto vira outro =====
// SH devolve atributo d centrado em 0,0 com raio r. Qualquer d de UM contorno fechado também serve.
const SH = {
  circle: (r) => `M0 ${-r}A${r} ${r} 0 1 1 -.01 ${-r}Z`,
  rect: (w, h, q = 0) =>
    `M0 ${-h / 2}H${w / 2 - q}Q${w / 2} ${-h / 2} ${w / 2} ${-h / 2 + q}V${h / 2 - q}Q${w / 2} ${h / 2} ${w / 2 - q} ${h / 2}H${-w / 2 + q}Q${-w / 2} ${h / 2} ${-w / 2} ${h / 2 - q}V${-h / 2 + q}Q${-w / 2} ${-h / 2} ${-w / 2 + q} ${-h / 2}Z`,
  heart: (r) =>
    `M0 ${-r * 0.55}C${r * 0.35} ${-r * 1.2} ${r * 1.15} ${-r * 0.95} ${r * 1.05} ${-r * 0.2}C${r * 0.95} ${r * 0.35} ${r * 0.35} ${r * 0.7} 0 ${r}C${-r * 0.35} ${r * 0.7} ${-r * 0.95} ${r * 0.35} ${-r * 1.05} ${-r * 0.2}C${-r * 1.15} ${-r * 0.95} ${-r * 0.35} ${-r * 1.2} 0 ${-r * 0.55}Z`,
  drop: (r) =>
    `M0 ${-r * 1.25}C${r * 0.3} ${-r * 0.6} ${r * 0.85} ${-r * 0.1} ${r * 0.85} ${r * 0.35}A${r * 0.85} ${r * 0.85} 0 0 1 ${-r * 0.85} ${r * 0.35}C${-r * 0.85} ${-r * 0.1} ${-r * 0.3} ${-r * 0.6} 0 ${-r * 1.25}Z`,
  bolt: (r) =>
    `M${r * 0.25} ${-r * 1.1}L${-r * 0.65} ${r * 0.15}L${-r * 0.05} ${r * 0.15}L${-r * 0.25} ${r * 1.1}L${r * 0.65} ${-r * 0.2}L${r * 0.08} ${-r * 0.2}Z`,
  star: (r, n = 5, q = 0.45) =>
    'M' +
    [...Array(n * 2)]
      .map((_, i) => {
        const a = (i * Math.PI) / n - Math.PI / 2,
          R = i % 2 ? r * q : r;
        return `${(R * Math.cos(a)).toFixed(2)} ${(R * Math.sin(a)).toFixed(2)}`;
      })
      .join('L') +
    'Z',
};
const _pl = {};
function contour(d, n = 240) {
  const key = n + d;
  if (_pl[key]) return _pl[key];
  const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  p.setAttribute('d', d);
  const L = p.getTotalLength();
  let q = [...Array(n)].map((_, i) => {
    const a = p.getPointAtLength((L * i) / n);
    return [a.x, a.y];
  });
  const ar = q.reduce((s, a, i) => {
    const b = q[(i + 1) % n];
    return s + a[0] * b[1] - b[0] * a[1];
  }, 0);
  if (ar < 0) q.reverse(); // mesmo sentido
  let m = 0;
  q.forEach((a, i) => {
    if (Math.atan2(a[0], -a[1]) ** 2 + (a[1] > 0 ? 9 : 0) < Math.atan2(q[m][0], -q[m][1]) ** 2 + (q[m][1] > 0 ? 9 : 0))
      m = i;
  });
  return (_pl[key] = [...q.slice(m), ...q.slice(0, m)]);
} // mesmo início: topo
// morph(path,t,[{at,d,dur,ease}]): a 1ª forma existe desde o início; cada uma seguinte começa a nascer em at.
function morph(path, t, st) {
  let i = 0;
  st.forEach((s, j) => {
    if (t >= s.at) i = j;
  });
  const b = contour(st[i].d),
    a = i ? contour(st[i - 1].d) : b,
    k = i ? P(t, st[i].at, st[i].dur ?? 0.4, st[i].ease || E.outBack) : 1;
  path.setAttribute(
    'd',
    'M' + a.map((p, j) => `${lerp(p[0], b[j][0], k).toFixed(1)} ${lerp(p[1], b[j][1], k).toFixed(1)}`).join('L') + 'Z',
  );
}
// ===== Pontos de luz =====
// ptsOf: amostra n pontos de um texto ou de uma função de desenho (ctx,w,h). Peça a fonte só depois de document.fonts.ready.
const _pc = {};
function ptsOf(src, n, { w = 1920, h = 1080, font = '700 300px sans-serif', key = String(src) + font } = {}) {
  const K = [key, n, w, h].join('|');
  if (_pc[K]) return _pc[K];
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d', { willReadFrequently: true });
  g.fillStyle = g.strokeStyle = '#fff';
  if (typeof src === 'function') src(g, w, h);
  else {
    g.font = font;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(src, w / 2, h / 2);
  }
  const d = g.getImageData(0, 0, w, h).data,
    on = [];
  for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) if (d[(y * w + x) * 4 + 3] > 120) on.push(x, y);
  if (!on.length) throw Error('ptsOf: desenho vazio');
  const o = new Float32Array(n * 2),
    m = on.length / 2;
  for (let i = 0; i < n; i++) {
    const j = Math.floor(rnd(i * 1.37 + 5) * m) * 2;
    o[i * 2] = on[j] + rnd(i + 0.3) * 2;
    o[i * 2 + 1] = on[j + 1] + rnd(i + 0.7) * 2;
  }
  return (_pc[K] = o);
}
const cloud = (n, { w = 1920, h = 1080, spread = 1 } = {}) => {
  const o = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) {
    const a = rnd(i * 2.1) * 7,
      r = Math.sqrt(rnd(i * 3.3 + 1)) * spread;
    o[i * 2] = w / 2 + Math.cos(a) * r * w * 0.6;
    o[i * 2 + 1] = h / 2 + Math.sin(a) * r * h * 0.65;
  }
  return o;
};
// particles(canvas,t,[{at,dur,pts}],{...}): os mesmos n pontos viajam de uma forma à seguinte, em redemoinho, com atraso individual.
function particles(cv, t, st, { color = [150, 175, 255], swirl = 140, drift = 2.5, glow = 1, o = 1, power = 70 } = {}) {
  const W = cv.width,
    H = cv.height,
    c = cv.getContext('2d');
  let i = 0;
  st.forEach((s, j) => {
    if (t >= s.at) i = j;
  });
  const B = st[i].pts,
    A = i ? st[i - 1].pts : B,
    n = B.length / 2,
    D = st[i].dur ?? 0.9,
    im = c.createImageData(W, H),
    d = im.data;
  for (let q = 3; q < d.length; q += 4) d[q] = 255;
  for (let j = 0; j < n; j++) {
    const u = rnd(j * 0.77 + 2),
      k = i ? E.inOut(clamp((t - st[i].at - u * D * 0.35) / (D * 0.65))) : 1,
      b = Math.sin(Math.PI * k) * swirl * (0.3 + u),
      a = u * 40 + t * 1.6,
      x = Math.round(lerp(A[j * 2], B[j * 2], k) + Math.cos(a) * (b + drift)),
      y = Math.round(lerp(A[j * 2 + 1], B[j * 2 + 1], k) + Math.sin(a * 1.1) * (b + drift));
    if (x < 0 || y < 0 || x >= W - 1 || y >= H - 1) continue;
    const l = (power / 100) * (0.35 + 0.65 * rnd(j + 9)) * (0.75 + 0.25 * Math.sin(t * 5 + j));
    for (const q of [0, 4, W * 4, W * 4 + 4]) {
      const p = (y * W + x) * 4 + q;
      d[p] += color[0] * l;
      d[p + 1] += color[1] * l;
      d[p + 2] += color[2] * l;
    }
  }
  c.putImageData(im, 0, 0);
  if (glow) {
    const g = cv._g || (cv._g = document.createElement('canvas'));
    g.width = W / 4;
    g.height = H / 4;
    const z = g.getContext('2d');
    z.filter = 'blur(5px)';
    z.drawImage(cv, 0, 0, W / 4, H / 4);
    c.globalCompositeOperation = 'lighter';
    c.globalAlpha = glow;
    c.drawImage(g, 0, 0, W, H);
    c.globalAlpha = 1;
    c.globalCompositeOperation = 'source-over';
  }
  cv.style.opacity = o;
} // fundo do canvas é preto: use em cena escura, ou mix-blend-mode:screen
// ===== Sequência 3D (PNGs do blender3d.py) e efeitos sobre imagem =====
// frames('r/cromo',{fallback:(ctx,t)=>...}): devolve {ready, at(t)}. Sem a pasta (sem Blender), usa o desenho 2D de fallback (640x640).
// Ponha FILM.ready=Promise.all([a.ready,b.ready]); o render espera.
function frames(dir, { fallback = null, loop = false } = {}) {
  const o = { im: [], fps: 15, ini: 0, is3d: false };
  o.ready = (async () => {
    let j;
    try {
      j = await (await fetch(dir + '/info.json')).json();
    } catch (e) {
      if (!fallback) throw Error('sem sequência em ' + dir + ' e sem fallback');
      return;
    }
    o.fps = j.fps;
    o.ini = j.ini || 0;
    o.is3d = true;
    o.im = await Promise.all(
      [...Array(j.n)].map(async (_, i) => {
        const m = new Image();
        m.src = `${dir}/${String(i).padStart(4, '0')}.png`;
        await m.decode();
        return m;
      }),
    );
  })();
  o.at = (t) => {
    if (o.is3d) {
      let i = Math.floor((t - o.ini) * o.fps + 1e-4);
      i = loop ? ((i % o.im.length) + o.im.length) % o.im.length : clamp(i, 0, o.im.length - 1);
      return o.im[i];
    }
    const c = o.cv || (o.cv = document.createElement('canvas'));
    c.width = c.height = 640;
    fallback && fallback(c.getContext('2d'), t);
    return c;
  };
  return o;
}
// Vídeo filmado (quadros do clipe.py): const A=clip('v/cena1'); photo(cv,A.at(t-2),{...}); look(cv,t). A.dur em segundos. at(t*.5) = câmera lenta; at(1.2) = quadro congelado.
// Guarda poucos quadros na memória: o render chama esperaClipes() e repete o seek até o quadro certo chegar. Ponha A.ready em FILM.ready.
const _falta = new Set();
async function esperaClipes() {
  if (!_falta.size) return false;
  await Promise.all(_falta);
  return true;
}
function clip(dir, { loop = false, max = 12 } = {}) {
  const o = { dur: 0, n: 0 },
    C = new Map(),
    pega = (i) => {
      let e = C.get(i);
      if (e) {
        C.delete(i);
        C.set(i, e);
        return e;
      }
      e = { im: new Image() };
      e.im.src = `${dir}/${String(i).padStart(5, '0')}.jpg`;
      const p = e.im.decode().then(() => {
        e.ok = true;
        _falta.delete(p);
      });
      _falta.add(p);
      C.set(i, e);
      if (C.size > max) C.delete(C.keys().next().value);
      return e;
    };
  o.ready = (async () => {
    const j = await (await fetch(dir + '/info.json')).json();
    Object.assign(o, j);
    o.vazio = document.createElement('canvas');
    const e = pega(0);
    await e.im.decode();
    o.vazio.width = e.im.width;
    o.vazio.height = e.im.height;
  })();
  o.at = (t) => {
    let i = Math.floor(t * o.fps + 1e-4);
    i = loop ? ((i % o.n) + o.n) % o.n : clamp(i, 0, o.n - 1);
    const e = pega(i);
    return e.ok ? e.im : o.vazio;
  };
  return o;
}
const _box = (cv, im, { x = 0, y = 0, s = 1 } = {}) => {
  const w = im.width * s,
    h = im.height * s;
  return [cv.width / 2 + x - w / 2, cv.height / 2 + y - h / 2, w, h];
};
const wipe = (cv) => cv.getContext('2d').clearRect(0, 0, cv.width, cv.height);
function image(cv, im, o = {}) {
  const c = cv.getContext('2d'),
    [x, y, w, h] = _box(cv, im, o);
  c.save();
  c.globalAlpha = o.o ?? 1;
  if (o.dark) c.filter = 'brightness(0)';
  c.drawImage(im, x, y, w, h);
  c.restore();
} // dark: silhueta
// Fatias: corta o objeto em lâminas que deslizam. k 0→1→0 desmonta e remonta; troque step para mudar o arranjo.
function slices(cv, im, k, { n = 14, amp = 130, step = 0, ...o } = {}) {
  const c = cv.getContext('2d'),
    [x, y, w, h] = _box(cv, im, o);
  for (let i = 0; i < n; i++) {
    const d = (rnd(i * 3.7 + step * 17) - 0.5) * 2 * amp * k * (rnd(i + step * 5 + 40) > 0.3 ? 1 : 0.15),
      sy = (im.height * i) / n;
    c.drawImage(im, 0, sy, im.width, im.height / n + 1, x + d, y + (h * i) / n, w, h / n + 1);
  }
}
// Serigrafia: reduz a luz do objeto a faixas de cor chapada, com rastro. Use 2-4 quadros num impacto.
function popart(cv, im, { colors = ['#0d1a2b', '#ff5a36', '#22b8dc', '#c6f135', '#ffffff'], streak = 26, ...o } = {}) {
  const a = document.createElement('canvas');
  a.width = im.width;
  a.height = im.height;
  const g = a.getContext('2d', { willReadFrequently: true });
  g.drawImage(im, 0, 0);
  const q = g.getImageData(0, 0, a.width, a.height),
    d = q.data,
    P0 = colors.map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)));
  for (let i = 0; i < d.length; i += 4) {
    if (d[i + 3] < 90) {
      d[i + 3] = 0;
      continue;
    }
    const l = (d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11) / 255,
      p = P0[Math.min(P0.length - 1, Math.floor(l ** 0.75 * P0.length))];
    d[i] = p[0];
    d[i + 1] = p[1];
    d[i + 2] = p[2];
    d[i + 3] = 255;
  }
  g.putImageData(q, 0, 0);
  const c = cv.getContext('2d'),
    [x, y, w, h] = _box(cv, im, o);
  for (let i = 0; i < streak; i++) {
    const sy = rnd(i * 7 + 1) * im.height * 0.8 + im.height * 0.1,
      sh = 3 + rnd(i + 3) * im.height * 0.02,
      dx = (rnd(i * 5) - 0.5) * w * 0.9;
    c.drawImage(a, 0, sy, im.width, sh, x + dx, y + (h * sy) / im.height - dx * 0.25, w, (h * sh) / im.height);
  }
  for (const [dx, dy] of [
    [-7, 0],
    [7, 0],
    [0, -7],
    [0, 7],
  ]) {
    c.save();
    c.filter = 'brightness(0)';
    c.drawImage(a, x + dx, y + dy, w, h);
    c.restore();
  }
  c.drawImage(a, x, y, w, h);
}
// Túnel: anéis concêntricos que crescem em progressão geométrica. z sobe = câmera avança; core é a cor da próxima cena.
function tunnel(
  cv,
  z,
  {
    colors = ['#22b8dc', '#c6f135', '#0d2b33', '#ff5a36'],
    n = 7,
    ratio = 1.55,
    r0 = 70,
    core = null,
    sx = 1,
    sy = 1,
  } = {},
) {
  const c = cv.getContext('2d'),
    W = cv.width,
    H = cv.height,
    R = Math.hypot(W, H);
  let i0 = 0;
  c.save();
  c.translate(W / 2, H / 2);
  for (let i = n; i >= 0; i--) {
    const r = r0 * ratio ** (i + z);
    if (r / ratio > R && i < n) continue;
    c.fillStyle = i === 0 && core ? core : colors[i % colors.length];
    c.beginPath();
    c.ellipse(0, 0, Math.min(r, R) * sx, Math.min(r, R) * sy, 0, 0, 7);
    c.fill();
  }
  c.restore();
}
// Pixel art: rows=['..##..',...]; pal mapeia caractere→cor. Troque rows a cada 3-6 quadros: animação de 2-4 poses já tem vida.
function pixelart(cv, rows, pal, { size = 30, x = 0, y = 0 } = {}) {
  const c = cv.getContext('2d'),
    w = rows[0].length * size,
    h = rows.length * size;
  rows.forEach((r, j) =>
    [...r].forEach((q, i) => {
      if (!pal[q]) return;
      c.fillStyle = pal[q];
      c.fillRect(
        Math.round(cv.width / 2 - w / 2 + x + i * size),
        Math.round(cv.height / 2 - h / 2 + y + j * size),
        size,
        size,
      );
    }),
  );
}
// Luz varrendo letra gigante: só o trecho iluminado aparece. k 0→1 percorre; dir 'x' ou 'y'.
function sweep(el, k, { light = '#eaf4ff', dark = '#0b0d16', w = 30, dir = 'x' } = {}) {
  const p = lerp(-w, 100 + w, k);
  el.style.backgroundImage = `linear-gradient(${dir === 'x' ? '100deg' : '0deg'},${dark} ${p - w}%,${light} ${p}%,${dark} ${p + w}%)`;
  el.style.webkitBackgroundClip = 'text';
  el.style.backgroundClip = 'text';
  el.style.color = 'transparent';
}
// ===== Montagem de fotos =====
// load({a:'a.jpg'}): devolve {ready,a,b...}; ponha .ready em FILM.ready.
function load(m) {
  const o = {};
  o.ready = Promise.all(
    Object.entries(m).map(async ([k, u]) => {
      const i = new Image();
      i.src = u;
      await i.decode();
      o[k] = i;
    }),
  );
  return o;
}
// photo: põe o ponto focal (fx,fy, fração da FOTO) em (x,y, fração da TELA), com o assunto (fw, fração da largura da foto) ocupando w da tela.
// Mesmo x,y,w em fotos diferentes = o olho não procura. push: aproximação lenta. Garante que a foto cobre a tela (cover) em vez de deixar borda.
function photo(cv, im, { fx = 0.5, fy = 0.5, fw = 1, x = 0.5, y = 0.5, w = 1, push = 0, cover = true, o = 1 } = {}) {
  const c = cv.getContext('2d'),
    W = cv.width,
    H = cv.height;
  let s = (W * w) / (im.width * fw);
  if (cover)
    s = Math.max(
      s,
      (W * x) / (im.width * fx || 1),
      (W * (1 - x)) / (im.width * (1 - fx) || 1),
      (H * y) / (im.height * fy || 1),
      (H * (1 - y)) / (im.height * (1 - fy) || 1),
    );
  s *= 1 + push;
  c.save();
  c.globalAlpha = o;
  c.drawImage(im, W * x - im.width * fx * s, H * y - im.height * fy * s, im.width * s, im.height * s);
  c.restore();
}
// smear: estica o que já está no canvas numa direção até virar riscas. k 0→1 na saída, troca a foto em k=1, 1→0 na entrada.
function smear(cv, k, dir = 'y') {
  if (k <= 0.01) return;
  const c = cv.getContext('2d'),
    W = cv.width,
    H = cv.height,
    a = cv._s || (cv._s = document.createElement('canvas'));
  a.width = W;
  a.height = H;
  const g = a.getContext('2d');
  for (let d = (dir === 'y' ? H : W) * 0.42 * clamp(k) ** 1.6; d >= 0.6; d /= 2) {
    g.globalCompositeOperation = 'copy';
    g.drawImage(cv, 0, 0);
    c.globalAlpha = 0.5;
    for (const q of [-d / 2, d / 2]) {
      c.globalAlpha = q < 0 ? 1 : 0.5;
      dir === 'y' ? c.drawImage(a, 0, q) : c.drawImage(a, q, 0);
    }
    c.globalAlpha = 1;
  }
}
// swap(t,at,dur): {k,next} para passagens de troca: k sobe até at e desce depois; next diz qual foto desenhar.
const swap = (t, at, dur = 0.24) => ({
  next: t >= at,
  k: t < at ? clamp((t - at + dur * 0.45) / (dur * 0.45)) ** 1.3 : (1 - clamp((t - at) / (dur * 0.55))) ** 1.3,
});
// shred: rasga o canvas em linhas que correm para um lado. Bom para sair de uma foto ou terminar o filme.
function shred(cv, k, { dir = -1, n = 110, len = 1.1 } = {}) {
  if (k <= 0) return;
  const c = cv.getContext('2d'),
    W = cv.width,
    H = cv.height,
    a = cv._h || (cv._h = document.createElement('canvas'));
  a.width = W;
  a.height = H;
  a.getContext('2d').drawImage(cv, 0, 0);
  const h = H / n;
  for (let i = 0; i < n; i++) {
    const d = clamp(k * 1.7 - rnd(Math.floor(i / 3) + 7) * 0.7) * (0.4 + 0.6 * rnd(i)) * W * len;
    if (d < 1) continue;
    const X = rnd(i + 50) * W * 0.6 + W * 0.2;
    c.drawImage(a, X, i * h, 2, h + 1, dir < 0 ? 0 : X, i * h, dir < 0 ? X : W - X, h + 1);
    c.drawImage(a, 0, i * h, W, h + 1, dir * d, i * h, W, h + 1);
  }
}
// grade: iguala fotos de origens diferentes. Chame por último no seek. gray 0-1, tint cor sobreposta, grain textura fixa por quadro.
function grade(
  cv,
  t,
  { contrast = 1.12, sat = 0.85, bright = 0.96, gray = 0, tint = null, tintO = 0.18, grain = 0.07, vig = 0.35 } = {},
) {
  const c = cv.getContext('2d'),
    W = cv.width,
    H = cv.height;
  c.save();
  c.filter = `contrast(${contrast}) saturate(${sat}) brightness(${bright}) grayscale(${gray})`;
  c.globalCompositeOperation = 'copy';
  c.drawImage(cv, 0, 0);
  c.restore();
  c.save();
  if (tint) {
    c.globalCompositeOperation = 'soft-light';
    c.globalAlpha = tintO;
    c.fillStyle = tint;
    c.fillRect(0, 0, W, H);
    c.globalAlpha = 1;
  }
  if (vig) {
    c.globalCompositeOperation = 'multiply';
    const g = c.createRadialGradient(W / 2, H / 2, Math.hypot(W, H) * 0.2, W / 2, H / 2, Math.hypot(W, H) * 0.53);
    g.addColorStop(0, '#fff');
    g.addColorStop(1, `rgb(${[1, 1, 1].map(() => Math.round(255 * (1 - vig)))})`);
    c.fillStyle = g;
    c.fillRect(0, 0, W, H);
  }
  if (grain) {
    let q = grade._n;
    if (!q) {
      q = grade._n = document.createElement('canvas');
      q.width = q.height = 256;
      const z = q.getContext('2d'),
        m = z.createImageData(256, 256);
      for (let i = 0; i < 65536; i++) {
        const v = rnd(i * 1.7) * 255;
        m.data.set([v, v, v, 255], i * 4);
      }
      z.putImageData(m, 0, 0);
    }
    const f = Math.round(t * 24);
    c.globalCompositeOperation = 'overlay';
    c.globalAlpha = grain * 2;
    c.translate(-rnd(f) * 256, -rnd(f + 9) * 256);
    c.fillStyle = c.createPattern(q, 'repeat');
    c.fillRect(0, 0, W + 256, H + 256);
  }
  c.restore();
}

// ---- Aparelho em 3D por código (sem Blender): duas telas e espessura real. Pai com perspective:1700px. Devolve o elemento; gire com .style.transform (translate3d ... rotateY(180deg) mostra o verso).
function phone3(
  parent,
  { front, back = front, w = 430, h = 900, x = 0, y = 0, r = w * 0.172, depth = 46, n = 16, edge = '#33363a' } = {},
) {
  const e = document.createElement('div'),
    b = `position:absolute;inset:0;width:100%;height:100%;border-radius:${r}px;`;
  e.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;transform-style:preserve-3d`;
  let s = '';
  for (let i = 0; i < n; i++)
    s += `<u style="${b}background:${edge};transform:translateZ(${-depth / 2 + (depth * i) / (n - 1)}px)"></u>`;
  s += `<img src="${front}" style="${b}backface-visibility:hidden;transform:translateZ(${depth / 2 + 1}px)"><img src="${back}" style="${b}backface-visibility:hidden;transform:rotateY(180deg) translateZ(${depth / 2 + 1}px)">`;
  e.innerHTML = s;
  parent.append(e);
  return e;
}
// fitText: reduz a fonte até a linha caber em max px. Chame depois de document.fonts.ready e antes do primeiro seek.
function fitText(el, max) {
  const g = document.createRange();
  g.selectNodeContents(el);
  const w = g.getBoundingClientRect().width,
    f = parseFloat(getComputedStyle(el).fontSize);
  if (w > max) el.style.fontSize = (f * max) / w + 'px';
}
// survivor: estado de um único elemento que atravessa o filme. ks=[{t,d,x,y,w,h,r,ease}], cada valor pode ser função de t; campos omitidos continuam.
function survivor(t, ks) {
  const s = {};
  for (const k of ks) {
    if (t < k.t) break;
    const p = k.d ? P(t, k.t, k.d, k.ease || E.outExpo) : 1;
    for (const n in k) {
      if (n === 't' || n === 'd' || n === 'ease') continue;
      const v = typeof k[n] === 'function' ? k[n](t) : k[n];
      s[n] = s[n] == null ? v : lerp(s[n], v, p);
    }
  }
  return s;
}
// ===== Estilo da casa: legenda por palavra, filtro, câmera, rabisco =====
// grupos: palavras medidas [[t,'palavra'],...] → 1 a 3 palavras por vez; as curtas (até 3 letras) andam com a seguinte. troca:{Marca:'Marca'} corrige marca.
function grupos(W, { max = 14, troca = {}, caixa = 'baixa' } = {}) {
  const o = [];
  let g = null;
  W.forEach(([t, w], i) => {
    const fim = /[.,!?:;]$/.test(w);
    let x = w.replace(/[,!?:;]+$|\.$/g, '');
    x = troca[x] ?? x;
    if (caixa === 'baixa' && !troca[x] && x === w.replace(/[.,!?:;]+$/, '')) x = x.toLowerCase();
    if (g && (g.x + ' ' + x).length > max) {
      o.push(g);
      g = null;
    }
    g ? (g.x += ' ' + x) : (g = { t, x });
    const prox = W[i + 1] ? W[i + 1][0] : t + 0.6;
    g.f = Math.min(prox, t + 0.9);
    if (fim || x.length > 3) {
      o.push(g);
      g = null;
    }
  });
  if (g) o.push(g);
  for (let i = o.length - 1; i > 0; i--)
    if (o[i].x.length <= 2 && o[i - 1].x.length + o[i].x.length < max) {
      o[i - 1].x += ' ' + o[i].x;
      o[i - 1].f = o[i].f;
      o.splice(i, 1);
    }
  return o;
}
// legenda: um único lugar da tela, sem caixa, entra em 0,1 s (desfocada → nítida) e troca seca. y em px. esconde:[[de,ate]] quando a tela já mostra a palavra.
function legenda(el, t, G, { modo = 'filme', y = 960, esconde = [] } = {}) {
  let i = -1;
  G.forEach((g, j) => {
    if (t >= g.t - 0.03) i = j;
  });
  const g = G[i];
  if (!g || t > g.f + 0.28 || esconde.some(([a, b]) => t >= a && t < b)) {
    el.style.display = 'none';
    return;
  }
  const k = P(t, g.t - 0.03, 0.12, E.outCubic),
    s = t > g.f + 0.13 ? 1 - P(t, g.f + 0.13, 0.15) : 1;
  el.style.display = '';
  el.className = 'leg ' + modo;
  el.style.top = y + 'px';
  if (el._x !== g.x) {
    el._x = g.x;
    el.innerHTML = '';
    const q = document.createElement('span');
    q.textContent = g.x;
    q.style.display = 'inline-block';
    el.append(q);
  }
  const q = el.firstChild;
  q.style.opacity = k * s;
  q.style.filter = k < 1 ? `blur(${(1 - k) * 9}px)` : 'none';
  q.style.transform = `translateY(${(1 - k) * 8}px)`;
}
// mao: respiração de câmera na mão, em fração da tela. Some em x,y de photo(); foto parada entrega que é foto.
const mao = (t, a = 1) => ({
  x: (Math.sin(t * 1.7) + 0.6 * Math.sin(t * 2.9 + 1)) * 0.0022 * a,
  y: (Math.cos(t * 1.3 + 0.4) + 0.5 * Math.sin(t * 3.3)) * 0.0016 * a,
});
// look: filtro único por mundo. Chame depois de desenhar a foto. borda: desfoque só nas margens, centro nítido.
const LOOK = {
  noite: { contrast: 1.1, sat: 0.7, bright: 0.74, tint: '#0b3a44', tintO: 0.42, grain: 0.05, vig: 0.55, borda: 1 },
  industria: {
    contrast: 1.22,
    sat: 0.35,
    bright: 0.78,
    gray: 0.55,
    tint: '#12303a',
    tintO: 0.3,
    grain: 0.06,
    vig: 0.5,
    borda: 1,
  },
  quente: { contrast: 1.04, sat: 0.88, bright: 0.94, tint: '#5a3a18', tintO: 0.22, grain: 0.04, vig: 0.3, borda: 1.2 },
  produto: { contrast: 1.1, sat: 0.85, bright: 1, grain: 0.035, vig: 0.35, borda: 0 },
  limpo: { contrast: 1.02, sat: 0.92, bright: 1, grain: 0.02, vig: 0.12, borda: 0 },
};
function look(cv, t, nome = 'noite', extra = {}) {
  const L = { ...LOOK[nome], ...extra },
    W = cv.width,
    H = cv.height,
    c = cv.getContext('2d');
  if (L.borda) {
    const a = cv._b || (cv._b = document.createElement('canvas')),
      w = (a.width = W >> 2),
      h = (a.height = H >> 2),
      g = a.getContext('2d');
    g.filter = `blur(${5 * L.borda}px)`;
    g.drawImage(cv, -8, -8, w + 16, h + 16);
    g.filter = 'none';
    g.globalCompositeOperation = 'destination-in';
    g.save();
    g.translate(w / 2, h / 2);
    g.scale(w / 2, h / 2);
    const r = g.createRadialGradient(0, 0, 0.52, 0, 0, 1.18);
    r.addColorStop(0, '#0000');
    r.addColorStop(1, '#000f');
    g.fillStyle = r;
    g.fillRect(-1, -1, 2, 2);
    g.restore();
    g.globalCompositeOperation = 'source-over';
    c.drawImage(a, 0, 0, W, H);
  }
  grade(cv, t, L);
}
// mural: colunas de fotos rolando em velocidades diferentes (memória, trajetória, volume de trabalho)
function mural(cv, ims, t, { cols = 3, v = 520, gap = 18, r = 26, raz = 1.5 } = {}) {
  const c = cv.getContext('2d'),
    W = cv.width,
    H = cv.height,
    w = (W - gap * (cols - 1)) / cols,
    h = w * raz,
    p = h + gap,
    _0 = ((c.fillStyle = '#050506'), c.fillRect(0, 0, W, H)),
    N = Math.ceil(H / p) + 2;
  for (let q = 0; q < cols; q++) {
    const d = (q % 2 ? 1 : -1) * v * (0.8 + 0.35 * rnd(q + 2)) * t + rnd(q) * p,
      o = ((d % p) + p) % p,
      n0 = Math.floor(d / p);
    for (let i = -1; i < N; i++) {
      const im = ims[((((i - n0) * 3 + q * 2) % ims.length) + ims.length) % ims.length],
        y = i * p + o - p * 0.3,
        x = q * (w + gap),
        s = Math.max(w / im.width, h / im.height);
      c.save();
      c.beginPath();
      c.roundRect(x, y, w, h, r);
      c.clip();
      c.drawImage(im, x + w / 2 - (im.width * s) / 2, y + h / 2 - (im.height * s) / 2, im.width * s, im.height * s);
      c.restore();
    }
  }
}
// camera: mundo maior que a tela; ks=[{t,d,x,y,s,r}] leva o ponto (x,y) do mundo ao centro. Desfoca sozinha conforme a velocidade.
function camera(el, t, ks, { w = 1080, h = 1920, blur = 1 } = {}) {
  const at = (t) => {
      let a = { ...ks[0] };
      for (const k of ks) {
        if (t < k.t) break;
        const p = k.d ? P(t, k.t, k.d, k.ease || E.inOut) : 1;
        for (const n of ['x', 'y', 'r']) a[n] = lerp(a[n] || 0, k[n] ?? a[n] ?? 0, p);
        a.s = Math.exp(lerp(Math.log(a.s || 1), Math.log(k.s ?? a.s ?? 1), p));
      }
      return a;
    },
    a = at(t),
    b = at(t - 1 / 60),
    v = Math.hypot(a.x - b.x, a.y - b.y) * a.s + Math.abs(Math.log(a.s / b.s)) * 500;
  el.style.transformOrigin = '0 0';
  el.style.transform = `translate(${w / 2}px,${h / 2}px) rotate(${a.r || 0}deg) scale(${a.s}) translate(${-a.x}px,${-a.y}px)`;
  el.style.filter = blur && v > 14 ? `blur(${Math.min(9, (v - 14) * 0.16 * blur) / a.s}px)` : 'none';
}
// rabisco: traço à mão. Devolve d para <path>; anime com draw(path,k).
const rab = {
  _: (P, s, j) => {
    const q = P.map((p, i) => [p[0] + (rnd(s + i * 2.3) - 0.5) * j, p[1] + (rnd(s + i * 3.1 + 9) - 0.5) * j]),
      n = q.length - 1;
    let d = `M${q[0][0].toFixed(1)} ${q[0][1].toFixed(1)}`;
    for (let i = 1; i < n; i++)
      d += `Q${q[i][0].toFixed(1)} ${q[i][1].toFixed(1)} ${((q[i][0] + q[i + 1][0]) / 2).toFixed(1)} ${((q[i][1] + q[i + 1][1]) / 2).toFixed(1)}`;
    return d + `L${q[n][0].toFixed(1)} ${q[n][1].toFixed(1)}`;
  },
  linha: (x0, y0, x1, y1, s = 1, j = 7) =>
    rab._(
      [0, 0.25, 0.55, 0.8, 1].map((k) => [lerp(x0, x1, k), lerp(y0, y1, k) - Math.sin(k * 3.1) * 5]),
      s,
      j,
    ),
  circulo: (cx, cy, rx, ry, s = 1) =>
    rab._(
      [...Array(15)].map((_, i) => {
        const a = -2.3 + i * 0.478,
          k = 1 + i * 0.006;
        return [cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k];
      }),
      s,
      9,
    ),
  seta: (x0, y0, x1, y1, c = 60, s = 1) => {
    const mx = (x0 + x1) / 2 + ((y1 - y0) / Math.hypot(x1 - x0, y1 - y0)) * c,
      my = (y0 + y1) / 2 - ((x1 - x0) / Math.hypot(x1 - x0, y1 - y0)) * c,
      a = Math.atan2(y1 - my, x1 - mx),
      L = 34;
    return `M${x0} ${y0}Q${mx} ${my} ${x1} ${y1}M${x1 - Math.cos(a - 0.5) * L} ${y1 - Math.sin(a - 0.5) * L}L${x1} ${y1}L${x1 - Math.cos(a + 0.5) * L} ${y1 - Math.sin(a + 0.5) * L}`;
  },
};
function traco(svg, d, { w = 7, c = '#111' } = {}) {
  const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  p.setAttribute('d', d);
  p.setAttribute('fill', 'none');
  p.setAttribute('stroke', c);
  p.setAttribute('stroke-width', w);
  p.setAttribute('stroke-linecap', 'round');
  p.setAttribute('stroke-linejoin', 'round');
  svg.append(p);
  return p;
}
// ===== Desenho à mão: caixas, setas e hachura com traço de quadro branco =====
// Cada forma nasce em 3 versões quase iguais; alternar entre elas (ferve) dá vida ao traço parado.
const tosco = {
  // segmento em duas passadas, com pontas soltas e barriga
  seg: (a, b, s, j) => {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]),
      z = j * Math.min(1, L / 160 + 0.25),
      n = (i) => (rnd(s + i) - 0.5) * 2 * z,
      m = (k, i) => `${(lerp(a[0], b[0], k) + n(i)).toFixed(1)} ${(lerp(a[1], b[1], k) + n(i + 0.5)).toFixed(1)}`;
    return `M${m(0, 1)}C${m(0.3, 2)} ${m(0.62, 3)} ${m(1, 4)}`;
  },
  contorno: (P, s, j, fecha = true) => {
    const n = P.length - (fecha ? 0 : 1);
    return [0, 1].map((v) => [...Array(n)].map((_, i) => tosco.seg(P[i], P[(i + 1) % P.length], s + v * 40 + i * 7.3, j)).join('')).join('');
  },
  elipse: (cx, cy, rx, ry, s, j) =>
    [0, 1]
      .map((v) => {
        const a0 = rnd(s + v) * 6.28,
          q = [...Array(19)].map((_, i) => {
            const a = a0 + (i / 17) * 6.283;
            return [cx + Math.cos(a) * (rx + (rnd(s + v * 9 + i * 1.7) - 0.5) * j * 1.6), cy + Math.sin(a) * (ry + (rnd(s + v * 9 + i * 2.9) - 0.5) * j * 1.6)];
          });
        let d = `M${q[0][0].toFixed(1)} ${q[0][1].toFixed(1)}`;
        for (let i = 1; i < q.length - 1; i++) d += `Q${q[i][0].toFixed(1)} ${q[i][1].toFixed(1)} ${((q[i][0] + q[i + 1][0]) / 2).toFixed(1)} ${((q[i][1] + q[i + 1][1]) / 2).toFixed(1)}`;
        return d;
      })
      .join(''),
  // riscos paralelos recortados pelo polígono
  hachura: (P, s, j, vao = 20, ang = -41) => {
    const r = (ang * Math.PI) / 180,
      c = Math.cos(r),
      n = Math.sin(r),
      Q = P.map(([x, y]) => [x * c + y * n, -x * n + y * c]),
      y0 = Math.min(...Q.map((p) => p[1])),
      y1 = Math.max(...Q.map((p) => p[1]));
    let d = '',
      k = 0;
    for (let y = y0 + vao / 2; y < y1; y += vao, k++) {
      const X = [];
      Q.forEach((a, i) => {
        const b = Q[(i + 1) % Q.length];
        if (a[1] <= y !== b[1] <= y) X.push(a[0] + ((y - a[1]) / (b[1] - a[1])) * (b[0] - a[0]));
      });
      X.sort((a, b) => a - b);
      for (let i = 0; i + 1 < X.length; i += 2) {
        const u = (x) => [x * c - y * n, x * n + y * c];
        d += tosco.seg(u(X[i] + 3), u(X[i + 1] - 3), s + k * 3.7, j);
      }
    }
    return d;
  },
};
// esboco(svg,{tipo,x,y,w,h}|{tipo:'linha'|'seta'|'poli',pts}): devolve {em(t,{at,dur}),g}. fundo: cor da hachura; solto: 0 firme, 1 à mão, 2 criança.
function esboco(svg, o) {
  const { tipo = 'ret', x = 0, y = 0, w = 200, h = 120, pts = null, esp = 6, cor = '#111', fundo = null, vao = 20, ang = -41, solto = 1, s = x * 0.13 + y * 0.07 + w } = o,
    j = 4.5 * solto,
    NS = 'http://www.w3.org/2000/svg',
    pai = document.createElementNS(NS, 'g'),
    q = Math.min(26, w / 6, h / 6),
    poli =
      pts ||
      (tipo === 'losango'
        ? [[x + w / 2, y], [x + w, y + h / 2], [x + w / 2, y + h], [x, y + h / 2]]
        : tipo === 'elipse'
          ? [...Array(28)].map((_, i) => [x + w / 2 + (Math.cos(i * 0.2244) * w) / 2, y + h / 2 + (Math.sin(i * 0.2244) * h) / 2])
          : [[x + q, y], [x + w - q, y], [x + w, y + q], [x + w, y + h - q], [x + w - q, y + h], [x + q, y + h], [x, y + h - q], [x, y + q]]),
    aberto = tipo === 'linha' || tipo === 'seta',
    V = [0, 1, 2].map((v) => {
      const g = document.createElementNS(NS, 'g'),
        sv = s + v * 311,
        H = fundo && !aberto ? traco(g, tosco.hachura(poli, sv, j * 0.7, vao, ang), { w: esp * 0.62, c: fundo }) : null,
        C = [traco(g, tipo === 'elipse' ? tosco.elipse(x + w / 2, y + h / 2, w / 2, h / 2, sv, j) : tosco.contorno(poli, sv, j, !aberto), { w: esp, c: cor })];
      if (tipo === 'seta') {
        const b = poli[poli.length - 1],
          a = poli[poli.length - 2],
          r = Math.atan2(b[1] - a[1], b[0] - a[0]),
          L = esp * 5 + 12;
        C.push(traco(g, [-0.5, 0.5].map((z, i) => tosco.seg([b[0] - Math.cos(r + z) * L, b[1] - Math.sin(r + z) * L], b, sv + 90 + i, j * 0.5)).join(''), { w: esp, c: cor }));
      }
      pai.append(g);
      return { g, H, C };
    });
  svg.append(pai);
  // ferve: trocas por segundo (0 = parado)
  const em = (t, { at = 0, dur = 0.5, ferve = 7 } = {}) => {
    const k = clamp((t - at) / dur),
      n = ferve ? ((Math.floor(t * ferve) % 3) + 3) % 3 : 0;
    pai.style.display = k > 0 ? '' : 'none';
    if (k > 0)
      V.forEach((v, i) => {
        v.g.style.display = i === n ? '' : 'none';
        if (i !== n) return;
        draw(v.C[0], E.inOut(clamp(k / (v.H ? 0.65 : v.C[1] ? 0.8 : 1))));
        if (v.C[1]) {
          v.C[1].style.opacity = k > 0.78 ? 1 : 0;
          draw(v.C[1], clamp((k - 0.78) / 0.22));
        }
        if (v.H) {
          v.H.style.opacity = k > 0.4 ? 1 : 0;
          draw(v.H, clamp((k - 0.4) / 0.6));
        }
      });
    return k;
  };
  return { em, g: pai, poli };
}
// quadro(svg,json,{x,y,w}): abre um arquivo .excalidraw e desenha os elementos na ordem em que a pessoa criou. .em(t,{at,dur})
function quadro(svg, json, { x = 0, y = 0, w = 1000, fonte = "'Reenie Beanie',cursive", solto = 1, ferve = 7 } = {}) {
  const els = json.elements.filter((e) => !e.isDeleted && e.type !== 'image'),
    cx = (e) => (e.points ? e.points.map((p) => [e.x + p[0], e.y + p[1]]) : [[e.x, e.y], [e.x + e.width, e.y + e.height]]),
    todos = els.flatMap(cx),
    x0 = Math.min(...todos.map((p) => p[0])),
    y0 = Math.min(...todos.map((p) => p[1])),
    esc = w / (Math.max(...todos.map((p) => p[0])) - x0 || 1),
    X = (v) => x + (v - x0) * esc,
    Y = (v) => y + (v - y0) * esc,
    T = { rectangle: 'ret', ellipse: 'elipse', diamond: 'losango', line: 'linha', arrow: 'seta', freedraw: 'livre' },
    itens = els.map((e, i) => {
      const cor = e.strokeColor || '#111',
        esp = Math.max(3, (e.strokeWidth || 2) * esc * 1.4);
      if (e.type === 'text') {
        const f = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        f.setAttribute('font-size', e.fontSize * esc * 1.35);
        f.style.fontFamily = fonte;
        f.setAttribute('fill', cor);
        const meio = e.textAlign === 'center';
        f.setAttribute('text-anchor', meio ? 'middle' : 'start');
        e.text.split('\n').forEach((l, n) => {
          const p = document.createElementNS('http://www.w3.org/2000/svg', 'tspan');
          p.setAttribute('x', X(meio ? e.x + e.width / 2 : e.x));
          p.setAttribute('y', Y(e.y) + e.fontSize * esc * (0.95 + n * 1.25));
          p.textContent = l;
          f.append(p);
        });
        svg.append(f);
        return { peso: 0.3 + e.text.length * 0.03, em: (t, a, d) => (f.style.clipPath = `inset(-20% ${100 - 104 * clamp((t - a) / d)}% -20% -4%)`) };
      }
      const pts = e.points && e.points.map((p) => [X(e.x + p[0]), Y(e.y + p[1])]);
      if (e.type === 'freedraw') {
        const p = traco(svg, 'M' + pts.map((q) => q.map((v) => v.toFixed(1)).join(' ')).join('L'), { w: esp, c: cor });
        return { peso: 0.6, em: (t, a, d) => (draw(p, (t - a) / d), (p.style.opacity = t > a ? 1 : 0)) };
      }
      const o = esboco(svg, { tipo: T[e.type] || 'ret', x: X(e.x), y: Y(e.y), w: e.width * esc, h: e.height * esc, pts, esp, cor, solto, s: i * 17.3 + 1, vao: Math.max(12, esp * 3), fundo: e.backgroundColor && e.backgroundColor !== 'transparent' ? e.backgroundColor : null });
      return { peso: 1, em: (t, a, d) => o.em(t, { at: a, dur: d, ferve }) };
    }),
    tot = itens.reduce((a, b) => a + b.peso, 0);
  return {
    n: itens.length,
    em(t, { at = 0, dur = 3 } = {}) {
      let a = at;
      itens.forEach((i) => {
        const d = (i.peso / tot) * dur;
        i.em(t, a, d * 1.25);
        a += d;
      });
    },
  };
}
// ===== Papel recortado em 2D =====
// passo: segura cada quadro para dar cadência de stop motion. Use em seek(passo(t)) só no trecho de papel.
const passo = (t, fps = 12) => Math.floor(t * fps + 1e-6) / fps;
// peca(pai,{w,h,camadas:[{d,cor}]}): recorte de cartolina com fibra, borda escura fina, lábio claro do lado da luz e sombra entre camadas.
let _pp = 0;
function peca(pai, { x = 0, y = 0, w, h, camadas, sombra = '#5b3a1a', esp = 3 } = {}) {
  const id = 'pp' + _pp++,
    e = document.createElement('div');
  e.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;transform-origin:50% 100%`;
  e.innerHTML =
    `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="overflow:visible"><defs><filter id="${id}" x="-20%" y="-20%" width="150%" height="150%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".55 .7" numOctaves="3" seed="${_pp}" result="n"/><feColorMatrix in="n" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .5 .5 0 0 -.42" result="f"/><feComposite in="f" in2="SourceAlpha" operator="in" result="g"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="g"/></feMerge></filter></defs>` +
    camadas
      .map(
        (c, i) =>
          `<g style="filter:drop-shadow(${i ? 3 : 9}px ${i ? 4 : 14}px ${i ? 3 : 12}px ${sombra}${i ? '66' : '59'})"><path d="${c.d}" fill="${c.cor}" stroke="#0004" stroke-width="${esp}" filter="url(#${id})"/><path d="${c.d}" fill="none" stroke="#fff8" stroke-width="${esp * 0.7}" transform="translate(${-esp * 0.7} ${-esp * 0.7})" style="clip-path:path('${c.d}')"/></g>`,
      )
      .join('') +
    '</svg>';
  pai.append(e);
  return e;
}
// dobra: a peça se levanta da mesa girando no vinco de baixo, passa do ponto e assenta. Nada de escala nem de fade em papel.
function dobra(el, t, { at = 0, dur = 0.8, x = 0, y = 0, r = 0, p = 1500 } = {}) {
  const k = (t - at) / dur,
    a = k <= 0 ? 90 : k >= 1 ? 0 : 90 * Math.exp(-5.2 * k) * Math.cos(9.5 * k) * (1 - k * k);
  el.style.visibility = k <= 0 ? 'hidden' : 'visible';
  el.style.transform = `perspective(${p}px) translate(${x}px,${y}px) rotate(${r}deg) rotateX(${-a}deg)`;
  return k;
}
// ===== Música =====
// pulso: 1 na batida, caindo até 0. compasso: índice da batida atual. B aceita BPM ou a lista medida pelo ritmo.py.
const batidaEm = (t, B, ini = 0) => {
  if (!Array.isArray(B)) return { i: Math.floor((t - ini) * (B / 60) + 1e-6), f: (((t - ini) * B) / 60) % 1 };
  let i = -1;
  while (i + 1 < B.length && B[i + 1] <= t) i++;
  return { i, f: i < 0 ? 1 : clamp((t - B[i]) / ((B[i + 1] ?? B[i] + 0.5) - B[i])) };
};
const pulso = (t, B, { ini = 0, queda = 5 } = {}) => (t < ini ? 0 : Math.exp(-queda * batidaEm(t, B, ini).f));
