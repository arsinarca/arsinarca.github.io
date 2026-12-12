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
else {
  // οι ετικέτες στα χαρτόκουτα γράφονται με τις γραμματοσειρές του site: περίμενέ τες λίγο
  const f = document.fonts && document.fonts.load ? Promise.all(['700 40px Commissioner', '600 19px "JetBrains Mono"'].map((q) => document.fonts.load(q))).catch(() => 0) : Promise.resolve();
  Promise.race([f, new Promise((r) => setTimeout(r, 1200))]).then(init);
}

function init() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setClearColor(COL.ground, 1);
  host.appendChild(renderer.domElement);
  renderer.domElement.setAttribute('aria-hidden', 'true');

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(COL.ground, 45, 130);
  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 200);
  // η πόλη κάθεται λίγο πάνω δεξιά, για να μην την κρύβει ο τίτλος κάτω αριστερά
  const CT = new THREE.Vector3(-1.2, 0, 2.6);
  const CITY = CT.clone().add(new THREE.Vector3(21.5, 19.5, 23.5));
  camera.position.copy(CITY);
  const controls = new OrbitControls(camera, renderer.domElement); controls.target.copy(CT);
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
  const rng = mulberry(7);
  // διάταξη «πόλη»: ένα ιπποδάμειο ρυμοτομικό σχέδιο στο έδαφος, και τα κουτιά πάνω του σαν κτήρια,
  // ένα σε κάθε οικόπεδο. Όσοι έμαθαν στο ίδιο εργαστήριο μένουν στα ίδια οικοδομικά τετράγωνα·
  // οι φίλοι καλλιτέχνες στα τετράγωνα ανάμεσά τους. Καμία ταμπέλα.
  const P = 6.4, AV = 1.1, LOT = 1.27;
  const bx = (c) => (c - 1.5) * P + (c >= 2 ? AV / 2 : -AV / 2) + Math.floor((c - 2) / 4) * 0;   // λεωφόρος ανάμεσα στη 2η και 3η στήλη
  const bz = (r) => (r - 0.5) * P;
  const GROUPS = { dionysopoulou: [[1, 0], [0, 0], [0, 1]], beroutsos: [[2, 0], [3, 0], [3, 1]], friends: [[1, 1], [2, 1]] };
  const cityPos = {}, usedBlocks = new Set();
  Object.entries(GROUPS).forEach(([k, blocks]) => {
    const ms = D.members.filter((m) => (GROUPS[m.circle] ? m.circle : 'friends') === k);
    const t = ms.find((m) => m.teacher); const order = t ? [t, ...ms.filter((m) => m !== t)] : ms;
    // ο δάσκαλος στο οικόπεδο του πρώτου τετραγώνου που κοιτάζει προς τους άλλους
    const lots = []; blocks.forEach(([c, r]) => { usedBlocks.add(c + ',' + r); const dx = k === 'beroutsos' ? -1 : 1; [[dx, 1], [-dx, 1], [dx, -1], [-dx, -1]].forEach(([u, v]) => lots.push(new THREE.Vector3(bx(c) + u * LOT, 0, bz(r) + v * LOT))); });
    order.forEach((m, j) => { cityPos[m.slug] = lots[j % lots.length]; });
  });
  D.members.forEach((m, i) => {
    const w = m.founder ? 2.3 : 1.35 + Math.min(m.works, 30) / 60;
    const h = m.founder ? 1.6 : 0.55 + Math.log(1 + m.works) * 0.32;
    const g = new THREE.Group();
    // χαρτόκουτο: ξύλο-καφέ χαρτόνι, ετικέτα με το όνομα μπροστά, βέλη «αυτή η πλευρά πάνω» στα πλάγια
    const bodyGeo = new THREE.BoxGeometry(w, h, w);
    const shade = [0xd6ccc1, 0xb3a99e, 0x3a2e26, 0x3a2e26, 0xf3ede6, 0xa39a90]; // +x −x +y −y +z −z: ψεύτικος φωτισμός
    const faceTex = [kraftSide(), kraftSide(), kraftTex(), kraftTex(), kraftFront(m.name, i + 1), kraftTex()];
    const bodyMats = shade.map((c, k) => new THREE.MeshBasicMaterial({ color: c, map: faceTex[k] }));
    bodyMats.forEach((mm, k) => (mm.userData.base = shade[k]));
    const body = new THREE.Mesh(bodyGeo, bodyMats);
    body.position.y = h / 2;
    const edges = new THREE.LineSegments(new THREE.EdgesGeometry(bodyGeo), new THREE.LineBasicMaterial({ color: COL.line, transparent: true, opacity: 0.9 }));
    edges.position.y = h / 2;
    // τέσσερα πτερύγια: τα δύο μακριά (μπρος/πίσω) πάνω, τα δύο κοντά (πλάγια) από κάτω
    const T = 0.035;
    const flapLine = new THREE.LineBasicMaterial({ color: COL.line });
    const under = new THREE.MeshBasicMaterial({ color: 0x8c6a48, map: kraftTex() });
    const mkTop = (offV) => { const mm = new THREE.MeshBasicMaterial({ color: 0xe8e0d8, map: kraftTex() }); mm.userData.offV = offV; return mm; };
    const tops = [mkTop(0.5), mkTop(0)];
    const flap = (geoW, geoD, topMat, pos) => {
      const geo = new THREE.BoxGeometry(geoW, T, geoD);
      const mesh = new THREE.Mesh(geo, topMat ? [under, under, topMat, under, under, under] : under);
      mesh.position.copy(pos);
      const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo), flapLine); e.position.copy(pos);
      return [mesh, e];
    };
    const hinges = [];
    const mkHinge = (x, z, parts) => { const hg = new THREE.Group(); hg.position.set(x, h, z); hg.add(...parts); g.add(hg); hinges.push(hg); return hg; };
    const back = mkHinge(0, -w / 2, flap(w, w / 2, tops[0], new THREE.Vector3(0, T * 1.5, w / 4)));
    const front = mkHinge(0, w / 2, flap(w, w / 2, tops[1], new THREE.Vector3(0, T * 1.5, -w / 4)));
    const left = mkHinge(-w / 2, 0, flap(w / 2, w * 0.96, null, new THREE.Vector3(w / 4, T * 0.5, 0)));
    const right = mkHinge(w / 2, 0, flap(w / 2, w * 0.96, null, new THREE.Vector3(-w / 4, T * 0.5, 0)));
    const hinge = { back, front, left, right };
    // το έργο μέσα στο κουτί
    const card = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.9, w * 0.9), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, side: THREE.DoubleSide }));
    card.position.set(0, h * 0.5, 0); card.visible = false;
    const setTop = (img) => {
      const t = topTexture(img, m.initials);
      tops.forEach((mm) => { const c = t.clone(); c.needsUpdate = true; c.repeat.set(1, 0.5); c.offset.set(0, mm.userData.offV); mm.map = c; mm.needsUpdate = true; });
    };
    if (m.thumb) {
      loader.load(m.thumb, (t) => {
        t.colorSpace = THREE.SRGBColorSpace; card.material.map = t; card.material.needsUpdate = true;
        const a = t.image.width / t.image.height; card.scale.set(a >= 1 ? 1 : a, a >= 1 ? 1 / a : 1, 1);
        setTop(t.image); done();
      }, undefined, done);
    } else {
      const it = initialsTexture(m.initials); card.material.map = it; card.material.needsUpdate = true; setTop(null);
    }
    const top = tops;
    const lidEdges = flapLine;
    g.add(body, edges, card);
    const city = cityPos[m.slug].clone();
    g.position.copy(city);
    g.rotation.y = 0;   // κτήρια στη γραμμή του δρόμου
    scene.add(g);
    const b = { m, g, body, bodyMats, edges, lidEdges, hinge, card, top, h, w, city, time: new THREE.Vector3(), target: city.clone(), lidT: 0, lidA: 0, cardT: 0, cardA: 0, on: true };
    body.userData.b = b;
    boxes.push(b);
  });

  // ---------------------------------------------------------- ο χάρτης της πόλης στο έδαφος
  const MAPW = 84;
  const cityMap = new THREE.Mesh(new THREE.PlaneGeometry(MAPW, MAPW), new THREE.MeshBasicMaterial({ map: cityMapTexture(MAPW, bx, bz, P, AV, LOT, usedBlocks), transparent: true, depthWrite: false }));
  cityMap.rotation.x = -Math.PI / 2; cityMap.position.y = 0.012; scene.add(cityMap);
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
    const rc = document.querySelector('.rt-cur');
    if (rc) { rc.querySelector('.y').textContent = route.year; rc.querySelector('.rt-t').textContent = route.title; rc.querySelector('.rt-n').textContent = (D.exhibitions.indexOf(route) + 1) + ' / ' + D.exhibitions.length; }
    buildThread();
  }
  chips.forEach((c) => c.addEventListener('click', () => { setRoute(c.dataset.route); toggleMenu(false); }));
  // μπάρα δράσεων: ← τρέχουσα → και λίστα όλων ανά χρονιά (χωράει όσες δράσεις κι αν προστεθούν)
  const order = D.exhibitions.map((e) => e.slug);
  const menu = document.querySelector('.route-menu'), cur = document.querySelector('.rt-cur');
  function toggleMenu(open) {
    if (!menu) return; open = open === undefined ? menu.hidden : open;
    menu.hidden = !open; cur.setAttribute('aria-expanded', String(open)); stage.classList.toggle('menu-open', open);
    if (open) { const on = menu.querySelector('[aria-pressed=true]'); on && on.scrollIntoView({ block: 'nearest' }); }
  }
  cur && cur.addEventListener('click', () => toggleMenu());
  document.querySelectorAll('.rt-step').forEach((b) => b.addEventListener('click', () => {
    const k = (order.indexOf(route.slug) + Number(b.dataset.step) + order.length) % order.length; setRoute(order[k]);
  }));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') toggleMenu(false); });
  document.addEventListener('click', (e) => { if (menu && !menu.hidden && !e.target.closest('.route-menu,.rt-cur')) toggleMenu(false); });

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
    } else { tweenCamera(CITY.clone(), CT.clone()); controls.autoRotate = !reduce; }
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
  if (camera.aspect < 1) { CT.set(0, 0, 0); controls.target.copy(CT); CITY.set(18.5, 16.5, 20.5).multiplyScalar(1.15 / Math.max(camera.aspect, 0.45)); camera.position.copy(CITY); }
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
      b.lidT = open ? 1 : peek ? 0.18 : 0;
      b.lidA += (b.lidT - b.lidA) * (reduce ? 1 : 1 - Math.pow(0.0005, dt));
      // πρώτα ανοίγουν τα μακριά πτερύγια, λίγο μετά τα κοντά
      const la = b.lidA, sa = Math.max(0, (b.lidA - 0.25) / 0.75);
      b.hinge.back.rotation.x = -2.25 * la; b.hinge.front.rotation.x = 2.25 * la;
      b.hinge.left.rotation.z = 2.0 * sa; b.hinge.right.rotation.z = -2.0 * sa;
      b.cardT = open; b.cardA += (b.cardT - b.cardA) * (reduce ? 1 : 1 - Math.pow(0.001, dt));
      b.card.visible = b.cardA > 0.01; b.card.material.opacity = b.cardA;
      b.card.position.y = b.h * 0.5 + b.cardA * (b.w * 0.55 + 0.9);
      b.card.quaternion.copy(camera.quaternion);
      const lit = b.on || !route;
      const col = b === hover || b === selected ? COL.hot : lit ? 0x5a4030 : COL.dim;
      b.edges.material.color.setHex(col); b.lidEdges.color.setHex(col);
      b.edges.material.opacity = lit ? 0.95 : 0.45;
      // ετικέτα
      v.copy(b.g.position); v.y += b.h + 0.35 + b.cardA * (b.w * 1.05 + 0.9); v.project(camera);
      const x = (v.x * 0.5 + 0.5) * host.clientWidth, y = (-v.y * 0.5 + 0.5) * host.clientHeight;
            b.label.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px) translate(-50%,-100%)';
      b.label.style.opacity = v.z > 1 ? 0 : b === hover || b === selected ? 1 : 0;
      const want = b === hover || b === selected ? 0xffffff : lit ? 0xe8e0d8 : 0x4a4038;
      if (b.top[0].color.getHex() !== want) { b.top.forEach((mm) => mm.color.setHex(want)); b.bodyMats.forEach((mm) => mm.color.setHex(lit ? mm.userData.base : new THREE.Color(mm.userData.base).multiplyScalar(0.35).getHex())); }
      b.label.classList.toggle('hot', b === hover || b === selected);
    });
    cityMap.visible = mode === 'city'; ground.visible = mode !== 'city';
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
// ---------------------------------------------------------------- χαρτόνι
function kraftCanvas(W, H, seed) {
  const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#c29464'; x.fillRect(0, 0, W, H);
  const r = mulberry(seed || 3);
  for (let i = 0; i < W * H / 60; i++) { // ίνες
    const a = r() * 0.08; x.fillStyle = r() < 0.5 ? 'rgba(90,55,25,' + a + ')' : 'rgba(255,230,190,' + a + ')';
    x.fillRect(r() * W, r() * H, 1 + r() * 3, 1);
  }
  for (let y = 0; y < H; y += 7) { x.fillStyle = 'rgba(80,50,20,0.035)'; x.fillRect(0, y, W, 3); } // κυματοειδές χαρτόνι από μέσα
  return c;
}
function texOf(c) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
let _kraft = null;
function kraftTex() { return _kraft || (_kraft = texOf(kraftCanvas(256, 256, 1))); }
function kraftSide() {
  const c = kraftCanvas(256, 256, 2); const x = c.getContext('2d');
  x.strokeStyle = 'rgba(25,15,10,.72)'; x.fillStyle = 'rgba(25,15,10,.72)'; x.lineWidth = 7;
  [88, 168].forEach((ax) => { x.beginPath(); x.moveTo(ax, 150); x.lineTo(ax, 78); x.stroke(); x.beginPath(); x.moveTo(ax - 20, 98); x.lineTo(ax, 70); x.lineTo(ax + 20, 98); x.fill(); });
  x.font = '600 19px "JetBrains Mono", monospace'; x.textAlign = 'center'; x.fillText('ΑΥΤΗ Η ΠΛΕΥΡΑ ΠΑΝΩ', 128, 186);
  return texOf(c);
}
function kraftFront(name, no) {
  const c = kraftCanvas(512, 512, 10 + no); const x = c.getContext('2d');
  x.save(); x.translate(256, 250); x.rotate(((no * 37) % 9 - 4) * 0.012);
  x.fillStyle = '#f4efe6'; x.fillRect(-190, -92, 380, 184);
  x.strokeStyle = 'rgba(40,25,20,.55)'; x.lineWidth = 2; x.strokeRect(-178, -80, 356, 160);
  x.fillStyle = '#2a1a22'; x.textAlign = 'left';
  x.font = '500 18px "JetBrains Mono", monospace'; x.fillText('ARS IN ARCA · Νο ' + String(no).padStart(2, '0'), -160, -48);
  x.font = '700 40px Commissioner, sans-serif';
  const words = String(name).split(' '); let line = '', y = 6;
  words.forEach((wd) => { const t = line ? line + ' ' + wd : wd; if (x.measureText(t).width > 320 && line) { x.fillText(line, -160, y); line = wd; y += 44; } else line = t; });
  x.fillText(line, -160, y);
  x.restore();
  x.save(); x.translate(400, 420); x.rotate(-0.25); x.strokeStyle = 'rgba(200,30,70,.55)'; x.fillStyle = 'rgba(200,30,70,.55)'; x.lineWidth = 4;
  x.strokeRect(-92, -24, 184, 48); x.font = '700 24px "JetBrains Mono", monospace'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('ΕΥΘΡΑΥΣΤΟ', 0, 2); x.restore();
  return texOf(c);
}
function topTexture(img, ini) {
  const c = kraftCanvas(512, 512, 5); const x = c.getContext('2d');
  const m = 46, S = 512 - m * 2;
  if (img) {
    const a = img.width / img.height, sw = a >= 1 ? img.height : img.width, sx = (img.width - sw) / 2, sy = (img.height - sw) / 2;
    x.fillStyle = '#f4efe6'; x.fillRect(m - 8, m - 8, S + 16, S + 16);
    x.drawImage(img, sx, sy, sw, sw, m, m, S, S);
  } else {
    x.fillStyle = '#2a1a22'; x.font = '700 150px Commissioner, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(ini, 256, 270);
  }
  // ταινία συσκευασίας κατά μήκος της ραφής
  x.fillStyle = 'rgba(214,184,141,.55)'; x.fillRect(0, 226, 512, 60);
  x.fillStyle = 'rgba(255,255,255,.18)'; x.fillRect(0, 232, 512, 6);
  x.strokeStyle = 'rgba(60,35,20,.35)'; x.lineWidth = 2; x.beginPath(); x.moveTo(0, 256); x.lineTo(512, 256); x.stroke();
  return texOf(c);
}
// ---------------------------------------------------------- ρυμοτομικό σχέδιο (σαν τοπογραφικό του ΦΕΚ)
function cityMapTexture(W, bx, bz, P, AV, LOT, used) {
  const N = 3072, k = N / W, c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d');
  const X = (v) => (v + W / 2) * k, Z = (v) => (v + W / 2) * k;
  const r = mulberry(11), B = 5.0;   // πλευρά οικοδομικού τετραγώνου (ο δρόμος = P − B)
  const ink = (a) => 'rgba(239,228,214,' + a + ')';
  let ot = 101;
  for (let cc = -6; cc <= 9; cc++) for (let rr = -5; rr <= 6; rr++) {
    const cx = bx(cc), cz = bz(rr); if (Math.abs(cx) > W / 2 + 4 || Math.abs(cz) > W / 2 + 4) continue;
    const x0 = X(cx - B / 2), z0 = Z(cz - B / 2), s = B * k, key = cc + ',' + rr;
    const park = key === '-2,1' || key === '6,-1', square = key === '1,-2';
    x.fillStyle = ink(used.has(key) ? 0.075 : 0.035); x.fillRect(x0, z0, s, s);
    x.strokeStyle = ink(used.has(key) ? 0.6 : 0.34); x.lineWidth = used.has(key) ? 2.2 : 1.4; x.strokeRect(x0, z0, s, s);
    if (park) {   // πάρκο: διάδρομοι και δέντρα
      x.strokeStyle = ink(0.22); x.lineWidth = 1.2; x.beginPath(); x.arc(x0 + s / 2, z0 + s / 2, s * 0.32, 0, Math.PI * 2); x.stroke();
      x.beginPath(); x.moveTo(x0, z0); x.lineTo(x0 + s, z0 + s); x.moveTo(x0 + s, z0); x.lineTo(x0, z0 + s); x.stroke();
      x.fillStyle = ink(0.28); for (let t = 0; t < 70; t++) { x.beginPath(); x.arc(x0 + r() * s, z0 + r() * s, 2 + r() * 3, 0, Math.PI * 2); x.fill(); }
    } else if (square) {   // πλατεία
      x.strokeStyle = ink(0.25); x.lineWidth = 1.2; x.strokeRect(x0 + s * 0.18, z0 + s * 0.18, s * 0.64, s * 0.64);
      x.beginPath(); x.arc(x0 + s / 2, z0 + s / 2, s * 0.09, 0, Math.PI * 2); x.stroke();
    } else if (used.has(key)) {   // τα οικόπεδα των μελών: 2×2
      x.strokeStyle = ink(0.32); x.lineWidth = 1.2; x.setLineDash([6, 5]);
      x.beginPath(); x.moveTo(x0 + s / 2, z0); x.lineTo(x0 + s / 2, z0 + s); x.moveTo(x0, z0 + s / 2); x.lineTo(x0 + s, z0 + s / 2); x.stroke(); x.setLineDash([]);
    } else {   // πολυκατοικίες περιμετρικά, ακάλυπτος στη μέση
      const d = (1.05 + r() * 0.35) * k; x.fillStyle = ink(0.06); x.strokeStyle = ink(0.2); x.lineWidth = 1;
      const strip = (ax, az, bw, bh, alongX) => { let p = 0; const L = alongX ? bw : bh; while (p < L - 4) { const w = Math.min(L - p, (0.8 + r() * 1.3) * k); const rx = alongX ? ax + p : ax, rz = alongX ? az : az + p; const rw = alongX ? w : bw, rh = alongX ? bh : w; x.fillRect(rx, rz, rw, rh); x.strokeRect(rx, rz, rw, rh); p += w; } };
      strip(x0, z0, s, d, true); strip(x0, z0 + s - d, s, d, true); strip(x0, z0 + d, d, s - 2 * d, false); strip(x0 + s - d, z0 + d, d, s - 2 * d, false);
    }
    x.fillStyle = ink(0.32); x.font = '500 15px "JetBrains Mono", monospace'; x.fillText('Ο.Τ. ' + (ot++), x0 + 6, z0 + s - 8);
  }
  // λεωφόρος: διπλή διακεκομμένη γραμμή στη μέση
  x.strokeStyle = 'rgba(214,184,141,.45)'; x.lineWidth = 2; x.setLineDash([18, 14]);
  const ax = X((bx(1) + bx(2)) / 2); x.beginPath(); x.moveTo(ax - 4, 0); x.lineTo(ax - 4, N); x.moveTo(ax + 4, 0); x.lineTo(ax + 4, N); x.stroke(); x.setLineDash([]);
  // βορράς και κλίμακα, σε μια γωνία
  x.save(); x.translate(N * 0.83, N * 0.2); x.strokeStyle = ink(0.45); x.fillStyle = ink(0.45); x.lineWidth = 2;
  x.beginPath(); x.moveTo(0, -46); x.lineTo(14, 18); x.lineTo(0, 8); x.lineTo(-14, 18); x.closePath(); x.stroke();
  x.font = '600 22px "JetBrains Mono", monospace'; x.textAlign = 'center'; x.fillText('Β', 0, -56);
  x.translate(-60, 70); x.fillRect(0, 0, 120, 3); for (let t = 0; t <= 4; t++) x.fillRect(t * 30, -6, 2, 9); x.font = '500 14px "JetBrains Mono", monospace'; x.fillText('0      50     100 μ.', 60, 24); x.restore();
  // σβήνει προς τις άκρες, μέσα στη νύχτα
  x.globalCompositeOperation = 'destination-in';
  const g = x.createRadialGradient(N / 2, N / 2, N * 0.18, N / 2, N / 2, N * 0.5); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, N, N);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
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
