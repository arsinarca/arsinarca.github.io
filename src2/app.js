// Ars in Arca — η πόλη από κουτιά.
// Κάθε μέλος είναι ένα κουτί (arca). Κάθε δράση είναι μια διαδρομή (dérive) ανάμεσά τους.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Σε προεπισκόπηση (ή από δίσκο) οι σύνδεσμοι σε φάκελο δείχνουν ρητά στο index.html του.
if (location.protocol === 'file:' || !/arsinarca\.com$|github\.io$|^localhost$|^127\./.test(location.hostname)) {
  document.addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    const h = a.getAttribute('href'); if (/^[a-z]+:/i.test(h) || h.startsWith('#')) return;
    const [p, hash] = h.split('#');
    if (p === '' || p.endsWith('/')) { e.preventDefault(); location.href = p + 'index.html' + (hash ? '#' + hash : ''); }
  });
}

const D = JSON.parse(document.getElementById('arca-data').textContent);
const S = D.strings;
const stage = document.querySelector('.stage');
const host = document.getElementById('scene');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const COL = { ground: 0x120b10, line: 0xefe4d6, dim: 0x5b4a52, hot: 0xff2e93, face: 0x1b1217 };

// ---------------------------------------------------------------- χωρίς WebGL → αρχείο
function webglOK() {
  try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; }
}
if (!webglOK()) { stage.classList.add('no-gl'); setView('archive'); }
else init();

function init() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setClearColor(COL.ground, 1);
  host.appendChild(renderer.domElement);
  renderer.domElement.setAttribute('aria-hidden', 'true');

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(COL.ground, 30, 70);
  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 200);
  const CITY = new THREE.Vector3(17, 15, 19);
  camera.position.copy(CITY);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.dampingFactor = 0.07;
  controls.maxPolarAngle = Math.PI * 0.46; controls.minDistance = 8; controls.maxDistance = 70;
  controls.autoRotate = !reduce; controls.autoRotateSpeed = 0.35;
  controls.enablePan = true;

  // ---------------------------------------------------------- ο χάρτης της πόλης
  const ground = new THREE.Group(); scene.add(ground);
  const gl = [], gm = [];
  for (let i = -40; i <= 40; i += 1) {
    const arr = i % 4 === 0 ? gm : gl;
    arr.push(-40, 0, i, 40, 0, i, i, 0, -40, i, 0, 40);
  }
  const mkLines = (arr, color, op) => {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(arr, 3));
    return new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color, transparent: true, opacity: op }));
  };
  ground.add(mkLines(gl, 0x3b2833, 0.35), mkLines(gm, 0x6e4a5c, 0.45));

  // ---------------------------------------------------------- τα κουτιά
  const loader = new THREE.TextureLoader();
  let loaded = 0; const toLoad = D.members.filter((m) => m.thumb).length;
  const prog = document.querySelector('.loading b');
  const loadingEl = document.querySelector('.loading');
  const done = () => { loaded++; if (prog) prog.textContent = Math.round((loaded / Math.max(toLoad, 1)) * 100) + '%'; if (loaded >= toLoad) loadingEl && loadingEl.classList.add('gone'); };
  if (!toLoad) loadingEl && loadingEl.classList.add('gone');
  setTimeout(() => loadingEl && loadingEl.classList.add('gone'), 3500); // ποτέ δεν κρατά τη σκηνή όμηρο

  const boxes = [];
  const n = D.members.length;
  const cols = Math.ceil(Math.sqrt(n * 1.25));
  const rng = mulberry(7);
  D.members.forEach((m, i) => {
    const w = m.founder ? 2.3 : 1.35 + Math.min(m.works, 30) / 60;
    const h = m.founder ? 1.6 : 0.55 + Math.log(1 + m.works) * 0.32;
    const g = new THREE.Group();
    const bodyGeo = new THREE.BoxGeometry(w, h, w);
    const body = new THREE.Mesh(bodyGeo, new THREE.MeshBasicMaterial({ color: COL.face, transparent: true, opacity: 0.94 }));
    body.position.y = h / 2;
    const edges = new THREE.LineSegments(new THREE.EdgesGeometry(bodyGeo), new THREE.LineBasicMaterial({ color: COL.line, transparent: true, opacity: 0.9 }));
    edges.position.y = h / 2;
    // καπάκι με άρθρωση στην πίσω ακμή
    const hinge = new THREE.Group(); hinge.position.set(0, h, -w / 2);
    const lidGeo = new THREE.BoxGeometry(w * 1.04, 0.06, w * 1.04);
    const side = new THREE.MeshBasicMaterial({ color: 0x24171e });
    const top = new THREE.MeshBasicMaterial({ color: 0x8a7f86 });
    const lid = new THREE.Mesh(lidGeo, [side, side, top, side, side, side]);
    lid.position.set(0, 0.03, w / 2);
    const lidEdges = new THREE.LineSegments(new THREE.EdgesGeometry(lidGeo), new THREE.LineBasicMaterial({ color: COL.line }));
    lidEdges.position.copy(lid.position);
    hinge.add(lid, lidEdges);
    // το έργο μέσα στο κουτί
    const card = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.9, w * 0.9), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, side: THREE.DoubleSide }));
    card.position.set(0, h * 0.5, 0); card.visible = false;
    if (m.thumb) {
      loader.load(m.thumb, (t) => {
        t.colorSpace = THREE.SRGBColorSpace; card.material.map = t; card.material.needsUpdate = true;
        const a = t.image.width / t.image.height; card.scale.set(a >= 1 ? 1 : a, a >= 1 ? 1 / a : 1, 1);
        const c = t.clone(); c.needsUpdate = true; c.repeat.set(a >= 1 ? 1 / a : 1, a >= 1 ? 1 : a); c.offset.set(a >= 1 ? (1 - 1 / a) / 2 : 0, a >= 1 ? 0 : (1 - a) / 2);
        top.map = c; top.needsUpdate = true; done();
      }, undefined, done);
    } else {
      const it = initialsTexture(m.initials); card.material.map = it; card.material.needsUpdate = true; top.map = it; top.needsUpdate = true;
    }
    g.add(body, edges, hinge, card);
    const cx = (i % cols) - (cols - 1) / 2, cz = Math.floor(i / cols) - (Math.ceil(n / cols) - 1) / 2;
    const city = new THREE.Vector3(cx * 3.4 + (rng() - 0.5) * 0.9, 0, cz * 3.4 + (rng() - 0.5) * 0.9);
    g.position.copy(city);
    g.rotation.y = (rng() - 0.5) * 0.35;
    scene.add(g);
    const b = { m, g, body, edges, lidEdges, hinge, card, top, h, w, city, time: new THREE.Vector3(), target: city.clone(), lidT: 0, lidA: 0, cardT: 0, cardA: 0, on: true };
    body.userData.b = b;
    boxes.push(b);
  });
  const bySlug = Object.fromEntries(boxes.map((b) => [b.m.slug, b]));

  // διάταξη «χρόνος»: κάθε κουτί στη χρονιά της πρώτης του δράσης
  const years = [...new Set(D.exhibitions.map((e) => e.year))].sort();
  const yx = (y) => (years.indexOf(y) - (years.length - 1) / 2) * 7.2;
  const perYear = {};
  boxes.forEach((b) => {
    const y = b.m.first && years.includes(b.m.first) ? b.m.first : years[years.length - 1];
    const k = (perYear[y] = (perYear[y] || 0) + 1) - 1;
    b.time.set(yx(y) + ((k % 3) - 1) * 2.05, 0, -1.6 - Math.floor(k / 3) * 2.3);
  });
  // σταθμοί του χρόνου
  const stations = new THREE.Group(); stations.visible = false; scene.add(stations);
  const railPts = [];
  years.forEach((y) => railPts.push(yx(y), 0.02, 3, yx(y) + 0.001, 0.02, 3));
  const rail = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(yx(years[0]) - 3, 0.02, 3), new THREE.Vector3(yx(years[years.length - 1]) + 3, 0.02, 3)]), new THREE.LineBasicMaterial({ color: COL.line }));
  stations.add(rail);
  years.forEach((y) => {
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.32, 0.46, 32), new THREE.MeshBasicMaterial({ color: COL.line, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI / 2; ring.position.set(yx(y), 0.03, 3); stations.add(ring);
  });

  // ---------------------------------------------------------- η κλωστή (dérive)
  let thread = null, walker = null, curve = null, threadT = 0;
  const threadMat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { uTime: { value: 0 }, uReveal: { value: 0 }, uColor: { value: new THREE.Color(COL.hot) }, uLen: { value: 1 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform float uTime; uniform float uReveal; uniform vec3 uColor; uniform float uLen; varying vec2 vUv;' +
      'void main(){ if (vUv.x > uReveal) discard; float d = fract(vUv.x * uLen * 0.9 - uTime * 0.6); float a = smoothstep(0.0, 0.08, d) * (1.0 - smoothstep(0.55, 0.62, d)); gl_FragColor = vec4(uColor, 0.35 + 0.65 * a); }'
  });
  const walkerMesh = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 16), new THREE.MeshBasicMaterial({ color: 0xffffff }));
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), color: COL.hot, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  halo.scale.set(2.2, 2.2, 1); walkerMesh.add(halo);

  let route = D.exhibitions.length ? D.exhibitions[D.defaultRoute] : null;
  function buildThread() {
    if (thread) { scene.remove(thread); thread.geometry.dispose(); }
    if (!route) return;
    const parts = route.participants.map((s) => bySlug[s]).filter(Boolean);
    boxes.forEach((b) => { b.on = parts.length === 0 || parts.includes(b); });
    if (parts.length < 2) { curve = null; thread = null; walker && scene.remove(walker); return; }
    // περιπλάνηση: ο κοντινότερος γείτονας, όπως περπατάμε
    const left = parts.slice(); const walk = [left.shift()];
    while (left.length) {
      const last = walk[walk.length - 1].target;
      let bi = 0, bd = Infinity;
      left.forEach((b, i) => { const d = b.target.distanceToSquared(last); if (d < bd) { bd = d; bi = i; } });
      walk.push(left.splice(bi, 1)[0]);
    }
    const pts = [];
    walk.forEach((b, i) => {
      const p = b.target.clone(); p.y = b.h + 0.5;
      if (i > 0) { const prev = pts[pts.length - 1]; const mid = prev.clone().lerp(p, 0.5); mid.y = Math.max(prev.y, p.y) + 0.9 + prev.distanceTo(p) * 0.08; pts.push(mid); }
      pts.push(p);
    });
    curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal');
    const len = curve.getLength();
    thread = new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(64, pts.length * 24), 0.045, 8, false), threadMat);
    threadMat.uniforms.uLen.value = len; threadMat.uniforms.uReveal.value = reduce ? 1 : 0;
    scene.add(thread);
    walker = walkerMesh; scene.add(walker); threadT = 0;
  }

  // ---------------------------------------------------------- ετικέτες ονομάτων
  const labels = document.createElement('div'); labels.className = 'labels'; labels.setAttribute('aria-hidden', 'true');
  stage.appendChild(labels);
  boxes.forEach((b) => { const el = document.createElement('span'); el.textContent = b.m.name; labels.appendChild(el); b.label = el; });

  const yearLabels = years.map((y) => { const el = document.createElement('span'); el.className = 'yr'; el.textContent = y; labels.appendChild(el); return { el, p: new THREE.Vector3(yx(y), 0, 3.9) }; });

  // ---------------------------------------------------------- αλληλεπίδραση
  const ray = new THREE.Raycaster(); const ptr = new THREE.Vector2(); let hover = null, selected = null, downAt = null;
  const panel = document.querySelector('.panel');
  const pick = (e) => {
    const r = renderer.domElement.getBoundingClientRect();
    ptr.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ptr, camera);
    const hit = ray.intersectObjects(boxes.map((b) => b.body))[0];
    return hit ? hit.object.userData.b : null;
  };
  renderer.domElement.addEventListener('pointermove', (e) => {
    const b = pick(e); if (b !== hover) { hover = b; renderer.domElement.style.cursor = b ? 'pointer' : ''; }
  });
  renderer.domElement.addEventListener('pointerdown', (e) => { downAt = [e.clientX, e.clientY]; controls.autoRotate = false; });
  renderer.domElement.addEventListener('pointerup', (e) => {
    if (!downAt || Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 6) return;
    const b = pick(e); b ? select(b) : select(null);
  });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') select(null); });

  function select(b) {
    selected = b;
    stage.classList.toggle('focus', !!b);
    if (!b) { panel.hidden = true; return; }
    const m = b.m;
    panel.querySelector('.p-name').textContent = m.name;
    panel.querySelector('.p-meta').textContent = m.meta;
    const fig = panel.querySelector('.p-fig');
    fig.innerHTML = m.thumb ? '<img alt="" src="' + m.thumb + '">' : '<span class="ini">' + m.initials + '</span>';
    panel.querySelector('.p-routes').innerHTML = m.exs.map((s) => {
      const e = D.exhibitions.find((x) => x.slug === s); return e ? '<li><button type="button" data-route="' + e.slug + '"><span class="y">' + e.year + '</span> ' + esc(e.title) + '</button></li>' : '';
    }).join('');
    panel.querySelector('.p-link').href = m.url;
    panel.hidden = false;
    controls.autoRotate = false;
    tweenTarget(b.target.clone().setY(b.h * 0.6));
  }
  panel.querySelector('.p-close').addEventListener('click', () => select(null));
  panel.addEventListener('click', (e) => { const r = e.target.closest('[data-route]'); if (r) setRoute(r.dataset.route); });

  // διαδρομές (δράσεις)
  const chips = document.querySelectorAll('.routes [data-route]');
  function setRoute(slug) {
    route = D.exhibitions.find((e) => e.slug === slug) || route;
    chips.forEach((c) => c.setAttribute('aria-pressed', String(c.dataset.route === route.slug)));
    const cap = document.querySelector('.route-cap');
    if (cap) cap.innerHTML = '<a href="' + route.url + '">' + esc(route.title) + '</a> <span>' + esc(route.meta) + '</span>';
    buildThread();
  }
  chips.forEach((c) => c.addEventListener('click', () => setRoute(c.dataset.route)));

  // όψεις
  let mode = 'city';
  document.querySelectorAll('.views [data-view]').forEach((v) => v.addEventListener('click', () => {
    const want = v.dataset.view;
    if (want === 'archive') { setView('archive'); return; }
    setView('scene'); mode = want; select(null);
    stage.classList.toggle('timeview', mode === 'time');
    boxes.forEach((b) => b.target.copy(mode === 'time' ? b.time : b.city));
    stations.visible = mode === 'time';
    if (mode === 'time') {
      // κάδρο που χωρά όλες τις χρονιές
      const bb = new THREE.Box3(); boxes.forEach((b) => bb.expandByPoint(b.time)); bb.expandByPoint(new THREE.Vector3(0, 0, 4.5));
      const c = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
      const fit = Math.max(sz.x / camera.aspect, sz.z) * 1.2 + 6;
      controls.autoRotate = false;
      tweenCamera(new THREE.Vector3(c.x, fit * 1.05, c.z + fit * 0.62), c);
    } else { tweenCamera(CITY.clone(), new THREE.Vector3(0, 0, 0)); controls.autoRotate = !reduce; }
    setTimeout(buildThread, reduce ? 0 : 900);
    document.querySelectorAll('.views [data-view]').forEach((x) => x.setAttribute('aria-pressed', String(x === v)));
  }));

  // κάμερα
  let camFrom = null, camTo = null, tgtFrom = null, tgtTo = null, camK = 1;
  function tweenCamera(pos, tgt) { camFrom = camera.position.clone(); camTo = pos; tgtFrom = controls.target.clone(); tgtTo = tgt; camK = reduce ? 1 : 0; if (reduce) { camera.position.copy(pos); controls.target.copy(tgt); } }
  function tweenTarget(tgt) { tweenCamera(camera.position.clone().add(tgt.clone().sub(controls.target)).multiplyScalar(1).lerp(tgt.clone().add(new THREE.Vector3(6, 6, 7)), 0.6), tgt); }

  // ---------------------------------------------------------- βρόχος
  function resize() {
    const w = host.clientWidth, h = host.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(host); resize();
  if (camera.aspect < 1) { CITY.multiplyScalar(1.15 / Math.max(camera.aspect, 0.45)); camera.position.copy(CITY); }
  setRoute(route ? route.slug : null);

  const clock = new THREE.Clock(); const v = new THREE.Vector3();
  const ease = (t) => 1 - Math.pow(1 - t, 4);
  renderer.setAnimationLoop(() => {
    const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
    if (camK < 1) {
      camK = Math.min(1, camK + dt / 1.2); const k = ease(camK);
      camera.position.lerpVectors(camFrom, camTo, k); controls.target.lerpVectors(tgtFrom, tgtTo, k);
    }
    controls.update();
    boxes.forEach((b) => {
      b.g.position.lerp(b.target, reduce ? 1 : 1 - Math.pow(0.002, dt));
      const open = b === selected ? 1 : 0, peek = b === hover && b !== selected ? 1 : 0;
      b.lidT = open ? -1.95 : peek ? -0.35 : 0;
      b.lidA += (b.lidT - b.lidA) * (reduce ? 1 : 1 - Math.pow(0.0005, dt));
      b.hinge.rotation.x = b.lidA;
      b.cardT = open; b.cardA += (b.cardT - b.cardA) * (reduce ? 1 : 1 - Math.pow(0.001, dt));
      b.card.visible = b.cardA > 0.01; b.card.material.opacity = b.cardA;
      b.card.position.y = b.h * 0.5 + b.cardA * (b.w * 0.55 + 0.9);
      b.card.quaternion.copy(camera.quaternion);
      const lit = b.on || !route;
      const col = b === hover || b === selected ? COL.hot : lit ? COL.line : COL.dim;
      b.edges.material.color.setHex(col); b.lidEdges.material.color.setHex(col);
      b.edges.material.opacity = lit ? 0.95 : 0.45;
      // ετικέτα
      v.copy(b.g.position); v.y += b.h + 0.35 + b.cardA * (b.w * 1.05 + 0.9); v.project(camera);
      const x = (v.x * 0.5 + 0.5) * host.clientWidth, y = (-v.y * 0.5 + 0.5) * host.clientHeight;
            b.label.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px) translate(-50%,-100%)';
      b.label.style.opacity = v.z > 1 ? 0 : b === hover || b === selected ? 1 : 0;
      const tl = b.top.color.getHex(), want = b === hover || b === selected ? 0xffffff : lit ? 0x9a8f96 : 0x3a3035;
      if (tl !== want) b.top.color.setHex(want);
      b.label.classList.toggle('hot', b === hover || b === selected);
    });
    yearLabels.forEach((yl) => {
      if (!stations.visible) { yl.el.style.opacity = 0; return; }
      v.copy(yl.p).project(camera);
      yl.el.style.opacity = 1;
      yl.el.style.transform = 'translate(' + ((v.x * 0.5 + 0.5) * host.clientWidth).toFixed(1) + 'px,' + ((-v.y * 0.5 + 0.5) * host.clientHeight).toFixed(1) + 'px) translate(-50%,0)';
    });
    if (thread && curve) {
      threadMat.uniforms.uTime.value = reduce ? 0 : t;
      if (threadMat.uniforms.uReveal.value < 1) threadMat.uniforms.uReveal.value = Math.min(1, threadMat.uniforms.uReveal.value + dt / 2.2);
      threadT = (threadT + (reduce ? 0 : dt * 0.035)) % 1;
      const u = Math.min(threadT, threadMat.uniforms.uReveal.value);
      walker.position.copy(curve.getPointAt(u));
      halo.material.opacity = 0.75 + Math.sin(t * 3) * 0.2;
    }
    renderer.render(scene, camera);
  });
}

// ---------------------------------------------------------------- όψη αρχείου
function setView(v) {
  const arch = document.getElementById('archive');
  const isA = v === 'archive';
  arch.hidden = !isA; stage.classList.toggle('show-archive', isA);
  document.querySelectorAll('.views [data-view]').forEach((x) => x.setAttribute('aria-pressed', String(isA ? x.dataset.view === 'archive' : x.getAttribute('aria-pressed') === 'true' && x.dataset.view !== 'archive')));
  if (isA) arch.focus({ preventScroll: true });
}

// ---------------------------------------------------------------- βοηθητικά
function esc(s) { return String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
function mulberry(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function initialsTexture(txt) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  x.fillStyle = '#2a1a22'; x.fillRect(0, 0, 256, 256);
  x.strokeStyle = '#ff2e93'; x.lineWidth = 3; x.strokeRect(10, 10, 236, 236);
  x.fillStyle = '#efe4d6'; x.font = '600 96px Commissioner, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, 128, 134);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function glowTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,.5)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
