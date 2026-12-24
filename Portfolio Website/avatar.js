/* ============ YOUR AVATAR: edit this block ============ */
const AVATAR = {
  model: null,          // set to 'avatar.glb' (a file next to index.html) to use your own 3D model
  modelTurn: 0,         // degrees, if your model faces the wrong way
  skin:  '#8fd8cf',     // default colours are a neutral hologram look; change to match you
  hair:  '#b8ff5a',
  shirt: '#4d6fd6',
  pants: '#33478a',     // legs, seen when he walks in with the resume
  shoes: '#b8ff5a',
  hairStyle: 'short',   // 'short' | 'curly' | 'long' | 'none'
  glasses: false,
  shoulders: 1.0,       // 0.85 narrower, 1.15 broader
  faceWidth: 1.0
};

/* ============ builds a cloud of surface points (no need to edit) ============ */
function sampleDefaultAvatar(count, walking) {
  const W = AVATAR.shoulders, F = AVATAR.faceWidth;
  const len = Math.hypot;
  // distance functions: negative inside, positive outside
  const ell = (c, r) => ({ c, r: Math.max(...r), d: (x, y, z) => {
    const px = x - c[0], py = y - c[1], pz = z - c[2];
    const k0 = len(px / r[0], py / r[1], pz / r[2]), k1 = len(px / r[0] ** 2, py / r[1] ** 2, pz / r[2] ** 2);
    return k0 * (k0 - 1) / (k1 || 1e-6);
  } });
  const cap = (a, b, r1, r2) => {
    const v = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L2 = v[0] ** 2 + v[1] ** 2 + v[2] ** 2;
    return { c: [a[0] + v[0] / 2, a[1] + v[1] / 2, a[2] + v[2] / 2], r: Math.sqrt(L2) / 2 + Math.max(r1, r2), d: (x, y, z) => {
      const t = Math.max(0, Math.min(1, ((x - a[0]) * v[0] + (y - a[1]) * v[1] + (z - a[2]) * v[2]) / L2));
      return len(x - a[0] - v[0] * t, y - a[1] - v[1] * t, z - a[2] - v[2] * t) - (r1 + (r2 - r1) * t);
    } };
  };

  const parts = [];
  const add = (group, shape, blend = .05) => parts.push({ group, blend, ...shape });
  // head
  add('skin', ell([0, .94, 0], [.34 * F, .42, .36]));
  add('skin', ell([0, .75, .07], [.25 * F, .22, .27]), .09);
  add('skin', cap([0, .99, .34], [0, .86, .42], .028, .05), .045);
  add('skin', ell([-.34 * F, .91, -.01], [.045, .1, .065]), .025);
  add('skin', ell([.34 * F, .91, -.01], [.045, .1, .065]), .025);
  add('skin', cap([0, .68, -.03], [0, .36, -.05], .16, .18), .08);
  // torso
  add('shirt', cap([-.5 * W, .15, -.07], [.5 * W, .15, -.07], .24, .24), .2);
  add('shirt', ell([0, -.2, -.05], [.57 * W, .55, .32]), .2);
  add('shirt', ell([0, -.8, -.05], [.45 * W, .6, .28]), .2);
  add('shirt', cap([-.14, .37, -.03], [.14, .37, -.03], .15, .15), .09);
  // arms, crossed (the walking figure gets separate, jointed arms instead)
  if (walking) add('pants', ell([0, -1.07, -.05], [.4 * W, .22, .25]), .1);
  else {
  for (const s of [-1, 1]) {
    add('shirt', cap([s * .68 * W, .12, -.07], [s * .74 * W, -.5, .07], .19, .145), .06);
  }
  add('shirt', cap([-.74 * W, -.5, .07], [.34, -.34, .38], .14, .1), .035);
  add('shirt', cap([.74 * W, -.5, .07], [-.34, -.55, .42], .14, .1), .035);
  add('skin', ell([.43, -.31, .37], [.13, .085, .085]), .03);
  add('skin', ell([-.43, -.55, .39], [.13, .085, .085]), .03);
  }

  // optional scholar look: a mortarboard with a tassel and a stole down the front
  if (AVATAR.scholar) {
    const box = (c, h) => ({ c, r: len(...h), d: (x, y, z) => {
      const qx = Math.abs(x - c[0]) - h[0], qy = Math.abs(y - c[1]) - h[1], qz = Math.abs(z - c[2]) - h[2];
      return len(Math.max(qx, 0), Math.max(qy, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qy, qz), 0);
    } });
    add('cap', ell([0, 1.3, -.03], [.385 * F, .17, .41]), .05);
    add('cap', box([0, 1.47, -.03], [.5, .025, .5]), .01);
    add('gold', ell([0, 1.5, -.03], [.05, .035, .05]), .02);
    add('gold', cap([0, 1.5, -.03], [.5, 1.49, -.03], .014, .014), .01);
    add('gold', cap([.5, 1.49, -.03], [.53, 1.16, -.03], .03, .05), .03);
    add('gold', cap([-.2, .42, .27], [-.24, -.95, .29], .07, .07), .03);
    add('gold', cap([.2, .42, .27], [.24, -.95, .29], .07, .07), .03);
  }

  const body = (x, y, z) => {
    let d = 1e9;
    for (const p of parts) {
      const e = p.d(x, y, z), h = Math.max(p.blend - Math.abs(d - e), 0) / p.blend;
      d = Math.min(d, e) - h * h * p.blend * .25;
    }
    return d;
  };

  // hair is its own surface sitting over the head, with the face cut away
  const style = AVATAR.hairStyle;
  const cut = ell([0, .78, .36], [.34 * F, .43, .3]);
  const top = ell([0, 1.07, -.03], [.385 * F, .36, .41]);
  const back = ell([0, .72, -.14], [.43 * F, .62, .27]);
  const hair = (x, y, z) => {
    let d = top.d(x, y, z);
    if (style === 'long') d = Math.min(d, back.d(x, y, z));
    if (style === 'curly') d += .035 * Math.sin(x * 31) * Math.sin(y * 29) * Math.sin(z * 33) - .02;
    d = Math.max(d, -cut.d(x, y, z), (style === 'long' ? .22 : .86 - z * .55) - y);
    return Math.max(d, -body(x, y, z) - .02);
  };

  const pos = [], nor = [], col = [];
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  const C = { skin: rgb(AVATAR.skin), hair: rgb(AVATAR.hair), shirt: rgb(AVATAR.shirt), pants: rgb(AVATAR.pants), cap: rgb(AVATAR.capColor || '#3a4a8a'), gold: rgb('#ffd166'), dark: [.04, .09, .11], line: [.92, 1, .96] };
  const push = (p, n, c) => { pos.push(...p); nor.push(...n); col.push(...c); };

  // drop random points near a shape, then slide them onto its surface
  const project = (f, x, y, z) => {
    const e = .002;
    for (let i = 0; i < 7; i++) {
      const d = f(x, y, z);
      let gx = f(x + e, y, z) - d, gy = f(x, y + e, z) - d, gz = f(x, y, z + e) - d;
      const g = len(gx, gy, gz) || 1; gx /= g; gy /= g; gz /= g;
      if (Math.abs(d) < .004) return [[x, y, z], [gx, gy, gz]];
      x -= gx * d; y -= gy * d; z -= gz * d;
    }
    return null;
  };
  const near = s => {
    let a, b, c;
    do { a = Math.random() * 2 - 1; b = Math.random() * 2 - 1; c = Math.random() * 2 - 1; } while (a * a + b * b + c * c > 1);
    return [s.c[0] + a * s.r, s.c[1] + b * s.r, s.c[2] + c * s.r];
  };
  const weights = parts.map(p => p.r ** 1.6), total = weights.reduce((a, b) => a + b);
  const pickPart = () => { let t = Math.random() * total, i = 0; while ((t -= weights[i]) > 0) i++; return parts[i]; };

  const nHair = style === 'none' ? 0 : Math.round(count * .13);
  const fill = (n, f, source, colour) => {
    let made = 0, tries = 0;
    while (made < n && tries++ < n * 6) {
      const r = project(f, ...near(source()));
      if (!r || r[0][1] < (walking ? -1.3 : -1.15)) continue;
      push(r[0], r[1], colour(r[0])); made++;
    }
  };
  // face details are painted onto the surface so the figure reads as a person
  const eye = (x, y) => Math.hypot((Math.abs(x) - .125 * F) / 1.7, y - .955);
  const feature = (x, y) => eye(x, y) < .028
    || (Math.abs(y - 1.035) < .014 && Math.abs(Math.abs(x) - .13 * F) < .07)
    || (Math.abs(y - .745 - x * x * 1.3) < .013 && Math.abs(x) < .095);
  const colourAt = ([x, y, z]) => {
    if (z > .2 && y > .6 && feature(x, y)) return C.dark;
    let best = 1e9, g = 'skin';
    for (const p of parts) { const d = p.d(x, y, z); if (d < best) { best = d; g = p.group; } }
    return C[g];
  };
  const headParts = parts.filter(p => p.c[1] > .6);
  fill(Math.round(count * .2), body, () => headParts[Math.random() < .75 ? Math.random() * 2 | 0 : Math.random() * headParts.length | 0], colourAt);
  fill(Math.round(count * .8) - nHair - 900, body, pickPart, colourAt);
  // extra points exactly on the eyes, brows and mouth, sitting just above the skin
  for (let made = 0; made < 650;) {
    const x = (Math.random() - .5) * .46, y = .7 + Math.random() * .36;
    if (!feature(x, y)) continue;
    let z = .8;
    while (z > 0 && body(x, y, z) > .003) z -= Math.max(body(x, y, z) * .8, .002);
    push([x, y, z + .012], [0, 0, 1], C.dark); made++;
  }
  fill(nHair, hair, () => (style === 'long' && Math.random() < .5 ? back : top), () => C.hair);

  if (AVATAR.glasses) {
    for (let i = 0; i < 900; i++) {
      const a = i * .1047, s = i % 2 ? 1 : -1;
      const p = i < 760 ? [s * .135 * F + Math.cos(a) * .1, .955 + Math.sin(a) * .07, .405] : [(Math.random() - .5) * .08, .975, .41];
      push(p, [0, 0, 1], C.line);
    }
  }
  return { pos, nor, col };
}

/* ============ same thing, but from your own .glb model ============ */
async function sampleModelAvatar(url, count) {
  await new Promise((ok, no) => {
    const s = document.createElement('script');
    s.src = 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js';
    s.onload = ok; s.onerror = no; document.head.append(s);
  });
  const gltf = await new Promise((ok, no) => new THREE.GLTFLoader().load(url, ok, undefined, no));
  const root = gltf.scene;
  root.rotation.y = AVATAR.modelTurn * Math.PI / 180;
  root.updateMatrixWorld(true);

  const tris = [];
  let area = 0;
  root.traverse(o => {
    if (!o.isMesh) return;
    const g = o.geometry, p = g.attributes.position, uv = g.attributes.uv, ix = g.index;
    const mat = Array.isArray(o.material) ? o.material[0] : o.material;
    let tex = null;
    if (mat.map && mat.map.image) {
      const c = document.createElement('canvas'); c.width = c.height = 512;
      const x = c.getContext('2d'); x.drawImage(mat.map.image, 0, 0, 512, 512);
      tex = x.getImageData(0, 0, 512, 512).data;
    }
    const n = ix ? ix.count : p.count;
    for (let i = 0; i < n; i += 3) {
      const id = [0, 1, 2].map(k => ix ? ix.getX(i + k) : i + k);
      const v = id.map(j => {
        const q = new THREE.Vector3().fromBufferAttribute(p, j);
        if (o.isSkinnedMesh) o.boneTransform(j, q);
        return q.applyMatrix4(o.matrixWorld);
      });
      const t = new THREE.Triangle(...v), a = t.getArea();
      if (!a) continue;
      area += a;
      tris.push({ t, end: area, tex, colour: mat.color, uv: uv ? id.map(j => [uv.getX(j), uv.getY(j)]) : null });
    }
  });

  const box = new THREE.Box3().setFromObject(root), size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
  const k = 2.6 / size.y;
  const pos = [], nor = [], col = [], p = new THREE.Vector3(), n = new THREE.Vector3(), tmp = new THREE.Color();
  for (let i = 0; i < count; i++) {
    const want = Math.random() * area;
    let lo = 0, hi = tris.length - 1;
    while (lo < hi) { const m = (lo + hi) >> 1; tris[m].end < want ? lo = m + 1 : hi = m; }
    const f = tris[lo], r = Math.sqrt(Math.random()), s = Math.random(), w = [1 - r, r * (1 - s), r * s];
    p.set(0, 0, 0).addScaledVector(f.t.a, w[0]).addScaledVector(f.t.b, w[1]).addScaledVector(f.t.c, w[2]);
    f.t.getNormal(n);
    pos.push((p.x - mid.x) * k, (p.y - mid.y) * k + .1, (p.z - mid.z) * k);
    nor.push(n.x, n.y, n.z);
    if (f.tex && f.uv) {
      const frac = a => ((a % 1) + 1) % 1;
      const u = frac(w[0] * f.uv[0][0] + w[1] * f.uv[1][0] + w[2] * f.uv[2][0]);
      const v = frac(w[0] * f.uv[0][1] + w[1] * f.uv[1][1] + w[2] * f.uv[2][1]);
      const j = (Math.floor(v * 511) * 512 + Math.floor(u * 511)) * 4;
      col.push(f.tex[j] / 255, f.tex[j + 1] / 255, f.tex[j + 2] / 255);
    } else {
      tmp.copy(f.colour).convertLinearToSRGB();
      col.push(tmp.r, tmp.g, tmp.b);
    }
  }
  return { pos, nor, col };
}

/* one rounded limb segment hanging down from its joint */
function sampleLimb(count, length, r1, r2, colour) {
  const pos = [], nor = [], col = [], c = [1, 3, 5].map(i => parseInt(colour.slice(i, i + 2), 16) / 255);
  for (let i = 0; i < count; i++) {
    const t = Math.random() * 1.16 - .08, a = Math.random() * 6.283;
    const end = t < 0 ? t / .08 : t > 1 ? (t - 1) / .08 : 0, k = Math.sqrt(1 - end * end);
    const u = Math.max(0, Math.min(1, t)), r = r1 + (r2 - r1) * u;
    const n = [Math.cos(a) * k, -end, Math.sin(a) * k];
    pos.push(Math.cos(a) * r * k, -u * length - end * r, Math.sin(a) * r * k);
    nor.push(...n); col.push(...c);
  }
  return { pos, nor, col };
}
