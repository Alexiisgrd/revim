"""Draws the ReVim logo: R and V as marble Greek columns, ivy, butterflies."""
import math, random, sys, os

OUT = sys.argv[1]
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
def pts(ps): return " ".join(f"{f(x)} {f(y)}" for x, y in ps)
def poly(ps, close=False): return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in ps) + ("Z" if close else "")

def smooth(ps):
    """Catmull-Rom through the points, as cubic Beziers."""
    d = f"M{f(ps[0][0])} {f(ps[0][1])}"
    for i in range(len(ps) - 1):
        p0 = ps[max(i-1, 0)]; p1 = ps[i]; p2 = ps[i+1]; p3 = ps[min(i+2, len(ps)-1)]
        c1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6)
        c2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
        d += f"C{pts([c1])} {pts([c2])} {pts([p2])}"
    return d

DEFS = """
<linearGradient id="shaft" x1="0" x2="1" y1="0" y2="0">
 <stop offset="0" stop-color="#a9b2bd"/><stop offset=".1" stop-color="#d3d9df"/>
 <stop offset=".34" stop-color="#ffffff"/><stop offset=".58" stop-color="#f1f2f3"/>
 <stop offset=".84" stop-color="#c3cad2"/><stop offset="1" stop-color="#8b96a4"/></linearGradient>
<linearGradient id="flute" x1="0" x2="1" y1="0" y2="0">
 <stop offset="0" stop-color="#77859a" stop-opacity=".75"/><stop offset=".5" stop-color="#a7b2c0" stop-opacity=".35"/>
 <stop offset="1" stop-color="#fff" stop-opacity=".75"/></linearGradient>
<linearGradient id="slab" x1="0" x2="0" y1="0" y2="1">
 <stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#e9ecef"/><stop offset="1" stop-color="#aab4c0"/></linearGradient>
<linearGradient id="torus" x1="0" x2="0" y1="0" y2="1">
 <stop offset="0" stop-color="#c4ccd5"/><stop offset=".35" stop-color="#ffffff"/><stop offset="1" stop-color="#97a3b1"/></linearGradient>
<linearGradient id="fall" x1="0" x2="0" y1="0" y2="1">
 <stop offset="0" stop-color="#4c5a6e" stop-opacity=".5"/><stop offset="1" stop-color="#4c5a6e" stop-opacity="0"/></linearGradient>
<radialGradient id="volute" cx=".38" cy=".32" r=".8">
 <stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#e3e7eb"/><stop offset="1" stop-color="#98a4b2"/></radialGradient>
<linearGradient id="leafA" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#7fc25e"/><stop offset="1" stop-color="#2c7a3d"/></linearGradient>
<linearGradient id="leafB" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#4b9d4c"/><stop offset="1" stop-color="#17532f"/></linearGradient>
<linearGradient id="leafC" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#b2dc77"/><stop offset="1" stop-color="#4b9a45"/></linearGradient>
"""
OUTLINE = "#74808f"

def lerp(a, b, t): return a + (b - a) * t

class Column:
    """A fluted column with horizontal ends; its axis may lean."""
    def __init__(s, top, bot, wt, wb):
        s.top, s.bot, s.wt, s.wb = top, bot, wt, wb
    def at(s, t, u=0):              # t: 0 top .. 1 bottom, u: -1 left .. 1 right
        w = lerp(s.wt, s.wb, t) / 2 * (1 + .035 * math.sin(math.pi * t))   # entasis
        return (lerp(s.top[0], s.bot[0], t) + u * w, lerp(s.top[1], s.bot[1], t))
    def outline(s):
        n = 12
        return poly([s.at(i/n, -1) for i in range(n+1)] + [s.at(1-i/n, 1) for i in range(n+1)], True)
    def shaft(s, cid, rnd, shade=.16):
        lean = s.bot[0] - s.top[0]; h = s.bot[1] - s.top[1]
        k = math.degrees(math.atan2(lean, h))
        o = [f'<clipPath id="{cid}"><path d="{s.outline()}"/></clipPath>']
        # shading is drawn upright, then skewed along the axis
        m = f'matrix(1 0 {lean/h:.4f} 1 {f(s.top[0]-lean/h*s.top[1])} 0)'
        w = max(s.wt, s.wb) * 1.04
        o.append(f'<g clip-path="url(#{cid})"><rect transform="{m}" x="{f(-w/2)}" y="{f(s.top[1])}" width="{f(w)}" height="{f(h)}" fill="url(#shaft)"/>')
        n = 7
        for i in range(n):
            a0 = -math.pi/2 + math.pi * (i + .14) / n; a1 = -math.pi/2 + math.pi * (i + .86) / n
            u0, u1 = math.sin(a0), math.sin(a1)
            ta, tb = .035, .965
            L = [s.at(lerp(ta, tb, j/8), u0) for j in range(9)]
            R = [s.at(lerp(tb, ta, j/8), u1) for j in range(9)]
            r = (u1 - u0) * s.wt / 4
            d = poly(L) + f"A{f(r)} {f(r)} 0 0 0 {pts([R[0]])}" + "".join(f"L{pts([p])}" for p in R[1:]) + f"A{f(r)} {f(r)} 0 0 0 {pts([L[0]])}Z"
            o.append(f'<path d="{d}" fill="url(#flute)"/>')
        o.append(veins(rnd, lambda t, u: s.at(t, u), 4))
        o.append(f'<rect x="{f(min(s.top[0],s.bot[0])-w)}" y="{f(s.top[1])}" width="{f(abs(lean)+2*w)}" height="{f(h*shade)}" fill="url(#fall)"/></g>')
        o.append(f'<path d="{s.outline()}" fill="none" stroke="{OUTLINE}" stroke-width="2.2"/>')
        return "".join(o)

def veins(rnd, at, n):
    o = []
    for _ in range(n):
        t = rnd.uniform(.05, .8); u = rnd.uniform(-1, 1); d = rnd.choice([-1, 1]); ps = []
        for _ in range(7):
            ps.append(at(min(t, 1), u)); t += rnd.uniform(.015, .05); u += d * rnd.uniform(.05, .5)
        o.append(f'<path d="{smooth(ps)}" fill="none" stroke="#6f7f95" stroke-opacity="{rnd.uniform(.22,.42):.2f}" stroke-width="{rnd.uniform(.8,1.9):.1f}" stroke-linecap="round"/>')
    return "".join(o)

def slab(cx, y, w, h, r=3, fill="slab"):
    return f'<rect x="{f(cx-w/2)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{r}" fill="url(#{fill})" stroke="{OUTLINE}" stroke-width="2"/>'

def spiral(cx, cy, r, side):
    ps = []
    for i in range(46):
        a = -math.pi/2 + side * i * .3; q = r * (1 - i/49)
        ps.append((cx + q*math.cos(a), cy + q*math.sin(a)))
    return smooth(ps)

def capital(cx, y, w):
    """Ionic capital, 56 high: abacus, cushion with its volutes, necking."""
    r = 21; vx = w/2 - r + 5; vy = y + 33
    o = [slab(cx, y+44, w-44, 12, 5, "torus")]
    o.append(f'<path d="M{f(cx-vx)} {f(y+12)}H{f(cx+vx)}V{f(y+40)}Q{f(cx)} {f(y+54)} {f(cx-vx)} {f(y+40)}Z" fill="url(#slab)" stroke="{OUTLINE}" stroke-width="2"/>')
    for i in (-1, 0, 1):                       # egg and dart
        o.append(f'<ellipse cx="{f(cx+i*19)}" cy="{f(y+33)}" rx="6.5" ry="9" fill="url(#volute)" stroke="#8d99a8" stroke-width="1.4"/>')
    for sd in (-1, 1):
        x = cx + sd*vx
        o.append(f'<circle cx="{f(x)}" cy="{f(vy)}" r="{r}" fill="url(#volute)" stroke="{OUTLINE}" stroke-width="2"/>')
        o.append(f'<path d="{spiral(x, vy, r-4, sd)}" fill="none" stroke="#76859a" stroke-width="2.3" stroke-linecap="round"/>')
        o.append(f'<circle cx="{f(x)}" cy="{f(vy)}" r="3" fill="#fff" stroke="#76859a" stroke-width="1.2"/>')
    o.append(slab(cx, y, w, 14))
    return "".join(o)

def base(cx, y, w):
    """Attic base, 54 high."""
    return slab(cx, y, w-34, 14, 7, "torus") + slab(cx, y+13, w-44, 8, 2) + slab(cx, y+20, w-14, 17, 8, "torus") + slab(cx, y+36, w, 18)

# ---- ivy -------------------------------------------------------------------
LEAF = "M0 0C-3 -5 -12 -7 -19 -3C-18 -10 -22 -16 -29 -19C-21 -22 -14 -25 -13 -31C-8 -31 -3 -40 0 -50C3 -40 8 -31 13 -31C14 -25 21 -22 29 -19C22 -16 18 -10 19 -3C12 -7 3 -5 0 0Z"
LVEIN = "M0 0L0 -40M0 -4L-20 -17M0 -4L20 -17M0 -15L-9 -27M0 -15L9 -27"

def leaf(x, y, size, ang, kind, delay=None):
    return f'<use href="#lf{kind}" transform="translate({f(x)} {f(y)}) rotate({f(ang)}) scale({size/50:.3f})"/>'
LEAVES = "".join(f'<g id="lf{k}"><path d="{LEAF}" transform="translate(3 4)" fill="#22303f" opacity=".22"/>'
    f'<path d="{LEAF}" fill="url(#leaf{k})" stroke="#164a2a" stroke-width="1.8" stroke-linejoin="round"/>'
    f'<path d="{LVEIN}" fill="none" stroke="#dcf3b8" stroke-opacity=".65" stroke-width="1.7" stroke-linecap="round"/></g>' for k in "ABC")

def ivy(pos, t0, t1, turns, phase, rnd, size=(24, 40), step=2):
    """A vine winding round a column: returns (behind, in front)."""
    N = int(turns * 26); back, front, leaves = [], [], []
    run, was = [], None
    def flush():
        if len(run) > 1:
            d = smooth(run); w = 6.5
            tgt = front if was else back
            if was: tgt.append(f'<path d="{d}" transform="translate(3 5)" fill="none" stroke="#22303f" stroke-opacity=".25" stroke-width="{w}" stroke-linecap="round"/>')
            tgt.append(f'<path d="{d}" fill="none" stroke="#33512b" stroke-width="{w}" stroke-linecap="round"/>')
            tgt.append(f'<path d="{d}" fill="none" stroke="#7a9a55" stroke-width="2" stroke-linecap="round" transform="translate(-1 -1)"/>')
    for i in range(N + 1):
        q = i / N; a = phase + q * turns * 2 * math.pi
        p = pos(lerp(t0, t1, q), 1.1 * math.sin(a)); fr = math.cos(a) >= 0
        if was is not None and fr != was:
            run.append(p); flush(); run = [p]
        else: run.append(p)
        was = fr
        if i % step == 0 and (fr or abs(math.sin(a)) > .8):
            side = 1 if (i // step) % 2 else -1
            edge = math.sin(a)
            ang = edge * 75 + side * rnd.uniform(25, 60) + rnd.uniform(-12, 12)
            s = rnd.uniform(*size) * (1 - .45 * q)
            kind = "C" if q > .82 else rnd.choice("AAB")
            leaves.append(leaf(p[0], p[1], s, ang, kind))
    flush()
    rnd.shuffle(leaves)
    return "".join(back), "".join(front) + "".join(leaves)

def sprig(ps, rnd, size, kinds="AABC"):
    """A free hanging vine through the points."""
    d = smooth(ps)
    o = [f'<path d="{d}" fill="none" stroke="#33512b" stroke-width="4.5" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#7a9a55" stroke-width="1.5" stroke-linecap="round"/>']
    for i in range(len(ps)):
        a, b = ps[max(i-1, 0)], ps[min(i+1, len(ps)-1)]
        h = math.degrees(math.atan2(b[0]-a[0], -(b[1]-a[1])))
        k = size * (1 - .5 * i / len(ps))
        for sd in ((-1, 1) if i < len(ps)-1 else (0,)):
            o.append(leaf(ps[i][0], ps[i][1], k*rnd.uniform(.85, 1.1), h + sd*rnd.uniform(48, 75), rnd.choice(kinds)))
    return "".join(o)

# ---- butterflies -------------------------------------------------------------
PAL = {"monarch": ("#ffc24a", "#e8641b", "#2b1a14"), "morpho": ("#8fe3ff", "#1f6fe0", "#10244f"),
       "rose": ("#ffd3e4", "#e0558f", "#5a1d3b"), "lilac": ("#e6d5ff", "#8a5be0", "#33205f")}
UP = "M0 -4C6 -26 26 -50 50 -50C64 -49 62 -30 54 -18C46 -6 22 2 0 2Z"
LO = "M0 0C18 0 40 6 42 20C43 34 30 44 20 40C9 36 3 18 0 6Z"
def wings(pal):
    return (f'<path d="{LO}" fill="url(#w-{pal})" stroke="{PAL[pal][2]}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="{UP}" fill="url(#w-{pal})" stroke="{PAL[pal][2]}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<path d="M3 -5C18 -18 34 -32 50 -41M3 -4C20 -12 38 -18 53 -22M3 -3C18 -6 32 -8 45 -8M3 3C14 8 26 16 34 27M2 5C8 14 14 26 19 36" fill="none" stroke="{PAL[pal][2]}" stroke-width="1.5" stroke-linecap="round" opacity=".75"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity=".92"/>' for x, y, r in [(53,-43,2.4),(56,-35,2),(55,-27,1.7),(37,20,2),(35,29,2),(28,36,1.7)]))
def butterfly(x, y, s, rot, pal, i, near=.62):
    c = PAL[pal][2]
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})"><g class="bf" style="animation-delay:-{i*1.3:.1f}s">'
            f'<g transform="scale(-{near} 1) skewY(-8)"><g class="wing" style="animation-delay:-{i*.37:.2f}s"><use href="#wing-{pal}"/></g></g>'
            f'<g class="wing" style="animation-delay:-{i*.37:.2f}s"><use href="#wing-{pal}"/></g>'
            f'<path d="M-1 -16C-4 -26 -9 -32 -14 -34M1 -16C4 -26 8 -33 13 -36" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="-14" cy="-34" r="2" fill="{c}"/><circle cx="13" cy="-36" r="2" fill="{c}"/>'
            f'<ellipse cx="0" cy="3" rx="3.6" ry="17" fill="{c}"/><circle cx="0" cy="-14" r="4.6" fill="{c}"/></g></g>')

CSS = """
.wing{animation:flap 1.5s ease-in-out infinite;transform-origin:0 0}
.bf{animation:drift 7s ease-in-out infinite}
@keyframes flap{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.42)}}
@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(5px,-13px)}}
@media (prefers-reduced-motion:reduce){.wing,.bf{animation:none}}
"""

def bowl():
    x0, x1, yt, yb = 215, 335, 212, 398; R = (yb-yt)/2; cy = (yt+yb)/2; T = 78
    def ring(d, x1=x1):                       # D shaped line, d away from the axis
        r = R + d
        return f"M{x0} {f(cy-r)}H{x1}A{f(r)} {f(r)} 0 0 1 {x1} {f(cy+r)}H{x0}"
    o = [f'<path d="{ring(0)}" fill="none" stroke="{OUTLINE}" stroke-width="{T+4}"/>']
    # rounded relief: many thin rings, light in the middle and dark at the rims
    n = 26
    for i in range(n):
        u = -1 + 2*(i+.5)/n
        v = max(0, 1 - abs(u - .3)**1.7 / 1.5)
        c = [int(lerp(a, b, v)) for a, b in zip((139,150,164), (255,255,255))]
        o.append(f'<path d="{ring(u*T/2)}" fill="none" stroke="rgb({c[0]},{c[1]},{c[2]})" stroke-width="{f(T/n+.9)}"/>')
    for u in (-.66, -.33, 0, .33, .66):       # flutes
        w = 7.5 * math.sqrt(1-u*u) + 1
        o.append(f'<path d="{ring(u*T/2)}" fill="none" stroke="#8795a8" stroke-opacity=".5" stroke-width="{f(w)}"/>')
        o.append(f'<path d="{ring(u*T/2+w/2)}" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="1.6"/>')
    def at(t, u):
        a = -math.pi/2 + (t*1.25-.12) * math.pi; r = R + u*T/2*.92
        return (x1 + r*math.cos(a), cy + r*math.sin(a))
    a, c = R + T/2, R - T/2
    o.append(f'<clipPath id="c-bowl"><path clip-rule="evenodd" d="M{x0} {f(cy-a)}H{x1}A{f(a)} {f(a)} 0 0 1 {x1} {f(cy+a)}H{x0}ZM{x0} {f(cy-c)}H{x1}A{f(c)} {f(c)} 0 0 1 {x1} {f(cy+c)}H{x0}Z"/></clipPath>')
    o.append('<g clip-path="url(#c-bowl)">' + veins(random.Random(5), at, 6) + '</g>')
    return "".join(o), at

def relief(ring, T, nf=5):
    """Rounded, fluted marble band; ring(d) is the path at distance d of the axis."""
    o = [f'<path d="{ring(0)}" fill="none" stroke="{OUTLINE}" stroke-width="{T+4}"/>']
    n = 24
    for i in range(n):
        u = -1 + 2*(i+.5)/n; v = max(0, 1 - abs(u - .3)**1.7 / 1.5)
        c = [int(lerp(a, b, v)) for a, b in zip((139,150,164), (255,255,255))]
        o.append(f'<path d="{ring(u*T/2)}" fill="none" stroke="rgb({c[0]},{c[1]},{c[2]})" stroke-width="{f(T/n+.9)}"/>')
    for i in range(nf):
        u = -.66 + 1.32*i/(nf-1); w = T*.096*math.sqrt(1-u*u) + 1
        o.append(f'<path d="{ring(u*T/2)}" fill="none" stroke="#8795a8" stroke-opacity=".5" stroke-width="{f(w)}"/>')
        o.append(f'<path d="{ring(u*T/2+w/2)}" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="1.5"/>')
    return "".join(o)

def scaled(fn, cx, y, w, k):
    return f'<g transform="translate({f(cx)} {f(y)}) scale({k})">{fn(0, 0, w/k)}</g>'

XH, FOOT = 366, 628           # x-height, top of the small bases
def letter_e(cx, rnd):
    cy, R, T = 516, 119, 62
    a0, a1 = 13, -318         # from the bar, over the top, to the open end
    def pt(a, r): return (cx + r*math.cos(math.radians(a)), cy + r*math.sin(math.radians(a)))
    def ring(d):
        r = R + d
        return f"M{pts([pt(a0, r)])}A{f(r)} {f(r)} 0 1 0 {pts([pt(a1, r)])}"
    def at(t, u): return pt(lerp(a0, a1, t), R + u*T/2*.92)
    y = cy - 20
    o = [f'<rect x="{cx-R}" y="{y}" width="{2*R+20}" height="46" fill="url(#torus)" stroke="{OUTLINE}" stroke-width="2"/>']
    for q in (12, 23, 34):
        o.append(f'<path d="M{cx-R} {y+q}H{cx+R}" stroke="#8795a8" stroke-opacity=".5" stroke-width="5"/><path d="M{cx-R} {y+q+3}H{cx+R}" stroke="#fff" stroke-opacity=".85" stroke-width="1.4"/>')
    o.append(relief(ring, T, 4))
    o.append(f'<path d="M{pts([pt(a0, R-T/2-1)])}L{pts([pt(a0, R+T/2+1)])}" stroke="{OUTLINE}" stroke-width="2.2"/>')
    o.append(veins(rnd, lambda t, u: at(t, max(-.95, min(.95, u))), 5))
    x, yy = pt(a1, R)         # the open end rolls into a volute
    o.append(f'<circle cx="{f(x)}" cy="{f(yy)}" r="35" fill="url(#volute)" stroke="{OUTLINE}" stroke-width="2.2"/>'
             f'<path d="{spiral(x, yy, 29, 1)}" fill="none" stroke="#76859a" stroke-width="3" stroke-linecap="round"/><circle cx="{f(x)}" cy="{f(yy)}" r="4" fill="#fff" stroke="#76859a" stroke-width="1.4"/>')
    b1, f1 = ivy(at, .93, .40, 2.3, .4, rnd, (22, 34))
    return b1 + "".join(o) + f1

def small(cx, top, cid, rnd, w=62):
    """Small column: (its Column, drawing). Capital 37 high, base 38 high."""
    c = Column((cx, top + 36), (cx, FOOT), w, w + 8)
    return c, c.shaft(cid, rnd, .12) + scaled(base, cx, FOOT, 108, .7) + scaled(capital, cx, top, 112, .66)

def build(animated=True):
    rnd = random.Random(11)
    stem = Column((200, 170), (200, 612), 88, 100)
    leg = Column((322, 400), (432, 612), 78, 88)
    X = 180                   # V, moved to make room for the e
    vl = Column((610+X, 170), (742+X, 612), 92, 72)
    vr = Column((896+X, 170), (766+X, 612), 92, 72)
    b, bat = bowl()
    o = []
    grads = "".join(f'<linearGradient id="w-{k}" x1="0" x2="1" y1=".6" y2="0"><stop offset="0" stop-color="{v[0]}"/><stop offset="1" stop-color="{v[1]}"/></linearGradient><g id="wing-{k}">{wings(k)}</g>' for k, v in PAL.items())
    s1b, s1f = ivy(stem.at, .99, .16, 2.6, -.6, rnd)
    lgb, lgf = ivy(leg.at, .97, .30, 1.1, 1.2, rnd, (20, 32))
    bob, bof = ivy(bat, .62, .16, 1.5, .5, rnd, (18, 30))
    v1b, v1f = ivy(vl.at, .95, .22, 2.2, .4, rnd)
    v2b, v2f = ivy(vr.at, .74, .12, 1.8, 2.4, rnd, (22, 34))
    o.append('<g id="R">' + lgb + leg.shaft("c-leg", rnd, .3) + base(432, 612, 138) + lgf)
    o.append(bob + b + bof)
    o.append(s1b + stem.shaft("c-stem", rnd) + base(200, 612, 156) + capital(200, 116, 158) + s1f)
    o.append(sprig([(128, 652), (108, 640), (86, 646), (66, 634)], rnd, 27) + '</g>')
    o.append('<g id="e">' + letter_e(670, rnd) + '</g>')
    o.append('<g id="V">' + v2b + vr.shaft("c-vr", rnd) + capital(896+X, 116, 158) + v2f)
    o.append(v1b + vl.shaft("c-vl", rnd) + capital(610+X, 116, 158) + base(754+X, 612, 176) + v1f)
    o.append(sprig([(716, 140), (700, 162), (694, 192), (702, 222), (697, 250)], rnd, 28) + '</g>')
    # i: a small column under a marble ball
    ic, i_ = small(1150, XH, "c-i", rnd)
    ib, if_ = ivy(ic.at, .97, .2, 1.6, .2, rnd, (22, 34))
    ball = (f'<circle cx="1150" cy="305" r="37" fill="url(#ball)" stroke="{OUTLINE}" stroke-width="2.2"/>'
            f'<path d="M1124 292C1136 298 1138 310 1152 314S1168 328 1172 332M1152 314C1160 308 1170 310 1180 304" fill="none" stroke="#6f7f95" stroke-opacity=".4" stroke-width="1.5" stroke-linecap="round"/>')
    o.append('<g id="i">' + ib + i_ + ball + if_ + '</g>')
    # m: an arcade of three columns
    xs, spring = (1312, 1466, 1620), 471
    def arch(xa, xb):
        def ring(d):
            r = (xb-xa)/2 + d
            return f"M{f(xa-d)} {spring+24}V{spring}A{f(r)} {f(r)} 0 0 1 {f(xb+d)} {spring}V{spring+24}"
        def at(t, u):
            a = math.pi * (1 + t); r = (xb-xa)/2 + u*26
            return ((xa+xb)/2 + r*math.cos(a), spring + r*math.sin(a))
        return relief(ring, 56, 4) + veins(rnd, lambda t, u: at(t, max(-.95, min(.95, u))), 3), at
    a1, at1 = arch(xs[0], xs[1]); a2, at2 = arch(xs[1], xs[2])
    m1, d1 = small(xs[0], XH, "c-m1", rnd); m2, d2 = small(xs[1], spring, "c-m2", rnd); m3, d3 = small(xs[2], spring, "c-m3", rnd)
    b1, f1 = ivy(m1.at, .97, .2, 1.6, 2.6, rnd, (22, 34)); b2, f2 = ivy(m2.at, .9, .25, 1, .4, rnd, (20, 30)); b3, f3 = ivy(m3.at, .97, .15, 1.2, -.6, rnd, (22, 34))
    gb, gf = ivy(at2, .88, .3, 1.2, .3, rnd, (18, 28))
    o.append('<g id="m">' + gb + a1 + a2 + gf + b1 + d1 + f1 + b2 + d2 + f2 + b3 + d3 + f3)
    o.append(sprig([(1668, 654), (1688, 641), (1710, 648), (1730, 636)], rnd, 27) + '</g>')
    flies = [(92, 250, .82, -24, "morpho"), (566, 226, .9, 20, "monarch"), (330, 306, .5, -14, "rose"), (112, 480, .55, 18, "monarch"),
             (668, 318, .5, -16, "lilac"), (934, 236, .92, 12, "monarch"), (900, 92, .5, -18, "rose"), (1240, 330, .72, 22, "morpho"),
             (1236, 560, .5, -16, "rose"), (1390, 300, .85, -20, "monarch"), (1543, 545, .55, 14, "lilac"), (1660, 330, .8, 24, "morpho")]
    o.append('<g id="butterflies">' + "".join(butterfly(*a, i) for i, a in enumerate(flies)) + '</g>')
    css = f"<style>{CSS}</style>" if animated else ""
    ball_g = '<radialGradient id="ball" cx=".36" cy=".3" r=".78"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#e9ecef"/><stop offset="1" stop-color="#8793a3"/></radialGradient>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="30 40 1730 658" role="img" aria-labelledby="t"><title id="t">ReVim</title>'
            f'{css}<defs>{DEFS}{ball_g}{LEAVES}{grads}</defs>{"".join(o)}</svg>\n')

ICON = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><title>ReVim</title>
<defs><linearGradient id="g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#1f6b45"/><stop offset="1" stop-color="#0d3524"/></linearGradient>
<linearGradient id="m" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#d5dce3"/></linearGradient></defs>
<rect width="64" height="64" rx="14" fill="url(#g)"/>
<g fill="url(#m)"><path d="M6 13H17V18H15.500V46H17V51H6V46H7.500V18H6Z"/>
<path fill-rule="evenodd" d="M15 15H20A10 10 0 0 1 24.500 34L29.500 46H31V51H20.500V46H21.500L17.500 35H15ZM15 21.500V28.500H19.500A3.500 3.500 0 0 0 19.500 21.500Z"/>
<path d="M31 13H42V18H40.800L45.500 37L50.200 18H49V13H60V18H58.400L50.500 46H52V51H39V46H40.500L32.600 18H31Z"/></g>
<g transform="translate(54 60.5) rotate(0) scale(.22)"><path d="{LEAF}" fill="#9bd65f" stroke="#0d3524" stroke-width="4" stroke-linejoin="round"/></g></svg>
"""
os.makedirs(OUT, exist_ok=True)
for name, s in (("revim-logo.svg", build()), ("revim-logo-static.svg", build(False)), ("revim-icon.svg", ICON)):
    open(os.path.join(OUT, name), "w").write(s); print(name, len(s)//1024, "KB")
