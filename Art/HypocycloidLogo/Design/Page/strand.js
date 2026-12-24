/* The strand of the logo film, drawn live on a 2D canvas from the film's own geometry: one thread, which parts, and is walked round. */
/* one entry per letter tube: depth in the hall, order of lighting, path */
const STROKES = [{b:1,y:-2.59,r:0.0,p:[[-2.185,-1.8],[-2.185,-1.455]]},{b:1,y:4.21,r:0.061,p:[[-1.943,-1.8],[-1.943,-1.455]]},{b:1,y:0.01,r:0.03,p:[[-2.16,-1.627],[-1.968,-1.627]]},{b:1,y:-4.19,r:0.091,p:[[-1.764,-1.455],[-1.637,-1.627]]},{b:1,y:2.6,r:0.152,p:[[-1.509,-1.455],[-1.623,-1.609]]},{b:1,y:-1.6,r:0.121,p:[[-1.637,-1.652],[-1.637,-1.8]]},{b:1,y:-5.8,r:0.182,p:[[-1.347,-1.8],[-1.347,-1.455]]},{b:1,y:1.0,r:0.212,p:[[-1.323,-1.455],[-1.231,-1.455],[-1.218,-1.457],[-1.205,-1.461],[-1.193,-1.466],[-1.182,-1.473],[-1.172,-1.481],[-1.164,-1.491],[-1.156,-1.502],[-1.151,-1.513],[-1.147,-1.526],[-1.144,-1.538],[-1.144,-1.551],[-1.145,-1.564],[-1.148,-1.577],[-1.153,-1.589],[-1.16,-1.6],[-1.168,-1.61],[-1.177,-1.62],[-1.188,-1.627],[-1.199,-1.633],[-1.211,-1.638],[-1.224,-1.64],[-1.237,-1.641],[-1.323,-1.641]]},{b:1,y:-3.2,r:0.242,p:[[-0.818,-1.455],[-0.842,-1.459],[-0.865,-1.465],[-0.887,-1.475],[-0.908,-1.488],[-0.926,-1.503],[-0.942,-1.521],[-0.956,-1.541],[-0.966,-1.563],[-0.974,-1.586],[-0.978,-1.609],[-0.979,-1.634],[-0.976,-1.657],[-0.97,-1.681],[-0.961,-1.703],[-0.949,-1.724],[-0.934,-1.743],[-0.917,-1.76],[-0.898,-1.774],[-0.876,-1.785],[-0.854,-1.793],[-0.83,-1.798],[-0.818,-1.8]]},{b:1,y:3.6,r:0.273,p:[[-0.794,-1.455],[-0.77,-1.459],[-0.747,-1.465],[-0.725,-1.475],[-0.705,-1.488],[-0.686,-1.503],[-0.67,-1.521],[-0.657,-1.541],[-0.646,-1.563],[-0.639,-1.586],[-0.635,-1.609],[-0.634,-1.634],[-0.636,-1.657],[-0.642,-1.681],[-0.651,-1.703],[-0.663,-1.724],[-0.678,-1.743],[-0.695,-1.76],[-0.715,-1.774],[-0.736,-1.785],[-0.759,-1.793],[-0.782,-1.798],[-0.794,-1.8]]},{b:1,y:-0.61,r:0.333,p:[[-0.195,-1.499],[-0.214,-1.484],[-0.234,-1.472],[-0.257,-1.463],[-0.28,-1.458],[-0.304,-1.455],[-0.328,-1.456],[-0.352,-1.46],[-0.375,-1.468],[-0.396,-1.478],[-0.416,-1.492],[-0.434,-1.508],[-0.45,-1.526],[-0.462,-1.547],[-0.472,-1.569],[-0.479,-1.592],[-0.482,-1.615]]},{b:1,y:-4.81,r:0.303,p:[[-0.482,-1.64],[-0.479,-1.663],[-0.472,-1.686],[-0.462,-1.708],[-0.45,-1.729],[-0.434,-1.747],[-0.416,-1.763],[-0.396,-1.777],[-0.375,-1.787],[-0.352,-1.795],[-0.328,-1.799],[-0.304,-1.8],[-0.28,-1.797],[-0.257,-1.792],[-0.234,-1.783],[-0.214,-1.771],[-0.195,-1.756]]},{b:1,y:1.99,r:0.364,p:[[-0.028,-1.455],[0.1,-1.627]]},{b:1,y:-2.21,r:0.424,p:[[0.228,-1.455],[0.114,-1.609]]},{b:1,y:4.59,r:0.394,p:[[0.1,-1.652],[0.1,-1.8]]},{b:1,y:0.39,r:0.485,p:[[0.663,-1.499],[0.645,-1.484],[0.624,-1.472],[0.601,-1.463],[0.578,-1.458],[0.554,-1.455],[0.53,-1.456],[0.506,-1.46],[0.483,-1.468],[0.462,-1.478],[0.442,-1.492],[0.424,-1.508],[0.408,-1.526],[0.396,-1.547],[0.386,-1.569],[0.379,-1.592],[0.376,-1.615]]},{b:1,y:-3.82,r:0.455,p:[[0.376,-1.64],[0.379,-1.663],[0.386,-1.686],[0.396,-1.708],[0.408,-1.729],[0.424,-1.747],[0.442,-1.763],[0.462,-1.777],[0.483,-1.787],[0.506,-1.795],[0.53,-1.799],[0.554,-1.8],[0.578,-1.797],[0.601,-1.792],[0.624,-1.783],[0.645,-1.771],[0.663,-1.756]]},{b:1,y:2.98,r:0.515,p:[[0.855,-1.8],[0.855,-1.455]]},{b:1,y:-1.22,r:0.545,p:[[0.879,-1.8],[1.027,-1.8]]},{b:1,y:-5.42,r:0.576,p:[[1.325,-1.455],[1.301,-1.459],[1.278,-1.465],[1.256,-1.475],[1.236,-1.488],[1.217,-1.503],[1.201,-1.521],[1.188,-1.541],[1.177,-1.563],[1.17,-1.586],[1.166,-1.609],[1.165,-1.634],[1.167,-1.657],[1.173,-1.681],[1.182,-1.703],[1.194,-1.724],[1.209,-1.743],[1.226,-1.76],[1.246,-1.774],[1.267,-1.785],[1.29,-1.793],[1.313,-1.798],[1.325,-1.8]]},{b:1,y:1.38,r:0.606,p:[[1.349,-1.455],[1.373,-1.459],[1.396,-1.465],[1.418,-1.475],[1.438,-1.488],[1.457,-1.503],[1.473,-1.521],[1.486,-1.541],[1.497,-1.563],[1.504,-1.586],[1.509,-1.609],[1.509,-1.634],[1.507,-1.657],[1.501,-1.681],[1.492,-1.703],[1.48,-1.724],[1.465,-1.743],[1.448,-1.76],[1.429,-1.774],[1.407,-1.785],[1.385,-1.793],[1.361,-1.798],[1.349,-1.8]]},{b:1,y:-2.82,r:0.636,p:[[1.695,-1.8],[1.695,-1.455]]},{b:1,y:3.97,r:0.667,p:[[1.909,-1.8],[1.909,-1.455]]},{b:1,y:-0.23,r:0.697,p:[[1.934,-1.455],[2.024,-1.455],[2.048,-1.459],[2.071,-1.465],[2.093,-1.475],[2.114,-1.488],[2.132,-1.503],[2.148,-1.521],[2.162,-1.541],[2.172,-1.563],[2.18,-1.586],[2.184,-1.609],[2.185,-1.634],[2.182,-1.657],[2.176,-1.681],[2.167,-1.703],[2.155,-1.724],[2.14,-1.743],[2.123,-1.76],[2.104,-1.774],[2.082,-1.785],[2.06,-1.793],[2.036,-1.798],[2.012,-1.8],[1.934,-1.8]]},{b:0,y:-4.43,r:0.758,p:[[-0.974,-2.05],[-0.977,-2.046],[-0.982,-2.043],[-0.986,-2.04],[-0.991,-2.037],[-0.997,-2.036],[-1.002,-2.035],[-1.008,-2.035],[-1.013,-2.036],[-1.019,-2.037],[-1.024,-2.04],[-1.028,-2.043],[-1.033,-2.046],[-1.036,-2.05],[-1.039,-2.055],[-1.042,-2.06],[-1.044,-2.065],[-1.045,-2.071],[-1.045,-2.076],[-1.044,-2.082],[-1.043,-2.087],[-1.041,-2.092],[-1.038,-2.097],[-1.035,-2.101],[-1.031,-2.105],[-1.026,-2.108],[-1.021,-2.111],[-1.016,-2.113],[-1.011,-2.114],[-1.005,-2.113]]},{b:0,y:2.37,r:0.727,p:[[-1.002,-2.113],[-0.997,-2.111],[-0.991,-2.112],[-0.986,-2.115],[-0.982,-2.118],[-0.977,-2.121],[-0.974,-2.125],[-0.971,-2.13],[-0.968,-2.135],[-0.966,-2.14],[-0.965,-2.146],[-0.965,-2.151],[-0.966,-2.157],[-0.967,-2.162],[-0.969,-2.167],[-0.972,-2.172],[-0.975,-2.176],[-0.979,-2.18],[-0.984,-2.183],[-0.989,-2.186],[-0.994,-2.188],[-0.999,-2.189],[-1.005,-2.19],[-1.011,-2.189],[-1.016,-2.188],[-1.021,-2.186],[-1.026,-2.183],[-1.031,-2.18],[-1.035,-2.176],[-1.036,-2.174]]},{b:0,y:-1.83,r:0.788,p:[[-0.671,-2.035],[-0.566,-2.035]]},{b:0,y:4.97,r:0.818,p:[[-0.618,-2.046],[-0.618,-2.185]]},{b:0,y:0.76,r:0.848,p:[[-0.263,-2.035],[-0.262,-2.138],[-0.261,-2.145],[-0.259,-2.151],[-0.257,-2.158],[-0.253,-2.164],[-0.248,-2.169],[-0.243,-2.174],[-0.237,-2.178],[-0.231,-2.181],[-0.224,-2.183],[-0.217,-2.185],[-0.21,-2.185],[-0.203,-2.184],[-0.196,-2.183],[-0.189,-2.18],[-0.183,-2.176],[-0.177,-2.172],[-0.172,-2.167],[-0.168,-2.161],[-0.165,-2.155],[-0.162,-2.148],[-0.161,-2.141],[-0.161,-2.134],[-0.161,-2.035]]},{b:0,y:-3.44,r:0.879,p:[[0.16,-2.185],[0.16,-2.035]]},{b:0,y:3.36,r:0.909,p:[[0.171,-2.035],[0.211,-2.035],[0.221,-2.037],[0.231,-2.04],[0.241,-2.044],[0.25,-2.049],[0.258,-2.056],[0.265,-2.064],[0.27,-2.073],[0.275,-2.082],[0.278,-2.092],[0.28,-2.102],[0.28,-2.113],[0.279,-2.123],[0.277,-2.133],[0.273,-2.143],[0.268,-2.152],[0.261,-2.16],[0.254,-2.167],[0.245,-2.174],[0.236,-2.179],[0.226,-2.182],[0.216,-2.184],[0.205,-2.185],[0.171,-2.185]]},{b:0,y:-0.84,r:0.939,p:[[0.589,-2.185],[0.589,-2.035]]},{b:0,y:-5.04,r:0.97,p:[[0.968,-2.035],[0.958,-2.037],[0.948,-2.04],[0.938,-2.044],[0.929,-2.049],[0.921,-2.056],[0.914,-2.064],[0.909,-2.073],[0.904,-2.082],[0.901,-2.092],[0.899,-2.102],[0.899,-2.113],[0.9,-2.123],[0.902,-2.133],[0.906,-2.143],[0.911,-2.152],[0.918,-2.16],[0.925,-2.167],[0.934,-2.174],[0.943,-2.179],[0.953,-2.182],[0.963,-2.184],[0.968,-2.185]]},{b:0,y:1.76,r:1.0,p:[[0.979,-2.035],[0.989,-2.037],[0.999,-2.04],[1.009,-2.044],[1.018,-2.049],[1.026,-2.056],[1.033,-2.064],[1.038,-2.073],[1.043,-2.082],[1.046,-2.092],[1.048,-2.102],[1.048,-2.113],[1.047,-2.123],[1.045,-2.133],[1.041,-2.143],[1.036,-2.152],[1.029,-2.16],[1.022,-2.167],[1.013,-2.174],[1.004,-2.179],[0.994,-2.182],[0.984,-2.184],[0.979,-2.185]]}];

const Strand = (() => {
  const TAU = Math.PI * 2, ORBIT = .6, HALF = .4, LOOPS = 4, N = 73, LENGTH = 14, NAME = 'HYPOCYCLOID STUDIO';
  const PAIR = {A: 'T', T: 'A', C: 'G', G: 'C', '*': '*'};
  const HUE = {C: [39, 211, 245], G: [60, 120, 255], A: [154, 91, 255], T: [211, 218, 255], '*': [255, 255, 255]};
  const code = () => [...[...NAME].flatMap(c => [6, 4, 2, 0].map(s => 'ACGT'[c.charCodeAt(0) >> s & 3])), '*'];
  const at = (u, side) => { const a = TAU * LOOPS * u; return [-ORBIT * Math.sin(a) + side * HALF * Math.sin(1.5 * a), LENGTH * (.5 - u), ORBIT * Math.cos(a) + side * HALF * Math.cos(1.5 * a)]; };
  const SPLIT = .30, GOLD = [255, 178, 74];       /* up to here the slider parts the thread; from here it walks round to the axis */
  /* the same strand while it is still opening: 'front' is how far the light has run from its start, a quarter of the way along */
  const live = (u, side, front) => {
    const d = front - Math.abs(u - .25) / .75, p = ease(d, 0, .20), o = ease(d, .07, .40), a = TAU * LOOPS * u, y = LENGTH * (.5 - u);
    const q = TAU / 4 - 1.5 * a - 2.3 * (1 - p), r = side * .0265 * (1 - p), b = 10.5 * y;
    return [-o * ORBIT * Math.sin(a) + side * p * HALF * Math.cos(q) + r * Math.cos(b), y, o * ORBIT * Math.cos(a) + side * p * HALF * Math.sin(q) + r * Math.sin(b), p];
  };
  const ease = (x, a, b) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10); };
  const mix = (a, b, x) => a.map((v, i) => v + (b[i] - v) * x);
  const TOP = [75, 235, 242], MID = [74, 141, 255], LOW = [150, 88, 255];
  const metal = z => { const x = Math.min(1, Math.max(0, (z + .85) / 1.85)); return x > .5 ? mix(MID, TOP, x * 2 - 1) : mix(LOW, MID, x * 2); };
  const rgb = (c, k = 1) => `rgb(${c.map(v => Math.min(255, v * k) | 0).join()})`;

  function view(cv, {still, onWalk}) {
    const g = cv.getContext('2d'), seq = code(), parts = [];
    const SEG = 380, U0 = -.022, U1 = 1.022;
    for (const side of [1, -1]) for (let i = 0; i < SEG; i++) {
      const u = U0 + (U1 - U0) * i / SEG, v = U0 + (U1 - U0) * (i + 1) / SEG, e = Math.min(1, (u - U0 + .003) / .022, (U1 - v + .003) / .022), a = at(u, side), b = at(v, side), c = metal((a[2] + b[2]) / 2);
      parts.push({kind: 0, side, u, v, pts: [a, b], w: .052 * Math.sin(Math.PI / 2 * e), c: rgb(c)});
      if (i % 2 === 0 && e > .2) parts.push({kind: 3, side, u, v: U0 + (U1 - U0) * Math.min(SEG, i + 2.1) / SEG, pts: [a, a], w: .013, c: ''});
    }
    seq.forEach((b, k) => { const u = (k + .5) / N, p = at(u, 1), q = at(u, -1), m = mix(p, q, .5);
      for (const [end, base] of [[p, b], [q, PAIR[b]]]) parts.push({kind: 1, k, u, side: end === p ? 1 : -1, pts: [mix(m, end, .05), mix(m, end, .95)], w: .025, hue: HUE[base]}); });
    for (const s of STROKES) parts.push({kind: 2, pts: s.p.map(([x, z]) => [x, s.y, z]), w: s.b ? .037 : .021, r: s.r});
    let opened = -1;
    const open = front => {           /* put every piece where it is when the light has run this far */
      if (Math.abs(front - opened) < 1e-4) return; opened = front;
      for (const q of parts) {
        if (q.kind === 2) continue;
        if (q.kind === 1) { const p = live(q.u, 1, front), r = live(q.u, -1, front), m = mix(p, r, .5), e = q.side > 0 ? p : r; q.p = p[3]; q.pts = [mix(m, e, .05), mix(m, e, .95)]; continue; }
        const a = live(q.u, q.side, front), b = live(q.v, q.side, front), z = (a[2] + b[2]) / 2; q.p = (a[3] + b[3]) / 2; q.pts = [a, b];
        const c = mix(GOLD, metal(z), ease(q.p, .15, 1)); q.c = rgb(q.kind === 3 ? mix(c, [255, 255, 255], .6) : c);
      } };
    const order = parts.map((_, i) => i), depth = new Float32Array(parts.length);

    let w = 0, h = 0, dpr = 1, now = .32, want = .32, tilt = 0, wantTilt = 0, held = false, touched = false, lit = -1, litAt = -9, seen = true, raf = 0, last = 0, clock = 0;
    const size = () => { dpr = Math.min(2, devicePixelRatio || 1); w = cv.clientWidth; h = cv.clientHeight; cv.width = w * dpr; cv.height = h * dpr; draw(); };

    function draw() {
      if (!w) return;
      open(Math.min(1, now / SPLIT) ** 1.7 * 1.42);
      const turn = Math.max(0, (now - SPLIT) / (1 - SPLIT)), front = ease(turn, .62, 1), az = -(1 - turn) * Math.PI / 2, el = tilt * (1 - front);
      const back = [Math.sin(az) * Math.cos(el), -Math.cos(az) * Math.cos(el), Math.sin(el)], n = Math.hypot(back[0], back[1]);
      const right = [-back[1] / n, back[0] / n, 0], up = [back[1] * right[2] - back[2] * right[1], back[2] * right[0] - back[0] * right[2], back[0] * right[1] - back[1] * right[0]];
      const lens = .078 * (1 - ease(turn, .70, 1)), half = Math.max(2.25, 2.5 / (w / h)), S = h * dpr / 2 / half, cx = w * dpr / 2, cy = h * dpr / 2 - .60 * front * S;
      const to = p => { const d = p[0] * back[0] + p[1] * back[1] + p[2] * back[2], k = 1 / Math.max(.12, 1 - lens * d); return [cx + (p[0] * right[0] + p[1] * right[1]) * k * S, cy - (p[0] * up[0] + p[1] * up[1] + p[2] * up[2]) * k * S, d, k * S]; };
      parts.forEach((q, i) => { q.s = q.pts.map(to); depth[i] = (q.s[0][2] + q.s[q.s.length - 1][2]) / 2 + (q.kind === 0 ? .02 : q.kind === 3 ? .10 : 0); });
      order.sort((a, b) => depth[a] - depth[b]);
      g.clearRect(0, 0, cv.width, cv.height); g.lineJoin = 'round';
      const head = still ? -9 : (clock * .19 % 1.25) * N, name = ease(turn, .74, .93);
      const path = s => { g.beginPath(); g.moveTo(s[0][0], s[0][1]); for (let i = 1; i < s.length; i++) g.lineTo(s[i][0], s[i][1]); };
      for (const i of order) { const q = parts[i], s = q.s, k = (s[0][3] + s[s.length - 1][3]) / 2, lw = Math.max(.7 * dpr, q.w * k);
        if (q.kind === 0) {
          if (q.w <= 0.002) continue;
          if (q.p < .9) { g.lineCap = 'butt'; path(s); g.strokeStyle = '#ff9a2e'; for (const [f, t] of [[7, .05], [3.4, .10]]) { g.globalAlpha = t * (1 - q.p); g.lineWidth = lw * f; g.stroke(); } g.globalAlpha = 1; }
          g.lineCap = 'butt'; path(s); g.strokeStyle = '#07053a'; g.lineWidth = lw * 1.55; g.stroke();
          g.lineCap = 'round'; g.strokeStyle = q.c; g.lineWidth = lw; g.stroke();
        } else if (q.kind === 3) {
          g.lineCap = 'butt'; path(s); g.strokeStyle = q.c; g.lineWidth = lw; g.stroke();
        } else if (q.kind === 1) {
          if (q.p < .12) continue;
          const d = head - q.k, hot = Math.max(d < 0 ? 0 : Math.exp(-d / 2.6), (q.k / 4 | 0) === lit ? Math.exp(-(clock - litAt - (q.k % 4) * .17) / .5) * (clock - litAt > (q.k % 4) * .17) : 0);
          g.lineCap = 'round'; path(s);
          g.strokeStyle = rgb(q.hue); g.globalAlpha = .13 + .32 * hot; g.lineWidth = lw * (3 + 3.5 * hot); g.stroke();
          g.globalAlpha = 1; g.strokeStyle = rgb(mix(q.hue, [255, 255, 255], .12 + .8 * hot)); g.lineWidth = lw * (1 + .35 * hot); g.stroke();
        } else if (name > .01) {
          const a = Math.min(1, Math.max(0, name * 2.2 - q.r * 1.2)); if (a <= 0) continue;
          g.lineCap = 'butt'; path(s); g.strokeStyle = '#8fb4ff'; for (const [f, t] of [[6, .035], [4, .05], [2.3, .09]]) { g.globalAlpha = t * a; g.lineWidth = lw * f; g.stroke(); } g.globalAlpha = a; g.strokeStyle = '#f2f6ff'; g.lineWidth = lw; g.stroke(); g.globalAlpha = 1;
        } }
    }
    function tick(ms) {
      raf = 0; const dt = Math.min(.1, (ms - last) / 1000 || .016); last = ms; clock += dt;
      if (!touched && !still) { want = .5 - .5 * Math.cos((clock + 3.6) * TAU / 17); want = ease(want, .03, .92); onWalk(want); }
      now += (want - now) * (1 - Math.exp(-dt * 9)); tilt += (wantTilt - tilt) * (1 - Math.exp(-dt * 7));
      if (Math.abs(want - now) < .0009) now = want;
      draw(); run();
    }
    const busy = () => !still || Math.abs(want - now) > .0005 || Math.abs(wantTilt - tilt) > .0005 || held || clock - litAt < 2;
    const run = () => { if (seen && !raf && busy()) raf = requestAnimationFrame(tick); };
    const go = v => { touched = true; want = Math.min(1, Math.max(0, v)); last = performance.now(); run(); };
    let x0 = 0, y0 = 0, from = 0;
    cv.addEventListener('pointerdown', e => { held = touched = true; x0 = e.clientX; y0 = e.clientY; from = want; cv.setPointerCapture(e.pointerId); run(); });
    cv.addEventListener('pointermove', e => { if (!held) return; want = Math.min(1, Math.max(0, from - (e.clientX - x0) / (w * .75))); if (e.pointerType === 'mouse') wantTilt = Math.max(-.5, Math.min(.5, (e.clientY - y0) / h)); onWalk(want); run(); });
    const drop = () => { if (!held) return; held = false; wantTilt = 0; if (want > .93) want = 1; onWalk(want); run(); };
    cv.addEventListener('pointerup', drop); cv.addEventListener('pointercancel', drop);
    const ro = new ResizeObserver(size); ro.observe(cv);
    const io = new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; last = performance.now(); run(); }); io.observe(cv);
    run();
    return {walk: go, light: i => { if (want < SPLIT + .02) { go(SPLIT + .02); onWalk(want); } lit = i; litAt = clock; run(); }};
  }
  return {NAME, PAIR, code, at, view};
})();
