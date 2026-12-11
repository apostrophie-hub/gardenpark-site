#!/usr/bin/env python3
"""Builds index.html for gardenparkpublishing.com.

Run from the repo root:  python3 build/build.py
Every illustration on the page is drawn here as inline SVG, so the site has
no image files except the imprint logos in logos/.
"""
import math
import os
import random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
AMZ = "https://www.amazon.com/stores/author/B0FGJG274X/allbooks"


# ---------------------------------------------------------------- helpers
def n(v):
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    return "0" if s in ("-0", "") else s


def n2(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def use(i, x, y, a=0, s=1.0, sx=None, cls=None):
    t = f"translate({n(x)} {n(y)})"
    if a:
        t += f" rotate({n(a)})"
    if sx is not None:
        t += f" scale({n2(sx)} {n2(s)})"
    elif abs(s - 1) > 0.004:
        t += f" scale({n2(s)})"
    c = f' class="{cls}"' if cls else ""
    return f'<use href="#{i}" transform="{t}"{c}/>'


def rad(a):
    return math.radians(a)


def frange(a, b, step):
    v = a
    while v <= b + 1e-9:
        yield v
        v += step


def qb(p0, p1, p2, t):
    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
    return x, y


# ---------------------------------------------------------------- palette
# Garden colours. Every drawing reads them through CSS variables.
DAY = {
    "paper": "#F3E8CC", "paper2": "#FBF5E6", "ink": "#1E4A57", "text": "#2A3A36", "soft": "#56665F",
    "sky1": "#F8EED4", "sky2": "#F0DDB2", "cl": "#D3E2E1", "clh": "#F4F6EE", "sun": "#F6D88A",
    "l1": "#1E4430", "l2": "#2D6440", "l3": "#4E8646", "l4": "#86AE5A", "l5": "#C3D98A",
    "sg": "#7F9C86", "sg2": "#A9BFA4",
    "f1": "#9BBBA0", "f2": "#B1CBAA", "f3": "#CADBB8",
    "g1": "#7BA254", "g2": "#93BA66", "gv": "#DCCBA4", "gv2": "#C4B088",
    "r1": "#A93253", "r2": "#D9668A", "r3": "#F2A7BA",
    "w1": "#D8C8A6", "w2": "#F1E6CC", "w3": "#FFFBF0",
    "a1": "#D4803F", "a2": "#EFAD6C", "a3": "#F9D5A8",
    "lv1": "#5E4C9C", "lv2": "#8C79C9", "lv3": "#C2B6EA",
    "wi1": "#7462B4", "wi2": "#A493D9", "wi3": "#DCD3F4",
    "fg1": "#C2457E", "fg2": "#E486AF",
    "bt": "#F2C14E", "btd": "#A86E1A",
    "pp": "#CF4A34",
    "brick": "#A4442F", "brick2": "#7E3021", "roof": "#1E4A57", "roof2": "#15363F", "trim": "#F6EFDF",
    "stone": "#D6C9B0", "stone2": "#B5A688", "glass": "#2F4F5B",
    "wood": "#8E5D38", "wood2": "#6A4228", "wood3": "#B58052", "bark": "#6B4A33", "bark2": "#4B3222",
    "rb1": "#7D5E3C", "rb2": "#5A4129", "rb3": "#A98B62", "rred": "#E0642C", "rgrey": "#A3ACA6",
    "soil": "#3D2B1E", "brick3": "#B9715A", "wall": "#EBDCBC", "wall2": "#D9C69E", "tc": "#C26A3F", "tc2": "#9A4E2C",
    "water": "#9CC8D3", "water2": "#CFE6EA",
}
# fill classes and stroke classes used inside the SVG
FILL = ["l1", "l2", "l3", "l4", "l5", "sg", "sg2", "f1", "f2", "f3", "g1", "g2", "gv", "gv2",
        "r1", "r2", "r3", "w1", "w2", "w3", "a1", "a2", "a3", "lv1", "lv2", "lv3", "wi1", "wi2", "wi3",
        "fg1", "fg2", "bt", "btd", "pp", "brick", "brick2", "roof", "roof2", "trim", "stone", "stone2",
        "glass", "brick3", "wood", "wood2", "wood3", "bark", "bark2", "rb1", "rb2", "rb3", "rred", "rgrey", "soil",
        "cl", "clh", "sun", "wall", "wall2", "tc", "tc2", "water", "water2", "paper", "paper2", "ink"]


def css_vars(d):
    return ";".join(f"--{k}:{v}" for k, v in d.items())


def css_classes():
    out = [f".{c}{{fill:var(--{c})}}" for c in FILL]
    for c in ["r1", "w1", "a1", "l2", "l3", "bark", "bark2", "wood2", "rb2", "sg", "l1", "brick2", "trim", "roof"]:
        out.append(f".s-{c}{{fill:none;stroke:var(--{c});stroke-linecap:round;stroke-linejoin:round}}")
    return "".join(out)


# ---------------------------------------------------------------- shared shapes (defs)
def leaf_g(i, c1, c2, w=30):
    return (f'<g id="{i}"><path class="{c1}" d="M0,0C28,{-w} 72,{n(-w*.85)} 100,0C72,{n(w*.85)} 28,{w} 0,0Z"/>'
            f'<path class="{c2}" d="M0,0C28,{-w} 72,{n(-w*.85)} 100,0Q50,{n(w*.1)} 0,0Z"/>'
            f'<path class="vn" d="M6,0Q50,{n(w*.1)} 92,0"/>'
            f'<path class="lhl" d="M18,{n(-w*.42)}Q50,{n(-w*.78)} 82,{n(-w*.25)}"/></g>')


def rose_g(i, a, b, c):
    p = [f'<circle class="{a}" r="20"/>']
    for k in range(5):
        ang = k * 72 - 90 + (8 if k % 2 else -6)
        x, y = math.cos(rad(ang)) * 7.8, math.sin(rad(ang)) * 7.8
        p.append(f'<ellipse class="{b}" cx="{n(x)}" cy="{n(y)}" rx="12.2" ry="9" transform="rotate({n(ang + 90)} {n(x)} {n(y)})"/>')
    p.append(f'<circle class="{c}" cy="-1" r="10.2"/>')
    p.append(f'<path class="s-{a}" d="M-6.4,0a6.4,5.6 0 1 1 10,3.6" stroke-width="2.6"/>')
    p.append(f'<path class="s-{a}" d="M-2.4,-1.4a2.8,2.4 0 1 1 4,1.6" stroke-width="2"/>')
    p.append('<path class="rhl" d="M-14,-4q4,-11 15,-12"/>')
    return f'<g id="{i}">{"".join(p)}</g>'


def daisy_g(i, pc, cc="bt", k=12, rx=10, ry=3.6):
    pet = "".join(f'<ellipse class="{pc}" cx="11" rx="{rx}" ry="{ry}" transform="rotate({a})"/>' for a in range(0, 360, 360 // k))
    return f'<g id="{i}">{pet}<circle class="{cc}" r="6"/><circle class="btd" cx="-1" cy="-1" r="2.6"/></g>'


def allium_g():
    rr = random.Random(11)
    p = ['<g id="al"><circle class="lv1" r="15"/>']
    for _ in range(30):
        a = rr.uniform(0, 2 * math.pi)
        d = math.sqrt(rr.random()) * 13.5
        p.append(f'<circle class="{rr.choice(["lv1", "lv2", "lv2", "lv3"])}" cx="{n(math.cos(a)*d)}" cy="{n(math.sin(a)*d)}" r="{n(rr.uniform(2.6, 4))}"/>')
    return "".join(p) + "</g>"


def lav_g(i, c):
    p0, p1, p2 = (0, 0), (c, -50), (c * 1.4, -100)
    p = [f'<path class="s-sg" stroke-width="2" d="M0,0Q{n(c)},-50 {n(c*1.4)},-100"/>']
    for k, t in enumerate(frange(.44, 1.0, .045)):
        x, y = qb(p0, p1, p2, t)
        s = 1.1 - .45 * t
        for side in (-1, 1):
            cls = "lv1" if (k + (side > 0)) % 2 else "lv2"
            p.append(f'<ellipse class="{cls}" cx="{n(x + side*3*s)}" cy="{n(y)}" rx="{n(3*s)}" ry="{n(4.6*s)}" transform="rotate({side*24} {n(x + side*3*s)} {n(y)})"/>')
    return f'<g id="{i}">{"".join(p)}</g>'


def fox_g(i):
    p = ['<path class="s-l2" stroke-width="3" d="M0,0Q5,-100 0,-200"/>']
    for k, t in enumerate(frange(.30, .97, .052)):
        x, y = qb((0, 0), (5, -100), (0, -200), t)
        side = 1 if k % 2 else -1
        s = 1.3 - t * .85
        bx, by = x + side * 6 * s, y + 5 * s
        p.append(f'<ellipse class="fg1" cx="{n(bx)}" cy="{n(by)}" rx="{n(5.4*s)}" ry="{n(9.5*s)}" transform="rotate({side*-28} {n(bx)} {n(by)})"/>')
        mx, my = bx + side * 3.4 * s, by + 6 * s
        p.append(f'<ellipse class="fg2" cx="{n(mx)}" cy="{n(my)}" rx="{n(3.4*s)}" ry="{n(2.4*s)}"/>')
    for t in (.985, 1.0):
        x, y = qb((0, 0), (5, -100), (0, -200), t)
        p.append(f'<circle class="l4" cx="{n(x)}" cy="{n(y)}" r="2.4"/>')
    return f'<g id="{i}">{"".join(p)}</g>'


def holly_g(i, a, b):
    p = ['<path class="s-l2" stroke-width="3.4" d="M0,0Q-4,-120 0,-240"/>']
    for k, t in enumerate(frange(.42, .93, .075)):
        x, y = qb((0, 0), (-4, -120), (0, -240), t)
        side = 1 if k % 2 else -1
        s = 1.15 - t * .5
        fx, fy = x + side * 9 * s, y
        p.append(f'<circle class="{a}" cx="{n(fx)}" cy="{n(fy)}" r="{n(13*s)}"/>'
                 f'<circle class="{b}" cx="{n(fx-1.5)}" cy="{n(fy-1.5)}" r="{n(8.5*s)}"/>'
                 f'<circle class="bt" cx="{n(fx)}" cy="{n(fy)}" r="{n(2.6*s)}"/>')
    for t in (.96, .99):
        x, y = qb((0, 0), (-4, -120), (0, -240), t)
        p.append(f'<circle class="l3" cx="{n(x)}" cy="{n(y)}" r="4"/>')
    return f'<g id="{i}">{"".join(p)}</g>'


def tulip_g(i, a, b):
    return (f'<g id="{i}"><path class="s-l2" stroke-width="2.6" d="M0,0Q3,-30 0,-60"/>'
            '<path class="l3" d="M0,-4C-14,-20 -16,-38 -8,-50C-8,-34 -4,-18 0,-4Z"/>'
            f'<path class="{a}" d="M-9,-58C-11,-70 -6,-80 0,-82C6,-80 11,-70 9,-58C5,-54 -5,-54 -9,-58Z"/>'
            f'<path class="{b}" d="M-3,-56C-5,-66 -2,-76 2,-79C5,-72 5,-63 3,-56Z"/></g>')


def rac_g(i, length, curl):
    p = [f'<path class="s-bark" stroke-width="1.6" d="M0,0Q{n(curl)},{n(length*.5)} {n(curl*.6)},{n(length)}"/>']
    steps = 16
    for k in range(steps):
        t = k / (steps - 1)
        x, y = qb((0, 0), (curl, length * .5), (curl * .6, length), t)
        s = 1.05 - .6 * t
        cls = "wi1" if t < .3 else ("wi2" if t < .68 else "wi3")
        for side in (-1, 1):
            cx = x + side * 5 * s
            p.append(f'<ellipse class="{cls}" cx="{n(cx)}" cy="{n(y)}" rx="{n(6.6*s)}" ry="{n(4.6*s)}" transform="rotate({side*-22} {n(cx)} {n(y)})"/>')
        if k % 3 == 1:
            p.append(f'<ellipse class="{cls}" cx="{n(x)}" cy="{n(y+2.4)}" rx="{n(4.2*s)}" ry="{n(3.4*s)}"/>')
    tx, ty = qb((0, 0), (curl, length * .5), (curl * .6, length), 1)
    p.append(f'<circle class="wi3" cx="{n(tx)}" cy="{n(ty+3)}" r="2.4"/>')
    return f'<g id="{i}">{"".join(p)}</g>'


def pin_g():
    p = ['<g id="pin"><path class="s-bark" stroke-width="1.6" d="M0,0Q45,-4 92,0"/>']
    for x in (18, 36, 54, 72):
        p.append(use("lfB", x, 0, -58, .22))
        p.append(use("lfB", x, 0, 58, .22))
    p.append(use("lfB", 88, 0, 0, .26))
    return "".join(p) + "</g>"


def cloud_g(i, blobs):
    p = [f'<g id="{i}">']
    for x, y, r in blobs:
        p.append(f'<circle class="cl" cx="{x}" cy="{y}" r="{r}"/>')
    xs = [b[0] for b in blobs]
    p.append(f'<rect class="cl" x="{min(xs)}" y="{max(b[1] for b in blobs)}" width="{max(xs)-min(xs)}" height="{min(b[2] for b in blobs)}" rx="6"/>')
    for x, y, r in blobs:
        p.append(f'<circle class="clh" cx="{n(x - r*.18)}" cy="{n(y - r*.28)}" r="{n(r*.58)}"/>')
    return "".join(p) + "</g>"


def star_g():
    return ('<g id="st"><path class="trim" d="M0,-9Q1.3,-1.3 9,0Q1.3,1.3 0,9Q-1.3,1.3 -9,0Q-1.3,-1.3 0,-9Z"/></g>')


DEFS = "".join([
    '<filter id="paint" x="-4%" y="-4%" width="108%" height="108%" color-interpolation-filters="sRGB">'
    '<feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="3" result="w"/>'
    '<feDisplacementMap in="SourceGraphic" in2="w" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"/>'
    '<feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="9" result="g"/>'
    '<feColorMatrix in="g" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -1.1 .52" result="dk"/>'
    '<feColorMatrix in="g" type="matrix" values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 .95 0 0 0 1.1 -.6" result="lt"/>'
    '<feComposite in="dk" in2="d" operator="in" result="dk2"/>'
    '<feComposite in="lt" in2="d" operator="in" result="lt2"/>'
    '<feMerge><feMergeNode in="d"/><feMergeNode in="dk2"/><feMergeNode in="lt2"/></feMerge></filter>',
    '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>',
    '<pattern id="bricks" width="22" height="10" patternUnits="userSpaceOnUse">'
    '<path d="M0,9.5H22M0,4.5H22M5,0V4.5M16,5V9.5" style="stroke:var(--brick2)" stroke-width="1.2" opacity=".55" fill="none"/></pattern>',
    leaf_g("lfA", "l1", "l2"), leaf_g("lfB", "l2", "l3"), leaf_g("lfC", "l3", "l4"),
    leaf_g("lfD", "l2", "l3", 50), leaf_g("lfE", "l1", "l2", 50), leaf_g("lfS", "sg", "sg2", 13),
    rose_g("roP", "r1", "r2", "r3"), rose_g("roW", "w1", "w2", "w3"), rose_g("roA", "a1", "a2", "a3"),
    daisy_g("dsW", "w3"), daisy_g("dsP", "r3", "bt"), daisy_g("dsB", "bt", "btd", 14, 9, 3.4),
    allium_g(), lav_g("lv1", 6), lav_g("lv2", -5), lav_g("lv3", 2),
    fox_g("fx"), holly_g("hhP", "r2", "r3"), holly_g("hhW", "w2", "w3"), holly_g("hhA", "a2", "a3"),
    tulip_g("tuR", "pp", "a2"), tulip_g("tuP", "r2", "r3"),
    rac_g("rc1", 190, 10), rac_g("rc2", 140, -12), rac_g("rc3", 100, 6),
    pin_g(),
    cloud_g("cl1", [(0, 0, 34), (40, -18, 46), (88, -6, 38), (124, 6, 26)]),
    cloud_g("cl2", [(0, 0, 24), (30, -12, 32), (64, -2, 26)]),
])


# ---------------------------------------------------------------- plants placement
def clump(rr, x, y, k=7, spread=34, ids=("lfA", "lfB"), s=(.55, .95), up=True):
    out = []
    for _ in range(k):
        a = (-90 if up else 90) + rr.uniform(-75, 75)
        out.append(use(rr.choice(ids), x + rr.uniform(-spread, spread) * .5, y + rr.uniform(-6, 6), a, rr.uniform(*s)))
    return "".join(out)


def border_svg(seed, w=1600, h=400, lowmid=True, cls="front", extra="", hs=1.0, ls=1.0):
    rr = random.Random(seed)
    mid = w / 2

    def prof(x):
        d = abs(x - mid) / mid
        return ((130 + 190 * d ** 1.5) if lowmid else 200 + rr.uniform(-20, 30)) * hs

    back, mounds, flowers, front = [], [], [], []
    x = -30
    while x < w + 30:
        hgt = prof(x) * rr.uniform(.8, 1.08)
        far = abs(x - mid) > 320 or not lowmid
        kinds = ["fx", "hh", "lv", "al", "lv", "fx", "hh"] if far else ["lv", "al", "ds", "lv"]
        kd = rr.choice(kinds)
        base = h - 30
        if kd == "fx":
            back.append(use("fx", x, base, rr.uniform(-6, 6), hgt / 210))
        elif kd == "hh":
            back.append(use(rr.choice(["hhP", "hhW", "hhA", "hhP"]), x, base, rr.uniform(-5, 5), hgt / 250))
        elif kd == "lv":
            for _ in range(rr.randint(4, 7)):
                back.append(use(rr.choice(["lv1", "lv2", "lv3"]), x + rr.uniform(-16, 16), base, rr.uniform(-14, 14), hgt / 115 * rr.uniform(.75, 1)))
        elif kd == "al":
            for _ in range(rr.randint(2, 3)):
                xx = x + rr.uniform(-14, 14)
                top = base - hgt * rr.uniform(.8, 1)
                back.append(f'<path class="s-l2" stroke-width="2.4" d="M{n(xx)},{n(base)}Q{n(xx+rr.uniform(-8, 8))},{n((base+top)/2)} {n(xx)},{n(top)}"/>' + use("al", xx, top, 0, rr.uniform(.8, 1.1)))
        else:
            for _ in range(rr.randint(2, 4)):
                xx = x + rr.uniform(-16, 16)
                top = base - hgt * rr.uniform(.6, .9)
                back.append(f'<path class="s-l3" stroke-width="2" d="M{n(xx)},{n(base)}Q{n(xx+rr.uniform(-8, 8))},{n((base+top)/2)} {n(xx)},{n(top)}"/>' + use(rr.choice(["dsW", "dsP"]), xx, top, rr.uniform(0, 60), rr.uniform(.55, .8)))
        x += rr.uniform(26, 52)

    # foliage mounds
    x = -40
    while x < w + 40:
        top = h - 30 - prof(x) * rr.uniform(.35, .55)
        for _ in range(rr.randint(8, 12)):
            yy = rr.uniform(top, h - 10)
            a = rr.uniform(-170, -10)
            mounds.append(use(rr.choice(["lfA", "lfA", "lfB", "lfE"]), x + rr.uniform(-30, 30) * ls, yy + 20 * ls, a, rr.uniform(.6, 1.05) * ls))
        if rr.random() < .75:
            fy = top + rr.uniform(4, 40)
            flowers.append(use(rr.choice(["roP", "roP", "roW", "roA"]), x + rr.uniform(-20, 20), fy, rr.uniform(0, 70), rr.uniform(.8, 1.3) * max(ls, .7)))
            if rr.random() < .55:
                flowers.append(use(rr.choice(["roP", "roW", "roA"]), x + rr.uniform(-34, 34), fy + rr.uniform(10, 40), rr.uniform(0, 70), rr.uniform(.6, 1)))
        if rr.random() < .5:
            flowers.append(use(rr.choice(["dsW", "dsB"]), x + rr.uniform(-30, 30), top + rr.uniform(20, 60), rr.uniform(0, 60), rr.uniform(.6, .9)))
        x += rr.uniform(44, 70) * max(ls, .6)

    # front leaves
    x = -40
    while x < w + 40:
        for _ in range(rr.randint(3, 5)):
            front.append(use(rr.choice(["lfD", "lfC", "lfB"]), x + rr.uniform(-20, 20), h - rr.uniform(0, 18), rr.uniform(-160, -20), rr.uniform(.7, 1.15) * ls))
        x += rr.uniform(40, 70) * max(ls, .6)

    ground = f'<rect class="l1" x="-40" y="{h-26}" width="{w+80}" height="40"/>'
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
            f'<g filter="url(#paint)">{"".join(back)}{"".join(mounds)}{"".join(flowers)}{"".join(front)}{ground}</g>{extra}</svg>')


def far_trees(seed, w=1600, h=300, gap=True, cls="far", haze=True, blossom=0.0):
    rr = random.Random(seed)
    out = []
    x = -40
    mid = w / 2
    while x < w + 40:
        d = abs(x - mid) / mid
        ht = (46 + 130 * d ** 1.3) if gap else rr.uniform(110, 190)
        ht *= rr.uniform(.8, 1.15)
        if rr.random() < .18:
            out.append(f'<ellipse class="f1" cx="{n(x)}" cy="{n(h - ht*.62)}" rx="{n(ht*.16)}" ry="{n(ht*.66)}"/>'
                       f'<ellipse class="f2" cx="{n(x - ht*.04)}" cy="{n(h - ht*.7)}" rx="{n(ht*.08)}" ry="{n(ht*.5)}"/>')
            x += rr.uniform(26, 40)
            continue
        r = ht * .42
        cy = h - ht + r
        if rr.random() < blossom:
            out.append(f'<rect fill="#B79A93" x="{n(x-4)}" y="{n(cy)}" width="8" height="{n(ht)}"/><circle fill="#E2C1C4" cx="{n(x)}" cy="{n(cy)}" r="{n(r*.85)}"/>')
            for _ in range(3):
                out.append(f'<circle fill="#E2C1C4" cx="{n(x + rr.uniform(-r*.6, r*.6))}" cy="{n(cy + rr.uniform(-r*.2, r*.4))}" r="{n(r*rr.uniform(.6, .85))}"/>')
            out.append(f'<circle fill="#EED6D6" cx="{n(x - r*.2)}" cy="{n(cy - r*.15)}" r="{n(r*.45)}"/><circle fill="#F7E8E4" cx="{n(x - r*.3)}" cy="{n(cy - r*.3)}" r="{n(r*.2)}"/>')
            x += rr.uniform(r * .9, r * 1.5)
            continue
        out.append(f'<rect class="f1" x="{n(x-4)}" y="{n(cy)}" width="8" height="{n(ht)}"/>')
        out.append(f'<circle class="f1" cx="{n(x)}" cy="{n(cy)}" r="{n(r*.85)}"/>')
        for _ in range(3):
            out.append(f'<circle class="f1" cx="{n(x + rr.uniform(-r*.6, r*.6))}" cy="{n(cy + rr.uniform(-r*.2, r*.5))}" r="{n(r*rr.uniform(.65, .95))}"/>')
        for _ in range(3):
            out.append(f'<circle class="f2" cx="{n(x + rr.uniform(-r*.45, r*.1))}" cy="{n(cy + rr.uniform(-r*.3, r*.1))}" r="{n(r*rr.uniform(.3, .48))}"/>')
        out.append(f'<circle class="f3" cx="{n(x - r*.28)}" cy="{n(cy - r*.3)}" r="{n(r*.2)}"/>')
        x += rr.uniform(r * .9, r * 1.5)
    out.append(f'<rect class="f1" x="-40" y="{h-80}" width="{w+80}" height="86"/>')
    hz = f"hz{seed}"
    hz_svg = (f'<linearGradient id="{hz}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--sky2)" stop-opacity="0"/>'
            f'<stop offset="1" style="stop-color:var(--sky2)" stop-opacity=".45"/></linearGradient><rect x="-40" y="{h-170}" width="{w+80}" height="176" fill="url(#{hz})"/>')
    if not haze:
        haze_svg = ""
    else:
        haze_svg = hz_svg
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><g filter="url(#paint)">{"".join(out)}</g>{haze_svg}</svg>'


TULIPS = {
    "red": ("#B92F2A", "#EE6450", "#F59A84"),
    "yellow": ("#C98E1E", "#F2C14E", "#FAE29A"),
    "pink": ("#B44A72", "#E2769B", "#F7B9CC"),
    "purple": ("#553F8E", "#8467C0", "#B7A4E2"),
    "white": ("#CFC3A8", "#F6F0E2", "#FFFFFF"),
    "orange": ("#BC5E22", "#EC8C3A", "#F8BE80"),
}


def cub(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])


def tulip_river(near0, near1, far0, far1, fy, col, side, ny=548):
    """A Keukenhof style band of tulips sweeping from the foreground to the plaza."""
    c3, c1, c2 = TULIPS[col]
    bend = -170 if side < 0 else 170

    def edge(nx, fx):
        return ((nx, ny), (nx + (fx - nx) * .12, 430), (fx + bend, fy + 92), (fx, fy))

    A, B = edge(near0, far0), edge(near1, far1)
    d = (f"M{n(A[0][0])},{n(A[0][1])}C{n(A[1][0])},{n(A[1][1])} {n(A[2][0])},{n(A[2][1])} {n(A[3][0])},{n(A[3][1])}"
         f"L{n(B[3][0])},{n(B[3][1])}C{n(B[2][0])},{n(B[2][1])} {n(B[1][0])},{n(B[1][1])} {n(B[0][0])},{n(B[0][1])}Z")
    out = [f'<path fill="{c3}" d="{d}"/>']
    samples = [(t / 300, cub(*A, t / 300), cub(*B, t / 300)) for t in range(301)]
    level, k = ny - 4, 0
    for t, pa, pb in samples:
        y = (pa[1] + pb[1]) / 2
        if y > level:
            continue
        persp = max(0.0, min(1.0, (y - 20) / 520))
        width = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        bw = 9 + 15 * persp
        nb = max(2, int(width / bw))
        sx, sy = (pb[0] - pa[0]) / nb, (pb[1] - pa[1]) / nb
        amp = 1.6 + 5.5 * persp
        row = f"M{n(pa[0])},{n(pa[1])}" + "".join(f"q{n(sx/2)},{n(sy/2 - amp)} {n(sx)},{n(sy)}" for _ in range(nb))
        out.append(f'<path fill="none" stroke="{c1 if k % 2 else c2}" stroke-width="{n(1.6 + 5.4*persp)}" stroke-linecap="round" d="{row}"/>')
        level = y - (3.6 + 13 * persp)
        k += 1
    return "".join(out)


def blossom(x, base, size, pal):
    rr = random.Random(int(x * 7 + base))
    c1, c2, c3 = pal
    top = base - size
    s = [f'<path class="s-bark2" stroke-width="{n(size*.09)}" d="M{n(x)},{n(base)}C{n(x-size*.05)},{n(base-size*.4)} {n(x+size*.08)},{n(base-size*.6)} {n(x)},{n(top+size*.2)}"/>'
         f'<path class="s-bark2" stroke-width="{n(size*.04)}" d="M{n(x)},{n(base-size*.5)}Q{n(x-size*.3)},{n(base-size*.62)} {n(x-size*.36)},{n(base-size*.8)}M{n(x+size*.02)},{n(base-size*.58)}Q{n(x+size*.3)},{n(base-size*.66)} {n(x+size*.34)},{n(base-size*.86)}"/>']
    for _ in range(10):
        s.append(f'<circle fill="{c1}" cx="{n(x + rr.uniform(-size*.42, size*.42))}" cy="{n(top + size*.12 + rr.uniform(-size*.16, size*.2))}" r="{n(size*rr.uniform(.18, .26))}"/>')
    for _ in range(7):
        s.append(f'<circle fill="{c2}" cx="{n(x + rr.uniform(-size*.38, size*.2))}" cy="{n(top + size*.06 + rr.uniform(-size*.14, size*.1))}" r="{n(size*rr.uniform(.1, .16))}"/>')
    for _ in range(14):
        s.append(f'<circle fill="{c3}" cx="{n(x + rr.uniform(-size*.42, size*.36))}" cy="{n(top + rr.uniform(-size*.1, size*.3))}" r="{n(size*rr.uniform(.02, .04))}"/>')
    return "".join(s)


def bandstand(x, base, sc):
    cols = "".join(f'<rect class="trim" x="{c-2.4}" y="-50" width="4.8" height="50"/>' for c in (-36, -22, -7, 7, 22, 36))
    return (f'<g transform="translate({x} {base}) scale({sc})">'
            '<ellipse cx="0" cy="4" rx="58" ry="10" fill="#1b2a1a" opacity=".2"/>'
            '<path class="stone" d="M-50,0H50L46,8H-46Z"/><rect class="stone2" x="-50" y="-4" width="100" height="5"/>'
            f'{cols}<path class="s-trim" stroke-width="1.6" d="M-40,-16H40M-40,-12H40"/>'
            '<path class="roof" d="M-54,-48Q-30,-60 -16,-80Q-6,-92 0,-104Q6,-92 16,-80Q30,-60 54,-48Z"/>'
            '<path class="roof2" d="M0,-104Q6,-92 16,-80Q30,-60 54,-48H20Q16,-74 0,-104Z"/>'
            '<rect class="trim" x="-56" y="-50" width="112" height="5"/><circle class="trim" cx="0" cy="-108" r="4"/></g>')


def cone(x, base, sc):
    return (f'<ellipse cx="{n(x)}" cy="{n(base)}" rx="{n(18*sc)}" ry="{n(4*sc)}" fill="#1b2a1a" opacity=".22"/>'
            f'<path class="tc" d="M{n(x-9*sc)},{n(base-12*sc)}H{n(x+9*sc)}L{n(x+7*sc)},{n(base)}H{n(x-7*sc)}Z"/>'
            f'<path class="l2" d="M{n(x)},{n(base-62*sc)}C{n(x+14*sc)},{n(base-40*sc)} {n(x+18*sc)},{n(base-20*sc)} {n(x+13*sc)},{n(base-12*sc)}H{n(x-13*sc)}C{n(x-18*sc)},{n(base-20*sc)} {n(x-14*sc)},{n(base-40*sc)} {n(x)},{n(base-62*sc)}Z"/>'
            f'<path class="l3" d="M{n(x)},{n(base-58*sc)}C{n(x-8*sc)},{n(base-40*sc)} {n(x-11*sc)},{n(base-24*sc)} {n(x-9*sc)},{n(base-15*sc)}H{n(x-2*sc)}C{n(x-3*sc)},{n(base-30*sc)} {n(x-1*sc)},{n(base-46*sc)} {n(x)},{n(base-58*sc)}Z"/>')


def fountain():
    return ('<g transform="translate(800 150) scale(1.4)">'
            '<ellipse cx="0" cy="2" rx="98" ry="20" fill="#1b2a1a" opacity=".18"/>'
            '<ellipse class="stone2" cx="0" cy="0" rx="92" ry="18"/><ellipse class="stone" cx="0" cy="-4" rx="92" ry="17"/>'
            '<ellipse class="water" cx="0" cy="-4" rx="82" ry="12"/><ellipse class="water2" cx="-26" cy="-6" rx="30" ry="3.6"/>'
            '<path class="stone" d="M-8,-6C-6,-20 -10,-30 -12,-40H12C10,-30 6,-20 8,-6Z"/><path class="stone2" d="M3,-6C5,-20 8,-30 10,-40H12C10,-30 6,-20 8,-6Z"/>'
            '<ellipse class="stone" cx="0" cy="-42" rx="38" ry="8"/><ellipse class="water" cx="0" cy="-43" rx="32" ry="5"/>'
            '<path class="stone" d="M-5,-44C-4,-52 -6,-58 -7,-64H7C6,-58 4,-52 5,-44Z"/>'
            '<ellipse class="stone" cx="0" cy="-65" rx="16" ry="4"/><circle class="stone" cx="0" cy="-72" r="4"/>'
            '<g class="jets"><path d="M0,-76Q-14,-96 -26,-46M0,-76Q14,-96 26,-46M0,-76Q-4,-98 -10,-62M0,-76Q4,-98 10,-62"/>'
            '<path d="M-30,-42Q-56,-50 -62,-10M30,-42Q56,-50 62,-10M-20,-42Q-40,-46 -46,-12M20,-42Q40,-46 46,-12"/></g>'
            '<g class="ripple"><ellipse cx="-50" cy="-6" rx="10" ry="2"/><ellipse cx="54" cy="-8" rx="9" ry="2"/></g></g>')


def park_svg(seed, w=1600, h=520, cls="lawn"):
    rr = random.Random(seed)
    top = "M-20,40C260,20 560,34 820,26C1080,18 1340,32 1620,22L1620,560L-20,560Z"
    s = [f'<path class="g1" d="{top}"/>']
    s.append('<linearGradient id="lawnhz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--sky2)" stop-opacity=".38"/><stop offset="1" style="stop-color:var(--sky2)" stop-opacity="0"/></linearGradient>'
             '<rect x="-20" y="18" width="1640" height="120" fill="url(#lawnhz)"/>')
    # clipped hedge closing the garden at the back
    s.append('<path class="l2" d="M-20,64C200,56 500,62 690,60V78C500,80 200,74 -20,80Z"/><path class="l2" d="M910,60C1100,62 1400,56 1620,62V80C1400,74 1100,80 910,78Z"/>'
             '<path class="l3" d="M-20,64C200,56 500,62 690,60V66C500,68 200,62 -20,70Z" opacity=".8"/><path class="l3" d="M910,60C1100,62 1400,56 1620,62V68C1400,64 1100,68 910,66Z" opacity=".8"/>')
    # blossom trees in the distance, a bandstand on the right
    pink, pale = ("#E596AE", "#F4BED0", "#FFF2F5"), ("#F0D4DC", "#FFF4F6", "#E596AE")
    for (x, b, sz, pal) in [(300, 82, 96, pink), (470, 72, 80, pale), (1110, 72, 84, pink), (1330, 84, 100, pale), (90, 230, 190, pink), (1520, 240, 200, pink)]:
        s.append(blossom(x, b, sz, pal))
    s.append(bandstand(1222, 92, .95))
    # tulip rivers
    left = [(-380, -220, 250, 296, 118, "red"), (-170, -10, 316, 364, 130, "yellow"), (40, 200, 384, 436, 142, "pink"),
            (250, 400, 456, 508, 154, "purple"), (450, 590, 528, 590, 166, "white")]
    right_cols = ["orange", "pink", "yellow", "red", "purple"]
    for k, (a0, a1, f0, f1, fy, col) in enumerate(left):
        s.append(tulip_river(a0, a1, f0, f1, fy, col, -1))
        s.append(tulip_river(1600 - a0, 1600 - a1, 1600 - f0, 1600 - f1, fy, right_cols[k], 1))
    # main path and the fountain plaza
    s.append('<path class="gv" d="M640,560C690,420 760,260 772,178L828,178C840,260 910,420 960,560Z"/>'
             '<path class="s-l2" stroke-width="5" d="M640,556C690,420 760,260 772,180M960,556C910,420 840,260 828,180"/>')
    s.append('<ellipse class="gv" cx="800" cy="152" rx="214" ry="44"/><ellipse class="gv2" cx="800" cy="150" rx="214" ry="44" opacity=".25"/>')
    ring = []
    for _ in range(170):
        a = rr.uniform(0, 2 * math.pi)
        rad_ = rr.uniform(.72, .96)
        x, y = 800 + math.cos(a) * 176 * rad_, 152 + math.sin(a) * 36 * rad_
        c = rr.choice(["#E2769B", "#F7B9CC", "#EE6450", "#F2C14E", "#FFFFFF", "#B7A4E2"])
        ring.append(f'<ellipse fill="{c}" cx="{n(x)}" cy="{n(y)}" rx="{n(2.4 + (y-110)*.04)}" ry="{n(1.8 + (y-110)*.03)}"/>')
    s.append('<ellipse class="l2" cx="800" cy="152" rx="182" ry="38"/>' + "".join(ring) + '<ellipse class="gv" cx="800" cy="152" rx="124" ry="25"/>')
    s.append(fountain())
    # topiary cones along the path
    for (y, sc) in [(250, .9), (340, 1.15), (460, 1.45)]:
        t = (y - 178) / (560 - 178)
        lx = 772 - (772 - 640) * t ** 1.4 - 34 * sc
        rx_ = 828 + (960 - 828) * t ** 1.4 + 34 * sc
        s.append(cone(lx, y, sc) + cone(rx_, y, sc))
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMin slice" aria-hidden="true">'
            f'<g filter="url(#paint)">{"".join(s)}</g></svg>')


# ---------------------------------------------------------------- hero pieces
def sky_svg():
    day = (f'<circle class="sun" cx="1390" cy="250" r="150" opacity=".22"/><circle class="sun" cx="1390" cy="250" r="96"/>'
           f'<circle fill="#fff" cx="1366" cy="226" r="52" opacity=".25"/>'
           f'{use("cl1", 240, 210, 0, 1.3)}{use("cl2", 560, 120, 0, 1.1)}{use("cl1", 980, 300, 0, .9)}{use("cl2", 1370, 360, 0, 1.2)}{use("cl2", 80, 420, 0, .8)}')
    return f'<svg class="sky" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g filter="url(#paint)">{day}</g></svg>'


def window(x, y, w=28, h=38, shutters=True):
    s = ""
    if shutters:
        s += f'<rect class="roof" x="{x-12}" y="{y-1}" width="9" height="{h+2}"/><rect class="roof" x="{x+w+3}" y="{y-1}" width="9" height="{h+2}"/>'
    s += (f'<rect class="trim" x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}"/>'
          f'<rect class="glass" x="{x}" y="{y}" width="{w}" height="{h}"/>'
          f'<path class="s-trim" stroke-width="2" d="M{x+w/2},{y}V{y+h}M{x},{n(y+h/3)}H{x+w}M{x},{n(y+2*h/3)}H{x+w}"/>'
          f'<path stroke="#fff" stroke-opacity=".28" stroke-width="5" d="M{x+4},{y+h-6}L{x+w-6},{y+6}"/>'
          f'<rect class="trim" x="{x-6}" y="{y+h+2}" width="{w+12}" height="4"/>')
    return s


def house_svg():
    s = ['<svg class="house" viewBox="0 0 640 440" aria-hidden="true"><g filter="url(#paint)">']
    s.append('<ellipse cx="320" cy="384" rx="300" ry="20" fill="#1b2a1a" opacity=".22"/>')
    # chimneys
    s.append('<rect class="brick" x="118" y="104" width="22" height="44"/><rect class="trim" x="114" y="100" width="30" height="7"/>'
             '<rect class="brick" x="500" y="104" width="22" height="44"/><rect class="trim" x="496" y="100" width="30" height="7"/>')
    # wings
    for x0 in (86, 420):
        s.append(f'<rect class="brick" x="{x0}" y="178" width="134" height="182"/><rect fill="url(#bricks)" x="{x0}" y="178" width="134" height="182"/>')
    s.append('<polygon class="roof" points="72,184 104,136 222,136 222,184"/><polygon class="roof" points="418,184 418,136 536,136 568,184"/>')
    s.append('<polygon class="roof2" points="72,184 104,136 120,136 92,184"/>')
    s.append('<rect class="trim" x="78" y="180" width="146" height="8"/><rect class="trim" x="416" y="180" width="146" height="8"/>')
    # centre block
    s.append('<rect class="brick" x="214" y="118" width="212" height="242"/><rect fill="url(#bricks)" x="214" y="118" width="212" height="242"/>')
    s.append('<polygon class="roof" points="202,126 244,62 396,62 438,126"/><polygon class="roof2" points="202,126 244,62 262,62 224,126"/>')
    s.append('<polygon class="trim" points="242,126 320,78 398,126"/><polygon class="roof2" points="258,121 320,90 382,121"/>')
    s.append('<path class="trim" d="M302,121a18,18 0 0 1 36,0Z"/><path class="glass" d="M306,121a14,14 0 0 1 28,0Z"/>')
    s.append('<rect class="trim" x="206" y="122" width="228" height="9"/>')
    s.append('<rect fill="#000" opacity=".12" x="214" y="131" width="212" height="7"/><rect fill="#000" opacity=".12" x="86" y="188" width="134" height="6"/><rect fill="#000" opacity=".12" x="420" y="188" width="134" height="6"/>')
    # windows
    for x in (236, 306, 376):
        s.append(window(x - 0, 150))
    for x in (236, 376):
        s.append(window(x, 236))
    for x in (112, 168, 446, 502):
        s.append(window(x, 206, 26, 34))
        s.append(window(x, 280, 26, 34))
    # door and portico
    s.append('<rect class="trim" x="286" y="270" width="68" height="84"/>'
             '<rect class="roof" x="302" y="288" width="36" height="66"/>'
             '<path class="s-roof2" d="M320,290V352" stroke-width="2"/>'
             '<path class="glass" d="M304,286a16,14 0 0 1 32,0Z"/>'
             '<rect class="trim" x="288" y="272" width="7" height="82"/><rect class="trim" x="345" y="272" width="7" height="82"/>'
             '<polygon class="trim" points="280,274 320,248 360,274"/><polygon class="roof2" points="292,270 320,254 348,270"/>')
    s.append('<rect class="stone" x="86" y="352" width="468" height="10"/>'
             '<rect class="stone" x="290" y="354" width="60" height="8"/><rect class="stone2" x="282" y="362" width="76" height="8"/><rect class="stone" x="274" y="370" width="92" height="8"/>')
    # lanterns
    for x in (276, 364):
        s.append(f'<rect class="roof" x="{x-4}" y="292" width="8" height="12"/><circle class="glass" cx="{x}" cy="300" r="3"/>')
    # shade on right
    s.append('<rect fill="#000" opacity=".09" x="420" y="188" width="134" height="164"/><rect fill="#000" opacity=".06" x="360" y="138" width="66" height="214"/>')
    # trees flanking door
    for tx in (252, 388):
        s.append(f'<rect class="bark" x="{tx-4}" y="306" width="9" height="66"/>'
                 f'<circle class="l1" cx="{tx}" cy="300" r="38"/><circle class="l2" cx="{tx-18}" cy="306" r="26"/><circle class="l2" cx="{tx+18}" cy="304" r="26"/>'
                 f'<circle class="l2" cx="{tx}" cy="278" r="26"/><circle class="l3" cx="{tx-10}" cy="282" r="16"/><circle class="l3" cx="{tx+14}" cy="296" r="13"/>'
                 f'<circle class="l4" cx="{tx-14}" cy="276" r="7"/>')
    # bushes along the base
    rr = random.Random(9)
    for x in list(range(96, 236, 26)) + list(range(410, 560, 26)):
        r = rr.uniform(14, 20)
        s.append(f'<ellipse class="l2" cx="{x}" cy="{n(366 - r*.3)}" rx="{n(r*1.2)}" ry="{n(r)}"/><ellipse class="l3" cx="{x-4}" cy="{n(360 - r*.5)}" rx="{n(r*.7)}" ry="{n(r*.45)}"/>')
        if rr.random() < .5:
            s.append(use(rr.choice(["roP", "roW"]), x + rr.uniform(-6, 6), 352 + rr.uniform(-6, 6), 0, .34))
    s.append("</g></svg>")
    return "".join(s)


def robin_body(sleep_cls=True):
    return (
        '<path class="rb2" d="M262,214L338,148L352,164L276,238Z"/>'
        '<path class="s-rb2" stroke-width="2" d="M284,208L338,160M292,220L344,168" opacity=".6"/>'
        '<path class="rb1" d="M172,78C120,76 96,112 98,148C86,186 94,240 138,268C176,292 248,282 274,238C296,200 286,150 254,120C236,96 208,78 172,78Z"/>'
        '<path class="rred" d="M106,116C90,150 92,206 124,246C150,270 194,262 204,232C212,198 194,160 180,140C166,120 136,102 106,116Z"/>'
        '<path class="s-rb2" stroke="var(--rgrey)" style="stroke:var(--rgrey)" stroke-width="7" d="M112,110C138,98 168,112 184,140C198,166 210,196 206,232"/>'
        '<path class="w3" d="M128,252C162,282 232,276 258,240C228,258 176,262 128,252Z"/>'
        '<path class="rb2" d="M196,140C240,128 280,166 282,214C262,226 226,220 204,198C190,180 186,156 196,140Z"/>'
        '<path class="s-rb2" style="stroke:var(--rb3)" stroke-width="2.4" d="M214,170Q240,182 262,212M206,188Q228,200 248,216"/>'
        '<path fill="none" style="stroke:var(--rb3)" stroke-width="6" stroke-linecap="round" opacity=".7" d="M150,86C176,82 210,92 232,108"/>'
        '<path fill="#fff" opacity=".22" d="M120,150C112,180 118,212 136,236C126,206 124,178 132,150Z"/>'
        '<path fill="#2A1E17" d="M108,122L78,129L108,137Z"/><path stroke="#5a4636" stroke-width="1.2" d="M80,129L104,130"/>'
        '<circle fill="#1B1410" cx="130" cy="124" r="8"/><circle fill="#fff" cx="127" cy="121" r="2.6"/>'
        '<path stroke="#4A3527" stroke-width="4" stroke-linecap="round" fill="none" d="M170,276L166,322M194,276L196,322M154,324L180,322M184,324L208,322"/>'
    )


def robin_svg():
    rr = random.Random(21)
    vine = ['<path class="s-l2" stroke-width="4" d="M150,560C110,520 230,500 200,450C170,400 110,420 140,370C160,340 220,350 230,322"/>']
    for (x, y) in [(150, 540), (186, 500), (204, 456), (170, 412), (130, 392), (150, 360), (200, 344)]:
        vine.append(clump(rr, x, y, 4, 40, ("lfB", "lfC", "lfA"), (.35, .6)))
    vine.append(use("roP", 124, 470, 20, 1.15) + use("roP", 222, 404, 60, 1.0) + use("roW", 168, 532, 10, 1.05) + use("roP", 116, 380, 40, .8))
    return ('<svg class="robin" viewBox="0 0 380 560" aria-hidden="true"><g filter="url(#paint)">'
            '<ellipse cx="180" cy="556" rx="90" ry="10" fill="#1b2a1a" opacity=".25"/>'
            '<path class="wood" d="M124,328L180,302L236,328L236,560L124,560Z"/><rect class="wood2" x="204" y="316" width="32" height="244" opacity=".6"/>'
            '<path class="s-wood2" stroke-width="2" d="M146,340V550M168,330V556M190,336V520" opacity=".5"/>'
            '<path class="wood3" d="M124,328L180,302L188,306L132,332Z"/>'
            + "".join(vine) + robin_body() + '</g></svg>')


def wisteria_svg(seed, cls):
    rr = random.Random(seed)
    s = [f'<svg class="{cls}" viewBox="0 0 700 560" aria-hidden="true"><g filter="url(#paint)">']
    branches = [
        ("M-30,26C120,14 220,64 330,40C440,18 520,58 700,22", 20),
        ("M190,52C228,110 206,176 252,226", 10),
        ("M410,36C452,90 436,146 472,196", 9),
        ("M-20,120C60,110 110,140 160,130", 9),
        ("M560,40C590,70 600,110 640,130", 7),
    ]
    for d, w in branches:
        s.append(f'<path class="s-bark2" stroke-width="{w+3}" d="{d}"/><path class="s-bark" stroke-width="{w}" d="{d}"/>'
                 f'<path fill="none" stroke="#fff" stroke-opacity=".14" stroke-width="{max(2, w//4)}" stroke-linecap="round" d="{d}" transform="translate(-2 -3)"/>')
    # racemes
    spots = [(20, 40), (70, 34), (120, 30), (168, 40), (222, 140), (246, 222), (270, 60), (330, 44), (382, 40),
             (432, 110), (468, 190), (500, 44), (560, 44), (604, 100), (640, 128), (40, 128), (110, 134), (150, 130), (650, 30)]
    for (x, y) in spots:
        s.append(use(rr.choice(["rc1", "rc1", "rc2", "rc3"]), x, y, rr.uniform(-8, 8), rr.uniform(1, 1.6)))
        s.append(use(rr.choice(["rc2", "rc3"]), x + rr.uniform(10, 22), y + 4, rr.uniform(-8, 8), rr.uniform(.8, 1.2)))
    # leaves
    for (x, y) in spots + [(300, 50), (520, 50), (90, 30), (420, 70), (230, 180), (450, 150)]:
        for _ in range(3):
            s.append(use("pin", x + rr.uniform(-14, 14), y + rr.uniform(-10, 6), rr.uniform(-40, 220), rr.uniform(.8, 1.2)))
    # a few racemes in front of leaves
    for (x, y) in rr.sample(spots, 7):
        s.append(use(rr.choice(["rc2", "rc3"]), x + 12, y + 6, rr.uniform(-6, 6), rr.uniform(.8, 1.1)))
    s.append("</g></svg>")
    return "".join(s)


def curtain_svg(seed, cls):
    rr = random.Random(seed)
    s = [f'<svg class="{cls}" viewBox="0 0 900 1000" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">']
    edge = []
    for k in range(0, 21):
        y = k * 50
        edge.append(f"{n(780 + rr.uniform(-30, 30))},{y}")
    s.append(f'<polygon class="l1" points="0,0 {" ".join(edge)} 0,1000"/>')
    for y in range(-40, 1040, 46):
        for x in range(-40, 800, 66):
            s.append(use(rr.choice(["lfA", "lfE", "lfB", "lfA"]), x + rr.uniform(-20, 20), y + rr.uniform(-18, 18), rr.uniform(0, 360), rr.uniform(.8, 1.3)))
    for y in range(-30, 1040, 34):
        s.append(use(rr.choice(["lfA", "lfB", "lfC"]), 770 + rr.uniform(-20, 20), y, rr.uniform(-50, 50), rr.uniform(.9, 1.4)))
    for _ in range(26):
        s.append(use(rr.choice(["roP", "roP", "roW", "roA"]), rr.uniform(40, 820), rr.uniform(0, 1000), rr.uniform(0, 90), rr.uniform(1, 1.7)))
    for _ in range(8):
        s.append(use(rr.choice(["rc1", "rc2"]), rr.uniform(60, 760), rr.uniform(-20, 900), rr.uniform(-6, 6), rr.uniform(1, 1.3)))
    s.append("</svg>")
    return "".join(s)


def fringe_svg(seed, flowers=True):
    rr = random.Random(seed)
    s = ['<svg class="fringe" viewBox="0 0 1600 150" preserveAspectRatio="xMidYMin slice" aria-hidden="true"><g filter="url(#paint)">'
         '<rect class="l1" x="-40" y="-10" width="1680" height="34"/>']
    x = -40
    while x < 1640:
        for _ in range(rr.randint(2, 4)):
            s.append(use(rr.choice(["lfA", "lfB", "lfE", "lfC"]), x + rr.uniform(-16, 16), rr.uniform(8, 22), rr.uniform(55, 125), rr.uniform(.5, 1.05)))
        if flowers and rr.random() < .35:
            s.append(use(rr.choice(["roP", "roW", "roA"]), x, rr.uniform(26, 50), rr.uniform(0, 80), rr.uniform(.7, 1)))
        if flowers and rr.random() < .12:
            s.append(use("rc2", x + 10, 14, 0, rr.uniform(.6, .9)))
        x += rr.uniform(28, 48)
    s.append("</g></svg>")
    return "".join(s)


def garland_svg(seed):
    rr = random.Random(seed)
    s = ['<svg class="garland" viewBox="0 0 1600 190" preserveAspectRatio="xMidYMin slice" aria-hidden="true">']
    sw = 400
    d = "M-20,0"
    pts = []
    for k in range(-1, 5):
        x0 = k * sw
        d += f" L{x0},0 Q{x0 + sw/2},170 {x0 + sw},0"
        for t in frange(0, 1, .04):
            px, py = qb((x0, 0), (x0 + sw / 2, 170), (x0 + sw, 0), t)
            pts.append((px, py))
    s.append(f'<path class="paper" d="M-20,-10H1620V0 {d[6:]} L1620,0Z"/>')
    s.append('<path class="paper" d="M-20,-10H1620V8H-20Z"/>')
    g = ['<g filter="url(#paint)">']
    for (px, py) in pts:
        if -40 < px < 1640:
            for _ in range(2):
                g.append(use(rr.choice(["lfA", "lfB", "lfC"]), px + rr.uniform(-10, 10), py + rr.uniform(-6, 6), rr.uniform(0, 360), rr.uniform(.35, .6)))
    for (px, py) in pts[::3]:
        if -40 < px < 1640:
            g.append(use(rr.choice(["roP", "roP", "roW", "roA"]), px + rr.uniform(-6, 6), py + rr.uniform(-4, 6), rr.uniform(0, 90), rr.uniform(.7, 1.05)))
    for k in range(0, 5):
        x = k * sw
        g.append(f'<circle class="bark" cx="{x}" cy="4" r="7"/>')
    g.append("</g>")
    s.append("".join(g) + "</svg>")
    return "".join(s)


# ---------------------------------------------------------------- seed packet vignettes
def deckle_path(w=300, h=210, seed=1, amp=3.2):
    rr = random.Random(seed)
    pts = []
    for x in frange(0, w, 15):
        pts.append((x, rr.uniform(0, amp * 1.6)))
    for y in frange(15, h, 15):
        pts.append((w - rr.uniform(0, amp * 1.6), y))
    for x in frange(w - 15, 0, 15):
        pass
    xs = list(frange(0, w - 15, 15))[::-1]
    for x in xs:
        pts.append((x, h - rr.uniform(0, amp * 1.6)))
    for y in list(frange(15, h - 15, 15))[::-1]:
        pts.append((rr.uniform(0, amp * 1.6), y))
    return "M" + " ".join(f"{n(x)},{n(y)}" for x, y in pts) + "Z"


def vg_wrap(i, bg1, bg2, body):
    return (f'<svg class="vg" viewBox="0 0 300 210" aria-hidden="true"><defs><linearGradient id="vb{i}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient>'
            f'<clipPath id="dk{i}"><path d="{deckle_path(seed=i+3)}"/></clipPath></defs>'
            f'<g clip-path="url(#dk{i})"><g filter="url(#paint)"><rect width="300" height="210" fill="url(#vb{i})"/>{body}</g></g></svg>')


def vg_vessel():
    rr = random.Random(31)
    b = ['<circle cx="214" cy="76" r="40" fill="#F7C67C" opacity=".85"/><circle cx="214" cy="76" r="62" fill="#F7C67C" opacity=".25"/>',
         '<path d="M-10,160C60,138 120,150 170,142C220,134 260,146 310,138V220H-10Z" fill="#C9A978" opacity=".55"/>',
         '<path d="M-10,176C80,164 180,172 310,162V220H-10Z" fill="#9DB27A"/>',
         '<ellipse cx="150" cy="190" rx="62" ry="9" fill="#3a2a1c" opacity=".25"/>']
    for (x, a) in [(138, -22), (150, -4), (164, 18)]:
        top = (150 + math.sin(rad(a)) * 70, 96 - math.cos(rad(a)) * 70)
        b.append(f'<path class="s-l2" stroke-width="2.4" d="M150,96Q{n((150+top[0])/2 + a*.3)},{n((96+top[1])/2)} {n(top[0])},{n(top[1])}"/>')
        for t in (.35, .6):
            px, py = 150 + (top[0] - 150) * t, 96 + (top[1] - 96) * t
            b.append(use("lfS", px, py, a - 120 + rr.uniform(-10, 10), .55) + use("lfS", px, py, a - 60 + rr.uniform(-10, 10), .55))
        tx, ty = top
        petals = "".join(f'<path class="w3" d="M0,0C-4,-8 -2,-18 0,-22C2,-18 4,-8 0,0Z" transform="translate({n(tx)} {n(ty)}) rotate({ang + a})"/>' for ang in range(0, 360, 60))
        b.append(petals + f'<circle class="bt" cx="{n(tx)}" cy="{n(ty)}" r="3.2"/>')
    b.append('<path fill="#B4633C" d="M150,88C132,88 130,98 134,104C110,116 102,150 114,176C122,194 178,194 186,176C198,150 190,116 166,104C170,98 168,88 150,88Z"/>'
             '<path fill="#8D4728" d="M166,104C190,116 198,150 186,176C182,186 168,191 152,191C170,180 178,150 168,120C164,112 160,108 156,104Z"/>'
             '<path fill="none" stroke="#F3D7AE" stroke-width="2.6" d="M118,138C140,146 162,146 184,138"/>'
             '<path fill="none" stroke="#F3D7AE" stroke-width="1.6" d="M116,148C140,156 162,156 186,148"/>'
             '<path fill="none" stroke="#DB8E5E" stroke-width="5" stroke-linecap="round" d="M122,130C116,148 118,166 126,178"/>'
             '<rect x="136" y="84" width="28" height="7" rx="3" fill="#C97A4D"/>'
             '<path fill="none" stroke="#8D4728" stroke-width="5" stroke-linecap="round" d="M136,104C120,98 116,116 126,122M164,104C180,98 184,116 174,122"/>')
    b.append(use("lfC", 20, 206, -60, .6) + use("lfB", 10, 210, -30, .7) + use("lfC", 288, 208, -120, .6) + use("lfB", 296, 210, -150, .7))
    return vg_wrap(1, "#F7D7AE", "#F4E5C6", "".join(b))


def vg_originals():
    rr = random.Random(32)
    b = ['<circle cx="70" cy="60" r="26" fill="#FFF6D8" opacity=".8"/>',
         '<path d="M-10,168C80,156 200,162 310,150V220H-10Z" fill="#9CB67A"/>']
    stem = "M150,160C146,130 156,104 150,70C147,54 152,42 156,34"
    b.append(f'<path class="s-l2" stroke-width="4" d="{stem}"/>')
    for k, (x, y) in enumerate([(149, 140), (151, 120), (152, 100), (150, 82), (152, 64), (154, 48)]):
        side = 1 if k % 2 else -1
        b.append(use(rr.choice(["lfB", "lfC"]), x, y, -90 + side * 62, .42 - k * .03))
    b.append(use("dsW", 156, 32, 10, .9) + use("dsP", 128, 78, 30, .55) + f'<path class="s-l2" stroke-width="2" d="M150,96Q138,90 128,78"/>')
    b.append(use("dsB", 176, 92, 0, .5) + '<path class="s-l2" stroke-width="2" d="M151,110Q166,104 176,92"/>')
    # book
    b.append('<path fill="#1E4A57" d="M30,176Q92,154 150,170Q208,154 270,176L270,190Q208,170 150,186Q92,170 30,190Z"/>'
             '<path fill="#FBF3E2" d="M38,170Q94,148 150,164L150,178Q94,162 38,182Z"/><path fill="#EFE3C8" d="M262,170Q206,148 150,164L150,178Q206,162 262,182Z"/>'
             '<path fill="none" stroke="#C9B994" stroke-width="1.2" d="M52,170Q96,155 140,166M52,176Q96,161 140,172M160,166Q204,155 248,170M160,172Q204,161 248,176"/>')
    for _ in range(6):
        b.append(f'<ellipse class="r3" cx="{n(rr.uniform(40, 260))}" cy="{n(rr.uniform(20, 120))}" rx="3.4" ry="2" transform="rotate({rr.randint(0, 180)})" opacity=".8"/>')
    return vg_wrap(2, "#D3E2BB", "#F0F1DA", "".join(b))


def puzzle(x, y, a, col, s=1):
    d = "M0,0H18C16,-8 30,-8 28,0H46V18C54,16 54,30 46,28V46H28C30,54 16,54 18,46H0V28C8,30 8,16 0,18Z"
    return (f'<g transform="translate({x} {y}) rotate({a}) scale({s})"><path d="{d}" fill="#000" opacity=".18" transform="translate(3 4)"/>'
            f'<path d="{d}" fill="{col}"/><path d="M4,5H16" stroke="#fff" stroke-opacity=".45" stroke-width="3" stroke-linecap="round"/></g>')


def vg_poppop():
    rr = random.Random(33)
    b = [use("cl2", 60, 50, 0, .8), use("cl2", 220, 36, 0, .6),
         '<path d="M-10,118C80,104 200,112 310,100V220H-10Z" fill="#8DB35F"/>',
         '<path d="M-10,150C90,140 200,148 310,136V220H-10Z" fill="#7DA455"/>']
    b.append(puzzle(96, 128, -8, "#3E8B48", 1) + puzzle(146, 122, 6, "#EE9437", 1) + puzzle(104, 168, 4, "#F2C94C", .95) + puzzle(152, 166, -6, "#3F7CC8", .95))
    for (x, y, i) in [(40, 190, "tuR"), (58, 196, "tuP"), (246, 192, "tuR"), (262, 186, "tuP"), (278, 196, "tuR"), (24, 200, "tuP")]:
        b.append(use(i, x, y, rr.uniform(-8, 8), .9))
    # pinwheel
    b.append('<path stroke="#8E5D38" stroke-width="3.4" d="M236,160V86"/>')
    cols = ["#E8553E", "#F2C94C", "#3F7CC8", "#3E8B48"]
    for k, c in enumerate(cols):
        b.append(f'<path fill="{c}" d="M0,0L0,-26L18,-10Z" transform="translate(236 84) rotate({k*90})"/>')
    b.append('<circle cx="236" cy="84" r="3.4" fill="#FBF3E2"/>')
    return vg_wrap(3, "#BFDDEB", "#EAF4EE", "".join(b))


def vg_bll():
    rr = random.Random(34)
    b = ['<path d="M-10,150C90,140 200,146 310,136V220H-10Z" fill="#8DB35F"/>',
         '<path d="M96,206V104A54,54 0 0 1 204,104V206Z" fill="#FFF3D6"/>',
         '<path d="M120,206L142,120H158L180,206Z" fill="#D9C9A4"/>']
    for k in range(6):
        y = 124 + k * 14
        w = 8 + k * 6
        b.append(f'<ellipse cx="{n(150 + (k%2)*4 - 2)}" cy="{y}" rx="{n(w)}" ry="{n(2.4 + k*.8)}" fill="#BDAA84"/>')
    b.append('<path d="M128,150C140,132 160,132 172,150" fill="#A7C98C" opacity=".6"/>')
    arch = []
    for t in frange(0, 1, .025):
        ang = math.pi * (1 - t)
        arch.append((150 + math.cos(ang) * 66, 104 - math.sin(ang) * 66))
    for y in frange(110, 206, 9):
        arch.append((84, y))
        arch.append((216, y))
    for (x, y) in arch:
        b.append(use(rr.choice(["lfA", "lfB", "lfC"]), x + rr.uniform(-6, 6), y + rr.uniform(-6, 6), rr.uniform(0, 360), rr.uniform(.3, .46)))
    for (x, y) in arch[::4]:
        b.append(use(rr.choice(["roP", "roP", "roW"]), x + rr.uniform(-5, 5), y + rr.uniform(-5, 5), rr.uniform(0, 90), rr.uniform(.45, .65)))
    return vg_wrap(4, "#F5CAD0", "#FBE8E2", "".join(b))


def vg_w():
    rr = random.Random(35)
    b = ['<path d="M-10,178C90,170 200,176 310,166V220H-10Z" fill="#9CB67A"/>']
    lat = []
    for k in range(-6, 12):
        x = k * 30
        lat.append(f"M{x},210L{x+150},0M{x+150},210L{x},0")
    b.append(f'<g clip-path="none"><path d="{"".join(lat)}" stroke="#B58052" stroke-width="4" fill="none" opacity=".9"/></g>')
    b.append('<path d="M30,200C60,150 40,110 80,80C110,60 120,100 150,110C180,120 190,70 220,60C250,52 262,90 270,120" fill="none" stroke="#4E8646" stroke-width="3"/>')
    for t in frange(0, 1, .07):
        x = 30 + 240 * t
        y = 200 - 150 * math.sin(t * math.pi) + math.sin(t * 9) * 16
        b.append(use(rr.choice(["lfB", "lfC"]), x, y, rr.uniform(0, 360), .3))
        b.append(f'<path fill="none" stroke="#4E8646" stroke-width="1.4" d="M{n(x)},{n(y)}c6,-4 10,2 6,6c-3,3 -7,0 -4,-3"/>')
    wpts = [(54, 70), (96, 150), (150, 92), (204, 150), (246, 70), (75, 110), (123, 121), (177, 121), (225, 110)]
    cols = [("#E57FA8", "#F6B6CF"), ("#B8457E", "#E07FAA"), ("#FFF8EE", "#F3E3EE"), ("#9B88CF", "#C9BCEB")]
    for (x, y) in wpts:
        c1, c2 = rr.choice(cols)
        b.append(f'<g transform="translate({x} {y}) rotate({rr.randint(-30, 30)})"><path fill="{c1}" d="M0,0C-14,-4 -16,-20 -4,-22C4,-24 12,-14 6,-4Z"/>'
                 f'<path fill="{c2}" d="M0,0C10,-6 20,2 14,10C8,16 0,10 0,0Z"/><path fill="{c1}" d="M0,0C-6,6 -4,14 2,14C6,12 6,4 0,0Z"/></g>')
    return vg_wrap(5, "#DCD2F0", "#F3EEF8", "".join(b))


def vg_prompt():
    b = ['<path d="M200,-10L320,-10L320,120Z" fill="#FFF8E0" opacity=".55"/>',
         '<rect x="-10" y="170" width="320" height="50" fill="#B58052"/><rect x="-10" y="170" width="320" height="6" fill="#D49A68"/>',
         '<ellipse cx="150" cy="172" rx="66" ry="7" fill="#3a2a1c" opacity=".2"/>',
         '<path fill="#C26A3F" d="M124,140H176L170,172H130Z"/><rect x="120" y="134" width="60" height="10" rx="2" fill="#D98552"/>',
         '<path class="s-l2" stroke-width="3" d="M150,136C150,120 148,108 152,94"/>',
         use("lfC", 152, 104, -150, .45), use("lfB", 152, 98, -32, .5), use("lfC", 151, 120, -160, .3),
         '<path fill="#EAF6F4" opacity=".35" stroke="#fff" stroke-width="2.4" d="M96,172V108C96,70 120,48 150,48C180,48 204,70 204,108V172Z"/>',
         '<path fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="5" stroke-linecap="round" d="M110,150V110C110,86 124,68 140,62"/>',
         '<ellipse cx="150" cy="172" rx="56" ry="5" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="2"/>',
         '<circle cx="150" cy="44" r="7" fill="#D6EDE8" stroke="#fff" stroke-width="2"/>']
    for (x, y, s) in [(70, 70, .9), (232, 96, .7), (222, 50, .5), (84, 128, .5), (250, 140, .45)]:
        b.append(f'<path fill="#F2C14E" d="M0,-9Q1.3,-1.3 9,0Q1.3,1.3 0,9Q-1.3,1.3 -9,0Q-1.3,-1.3 0,-9Z" transform="translate({x} {y}) scale({s})"/>')
    return vg_wrap(6, "#CFE6DA", "#F2F4E5", "".join(b))


# ---------------------------------------------------------------- bookshop
def shop_svg():
    rr = random.Random(41)
    s = ['<svg class="shopart" viewBox="0 0 520 480" aria-hidden="true"><defs><clipPath id="shopclip"><path d="',
         deckle_path(520, 480, 77, 4), '"/></clipPath>'
         '<linearGradient id="winday" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFDCE6"/><stop offset="1" stop-color="#F2E8CC"/></linearGradient>'
         '</defs><g clip-path="url(#shopclip)"><g filter="url(#paint)">']
    s.append('<rect class="wall" width="520" height="480"/>')
    for x in range(0, 520, 40):
        s.append(f'<path style="stroke:var(--wall2)" stroke-width="2" d="M{x},0V330"/>')
    # window
    s.append('<rect class="trim" x="236" y="40" width="250" height="196"/>'
             '<rect x="246" y="50" width="230" height="176" fill="url(#winday)"/>'
             f'{use("cl2", 290, 92, 0, .7)}{use("cl2", 410, 74, 0, .55)}<circle class="sun" cx="440" cy="120" r="16"/>'
             '<path class="l2" d="M246,226V170C270,150 300,160 320,150C350,136 380,156 410,146C440,138 460,150 476,144V226Z"/>'
             '<path class="l3" d="M246,226V196C280,182 320,194 360,184C400,176 440,190 476,182V226Z"/>'
             '<path class="s-trim" stroke-width="7" d="M361,50V226M246,138H476"/>')
    # open sign
    s.append('<path stroke="#6A4228" stroke-width="2" fill="none" d="M300,50L318,92M342,50L324,92"/>'
             '<rect class="wood3" x="292" y="90" width="58" height="26" rx="3"/>'
             '<text x="321" y="108" text-anchor="middle" font-family="Fraunces,Georgia,serif" font-weight="800" font-size="13" fill="#FBF3E2" letter-spacing="1">OPEN</text>')
    # shelves with books
    cols = ["#1E4A57", "#A4442F", "#7F9C86", "#F2C14E", "#D9668A", "#8C79C9", "#F1E6CC", "#2D6440", "#C26A3F", "#5E4C9C"]
    for sy in (120, 210, 300):
        s.append(f'<rect class="wood2" x="20" y="{sy}" width="190" height="9"/><rect class="wood" x="20" y="{sy}" width="190" height="4"/>')
        x = 28
        while x < 196:
            if rr.random() < .14:
                s.append(f'<path class="tc" d="M{x},{sy}l3,-20h22l3,20Z"/>{use("lfC", x+14, sy-20, -60, .25)}{use("lfB", x+14, sy-20, -120, .25)}{use("lfC", x+14, sy-20, -95, .28)}')
                x += 32
                continue
            w = rr.randint(9, 16)
            h = rr.randint(48, 72)
            c = rr.choice(cols)
            lean = rr.random() < .1
            tr = f' transform="rotate(-12 {x} {sy})"' if lean else ""
            s.append(f'<rect x="{x}" y="{sy-h}" width="{w}" height="{h}" fill="{c}"{tr}/><rect x="{x+2}" y="{sy-h+8}" width="{w-4}" height="3" fill="#fff" opacity=".35"{tr}/>')
            x += w + (8 if lean else 1)
    # hanging basket
    s.append('<path stroke="#6A4228" stroke-width="1.6" fill="none" d="M110,0L84,46M110,0L136,46"/><path class="tc" d="M80,44H140L132,62H88Z"/>')
    for k in range(7):
        x = 84 + k * 9
        s.append(f'<path class="s-l2" stroke-width="2" d="M{x},58C{x-6},90 {x+8},110 {x-2},{130 + k*6}"/>')
        for t in range(3):
            s.append(use(rr.choice(["lfB", "lfC"]), x - 2 + rr.uniform(-4, 4), 72 + t * 22 + k * 2, rr.uniform(40, 140), .22))
    # lamp
    s.append('<path stroke="#3B2A1E" stroke-width="2" d="M200,0V48"/>'
             '<path fill="#2B3B35" d="M184,48H216L212,58H188Z"/><rect class="glass" x="190" y="58" width="20" height="22" rx="3"/>'
             '<path fill="#2B3B35" d="M186,80H214L208,88H192Z"/>')
    # bench
    s.append('<rect class="wood" x="0" y="372" width="520" height="16"/><rect class="wood3" x="0" y="372" width="520" height="5"/>'
             '<rect class="wood2" x="24" y="388" width="14" height="92"/><rect class="wood2" x="482" y="388" width="14" height="92"/>'
             '<rect class="wood2" x="0" y="388" width="520" height="92" opacity=".35"/>')
    for (x, w, h, c) in [(40, 70, 12, "#1E4A57"), (44, 64, 11, "#F2C14E"), (38, 72, 12, "#A4442F"), (46, 62, 10, "#7F9C86")]:
        pass
    y = 372
    for (dx, w, h, c) in [(0, 74, 12, "#A4442F"), (4, 66, 11, "#F2C14E"), (-2, 72, 12, "#1E4A57"), (6, 62, 10, "#D9668A")]:
        y -= h
        s.append(f'<rect x="{40+dx}" y="{y}" width="{w}" height="{h}" fill="{c}"/><rect x="{40+dx+w-8}" y="{y+2}" width="6" height="{h-4}" fill="#FBF3E2" opacity=".85"/>')
    # pots
    for (x, kind) in [(170, "ger"), (250, "fern"), (420, "ger2")]:
        s.append(f'<path class="tc" d="M{x-26},{332}H{x+26}L{x+20},{372}H{x-20}Z"/><rect class="tc2" x="{x-29}" y="326" width="58" height="10" rx="2"/>')
        if kind == "fern":
            for a in range(-160, -10, 16):
                s.append(use("lfC", x, 328, a, .55) + use("lfB", x, 328, a + 8, .45))
        else:
            for a in range(-170, -5, 22):
                s.append(use("lfD", x, 328, a, .45))
            for _ in range(4 if kind == "ger" else 3):
                fx, fy = x + rr.uniform(-28, 28), 290 + rr.uniform(-20, 14)
                col = "pp" if kind == "ger" else "r2"
                s.append(f'<path class="s-l2" stroke-width="2" d="M{x},{328}Q{n(fx)},{n(fy+30)} {n(fx)},{n(fy)}"/>')
                for _ in range(6):
                    s.append(f'<circle class="{col}" cx="{n(fx + rr.uniform(-8, 8))}" cy="{n(fy + rr.uniform(-7, 7))}" r="{n(rr.uniform(3.6, 5.4))}"/>')
    # watering can
    s.append('<g transform="translate(320 330)"><path class="roof" d="M0,0H56L52,42H4Z"/><path class="s-roof" stroke-width="7" d="M54,10L84,-14"/>'
             '<path class="roof" d="M80,-20L96,-22L92,-8Z"/><path class="s-roof" stroke-width="5" fill="none" d="M10,0C10,-22 46,-22 46,0"/>'
             '<path stroke="#fff" stroke-opacity=".25" stroke-width="4" d="M8,8V34"/></g>')
    # seed packets on bench
    s.append('<rect x="372" y="346" width="26" height="26" fill="#F3E8CC" transform="rotate(-8 372 346)"/><rect x="392" y="348" width="26" height="24" fill="#DCD2F0" transform="rotate(6 392 348)"/>')
    # floor boards
    s.append('<rect class="wood2" x="0" y="440" width="520" height="40" opacity=".5"/>')
    s.append("</g></g></svg>")
    return "".join(s)


# ---------------------------------------------------------------- the garden scene
def sunflower(x, base, h, k, delay):
    rr = random.Random(int(x))
    top = base - h
    s = [f'<g class="grow" style="--d:{delay}s"><path class="s-l2" stroke-width="5" d="M{x},{base}Q{x+8},{n(base-h/2)} {x},{n(top)}"/>']
    for t in (.3, .55, .75):
        y = base - h * t
        s.append(use("lfD", x, y, -20 - rr.uniform(0, 30), .55) + use("lfD", x, y + 10, -160 + rr.uniform(0, 30), .55))
    pet = "".join(f'<ellipse class="bt" cx="{n(x + math.cos(rad(a))*20)}" cy="{n(top + math.sin(rad(a))*20)}" rx="12" ry="5" transform="rotate({a} {n(x + math.cos(rad(a))*20)} {n(top + math.sin(rad(a))*20)})"/>' for a in range(0, 360, 24))
    pet2 = "".join(f'<ellipse fill="#E9A93A" cx="{n(x + math.cos(rad(a))*17)}" cy="{n(top + math.sin(rad(a))*17)}" rx="9" ry="3.6" transform="rotate({a} {n(x + math.cos(rad(a))*17)} {n(top + math.sin(rad(a))*17)})"/>' for a in range(12, 372, 24))
    s.append(f'<g class="bloom">{pet}{pet2}<circle fill="#5A3A1E" cx="{x}" cy="{n(top)}" r="15"/><circle fill="#7A5230" cx="{x-3}" cy="{n(top-3)}" r="8"/></g>')
    s.append(f'<g class="bud"><circle class="l3" cx="{x}" cy="{n(top)}" r="9"/><path class="l2" d="M{x-9},{n(top)}Q{x},{n(top+12)} {x+9},{n(top)}Z"/></g></g>')
    return "".join(s)


def cosmos(x, base, h, delay, col="dsP"):
    top = base - h
    return (f'<g class="grow" style="--d:{delay}s"><path class="s-l3" stroke-width="2.6" d="M{x},{base}Q{x-10},{n(base-h/2)} {x},{n(top)}"/>'
            f'{use("lfS", x-4, base - h*.4, -140, .9)}{use("lfS", x-2, base - h*.6, -40, .8)}'
            f'<g class="bloom">{use(col, x, top, 15, 1.05)}</g><g class="bud"><circle class="l4" cx="{x}" cy="{n(top)}" r="5"/></g></g>')


def tulips(x, base, delay, kind):
    return f'<g class="grow" style="--d:{delay}s">{use(kind, x, base, -4, 1.3)}{use(kind, x+16, base, 6, 1.1)}</g>'


def garden_svg():
    rr = random.Random(51)
    s = ['<svg class="gsvg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice" aria-hidden="true">']
    s.append('<g filter="url(#paint)">')
    # far trees above the wall
    s.append(far_trees(61, gap=False, haze=False).replace('<svg class="far" viewBox="0 0 1600 300" preserveAspectRatio="xMidYMax slice" aria-hidden="true">', '<g transform="translate(0 130)">').replace("</svg>", "</g>").replace('<g filter="url(#paint)">', "<g>"))
    # wall
    s.append('<rect class="brick3" x="-20" y="404" width="1640" height="200"/><rect fill="url(#bricks)" x="-20" y="404" width="1640" height="200" opacity=".7"/>'
             '<rect class="stone" x="-20" y="388" width="1640" height="20"/><rect class="stone2" x="-20" y="404" width="1640" height="5"/>')
    for x in range(-20, 1620, 62):
        s.append(f'<path style="stroke:var(--stone2)" stroke-width="2" d="M{x},388V404"/>')
    # climbing roses and ivy on the wall
    for (cx, k) in [(300, 26), (1180, 20), (1520, 22)]:
        for _ in range(k):
            s.append(use(rr.choice(["lfA", "lfB", "lfC"]), cx + rr.uniform(-80, 80), rr.uniform(384, 570), rr.uniform(0, 360), rr.uniform(.3, .46)))
        for _ in range(k // 3):
            s.append(use(rr.choice(["roP", "roP", "roW", "roA"]), cx + rr.uniform(-74, 74), rr.uniform(384, 550), rr.uniform(0, 90), rr.uniform(.6, .9)))
    for (cx, cy, k) in [(90, 450, 18), (760, 430, 12), (1380, 440, 12)]:
        for _ in range(k):
            s.append(use(rr.choice(["lfA", "lfB"]), cx + rr.uniform(-60, 60), cy + rr.uniform(-30, 110), rr.uniform(0, 360), rr.uniform(.25, .38)))
    s.append('<rect fill="#000" opacity=".08" x="-20" y="560" width="1640" height="44"/>')
    s.append("</g>")
    # lawn
    s.append('<g filter="url(#paint)"><path class="g1" d="M-20,600C400,590 1200,596 1620,592V920H-20Z"/>'
             '<clipPath id="gl"><path d="M-20,600C400,590 1200,596 1620,592V920H-20Z"/></clipPath><g clip-path="url(#gl)" opacity=".75">')
    for k in range(-8, 16, 2):
        s.append(f'<path class="g2" d="M800,420L{k*120},920L{(k+1)*120},920Z"/>')
    s.append('</g>')
    # lavender behind the birdbath
    for _ in range(16):
        s.append(use(rr.choice(["lv1", "lv2", "lv3"]), 1318 + rr.uniform(-44, 44), 830, rr.uniform(-18, 18), rr.uniform(1.3, 1.8)))
    # birdbath
    s.append('<g transform="translate(1450 0)">'
             '<ellipse cx="0" cy="836" rx="110" ry="16" fill="#1b2a1a" opacity=".25"/>'
             '<path class="stone" d="M-50,836H50L34,800H-34Z"/><path class="stone" d="M-22,800C-16,744 -26,708 -30,676H30C26,708 16,744 22,800Z"/>'
             '<path class="stone2" d="M4,800C8,744 18,708 24,676H30C26,708 16,744 22,800Z" opacity=".8"/>'
             '<ellipse class="stone" cx="0" cy="666" rx="122" ry="26"/><ellipse class="stone2" cx="0" cy="660" rx="108" ry="18"/>'
             '<ellipse class="water" cx="0" cy="661" rx="98" ry="13"/><ellipse class="water2" cx="-28" cy="658" rx="34" ry="4.6"/>'
             '<path fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.8" d="M20,662q16,-7 32,0"/></g>')
    # sparrow on the rim, facing left
    s.append('<g transform="translate(1376 650) scale(1.25)">'
             '<path class="rb2" d="M28,-10L58,-22L60,-14L32,0Z"/>'
             '<path class="rb1" d="M-6,-34C-24,-34 -32,-20 -28,-8C-30,8 -14,20 8,20C30,20 40,6 34,-8C28,-24 12,-34 -6,-34Z"/>'
             '<path class="w2" d="M-26,-6C-24,10 -8,20 10,18C-6,12 -18,4 -26,-6Z"/>'
             '<path class="rgrey" d="M-18,-34C-8,-42 6,-40 12,-30C2,-34 -10,-34 -18,-34Z"/>'
             '<path class="rb2" d="M2,-14C16,-20 32,-12 34,2C24,6 10,4 2,-6Z"/>'
             '<path class="s-rb2" style="stroke:var(--rb3)" stroke-width="1.6" d="M8,-8Q18,-4 26,2M6,-2Q14,2 20,6"/>'
             '<path fill="#2A1E17" d="M-28,-20L-40,-16L-28,-12Z"/>'
             '<circle fill="#1B1410" cx="-16" cy="-22" r="3.2"/><circle fill="#fff" cx="-17" cy="-23" r="1"/>'
             '<path stroke="#4A3527" stroke-width="2.4" d="M0,18L-2,28M10,18L12,28"/>'
             '<circle id="a-bird" cx="-8" cy="-54" r="1" fill="none"/></g>')
    # raised bed soil
    s.append('<ellipse cx="840" cy="812" rx="300" ry="18" fill="#1b2a1a" opacity=".25"/>'
             '<path class="soil" d="M562,668C640,648 1040,648 1118,668V692H562Z"/>')
    s.append("</g>")
    # plants that grow
    b = 674
    plants = [cosmos(600, b, 140, .5, "dsW"), sunflower(652, b, 300, 0, 0), cosmos(706, b, 170, .15), tulips(744, b, .3, "tuR"),
              sunflower(812, b, 360, 1, .2), cosmos(870, b, 190, .35, "dsW"), tulips(904, b, .1, "tuP"), sunflower(966, b, 290, 2, .4),
              cosmos(1024, b, 160, .25), tulips(1052, b, .45, "tuR")]
    s.append(f'<g class="plants" filter="url(#paint)">{"".join(plants)}</g>')
    s.append('<g filter="url(#paint)">'
             '<rect class="wood" x="548" y="672" width="584" height="134"/><rect class="wood3" x="548" y="672" width="584" height="12"/>'
             '<path class="s-wood2" stroke-width="3" d="M548,716H1132M548,760H1132M694,684V806M840,684V806M986,684V806" opacity=".6"/>'
             '<rect class="wood2" x="548" y="672" width="18" height="134"/><rect class="wood2" x="1114" y="672" width="18" height="134"/>')
    # snail on the bed edge
    s.append('<g transform="translate(1072 674) scale(1.15)"><path class="w1" d="M-30,0C-30,-8 -10,-10 10,-8L26,-22L28,-20L18,-6L24,-24L26,-23L22,-4C26,-2 26,0 24,0Z"/>'
             '<circle class="a1" cx="-6" cy="-20" r="17"/><path fill="none" style="stroke:var(--bark2)" stroke-width="2.4" d="M-6,-20m-4,0a4,4 0 1 1 8,0a8,8 0 1 1 -16,0a12,12 0 1 1 24,0"/>'
             '<circle fill="#fff" opacity=".35" cx="-12" cy="-28" r="4"/><circle id="a-snail" cx="-6" cy="-54" r="1" fill="none"/></g>')
    s.append("</g>")
    # bee
    s.append('<g class="gbee" transform="translate(1250 560)"><g class="hov"><g class="bwing"><ellipse cx="-3" cy="-8" rx="8" ry="5" fill="#fff" opacity=".75" transform="rotate(-25 -3 -8)"/>'
             '<ellipse cx="5" cy="-8" rx="7" ry="4.6" fill="#fff" opacity=".7" transform="rotate(20 5 -8)"/></g>'
             '<ellipse class="bt" rx="11" ry="8"/><path d="M-3,-7.4V7.4M3,-7V7" stroke="#2a2118" stroke-width="3"/><circle cx="-11" cy="-1" r="5" fill="#2a2118"/>'
             '<circle id="a-bee" cx="0" cy="-44" r="1" fill="none"/></g></g>')
    # watering can on the lawn, spout to the left, pours over the bed when tilted
    s.append('<g class="can" filter="url(#paint)"><g transform="translate(1286 716) scale(-1.15 1.15)"><path class="roof" d="M0,0H80L74,62H6Z"/><path class="s-roof" stroke-width="10" d="M76,16L122,-16"/>'
             '<path class="roof" d="M116,-26L140,-30L134,-8Z"/><path class="s-roof" stroke-width="7" fill="none" d="M12,0C12,-34 66,-34 66,0"/>'
             '<path stroke="#fff" stroke-opacity=".25" stroke-width="6" stroke-linecap="round" d="M12,10V50"/><rect class="roof2" x="-2" y="-4" width="84" height="8" rx="3"/></g></g>')
    drops = []
    for k in range(16):
        x = 960 + rr.uniform(-34, 34)
        drops.append(f'<path class="water2" style="--k:{n(rr.uniform(0, .9))}s" d="M{n(x)},{n(560 + rr.uniform(-8, 8))}c-3,6 -4,10 0,12c4,-2 3,-6 0,-12Z"/>')
    s.append(f'<g class="drops">{"".join(drops)}</g>')
    # low front border
    front = border_svg(71, 1600, 130, lowmid=False, cls="x", hs=.34, ls=.5).replace('<svg class="x" viewBox="0 0 1600 130" preserveAspectRatio="xMidYMax slice" aria-hidden="true">', '<g transform="translate(0 786)">').replace("</g></svg>", "</g></g>")
    s.append(front)
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------- footer
def hedge_top():
    rr = random.Random(81)
    s = ['<svg class="hedge" viewBox="0 0 1600 170" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><g filter="url(#paint)">']
    d = "M-20,170V70"
    x = -20
    while x < 1620:
        w = rr.uniform(50, 90)
        d += f" Q{n(x + w/2)},{n(rr.uniform(34, 58))} {n(x + w)},{n(rr.uniform(62, 74))}"
        x += w
    d += " V170Z"
    s.append(f'<path class="hd1" d="{d}"/>')
    for cx in (180, 560, 1040, 1420):
        s.append(f'<ellipse class="hd1" cx="{cx}" cy="58" rx="70" ry="46"/><ellipse class="hd2" cx="{cx-18}" cy="34" rx="30" ry="14" opacity=".8"/>')
    for _ in range(140):
        s.append(use("lfA", rr.uniform(-20, 1620), rr.uniform(64, 170), rr.uniform(0, 360), rr.uniform(.3, .5), cls="dim"))
    s.append("</g></svg>")
    return "".join(s)


def hedgehog_svg():
    rr = random.Random(91)
    spikes = []
    pts = []
    for k in range(0, 31):
        a = math.pi + k * math.pi / 30
        r = 62 if k % 2 == 0 else 74
        pts.append(f"{n(96 + math.cos(a)*r*1.15)},{n(84 + math.sin(a)*r*.82)}")
    spikes.append(f'<polygon class="bark2" points="{" ".join(pts)} 168,90 28,90"/>')
    spikes.append('<path class="bark" d="M30,86C30,50 60,26 98,26C134,26 160,50 160,86Z"/>')
    for _ in range(60):
        x, y = rr.uniform(44, 150), rr.uniform(34, 84)
        a = rr.uniform(-150, -30)
        spikes.append(f'<path stroke="#C9A77C" stroke-opacity=".6" stroke-width="2" stroke-linecap="round" d="M{n(x)},{n(y)}l{n(math.cos(rad(a))*9)},{n(math.sin(rad(a))*9)}"/>')
    return ('<svg class="hog" viewBox="0 0 210 120" aria-hidden="true"><g filter="url(#paint)">'
            '<ellipse cx="104" cy="110" rx="80" ry="7" fill="#000" opacity=".25"/>'
            '<g class="lg l-a"><rect fill="#3a2a1e" x="52" y="88" width="10" height="20" rx="5"/><rect fill="#3a2a1e" x="128" y="88" width="10" height="20" rx="5"/></g>'
            '<g class="lg l-b"><rect fill="#2a1e17" x="70" y="88" width="10" height="20" rx="5"/><rect fill="#2a1e17" x="146" y="88" width="10" height="20" rx="5"/></g>'
            + "".join(spikes) +
            '<path fill="#D9B98E" d="M146,58C164,58 188,72 200,84C192,92 166,98 148,96C138,86 136,66 146,58Z"/>'
            '<path fill="#E9D3AE" d="M152,70C170,72 186,80 194,86C178,92 160,92 150,88Z"/>'
            '<circle fill="#1b1410" cx="202" cy="84" r="5"/><circle fill="#1b1410" cx="168" cy="72" r="3.4"/><circle fill="#fff" cx="167" cy="71" r="1"/>'
            '<circle fill="#B8946A" cx="152" cy="60" r="6"/></g></svg>')


# ---------------------------------------------------------------- page
IMPRINTS = [
    dict(id="vessel", name="Vessel Books", logo="vessel-books.png", w=736, h=827, art=vg_vessel,
         text="Books that keep Scripture close. Made for quiet mornings, small groups and families who want to grow in the Word together.",
         who="Families of faith", grows="Devotionals, Bible trivia, journals, word searches"),
    dict(id="originals", name="Garden Park Originals", logo="garden-park-originals.png", w=947, h=892, art=vg_originals,
         text="Original stories and practical books for readers who want to be carried away or built up. Sometimes both.",
         who="Growing readers", grows="Chapter books, novels, self improvement"),
    dict(id="pop-pop", name="Pop Pop!", logo="pop-pop.png", w=1890, h=474, art=vg_poppop, wide=True,
         text="Games with your grandkids. Bright, busy books that keep little hands moving and little minds sharp, made for sharing at the table.",
         who="Kids and grandparents", grows="Word searches, activity books"),
    dict(id="big-little-life", name="Big Little Life", logo="big-little-life.png", w=557, h=596, art=vg_bll,
         text="Part of the Garden Park family of books.",
         who="A Garden Park imprint", grows="See the full shelf on Amazon"),
    dict(id="w-series", name="W Series", logo="w-series.png", w=488, h=459, art=vg_w,
         text="Part of the Garden Park family of books.",
         who="A Garden Park imprint", grows="See the full shelf on Amazon"),
    dict(id="prompt-academy", name="Prompt Academy", logo="prompt-academy.png", w=849, h=258, art=vg_prompt, wide=True,
         text="Agentic education. Practical books that teach readers how to work alongside AI agents and put them to work.",
         who="Curious minds", grows="Practical guides to AI agents"),
]

ICON_WHO = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="8" cy="7" r="3.4"/><circle cx="16.5" cy="8.5" r="2.8"/><path d="M2,20c0-4 2.8-6.6 6-6.6s6,2.6 6,6.6Z"/><path d="M13.6,20c0-3 1.2-5.2 3-5.2s5.2,1.4 5.2,5.2Z"/></svg>'
ICON_GROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12,22V11" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round"/><path d="M12,12C12,6 7,4 3,4C3,9 6,12 12,12Z"/><path d="M12,10C12,5 16,2 21,2C21,7 17,10 12,10Z"/></svg>'
ICON_ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4,12H19M13,6L19,12L13,18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def packets():
    out = []
    for im in IMPRINTS:
        wide = " wide" if im.get("wide") else ""
        out.append(f'''<li class="pkw"><article class="pk" id="{im["id"]}">
<div class="pk-art">{im["art"]()}<span class="pk-logo{wide}"><img src="logos/{im["logo"]}" alt="{im["name"]} logo" width="{im["w"]}" height="{im["h"]}" loading="lazy"></span></div>
<h3>{im["name"]}</h3>
<p>{im["text"]}</p>
<div class="pk-row"><span>{ICON_WHO}{im["who"]}</span><span>{ICON_GROW}{im["grows"]}</span><a href="{AMZ}" target="_blank" rel="noopener" aria-label="Shop {im["name"]} on Amazon">{ICON_ARROW}</a></div>
</article></li>''')
    return "\n".join(out)


def menu_imprints():
    out = []
    for im in IMPRINTS:
        out.append(f'<li><a class="mi" href="#{im["id"]}"><span class="mlogo"><img src="logos/{im["logo"]}" alt="" width="{im["w"]}" height="{im["h"]}" loading="lazy"></span>'
                   f'<span><b>{im["name"]}</b><small>{im["who"] if not im["who"].startswith("A Garden") else "A Garden Park imprint"}</small></span></a></li>')
    return "".join(out)


BRUSH = ('<svg class="brush" viewBox="0 0 300 80" preserveAspectRatio="none" aria-hidden="true"><path filter="url(#paint)" class="pp" '
         'd="M14,22C60,10 150,8 236,10C262,10 286,8 294,16C298,24 290,30 296,38C300,48 292,56 286,62C240,72 150,74 70,72C46,72 22,74 10,66C2,58 8,50 4,42C0,32 4,26 14,22Z"/>'
         '<path class="pp" opacity=".6" d="M30,70C80,76 190,78 270,70L268,74C190,80 80,80 30,74Z"/></svg>')

LOGO_MARK = ('<svg viewBox="0 0 40 32" aria-hidden="true"><path d="M3,30C12,26 28,26 37,30" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
             '<path d="M8,26V13L20,5L32,13V26Z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/>'
             '<path d="M17,26V19H23V26" fill="none" stroke="currentColor" stroke-width="2.2"/><circle cx="20" cy="13" r="2" fill="currentColor"/></svg>')


def zigzag(teeth=28, depth=9):
    pts = []
    for k in range(teeth * 2 + 1):
        x = k * 100 / (teeth * 2)
        pts.append(f"{n2(x)}% {0 if k % 2 else depth}px")
    return "polygon(" + ",".join(pts) + ",100% 100%,0 100%)"


def build():
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")).read()
    rep = {
        "@@VARS_DAY@@": css_vars(DAY),
        "@@CLASSES@@": css_classes(),
        "@@DEFS@@": DEFS,
        "@@SKY@@": sky_svg(),
        "@@FAR@@": far_trees(7, blossom=.3),
        "@@LAWN@@": park_svg(8),
        "@@HOUSE@@": house_svg(),
        "@@ROBIN@@": robin_svg(),
        "@@FRONT@@": border_svg(12),
        "@@WIS_L@@": wisteria_svg(3, "wis wl"),
        "@@WIS_R@@": wisteria_svg(4, "wis wr"),
        "@@CURTAIN_L@@": curtain_svg(13, "cv"),
        "@@CURTAIN_R@@": curtain_svg(14, "cv"),
        "@@FRINGE1@@": fringe_svg(15),
        "@@FRINGE2@@": fringe_svg(16),
        "@@GARLAND@@": garland_svg(17),
        "@@PACKETS@@": packets(),
        "@@GARDEN@@": garden_svg(),
        "@@SHOP@@": shop_svg(),
        "@@HEDGE@@": hedge_top(),
        "@@HOG@@": hedgehog_svg(),
        "@@FOOTFLOWERS@@": border_svg(18, 1600, 200, lowmid=False, cls="fflow", hs=.75, ls=.6),
        "@@BRUSH@@": BRUSH,
        "@@LOGO@@": LOGO_MARK,
        "@@ARROW@@": ICON_ARROW,
        "@@AMZ@@": AMZ,
        "@@ZIGZAG@@": zigzag(),
        "@@MENU_IMPRINTS@@": menu_imprints(),
        "@@MENU_FRINGE@@": fringe_svg(19).replace('class="fringe"', 'class="fringe mfringe"'),
        "@@MENU_FLOWERS@@": border_svg(20, 1600, 240, lowmid=True, cls="mflow", hs=.62, ls=.7),
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    assert "@@" not in tpl, [l for l in tpl.split("@@")[1::2]][:5]
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(tpl)
    print("index.html", len(tpl) // 1024, "KB")


if __name__ == "__main__":
    build()
