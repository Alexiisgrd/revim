// The motion of the site, with anime.js. Nothing here is needed to read it:
// the pages are whole without this file, and each part below can fail alone.
export default function start(anime) {
const { animate, createTimeline, createTimer, createAnimatable, createDrawable, createLayout, onScroll, splitText, scrambleText, stagger, random, set, spring } = anime;
const $ = (s, e = document) => [...e.querySelectorAll(s)];
const $1 = (s, e = document) => e.querySelector(s);
const NS = "http://www.w3.org/2000/svg";
const div = (c = "") => Object.assign(document.createElement("div"), { className: c });
const svg = (html, vb) => { const s = document.createElementNS(NS, "svg"); if (vb) s.setAttribute("viewBox", vb); s.innerHTML = html; return s; };
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const fine = matchMedia("(hover: hover) and (pointer: fine)").matches;
const hero = $1(".hero");

// ---- tools -------------------------------------------------------------------

// Hides what is still below the screen; it comes back when it is reached.
const waiting = new Set();
const below = e => e.getBoundingClientRect().top > innerHeight * .96;
const clear = (...els) => els.flat().forEach(e => { e.style.opacity = e.style.transform = ""; });
function reach(els, play, { hide = true, margin = "0px 0px -9% 0px" } = {}) {
  els = els.filter(below);
  if (hide) els.forEach(e => { e.style.opacity = 0; waiting.add(e); });
  const seen = new IntersectionObserver(list => {
    // what was jumped over is shown too
    const now = list.filter(x => x.isIntersecting || x.boundingClientRect.top < 0).map(x => x.target);
    if (!now.length) return;
    now.forEach(e => { seen.unobserve(e); waiting.delete(e); });
    play(now);
  }, { rootMargin: margin });
  els.forEach(e => seen.observe(e));
}
const visible = (el, on, off = () => {}) => new IntersectionObserver(l => (l[l.length - 1].isIntersecting ? on : off)(), { rootMargin: "80px" }).observe(el);

const LEAF = "M0 0C-3-6-12-6-14-1-18-5-20-14-13-18-14-25-6-27 0-36 6-27 14-25 13-18 20-14 18-5 14-1 12-6 3-6 0 0Z";
const leafMarkup = b => `<g class="leaf${b ? " b" : ""}"><path d="${LEAF}"/><path d="M0 0V-27M0-8l-9-6M0-8l9-6"/></g>`;
const BFLY = $1(".mot svg");
function butterfly(kind = 0, size = 30) {
  const f = BFLY.cloneNode(true), d = div("falling flap");
  f.setAttribute("width", size); f.setAttribute("height", size * .87);
  f.classList.add("k" + kind);
  d.append(f);
  return d;
}
// Ivy leaves that fall from a point of the screen.
function shed(x, y, n = 1, spread = 30) {
  for (let i = 0; i < n; i++) {
    const d = div("falling"), s = svg(leafMarkup(i % 2), "-22 -38 44 42"), w = random(12, 24);
    s.setAttribute("width", w); s.setAttribute("height", w); d.append(s); document.body.append(d);
    const x0 = x + random(-spread, spread), way = random(0, 1) ? 1 : -1, fall = random(220, 520), t = random(2200, 3800);
    animate(d, {
      translateX: { to: [x0, x0 + way * 40, x0 - way * 26, x0 + way * 34], ease: "inOutSine" },
      translateY: { to: [y, y + fall], ease: "in(1.3)" }, rotate: [random(-90, 90), random(-400, 400)],
      rotateY: [0, 540], opacity: { to: [1, 1, 0], ease: "linear" }, duration: t, delay: i * 45, onComplete: () => d.remove() });
  }
}
// Butterflies that leave a point of the screen.
function release(x, y, n) {
  for (let i = 0; i < n; i++) {
    const d = butterfly(i % 4, random(18, 34)), a = -Math.PI * (.12 + .76 * (i + .5) / n), r = random(240, 460), way = Math.cos(a) > 0 ? 1 : -1;
    document.body.append(d);
    animate(d, {
      translateX: { to: [x, x + Math.cos(a) * r], ease: "outSine" },
      translateY: { to: [y, y + Math.sin(a) * r * .55, y + Math.sin(a) * r * .45, y + Math.sin(a) * r], ease: "inOutSine" },
      rotate: [0, way * 40, way * 12, way * 34], scale: { to: [0, 1, 1, .7] }, opacity: { to: [1, 1, 1, 0] },
      duration: random(1900, 3000), delay: i * 40, onComplete: () => d.remove() });
  }
}

// ---- the logo: columns rise, ivy grows, butterflies come ------------------------

async function logo() {
  const img = $1("#logo");
  if (!img) return;
  const src = new DOMParser().parseFromString(await (await fetch(img.src)).text(), "image/svg+xml").documentElement;
  const late = performance.now() > 3000 || scrollY > innerHeight * .6;   // already there: no entrance
  const [vx, vy, vw, vh] = src.getAttribute("viewBox").split(" ").map(Number);
  const box = div("logo live");
  box.setAttribute("role", "img"); box.setAttribute("aria-label", "ReVim");
  const defs = svg(""); defs.setAttribute("class", "defs"); defs.append($1("defs", src)); box.append(defs);
  const leaves = [], stems = [];
  // Each letter is a layer of its own: scroll moves the first box, the pointer the second, a click the picture.
  const letters = ["R", "e", "V", "i", "m"].map(id => {
    const g = src.querySelector(`[id="${id}"]`), s = svg("", `${vx} ${vy} ${vw} ${vh}`), scroll = div("ltr"), point = div();
    for (const u of [...g.querySelectorAll("use")]) {
      const place = document.createElementNS(NS, "g");
      place.setAttribute("transform", u.getAttribute("transform") || ""); u.removeAttribute("transform");
      u.replaceWith(place); place.append(u); leaves.push(u);
    }
    stems.push(...[...g.querySelectorAll("path")].filter(p => /#33512b|#7a9a55/.test(p.getAttribute("stroke"))));
    s.append(g); point.append(s); scroll.append(point); box.append(scroll);
    return { scroll, point, s };
  });
  const flies = [...src.querySelector('[id="butterflies"]').children].map(g => {
    const [x, y, r, k] = g.getAttribute("transform").match(/-?[\d.]+/g).map(Number), f = div("fly"), size = 120 * k;
    const s = svg("", "-60 -60 120 120"); s.append(...g.children); s.style.rotate = r + "deg"; f.append(s); box.append(f);
    f.style.cssText = `left:${(x - size / 2 - vx) / vw * 100}%;top:${(y - size / 2 - vy) / vh * 100}%;width:${size / vw * 100}%;height:${size / vh * 100}%`;
    return { f, busy: !late };
  });
  $(".bf, .wing", box).forEach(e => { e.style.animationDelay = `${-random(0, 1000)}ms`; });
  leaves.forEach(l => { l.style.transformOrigin = "0 0"; });

  let shown = true;
  const wander = o => {
    if (!shown) { o.idle = true; return; }
    o.idle = false;
    animate(o.f, { translateX: random(-16, 16), translateY: random(-20, 12), rotate: random(-12, 12), duration: random(1500, 2900), ease: "inOutSine", onComplete: () => { if (!o.busy) wander(o); } });
  };
  if (late) { img.replaceWith(box); flies.forEach(wander); }
  else {
    box.classList.add("rise");
    const drawn = createDrawable(stems), pic = letters.map(l => l.s), w = innerWidth;
    set(pic, { translateY: "106%" }); set(leaves, { scale: 0 }); flies.forEach(o => { o.f.style.opacity = 0; });
    img.replaceWith(box);
    createTimeline()
      .add(pic, { translateY: ["106%", "0%"], rotate: [i => (i % 2 ? 5 : -5), 0], duration: 1150, delay: stagger(95), ease: "outBack(1.15)" }, 0)
      .call(() => box.classList.remove("rise"), 1700)
      .add(drawn, { draw: ["0 0", "0 1"], duration: 700, delay: stagger(9), ease: "inOutSine" }, 520)
      .add(leaves, { scale: [0, 1], rotate: [-100, 0], duration: 620, delay: stagger(6), ease: "outBack(2.4)" }, 700);
    flies.forEach((o, i) => animate(o.f, {
      translateX: { from: (i % 2 ? 1 : -1) * w * random(30, 60) / 100, to: 0, ease: "outSine" }, translateY: { from: random(-260, 60), to: 0, ease: "outBack(3)" },
      rotate: { from: (i % 2 ? -1 : 1) * 60, to: 0 }, opacity: { from: 0, to: 1, duration: 300 }, duration: random(1500, 2300), delay: 900 + i * 95,
      onComplete: () => { o.busy = false; wander(o); } }));
  }
  visible(hero, () => { shown = true; flies.forEach(o => o.idle && wander(o)); }, () => { shown = false; });

  // Scrolled away, the letters part.
  animate(letters.map(l => l.scroll), { translateY: (e, i) => [0, [-70, 60, -150, 95, -40][i]], rotate: (e, i) => [0, [-5, 4, 2, -7, 6][i]], ease: "linear",
    autoplay: onScroll({ target: hero, enter: "start start", leave: "start end", sync: .5 }) });
  // A leaf falls now and then.
  createTimer({ duration: 2600, loop: true, onLoop: () => {
    if (!shown || document.hidden) return;
    const r = box.getBoundingClientRect(); if (r.bottom > 80) shed(r.left + random(5, 95) / 100 * r.width, r.top + r.height * .5, 1);
  } });
  letters.forEach((l, i) => l.s.addEventListener("click", e => {
    shed(e.clientX, e.clientY, 14, 50);
    animate(l.s, { translateY: [0, -44, 0, -12, 0], rotate: [0, i % 2 ? 7 : -7, 0], duration: 900, ease: "inOutSine" });
    letters.forEach((o, j) => { if (o !== l) animate(o.s, { translateY: [0, -14 / Math.abs(i - j), 0], duration: 480, delay: 70 * Math.abs(i - j), ease: "inOutSine" }); });
  }));
  if (!fine) return;
  const move = letters.map(l => createAnimatable(l.point, { translateX: 700, translateY: 700, ease: "out(3)" }));
  hero.addEventListener("pointermove", e => {
    const x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .4;
    move.forEach((m, i) => { const k = [14, 26, 10, 32, 20][i]; m.translateX(x * k); m.translateY(y * k * .7); });
    // Butterflies keep away from the pointer.
    for (const o of flies) {
      if (o.busy) continue;
      const r = o.f.getBoundingClientRect(), dx = r.left + r.width / 2 - e.clientX, dy = r.top + r.height / 2 - e.clientY, d = Math.hypot(dx, dy);
      if (d > 62) continue;
      o.busy = true; o.f.classList.add("fast");
      const a = Math.atan2(dy, dx) + random(-60, 60) / 100, k = random(110, 190);
      animate(o.f, { translateX: Math.cos(a) * k, translateY: Math.sin(a) * k - 30, rotate: Math.cos(a) * 45, duration: 650, ease: "out(3)", onComplete: () =>
        animate(o.f, { translateX: 0, translateY: 0, rotate: 0, duration: 1900, delay: 500, ease: "inOutSine", onComplete: () => { o.busy = false; o.f.classList.remove("fast"); wander(o); } }) });
    }
  });
}

// ---- titles --------------------------------------------------------------------

function titles() {
  // The main title is read at once: a wave runs through it, nothing is hidden.
  const h1 = $1("h1");
  splitText(h1, { chars: true, words: true }).addEffect(s => animate(s.chars, { translateY: [0, "-.24em", 0], rotate: [0, -5, 0], duration: 620, delay: stagger(24, { start: 260 }), ease: "inOutSine", onComplete: () => s.revert() }));
  reach($("main h2"), now => now.forEach(h => splitText(h, { chars: true, words: true }).addEffect(s => {
    h.style.opacity = "";
    return animate(s.chars, { opacity: [0, 1], translateY: ["70%", "0%"], rotate: [14, 0], duration: 650, delay: stagger(20), ease: "outBack(1.8)", onComplete: () => s.revert() });
  })));
  const rise = (now, gap = 60) => animate(now, { opacity: [0, 1], translateY: [26, 0], duration: 620, delay: stagger(gap), ease: "out(3)", onComplete: () => clear(now) });
  reach($(".why > div p, .sub, .filter, .steps .wrap > p, .steps .cmd, .together > div > p"), n => rise(n));
  reach($(".together li"), now => animate(now, { opacity: [0, 1], translateX: [-40, 0], duration: 600, delay: stagger(70), ease: "out(4)", onComplete: () => clear(now) }));
  // Plugin pages
  reach($("article section > *:not(h2):not(.scroll):not(.shots), .pager"), n => rise(n, 45));
  reach($("article .shots figure"), now => animate(now, { opacity: [0, 1], scale: [.86, 1], rotate: [i => (i % 2 ? 3 : -3), 0], duration: 800, delay: stagger(110), ease: "outBack(1.4)", onComplete: () => clear(now) }));
  reach($("article tr"), now => animate(now, { opacity: [0, 1], translateX: [-24, 0], duration: 420, delay: stagger(38), ease: "out(3)", onComplete: () => clear(now) }));
  $("details").forEach(d => d.addEventListener("toggle", () => {
    const inside = $(":scope > :not(summary)", d);
    if (d.open) animate(inside, { opacity: [0, 1], translateY: [-14, 0], duration: 380, delay: stagger(50), ease: "out(3)", onComplete: () => clear(inside) });
  }));
}

// ---- the four pillars, the three steps ----------------------------------------------

function pillars() {
  reach($(".rules li"), now => {
    now.forEach((li, i) => {
      const text = $("h3, p", li), h = text[0], was = h.textContent;
      li.style.opacity = "";
      animate($1(".col", li), { scaleY: [0, 1], duration: 1100, delay: i * 130, ease: "out(5)" });
      animate(text, { opacity: [0, 1], translateX: [22, 0], duration: 600, delay: stagger(90, { start: 200 + i * 130 }), ease: "out(3)", onComplete: () => clear(text) });
      h.setAttribute("aria-label", was);
      animate(h, { innerHTML: scrambleText({ text: was, chars: "#%&@*+=-/|" }), delay: 200 + i * 130, onComplete: () => { h.textContent = was; h.removeAttribute("aria-label"); } });
    });
  });
  const steps = $(".steps li");
  steps.forEach((li, i) => {
    const r = document.createElement("i"); r.className = "rule"; li.append(r);
    animate(r, { scaleX: [0, 1], ease: "linear", autoplay: onScroll({ target: li, enter: `${88 - i * 9}% start`, leave: `${64 - i * 9}% start`, sync: .4 }) });
  });
  reach(steps, now => { now.forEach((li, i) => {
    const t = $("h3, p", li); li.style.opacity = "";
    animate(t, { opacity: [0, 1], translateY: [34, 0], duration: 700, delay: stagger(110, { start: i * 140 }), ease: "out(4)", onComplete: () => clear(t) });
  }); });
}

// ---- the small Vim screens --------------------------------------------------------------

const players = new Map();
function screen(el) {
  const acts = $("[data-a]", el), bar = $1(".bar", el), themes = el.dataset.themes?.split(",");
  const final = new Map(acts.map(a => [a, a.textContent]));
  for (const a of acts) if (a.dataset.a === "type") a.innerHTML = [...a.textContent].map(c => `<span>${c === "<" ? "&lt;" : c === "&" ? "&amp;" : c}</span>`).join("");
  let tl;
  const theme = t => { el.className = "scene t-" + t; };
  const play = () => {
    if (tl && !tl.completed) return;
    tl?.pause();
    const start = [];              // the first picture, put in place before the motion starts
    tl = createTimeline({ autoplay: false });
    let at = 250;
    if (bar) {
      const rows = bar.dataset.path.split(",").map(Number), last = rows[rows.length - 1], y = r => (r - last) * 1.4 + "em";
      start.push(() => { set(bar, { translateY: y(rows[0]) }); if (themes) theme(themes[0]); });
      rows.slice(1).forEach((r, i) => {
        at += themes ? 620 : 260;
        tl.add(bar, { translateY: y(r), duration: 170, ease: "out(3)" }, at);
        if (themes) tl.call(() => theme(themes[i + 1]), at + 60);
      });
      if (rows.length > 1) at += 420;
    }
    for (const step of [...new Set(acts.map(a => a.dataset.t))].sort()) {
      let end = at, n = 0;
      for (const a of acts.filter(a => a.dataset.t === step)) {
        const kind = a.dataset.a, v = a.dataset.v, text = final.get(a), t = at + n * 85;
        let d = 260;
        if (kind === "type") {
          const c = [...a.children]; d = c.length * 62;
          start.push(() => set(c, { opacity: 0 }));
          c.forEach((e, i) => tl.set(e, { opacity: 1 }, end + i * 62)); end += d; continue;
        } else if (kind === "flow") {
          const o = { n: 0 }; d = text.length * 62;
          start.push(() => { a.textContent = ""; });
          tl.add(o, { n: text.length, duration: d, ease: "linear", onUpdate: () => { a.textContent = text.slice(0, Math.round(o.n)); } }, end); end += d; continue;
        } else if (kind === "in") {
          start.push(() => set(a, { opacity: 0 })); n++;
          tl.add(a, { opacity: [0, 1], scale: [1.5, 1], duration: d, ease: "out(3)" }, t);
        } else if (kind === "out") {
          start.push(() => set(a, { opacity: 1 }));
          tl.add(a, { opacity: [1, 0], translateX: ["0ch", "-3ch"], duration: d, ease: "in(2)" }, t);
        } else if (kind === "was") {
          const old = v.split(",");
          start.push(() => { a.textContent = old[0]; });
          [...old.slice(1), text].forEach((x, i) => {
            const at2 = t + 500 * (i + 1) - 350; d = 500 * (i + 1);
            tl.call(() => { a.textContent = x; }, at2);
            tl.add(a, { opacity: [.1, 1], duration: 220, ease: "out(2)" }, at2 + 1);
          });
        } else if (kind === "x" || kind === "y") {
          const typed = a.classList.contains("C"), from = kind === "x" ? v + "ch" : v * 1.4 + "em", prop = kind === "x" ? "translateX" : "translateY";
          d = typed ? 62 * Math.abs(v) : 480;
          start.push(() => set(a, { [prop]: from }));
          tl.add(a, { [prop]: [from, kind === "x" ? "0ch" : "0em"], duration: d, ease: typed ? `steps(${Math.abs(v)})` : "outBack(1.3)" }, typed ? at : at + n++ * 45);
          end = Math.max(end, typed ? at + d : at + n * 45 + d); continue;
        } else if (kind === "thin") {
          start.push(() => set(a, { scaleX: 1 }));
          tl.add(a, { scaleX: [1, .18], duration: 420, ease: "outBack(3)" }, at + 500).add(a, { opacity: [1, 0, 1, 0, 1], duration: 1600, ease: "steps(1)" }, at + 1000); d = 2600;
        }
        end = Math.max(end, t + d);
      }
      at = end + 260;
    }
    start.forEach(f => f());
    tl.play();
  };
  players.set(el, play);
  return play;
}

// ---- the cards -----------------------------------------------------------------------------

function cards() {
  const list = $1(".cards"), all = $(".card");
  if (!list) return;
  all.forEach(c => screen($1(".scene", c)));
  const inner = new Map(all.map(c => [c, $1(".in", c)]));
  reach(all, now => {
    const box = now.map(c => inner.get(c));
    clear(now);
    animate(box, { opacity: [0, 1], translateY: [90, 0], rotateX: [-28, 0], scale: [.9, 1], duration: 950, delay: stagger(95), ease: "out(4)", onComplete: () => clear(box) });
    now.forEach((c, i) => setTimeout(players.get($1(".scene", c)), 420 + i * 260));
  }, { margin: "0px 0px -4% 0px" });

  // One of the screens in view plays again from time to time.
  const near = new Set();
  const io = new IntersectionObserver(l => l.forEach(x => near[x.isIntersecting ? "add" : "delete"](x.target)), { threshold: .8 });
  all.forEach(c => io.observe(c));
  let last;
  createTimer({ duration: 1900, loop: true, onLoop: () => {
    const c = [...near].filter(c => c !== last && !c.hidden);
    if (!c.length || document.hidden) return;
    last = c[random(0, c.length - 1)]; players.get($1(".scene", last))();
  } });

  for (const c of all) {
    const box = inner.get(c), play = players.get($1(".scene", c));
    c.addEventListener("pointerenter", play);
    c.addEventListener("focusin", play);
    if (!fine) continue;
    let m;
    c.addEventListener("pointermove", e => {
      if (c.style.opacity === "0") return;
      m ||= createAnimatable(box, { rotateX: 350, rotateY: 350, translateZ: 350, ease: "out(3)" });
      const r = c.getBoundingClientRect();
      m.rotateY(((e.clientX - r.left) / r.width - .5) * 15); m.rotateX((.5 - (e.clientY - r.top) / r.height) * 13); m.translateZ(24);
    });
    c.addEventListener("pointerleave", () => { m?.rotateX(0); m?.rotateY(0); m?.translateZ(0); });
  }

  // Filtered, the cards travel to their new place.
  const layout = createLayout(list, { children: ".card", duration: 650, ease: "out(4)", delay: stagger(16), enterFrom: { opacity: 0, scale: .5 }, leaveTo: { opacity: 0, scale: .5 } });
  window.revimLayout = apply => {
    all.forEach(c => { if (waiting.delete(c)) clear(c); });
    layout.update(apply);
  };
}

// ---- who uses whom: hold a name and pull ------------------------------------------------------

function network() {
  const net = $1(".net");
  if (!net) return;
  const nodes = new Map($(".node", net).map((el, i) => [el.dataset.n, { el, x: 0, y: 0, vx: 0, vy: 0, px: parseFloat(el.style.left), py: parseFloat(el.style.top), i }]));
  const all = [...nodes.values()], pic = $1("svg", net);
  const lines = $("line", net).map(el => ({ el, a: nodes.get(el.dataset.a), b: nodes.get(el.dataset.b), use: el.classList.contains("use") }));
  let W = net.clientWidth, H = net.clientHeight, held = null, live = false;
  new ResizeObserver(() => { W = net.clientWidth; H = net.clientHeight; }).observe(net);
  // A small physics: each name is on a spring, and pulls those it is tied to.
  const world = createTimer({ autoplay: false, onUpdate: t => {
    const now = t.currentTime / 1000;
    for (const l of lines) {
      const k = l.use ? .05 : .012, dx = (l.b.x - l.a.x) * k, dy = (l.b.y - l.a.y) * k;
      l.a.vx += dx; l.a.vy += dy; l.b.vx -= dx; l.b.vy -= dy;
    }
    for (const n of all) {
      if (n !== held) {
        n.vx = (n.vx + (Math.sin(now * .9 + n.i * 1.7) * 6 - n.x) * .035) * .9;
        n.vy = (n.vy + (Math.cos(now * .7 + n.i * 2.3) * 6 - n.y) * .035) * .9;
        n.x += n.vx; n.y += n.vy;
      }
      n.el.style.transform = `translate(${n.x.toFixed(2)}px,${n.y.toFixed(2)}px)`;
    }
    for (const { el, a, b } of lines) {
      el.setAttribute("x1", a.px + a.x / W * 100 + "%"); el.setAttribute("y1", a.py + a.y / H * 100 + "%");
      el.setAttribute("x2", b.px + b.x / W * 100 + "%"); el.setAttribute("y2", b.py + b.y / H * 100 + "%");
    }
  } });
  visible(net, () => { live = true; world.play(); }, () => { live = false; world.pause(); });
  const pick = n => {
    net.classList.toggle("pick", !!n);
    lines.forEach(l => l.el.classList.toggle("on", !!n && (l.a === n || l.b === n)));
  };
  for (const n of all) {
    let sx, sy;
    n.el.addEventListener("pointerenter", () => { if (!held) pick(n); });
    n.el.addEventListener("pointerleave", () => { if (!held) pick(); });
    n.el.addEventListener("pointerdown", e => {
      held = n; sx = e.clientX - n.x; sy = e.clientY - n.y; n.el.setPointerCapture(e.pointerId); pick(n); n.el.style.zIndex = 2;
      animate(n.el, { scale: 1, duration: 1 });
    });
    n.el.addEventListener("pointermove", e => {
      if (held !== n) return;
      const x = e.clientX - sx, y = e.clientY - sy; n.vx = x - n.x; n.vy = y - n.y; n.x = x; n.y = y;
    });
    const drop = () => { if (held === n) { held = null; pick(); n.el.style.zIndex = ""; } };
    n.el.addEventListener("pointerup", drop); n.el.addEventListener("pointercancel", drop);
  }
  $(".together li").forEach(li => {
    const n = nodes.get($1("a", li).textContent.replace("vim-", ""));
    li.addEventListener("pointerenter", () => pick(n)); li.addEventListener("pointerleave", () => pick());
  });
  // The lines are drawn, then something runs along them.
  if (below(net)) {
    const draw = createDrawable(lines.map(l => l.el)), names = all.map(n => n.el);
    names.forEach(e => { e.style.opacity = 0; });
    let done = false;
    const show = new IntersectionObserver(l => {
      if (done || !(l[0].isIntersecting || l[0].boundingClientRect.top < 0)) return;
      done = true; show.disconnect();
      animate(draw, { draw: ["0 0", "0 1"], duration: 900, delay: stagger(28), ease: "inOutSine", onComplete: () => lines.forEach(l => ["pathLength", "stroke-dasharray", "stroke-dashoffset"].forEach(a => l.el.removeAttribute(a))) });
      animate(names, { opacity: [0, 1], duration: 400, delay: stagger(55) });
      animate(names, { fontSize: ["0px", e => getComputedStyle(e).fontSize], duration: 700, delay: stagger(55), ease: "outBack(2)", onComplete: () => names.forEach(e => { e.style.fontSize = ""; }) });
    }, { rootMargin: "0px 0px -20% 0px" });
    show.observe(net);
  }
  const uses = lines.filter(l => l.use);
  createTimer({ duration: 420, loop: true, onLoop: () => {
    if (!live || document.hidden) return;
    const l = random(0, 2) ? uses[random(0, uses.length - 1)] : lines[random(0, lines.length - 1)];
    const c = document.createElementNS(NS, "circle"), p = { t: 0 }; c.setAttribute("r", l.use ? 4 : 2.5); c.setAttribute("class", "pulse"); pic.append(c);
    animate(p, { t: 1, duration: 1200, ease: "inOutSine", onUpdate: () => {     // from the one used to the one that uses it
      const x = (l.b.px * W / 100 + l.b.x) * (1 - p.t) + (l.a.px * W / 100 + l.a.x) * p.t, y = (l.b.py * H / 100 + l.b.y) * (1 - p.t) + (l.a.py * H / 100 + l.a.y) * p.t;
      c.setAttribute("cx", x); c.setAttribute("cy", y); c.style.opacity = Math.sin(p.t * Math.PI);
    }, onComplete: () => c.remove() });
  } });
}

// ---- the ivy along the page, and the butterfly that shows the way -------------------------------

function vine() {
  const main = $1("main"), home = !!hero;
  if (!home && !$1(".doc")) return;
  const box = div("vine"), guide = butterfly(0, 34);
  guide.className = "guide flap"; main.prepend(box); main.append(guide);
  let path, table, total = 0, grown = 0, leaves = [], head = 0, x = 0, y = 0, tilt = 0, first = true, snug = false;

  function plant() {
    const W = main.clientWidth, H = main.scrollHeight, top = main.getBoundingClientRect().top;
    const inner = Math.min(W - 40, 1152), gap = (W - inner) / 2, wide = gap > 60;
    snug = !wide; guide.firstChild.setAttribute("width", snug ? 20 : 34); guide.firstChild.setAttribute("height", snug ? 17 : 30);
    const px = side => side < 0 ? (wide ? gap * .42 : 6) : W - (wide ? gap * .42 : 6), sway = wide ? Math.min(gap * .16, 46) : 2;
    // The turns: on the home page the ivy crosses between two sections, elsewhere it stays on the right.
    const from = home ? $1("#logo, .live").getBoundingClientRect().bottom - top - 20 : $1(".doc").getBoundingClientRect().top - top;
    const cuts = home ? $(".list, .together, .steps", main).map(e => e.getBoundingClientRect().top - top) : [];
    const pts = []; let side = home ? -1 : 1, at = from;
    for (const end of [...cuts, H - 30]) {
      const n = Math.max(2, Math.round((end - at - 90) / 210));
      for (let i = 0; i <= n; i++) pts.push([px(side) + (i % 2 ? sway : -sway), at + 45 + (end - at - 90) * i / n]);
      if (end < H - 40) for (const k of [.3, .5, .7]) pts.push([px(side) + (px(-side) - px(side)) * k, end - 26 + 52 * k + Math.sin(k * 9) * 7]);
      side = -side; at = end;
    }
    let d = `M${pts[0]}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const [a, b, c, e] = [pts[i - 1] || pts[i], pts[i], pts[i + 1], pts[i + 2] || pts[i + 1]];
      d += `C${b[0] + (c[0] - a[0]) / 6} ${b[1] + (c[1] - a[1]) / 6} ${c[0] - (e[0] - b[0]) / 6} ${c[1] - (e[1] - b[1]) / 6} ${c[0]} ${c[1]}`;
    }
    const size = wide ? Math.min(.95, gap / 125) : .3, s = svg(`<path class="stem" stroke-width="${wide ? 4 : 2}" d="${d}"/>`);
    s.setAttribute("width", W); s.setAttribute("height", H);
    box.replaceChildren(s); path = s.firstChild; total = path.getTotalLength(); table = []; leaves = [];
    for (let l = 0; l <= total; l += 12) { const p = path.getPointAtLength(l); table.push([p.x, p.y]); }
    const step = wide ? 5 : 4;
    for (let i = step, k = 0; i < table.length - 1; i += step, k++) {
      const [ax, ay] = table[i], [bx, by] = table[i + 1], turn = Math.atan2(by - ay, bx - ax) * 180 / Math.PI + (k % 2 ? 145 : 35);
      const g = document.createElementNS(NS, "g"); g.setAttribute("transform", `translate(${ax.toFixed(1)} ${ay.toFixed(1)}) rotate(${turn.toFixed(0)}) scale(${(size * (.7 + (k * 37 % 50) / 100)).toFixed(2)})`);
      g.innerHTML = leafMarkup(k % 3 === 0); const leaf = g.firstChild; leaf.style.transformOrigin = "0 0"; leaf.style.scale = 0;
      s.append(g); leaves.push({ leaf, at: i * 12, out: false });
    }
    path.style.strokeDasharray = `${total} ${total}`; grow(grown = Math.min(where(), total), true);
  }
  // The length of ivy that reaches 62% of the screen, or the end when the page is at its end.
  function where() {
    const bottom = scrollY + innerHeight >= document.documentElement.scrollHeight - 4;
    const goal = bottom ? 1e9 : innerHeight * .62 - main.getBoundingClientRect().top;
    let a = 0, b = table.length - 1;
    while (a < b) { const m = (a + b) >> 1; if (table[m][1] < goal) a = m + 1; else b = m; }
    return a * 12;
  }
  function grow(len, now) {
    path.style.strokeDashoffset = total - len;
    for (const l of leaves) if (!l.out && l.at < len) {
      l.out = true;
      if (now) l.leaf.style.scale = 1;
      else { l.leaf.style.scale = ""; animate(l.leaf, { scale: [0, 1], rotate: [-120, 0], duration: 800, ease: "outElastic(1,.6)" }); }
    }
  }
  plant();
  head = where();
  const tick = createTimer({ onUpdate: () => {
    const goal = where(), was = head;
    head += (goal - head) * .085;
    if (head > grown + .5) grow(grown = head);
    const [tx, ty] = table[clamp(Math.round(head / 12), 0, table.length - 1)], speed = head - was, t = performance.now() / 1000;
    const gx = tx + Math.sin(t * 1.9) * (snug ? 1 : 9) - (snug ? 10 : 17), gy = ty + Math.cos(t * 2.6) * 7 - (snug ? 14 : 26);
    if (first) { x = gx; y = gy; first = false; }
    const dx = gx - x; x += dx * .14; y += (gy - y) * .14;
    tilt += (clamp(dx * 1.2, -50, 50) + (speed < -2 ? 0 : 6) - tilt) * .1;
    guide.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) rotate(${tilt.toFixed(1)}deg)`;
    guide.classList.toggle("fast", Math.abs(speed) > 3);
  } });
  document.addEventListener("visibilitychange", () => tick[document.hidden ? "pause" : "resume"]());
  let wait, size = main.scrollHeight + "x" + main.clientWidth;
  new ResizeObserver(() => { clearTimeout(wait); wait = setTimeout(() => { const s = main.scrollHeight + "x" + main.clientWidth; if (s !== size) { size = s; plant(); } }, 250); }).observe(main);

  const prog = div("prog"); $1(".top").append(prog);
  animate(prog, { scaleX: [0, 1], ease: "linear", autoplay: onScroll({ target: document.body, enter: "start start", leave: "end end", sync: .3 }) });
}

// ---- the install box ------------------------------------------------------------------------------

function install() {
  const fly = $1(".butterfly");
  if (fly) fly.classList.add("bfly");
  let busy = false;
  document.addEventListener("copied", e => {
    const b = e.detail, r = b.getBoundingClientRect();
    release(r.left + r.width / 2 - 15, r.top, 12);
    animate(b, { scale: [1, .86, 1], duration: 520, ease: spring({ stiffness: 260, damping: 9 }) });
    if (!fly || busy || !b.closest(".perch")) return;
    busy = true; fly.classList.add("fast", "flap");
    animate(fly, { translateX: [0, -70, -190, -320, -180, 0], translateY: [0, -60, -84, -30, -92, 0], rotate: [0, -24, -10, 26, 18, 0], duration: 2600, ease: "inOutSine",
      onComplete: () => { busy = false; fly.classList.remove("fast", "flap"); } });
  });
  // Another system: the command rewrites itself.
  $(".installer input").forEach(i => i.addEventListener("change", () => {
    const code = $1(i.id.endsWith("-win") ? ".win code" : ".unix code", i.parentNode);
    const text = code.dataset.text ||= code.textContent;
    animate(code, { textContent: scrambleText({ text, chars: "a-z/|$-", override: "" }), duration: 700, onComplete: () => { code.textContent = text; } });
  }));
  if (fine) $(".btn, .copy, .chips button").forEach(b => {
    const m = createAnimatable(b, { translateX: 350, translateY: 350, ease: "out(4)" });
    b.addEventListener("pointermove", e => { const r = b.getBoundingClientRect(); m.translateX((e.clientX - r.left - r.width / 2) * .22); m.translateY((e.clientY - r.top - r.height / 2) * .3); });
    b.addEventListener("pointerleave", () => { m.translateX(0); m.translateY(0); });
  });
}

// ---- the page of a plugin ---------------------------------------------------------------------------

function plugin() {
  const demo = $1(".demo");
  if (!demo) return;
  animate(demo, { rotateX: [16, 0], translateY: [46, 0], scale: [.95, 1], duration: 1100, ease: "out(4)" }).then(() => {
    animate(demo, { rotateX: [0, 14], scale: [1, .93], ease: "linear", autoplay: onScroll({ target: demo, enter: "start start", leave: "start end", sync: .4 }) });
  });
  const buttons = $(".act .btn");
  animate(buttons, { translateX: [-30, 0], duration: 700, delay: stagger(80), ease: "outBack(2)", onComplete: () => clear(buttons) });

  // A mark slides along the table of contents.
  const links = $(".toc a"), list = $1(".toc ul");
  const mark = document.createElement("li"); mark.className = "mark"; mark.setAttribute("aria-hidden", "true"); list.append(mark);
  const heads = links.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1))));
  let current = -1, queued = false;
  const follow = () => {
    queued = false;
    let i = heads.findLastIndex(h => h && h.getBoundingClientRect().top < innerHeight * .4); if (i < 0) i = 0;
    if (scrollY + innerHeight > document.documentElement.scrollHeight - 4) i = links.length - 1;
    if (i === current) return;
    current = i; const a = links[i];
    animate(mark, { translateY: a.offsetTop + 5, height: a.offsetHeight - 10, duration: 520, ease: "outBack(1.7)" });
    links.forEach((l, j) => { l.style.color = j === i ? "var(--ivy)" : ""; });
  };
  addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(follow); } }, { passive: true });
  follow();
}

// A heavy demo: its first picture is there, the moving one takes its place.
function demos() {
  for (const i of $("img[data-play]")) {
    const full = new Image();
    full.onload = () => { i.src = full.src; };
    full.src = i.dataset.play;
  }
}

const show = () => { waiting.forEach(e => { e.style.opacity = ""; }); waiting.clear(); };
for (const part of [logo, titles, pillars, cards, network, install, plugin, demos, vine])
  Promise.resolve().then(part).catch(e => { console.error(part.name, e); show(); $1("#logo")?.style.setProperty("animation", "none"); });
}
