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


def dab_pattern(pid, size, cols, count, seed, rmin, rmax):
    rr = random.Random(seed)
    els = []
    for _ in range(count):
        x, y = rr.uniform(0, size), rr.uniform(0, size)
        r = rr.uniform(rmin, rmax)
        c = rr.choice(cols)
        for dx in (0, -size, size):
            for dy in (0, -size, size):
                if 0 - r < x + dx < size + r and 0 - r < y + dy < size + r:
                    els.append(f'<ellipse fill="{c}" cx="{n(x + dx)}" cy="{n(y + dy)}" rx="{n(r)}" ry="{n(r*.72)}" transform="rotate({rr.randint(-50, 50)} {n(x + dx)} {n(y + dy)})"/>')
    return f'<pattern id="{pid}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">{"".join(els)}</pattern>'


PATTERNS = "".join([
    dab_pattern("dabL1", 90, ["#A9C292", "#BCD1A2", "#93B07F", "#CADBB0"], 34, 1, 3.5, 8),
    dab_pattern("dabL2", 130, ["#9DB98A", "#B4CB9A", "#C7D8AC"], 40, 2, 4.5, 11),
    dab_pattern("dabL3", 70, ["#B9CFA0", "#D4E2B8", "#A6C190"], 30, 3, 3, 6.5),
    dab_pattern("dabD1", 100, ["#3A5A3C", "#2F4D33", "#4A6B48"], 34, 4, 4, 9),
    dab_pattern("dabD2", 140, ["#365538", "#2C4930", "#43633F"], 40, 5, 5, 12),
    dab_pattern("dabM1", 110, ["#668A5C", "#5A7E54", "#759A68"], 38, 6, 4, 10),
])


DEFS = "".join([
    PATTERNS,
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


def cub(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])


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


def sky_svg():
    day = (f'{use("cl1", 240, 210, 0, 1.3)}{use("cl2", 560, 120, 0, 1.1)}{use("cl1", 980, 300, 0, .9)}{use("cl2", 1370, 360, 0, 1.2)}{use("cl2", 80, 420, 0, .8)}')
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


# Not used since Dec 12, 2026: the Gospel Series shelf replaced the garden section. Kept for reuse.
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


# ---------------------------------------------------------------- the Eden hero: the house on the open book
BR, BR2, BRB = "#B65C3E", "#9A4A30", "#C0684A"
RF, RF2 = "#3B3431", "#27211F"
TR, TR2 = "#EFE5CF", "#D6C9AD"
SH, GLS = "#25292C", "#3C5661"
PAGE, PLINE, COVER, COVER2 = "#FDFAF1", "#1F4254", "#1E4A57", "#143642"
VAL = (600, 614)          # the valley of the open book, where the pages meet
CPW, CPH = 1200, 840      # centerpiece viewBox


def win6(x, y, w=24, h=38, shut=False):
    s = ""
    if shut:
        s += f'<rect fill="{SH}" x="{x-12}" y="{y-1}" width="9" height="{h+2}"/><rect fill="{SH}" x="{x+w+3}" y="{y-1}" width="9" height="{h+2}"/>'
    s += (f'<rect fill="{TR}" x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}"/><rect fill="{GLS}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
          f'<path stroke="{TR}" stroke-width="1.5" fill="none" d="M{n(x+w/3)},{y}V{y+h}M{n(x+2*w/3)},{y}V{y+h}M{x},{n(y+h/2)}H{x+w}"/>'
          f'<path stroke="#fff" stroke-opacity=".2" stroke-width="4" d="M{x+3},{y+h-5}L{x+w-5},{y+5}"/>'
          f'<rect fill="{TR}" x="{x-5}" y="{y+h+2}" width="{w+10}" height="4"/>')
    return s


def dormer(cx, y):
    return (f'<path fill="{RF2}" d="M{cx-19},{y+46}V{y+8}L{cx},{y-10}L{cx+19},{y+8}V{y+46}Z"/>'
            f'<rect fill="{TR}" x="{cx-15}" y="{y+6}" width="30" height="38"/><rect fill="{GLS}" x="{cx-10}" y="{y+11}" width="20" height="28"/>'
            f'<path stroke="{TR}" stroke-width="1.4" fill="none" d="M{cx},{y+11}V{y+39}M{cx-10},{y+25}H{cx+10}"/>'
            f'<path fill="{RF}" d="M{cx-24},{y+10}L{cx},{y-14}L{cx+24},{y+10}L{cx+19},{y+10}L{cx},{y-7}L{cx-19},{y+10}Z"/>'
            f'<path fill="none" stroke="{TR}" stroke-width="2.6" stroke-linejoin="round" d="M{cx-18},{y+8}L{cx},{y-7}L{cx+18},{y+8}"/>'
            f'<rect fill="{TR}" x="{cx-17}" y="{y+43}" width="34" height="4"/>')


def dentils(x, y, w, step=6):
    return "".join(f'<rect fill="{TR2}" x="{x + k*step}" y="{y}" width="3.4" height="4"/>' for k in range(int(w // step)))


def shrub(x, y, r, rr):
    return (f'<ellipse fill="#2E5733" cx="{n(x)}" cy="{n(y)}" rx="{n(r*1.15)}" ry="{n(r)}"/>'
            f'<ellipse fill="#3F6E40" cx="{n(x - r*.2)}" cy="{n(y - r*.25)}" rx="{n(r*.8)}" ry="{n(r*.62)}"/>'
            f'<ellipse fill="#5E8D50" cx="{n(x - r*.38)}" cy="{n(y - r*.45)}" rx="{n(r*.32)}" ry="{n(r*.22)}"/>')


def house_photo():
    """The house, drawn as a flat storybook elevation. Local box 680 x 400, ground at y 386."""
    rr = random.Random(77)
    s = ['<ellipse cx="340" cy="390" rx="338" ry="12" fill="#1b2a1a" opacity=".22"/>']
    # centre block
    s.append(f'<rect fill="{BR}" x="196" y="140" width="288" height="248"/><rect fill="url(#bricks2)" x="196" y="140" width="288" height="248"/>')
    s.append(f'<path fill="{RF}" d="M182,146L234,88H446L498,146Z"/><path fill="{RF2}" d="M182,146L234,88H254L206,146Z" opacity=".85"/>'
             f'<path fill="none" stroke="#fff" stroke-opacity=".07" stroke-width="2" d="M196,132H484M210,116H470M224,100H456"/>')
    s.append(f'<rect fill="{TR}" x="186" y="140" width="308" height="9"/>' + dentils(190, 149, 300))
    # central bay with pediment and fanlight
    s.append(f'<rect fill="{BRB}" x="290" y="146" width="100" height="242"/><rect fill="url(#bricks2)" x="290" y="146" width="100" height="242"/>'
             f'<rect fill="#000" opacity=".06" x="386" y="146" width="4" height="242"/>')
    s.append(f'<path fill="{TR}" d="M272,151L340,90L408,151Z"/><path fill="{BRB}" d="M290,146L340,102L390,146Z"/><path fill="url(#bricks2)" d="M290,146L340,102L390,146Z"/>'
             + dentils(292, 146, 96) +
             f'<path fill="{TR}" d="M317,145a23,23 0 0 1 46,0Z"/><path fill="{GLS}" d="M322,145a18,18 0 0 1 36,0Z"/>'
             f'<path stroke="{TR}" stroke-width="1.4" fill="none" d="M340,145V127M340,145L328,132M340,145L352,132"/>')
    # second floor
    for x in (214, 252, 404, 442):
        s.append(win6(x, 168))
    s.append(f'<path fill="{TR}" d="M305,218V182H318V172a22,22 0 0 1 44,0V182H375V218Z"/>'
             f'<path fill="{GLS}" d="M326,214V173a14,14 0 0 1 28,0V214Z"/><rect fill="{GLS}" x="310" y="186" width="11" height="28"/><rect fill="{GLS}" x="359" y="186" width="11" height="28"/>'
             f'<path stroke="{TR}" stroke-width="1.5" fill="none" d="M340,159V214M326,187H354M326,200H354M310,200H321M359,200H370"/>'
             f'<rect fill="{TR}" x="301" y="216" width="78" height="5"/>')
    # first floor of the centre block
    for x in (214, 442):
        s.append(win6(x, 268, 24, 46))
    # wings with dormers
    for x0 in (40, 482):
        s.append(f'<rect fill="{BR}" x="{x0}" y="250" width="158" height="138"/><rect fill="url(#bricks2)" x="{x0}" y="250" width="158" height="138"/>')
    s.append(f'<path fill="{RF}" d="M26,255L62,180H200V255Z"/><path fill="{RF}" d="M654,255L618,180H480V255Z"/>'
             f'<path fill="{RF2}" d="M26,255L62,180H80L46,255Z" opacity=".85"/><path fill="#fff" opacity=".06" d="M654,255L618,180H600L634,255Z"/>')
    s.append(f'<rect fill="{TR}" x="30" y="250" width="172" height="8"/><rect fill="{TR}" x="478" y="250" width="172" height="8"/>')
    for cx in (96, 156, 524, 584):
        s.append(dormer(cx, 192))
    for x in (70, 142, 510, 582):
        s.append(win6(x, 292, 28, 48, shut=True))
    s.append('<rect fill="#000" opacity=".09" x="482" y="258" width="158" height="130"/><rect fill="#000" opacity=".05" x="390" y="150" width="94" height="238"/>'
             '<rect fill="#000" opacity=".14" x="196" y="149" width="288" height="6"/>')
    # entrance
    s.append(f'<rect fill="{TR}" x="311" y="270" width="58" height="64"/><path fill="{TR}" d="M302,275L340,245L378,275Z"/><path fill="{TR2}" d="M314,271L340,252L366,271Z"/>'
             f'<path fill="{TR2}" d="M323,288a17,17 0 0 1 34,0Z"/><path fill="{GLS}" d="M327,288a13,13 0 0 1 26,0Z"/>'
             f'<rect fill="{GLS}" x="319" y="290" width="8" height="44"/><rect fill="{GLS}" x="353" y="290" width="8" height="44"/>'
             f'<rect fill="{SH}" x="330" y="290" width="20" height="44"/><path stroke="#454c51" stroke-width="1.2" fill="none" d="M333,294h14v16h-14zM333,314h14v16h-14z"/><circle fill="#C9A96A" cx="347" cy="314" r="1.3"/>')
    for x in (300, 380):
        s.append(f'<rect fill="{SH}" x="{x-4}" y="284" width="8" height="13" rx="1.5"/><rect fill="#F2D58A" x="{x-2}" y="287" width="4" height="7"/><path stroke="{SH}" stroke-width="1.6" d="M{x},284V279"/>')
    # landing, balustrade, steps and railings
    s.append(f'<rect fill="{BR2}" x="292" y="334" width="96" height="6"/><rect fill="{TR}" x="292" y="332" width="96" height="3"/>')
    for x0, x1 in ((292, 316), (364, 388)):
        s.append(f'<rect fill="{TR}" x="{x0}" y="317" width="{x1-x0}" height="3"/>' + "".join(f'<rect fill="{TR}" x="{x}" y="320" width="1.6" height="12"/>' for x in range(x0 + 2, x1, 4)))
    for x in (299, 381):
        s.append(f'<path fill="{TR}" d="M{x-5},332h10l-2,-6h-6Z"/><circle fill="#3E6E40" cx="{x}" cy="322" r="5"/><circle fill="#4F7F46" cx="{x}" cy="313" r="4"/><circle fill="#5E8D50" cx="{x}" cy="306" r="3"/>')
    for i in range(7):
        y = 340 + i * 7
        w = 46 + i * 3.4
        s.append(f'<rect fill="{BR}" x="{n(340 - w/2)}" y="{y}" width="{n(w)}" height="7"/><rect fill="#D9876A" x="{n(340 - w/2)}" y="{y}" width="{n(w)}" height="1.6"/>')
    for sx in (-1, 1):
        x_top, x_bot = 340 + sx * 24, 340 + sx * 34
        s.append(f'<path stroke="{TR}" stroke-width="2.6" stroke-linecap="round" d="M{x_top},318L{x_bot},366"/>')
        for t in frange(.12, .95, .11):
            bx, by = x_top + (x_bot - x_top) * t, 318 + 48 * t
            s.append(f'<rect fill="{TR}" x="{n(bx - .8)}" y="{n(by)}" width="1.6" height="{n(340 + t*48 - by + 4)}"/>')
        s.append(f'<rect fill="{TR}" x="{x_bot-4}" y="362" width="8" height="26"/><rect fill="{TR}" x="{x_bot-5.5}" y="358" width="11" height="5"/>')
    # mulch bed and shrubs
    s.append('<path fill="#3A2A20" d="M14,392C60,372 260,372 300,380L300,392ZM380,380C420,372 620,372 666,392L380,392Z"/>')
    for (x, y, r) in [(40, 374, 18), (70, 370, 21), (104, 372, 19), (136, 368, 22), (172, 372, 20), (210, 370, 22), (258, 366, 26),
                      (422, 366, 26), (470, 370, 22), (508, 372, 20), (544, 368, 22), (578, 372, 19), (612, 370, 21), (642, 374, 18)]:
        s.append(shrub(x, y, r, rr))
    return "".join(s)


def crape(x, base, pinks, seed):
    rr = random.Random(seed)
    s = []
    for dx in (-12, -5, 3, 10):
        s.append(f'<path fill="none" stroke="#CDBEA3" stroke-width="3.4" stroke-linecap="round" d="M{n(x + dx*.35)},{base}C{n(x + dx*.7)},{base-30} {n(x + dx*1.5)},{base-62} {n(x + dx*2.3)},{base-92}"/>'
                 f'<path fill="none" stroke="#E6DAC4" stroke-width="1.2" stroke-linecap="round" d="M{n(x + dx*.35 - 1)},{base-4}C{n(x + dx*.7 - 1)},{base-30} {n(x + dx*1.5 - 1)},{base-62} {n(x + dx*2.3 - 1)},{base-90}"/>')
    for _ in range(15):
        s.append(f'<circle fill="{rr.choice(["#2F5A33", "#3A6838", "#2A5130"])}" cx="{n(x + rr.uniform(-48, 48))}" cy="{n(base - 126 + rr.uniform(-30, 30))}" r="{n(rr.uniform(17, 27))}"/>')
    for _ in range(10):
        s.append(f'<circle fill="#4C7C45" cx="{n(x + rr.uniform(-40, 30))}" cy="{n(base - 136 + rr.uniform(-26, 18))}" r="{n(rr.uniform(9, 15))}"/>')
    for _ in range(6):
        s.append(f'<circle fill="#6D9B58" cx="{n(x + rr.uniform(-36, 20))}" cy="{n(base - 146 + rr.uniform(-18, 10))}" r="{n(rr.uniform(4, 7))}"/>')
    for _ in range(pinks):
        px, py = x + rr.uniform(-46, 46), base - 126 + rr.uniform(-34, 26)
        s.append(f'<circle fill="#E59BC5" cx="{n(px)}" cy="{n(py)}" r="{n(rr.uniform(3.4, 5.6))}"/><circle fill="#F6C9E0" cx="{n(px - 1.2)}" cy="{n(py - 1.2)}" r="{n(rr.uniform(1.4, 2.4))}"/>')
    return "".join(s)


def lamp_post(x, base):
    return (f'<rect fill="{SH}" x="{x-2.4}" y="{base-96}" width="4.8" height="96"/><path fill="{SH}" d="M{x-7},{base}h14l-2,-12h-10Z"/>'
            f'<path fill="{SH}" d="M{x-9},{base-96}h18l-4,-4h-10Z"/><path fill="#F4DFA6" d="M{x-7},{base-100}L{x-9},{base-122}H{x+9}L{x+7},{base-100}Z"/>'
            f'<path stroke="{SH}" stroke-width="1.6" fill="none" d="M{x-7},{base-100}L{x-9},{base-122}H{x+9}L{x+7},{base-100}ZM{x},{base-100}V{base-122}"/>'
            f'<path fill="{SH}" d="M{x-12},{base-122}L{x},{base-132}L{x+12},{base-122}Z"/><circle fill="{SH}" cx="{x}" cy="{base-135}" r="2.6"/>')


def page_lines(side):
    """Stacked page edges of one half of the open book, like the logo. side 1 = right, -1 = left."""
    def X(x):
        return n(600 + side * (x - 600))
    lines = []
    for k in range(7):
        a = (604, 616 + k * 13)
        c1, c2, m = (632, 598 + k * 10.5), (724, 588 + k * 10), (842, 589 + k * 10)
        c3, c4, e = (966, 590 + k * 10), (1078, 591 + k * 10.2), (1120 + k * 4, 597 + k * 10.8)
        lines.append(f"M{X(a[0])},{n(a[1])}C{X(c1[0])},{n(c1[1])} {X(c2[0])},{n(c2[1])} {X(m[0])},{n(m[1])}C{X(c3[0])},{n(c3[1])} {X(c4[0])},{n(c4[1])} {X(e[0])},{n(e[1])}")
    top, bot = lines[0], lines[-1]
    # fill between top and bottom line: top forward, then the outer edge, then bottom backward (approximate with a polygon of samples)
    def sample(k):
        pts = []
        a = (604, 616 + k * 13)
        seg1 = (a, (632, 598 + k * 10.5), (724, 588 + k * 10), (842, 589 + k * 10))
        seg2 = ((842, 589 + k * 10), (966, 590 + k * 10), (1078, 591 + k * 10.2), (1120 + k * 4, 597 + k * 10.8))
        for seg in (seg1, seg2):
            for t in frange(0, 1, .1):
                pts.append(cub(*seg, t))
        return pts
    t_pts, b_pts = sample(0), sample(6)
    poly = " ".join(f"{X(x)},{n(y)}" for x, y in t_pts + b_pts[::-1])
    out = [f'<polygon fill="{PAGE}" points="{poly}"/>']
    # cover under the pages
    cov = sample(6)
    cpoly = " ".join(f"{X(x)},{n(y)}" for x, y in cov) + f" {X(1158)},{n(cov[-1][1] - 2)} {X(1160)},{n(cov[-1][1] + 9)} " + " ".join(f"{X(x + (4 if x > 1100 else 0))},{n(y + 10)}" for x, y in cov[::-1])
    out.append(f'<polygon fill="{COVER}" points="{cpoly}"/>')
    for k, d in enumerate(lines):
        out.append(f'<path fill="none" stroke="{PLINE}" stroke-width="{3 if k in (0, 6) else 2.2}" stroke-linecap="round" d="{d}"/>')
    out.append(f'<path fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="3" stroke-linecap="round" d="M{X(660)},598C{X(760)},592 {X(900)},592 {X(1060)},594"/>')
    return "".join(out)


def book_lawn(side):
    def X(x):
        return n(600 + side * (x - 600))
    pts = []
    for seg in (((604, 616), (632, 598), (724, 588), (842, 589)), ((842, 589), (966, 590), (1078, 591), (1120, 597))):
        for t in frange(0, 1, .1):
            pts.append(cub(*seg, t))
    edge = " ".join(f"{X(x)},{n(y)}" for x, y in pts)
    back = f"{X(1116)},574 {X(1040)},566 {X(900)},560 {X(760)},556 {X(640)},552 {X(604)},552"
    grass = []
    rr = random.Random(5 + side)
    for _ in range(40):
        x = rr.uniform(630, 1100)
        y = 560 + (x - 600) * .01 + rr.uniform(0, 26)
        grass.append(f'<path stroke="#8CBD5E" stroke-width="1.6" stroke-linecap="round" d="M{X(x)},{n(y)}l{n(side*rr.uniform(-2, 2))},-5"/>')
    return (f'<polygon fill="#7DB451" points="{edge} {back}"/>'
            f'<polygon fill="#9CCB68" opacity=".8" points="{X(620)},556 {X(760)},560 {X(900)},564 {X(1040)},570 {X(1112)},578 {X(1112)},584 {X(1040)},578 {X(900)},572 {X(760)},568 {X(620)},566"/>'
            f'<path fill="none" stroke="#3F7A2E" stroke-width="6" d="M{" L".join(f"{X(x)},{n(y - 2)}" for x, y in pts)}"/>'
            + "".join(grass))


def sprigs(side, seed):
    """Garden spilling out of the outer edge of one page. In the closed book these are what peeks out."""
    rr = random.Random(seed)
    def X(x):
        return 600 + side * (x - 600)
    s = []
    for (x, y, a, sc) in [(1118, 598, -40, .7), (1124, 604, -8, .8), (1128, 612, 20, .75), (1116, 594, -70, .6), (1130, 622, 46, .6), (1110, 600, -100, .5)]:
        s.append(use(rr.choice(["lfA", "lfB", "lfC"]), X(x), y, a if side > 0 else 180 - a, sc))
    s.append(use("rc2", X(1138), 618, side * -10, .8))
    s.append(use("rc3", X(1112), 622, side * 6, .7))
    s.append(f'<path class="s-l2" stroke-width="2" d="M{n(X(1112))},600Q{n(X(1132))},580 {n(X(1150))},566"/>' + use("dsW", X(1150), 566, 20, .6))
    s.append(use("roP", X(1146), 604, 30, .95) + use("roW", X(1128), 590, 10, .7) + use("roA", X(1160), 618, 60, .62))
    s.append(use("lv2", X(1104), 600, side * 18, .55))
    return "".join(s)


def book_flowers(side, seed):
    """Low flowers and climbing vines growing on one page and down its edge."""
    rr = random.Random(seed)
    def X(x):
        return 600 + side * (x - 600)
    s = []
    for x in frange(960, 1100, 14):
        y = 590 + (x - 960) * .03
        if rr.random() < .7:
            s.append(use(rr.choice(["lfB", "lfC", "lfA"]), X(x), y, -90 + rr.uniform(-60, 60), rr.uniform(.32, .5)))
        if rr.random() < .45:
            s.append(use(rr.choice(["dsW", "dsP", "dsB", "roP", "roW"]), X(x), y - rr.uniform(4, 16), rr.uniform(0, 90), rr.uniform(.4, .62)))
    for _ in range(3):
        s.append(use(rr.choice(["lv1", "lv2", "lv3"]), X(rr.uniform(1000, 1090)), 592, side * rr.uniform(-12, 12), rr.uniform(.45, .6)))
    # a vine trailing down the stacked pages at the outer end
    vx = 1108
    s.append(f'<path class="s-l2" stroke-width="1.8" d="M{n(X(vx))},598C{n(X(vx - 8))},620 {n(X(vx + 10))},634 {n(X(vx - 4))},660"/>')
    for t in (606, 622, 640, 656):
        s.append(use(rr.choice(["lfB", "lfC"]), X(vx + rr.uniform(-6, 6)), t, side * rr.uniform(20, 160), .26))
    s.append(use("roP", X(vx - 2), 636, 0, .42))
    return "".join(s)


def river():
    rr = random.Random(9)
    streams = []
    for (ex, cx) in [(300, 470), (480, 560), (720, 640), (900, 730)]:
        d = f"M600,784C{cx},796 {ex + (cx - ex)*.3},814 {ex},850"
        streams.append(f'<path d="{d}" class="stream"/><path d="{d}" class="streamhl"/>')
    flecks = "".join(f'<path class="fleck" style="--k:{n(rr.uniform(0, 1.6))}s" d="M{n(600 + rr.uniform(-4, 4))},{n(700 + rr.uniform(0, 40))}v{n(rr.uniform(8, 16))}"/>' for _ in range(8))
    return ('<g class="river">'
            '<path class="fall" d="M590,690C588,720 586,748 580,776H620C614,748 612,720 610,690Z" fill="url(#waterfall)"/>'
            f'<g class="falllines">{flecks}</g>'
            '<ellipse class="pool" cx="600" cy="784" rx="80" ry="16" fill="#8FC3D2"/><ellipse class="pool" cx="590" cy="781" rx="40" ry="5" fill="#D8EEF2"/>'
            f'<g class="streams">{"".join(streams)}</g>'
            '<g class="mist"><circle cx="584" cy="776" r="9"/><circle cx="604" cy="774" r="11"/><circle cx="620" cy="778" r="8"/></g></g>')


def centerpiece_svg():
    s = [f'<svg class="cpsvg" viewBox="0 0 {CPW} {CPH}" aria-hidden="true" overflow="visible"><defs>'
         '<pattern id="bricks2" width="14" height="6" patternUnits="userSpaceOnUse"><path d="M0,5.6H14M0,2.6H14M3.5,0V2.6M10.5,3V5.6" style="stroke:#8E4128" stroke-width=".8" opacity=".5" fill="none"/></pattern>'
         '<linearGradient id="waterfall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#CFE8EE"/><stop offset="1" stop-color="#8FC3D2"/></linearGradient>'
         '<filter id="softshadow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'
         '</defs><g filter="url(#paint)">']
    s.append('<g class="bshadow"><ellipse cx="600" cy="712" rx="560" ry="34" fill="#1b2a1a" opacity=".2"/><ellipse cx="600" cy="706" rx="470" ry="20" fill="#1b2a1a" opacity=".16"/></g>')
    s.append(river())
    s.append(f'<g class="rh"><g>{page_lines(1)}</g><g class="lawn">{book_lawn(1)}</g><g class="pf">{book_flowers(1, 42)}</g><g class="sprigR">{sprigs(1, 52)}</g></g>')
    s.append(f'<g class="lh"><g>{page_lines(-1)}</g><g class="lawn">{book_lawn(-1)}</g><g class="pf">{book_flowers(-1, 41)}</g><g class="sprigL">{sprigs(-1, 51)}</g></g>')
    s.append(f'<path class="notch" fill="{COVER}" d="M590,688L600,704L610,688Z"/>')
    s.append(f'<g class="pu house"><g transform="translate(260 188)">{house_photo()}</g></g>')
    s.append(f'<g class="pu tree cm1"><g transform="translate(260 188)">{crape(252, 386, 5, 3)}</g></g>')
    s.append(f'<g class="pu tree cm2"><g transform="translate(260 188)">{crape(428, 386, 18, 4)}</g></g>')
    s.append(f'<g class="pu lamp">{lamp_post(938, 576)}<g transform="translate(918 417) scale(.12)">{robin_body()}</g></g>')
    s.append(f'<g class="seam">{seam_sprigs()}</g>')
    # the spine and shadows of the closed, upright book; only seen before it opens
    s.append(f'<g class="spine"><ellipse cx="610" cy="650" rx="170" ry="14" fill="#1b2a1a" opacity=".2" filter="url(#softshadow)"/>'
             f'<path fill="#1b2a1a" opacity=".12" filter="url(#softshadow)" d="M706,96L730,110L736,600L712,610Z"/>'
             f'<path fill="{COVER}" d="M494,588C494,632 540,654 600,654C660,654 706,632 706,588C682,602 642,608 600,608C558,608 518,602 494,588Z"/>'
             f'<path fill="#fff" opacity=".16" d="M512,604C540,628 600,636 640,632C600,630 552,622 512,604Z"/></g>')
    s.append("</g></svg>")
    return "".join(s)

def rabbit(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({n2(s)})"><ellipse cx="0" cy="14" rx="18" ry="4" fill="#1b2a1a" opacity=".18"/>'
            '<ellipse fill="#A88E74" cx="2" cy="2" rx="15" ry="12"/><circle fill="#A88E74" cx="-11" cy="-8" r="8"/>'
            '<ellipse fill="#A88E74" cx="-14" cy="-22" rx="3" ry="10" transform="rotate(-12 -14 -22)"/><ellipse fill="#A88E74" cx="-8" cy="-22" rx="3" ry="10" transform="rotate(10 -8 -22)"/>'
            '<ellipse fill="#E8C6C0" cx="-8" cy="-22" rx="1.2" ry="6" transform="rotate(10 -8 -22)"/>'
            '<circle fill="#F4EEE4" cx="16" cy="2" r="4"/><circle fill="#2a1e17" cx="-14" cy="-9" r="1.4"/></g>')


def eden_border():
    """Front border for the Eden hero, with a gap in the middle where the river runs out."""
    rr = random.Random(23)
    w, h = 1600, 300
    back, mounds, flowers = [], [], []

    def prof(x):
        d = abs(x - w / 2)
        if d < 150:
            return 30
        return min(240, 40 + (d - 150) * .5)

    x = -30
    while x < w + 30:
        hgt = prof(x) * rr.uniform(.8, 1.1)
        if hgt > 90:
            kd = rr.choice(["fx", "hh", "lv", "al", "lv"])
            base = h - 24
            if kd == "fx":
                back.append(use("fx", x, base, rr.uniform(-6, 6), hgt / 210))
            elif kd == "hh":
                back.append(use(rr.choice(["hhP", "hhW", "hhA"]), x, base, rr.uniform(-5, 5), hgt / 250))
            elif kd == "lv":
                for _ in range(rr.randint(4, 6)):
                    back.append(use(rr.choice(["lv1", "lv2", "lv3"]), x + rr.uniform(-14, 14), base, rr.uniform(-14, 14), hgt / 120 * rr.uniform(.75, 1)))
            else:
                for _ in range(2):
                    xx = x + rr.uniform(-12, 12)
                    top = base - hgt * rr.uniform(.8, 1)
                    back.append(f'<path class="s-l2" stroke-width="2.4" d="M{n(xx)},{base}Q{n(xx + rr.uniform(-8, 8))},{n((base + top)/2)} {n(xx)},{n(top)}"/>' + use("al", xx, top, 0, rr.uniform(.8, 1.05)))
        x += rr.uniform(26, 48)
    x = -40
    while x < w + 40:
        p = prof(x)
        top = h - 24 - p * .5
        for _ in range(rr.randint(6, 10) if p > 60 else 2):
            mounds.append(use(rr.choice(["lfA", "lfB", "lfE"]), x + rr.uniform(-26, 26), rr.uniform(top, h - 6) + 18, rr.uniform(-170, -10), rr.uniform(.55, 1.0) * (1 if p > 60 else .45)))
        if p > 60 and rr.random() < .8:
            flowers.append(use(rr.choice(["roP", "roP", "roW", "roA"]), x + rr.uniform(-18, 18), top + rr.uniform(6, 40), rr.uniform(0, 70), rr.uniform(.8, 1.25)))
        if rr.random() < .5:
            flowers.append(use(rr.choice(["dsW", "dsB", "dsP"]), x + rr.uniform(-26, 26), top + rr.uniform(16, 50), rr.uniform(0, 60), rr.uniform(.55, .85)))
        x += rr.uniform(40, 62)
    ground = f'<path class="l1" d="M-40,{h-22}H{w/2 - 120}C{w/2 - 60},{h-14} {w/2 + 60},{h-14} {w/2 + 120},{h-22}H{w+40}V{h+20}H-40Z"/>'
    return (f'<svg class="front" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
            f'<g filter="url(#paint)">{"".join(back)}{"".join(mounds)}{"".join(flowers)}{ground}</g></svg>')


# ---------------------------------------------------------------- the intimate garden around the book
LEAVES = ["#5E7F58", "#6F8F63", "#4F7050", "#7F9C6E", "#8EAA7A"]
LEAVES_DARK = ["#3E5E3E", "#47684A", "#355336", "#56764F"]
LIGHT = ["#B9CC9A", "#CBD9AA", "#DCE5BE"]


def dabs(rr, cx, cy, rx, ry, count, cols, rmin, rmax, squash=.78):
    out = []
    for _ in range(count):
        a = rr.uniform(0, 2 * math.pi)
        d = math.sqrt(rr.random())
        x, y = cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d
        r = rr.uniform(rmin, rmax)
        out.append(f'<ellipse fill="{rr.choice(cols)}" cx="{n(x)}" cy="{n(y)}" rx="{n(r)}" ry="{n(r*squash)}" transform="rotate({rr.randint(-40, 40)} {n(x)} {n(y)})"/>')
    return "".join(out)


def blob_path(rr, cx, cy, rx, ry, k=30, jitter=.12, scallop=.05):
    pts = []
    for i in range(k):
        a = 2 * math.pi * i / k
        r = 1 + rr.uniform(-jitter, jitter) + (scallop if i % 2 else -scallop)
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    def mid(p, q):
        return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    m0 = mid(pts[-1], pts[0])
    d = f"M{n(m0[0])},{n(m0[1])}"
    for i in range(k):
        p, m = pts[i], mid(pts[i], pts[(i + 1) % k])
        d += f"Q{n(p[0])},{n(p[1])} {n(m[0])},{n(m[1])}"
    return d + "Z"


FOLIAGE = {
    "dark": ("#3F5F42", "dabM1", "dabD2"),
    "mid": ("#5F8158", "dabL2", "dabD1"),
    "light": ("#88A679", "dabL1", "dabM1"),
    "pale": ("#A7BF94", "dabL3", "dabL2"),
}


def foliage(rr, cx, cy, rx, ry, tone="mid"):
    base, lightpat, darkpat = FOLIAGE[tone]
    return (f'<path fill="{base}" d="{blob_path(rr, cx, cy, rx, ry)}"/>'
            f'<path fill="url(#{darkpat})" opacity=".75" d="{blob_path(rr, cx + rx*.05, cy + ry*.22, rx*.9, ry*.72)}"/>'
            f'<path fill="url(#{lightpat})" opacity=".9" d="{blob_path(rr, cx - rx*.16, cy - ry*.2, rx*.66, ry*.58)}"/>')


def blooms(rr, cx, cy, rx, ry, count, cols, rmin, rmax):
    out = []
    for _ in range(count):
        a = rr.uniform(0, 2 * math.pi)
        d = math.sqrt(rr.random())
        x, y = cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d
        r = rr.uniform(rmin, rmax)
        c1, c2 = rr.choice(cols)
        out.append(f'<circle fill="{c1}" cx="{n(x)}" cy="{n(y)}" r="{n(r)}"/><circle fill="{c2}" cx="{n(x - r*.25)}" cy="{n(y - r*.3)}" r="{n(r*.55)}"/>')
    return "".join(out)


SOFT_FLOWERS = [("#E7AFC0", "#F6D5DE"), ("#F6F0E4", "#FFFFFF"), ("#D9879E", "#EFB7C6"), ("#F3D9C4", "#FBEBDD")]


def rotunda(x, base, sc):
    cols = "".join(f'<rect fill="#F4F0E6" x="{c-3}" y="-58" width="6" height="58"/>' for c in (-30, -15, 0, 15, 30))
    return (f'<g transform="translate({x} {base}) scale({sc})"><rect fill="#E8E2D2" x="-44" y="-6" width="88" height="8"/>'
            f'<rect fill="#D9D1BE" x="-40" y="-60" width="80" height="58" opacity=".5"/>{cols}'
            '<rect fill="#F4F0E6" x="-44" y="-68" width="88" height="10"/><path fill="#ECE6D8" d="M-36,-68C-36,-96 36,-96 36,-68Z"/>'
            '<path fill="#fff" opacity=".5" d="M-28,-70C-26,-88 -6,-92 2,-91C-10,-86 -20,-80 -22,-70Z"/></g>')


def garden_back():
    rr = random.Random(301)
    s = ['<svg class="gback" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
         '<defs><radialGradient id="lightgap" cx="800" cy="300" r="640" gradientUnits="userSpaceOnUse">'
         '<stop offset="0" stop-color="#FBF6E2"/><stop offset=".4" stop-color="#EFF1D8"/><stop offset=".72" stop-color="#CBD8B2"/><stop offset="1" stop-color="#A3BA90"/></radialGradient>'
         '<filter id="dof" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="1.6"/></filter></defs>'
         '<rect width="1600" height="1000" fill="url(#lightgap)"/><g filter="url(#dof)">']
    # far, pale masses close to the light
    for (cx, cy, rx, ry) in [(520, 330, 150, 120), (1080, 330, 150, 120), (640, 520, 140, 80), (960, 520, 140, 80), (420, 470, 120, 90), (1180, 470, 120, 90)]:
        s.append(foliage(rr, cx, cy, rx, ry, "pale"))
    s.append(rotunda(420, 642, .9))
    # nearer walls of green on both sides and the top corners
    for (cx, cy, rx, ry, tone) in [(330, 320, 220, 180, "light"), (1270, 320, 220, 180, "light"), (440, 110, 220, 110, "pale"), (1160, 110, 220, 110, "pale"),
                                   (150, 220, 230, 210, "mid"), (1450, 220, 230, 210, "mid"), (230, 560, 220, 120, "mid"), (1370, 560, 220, 120, "mid"),
                                   (40, 120, 280, 260, "dark"), (1560, 120, 280, 260, "dark"), (20, 520, 200, 300, "dark"), (1580, 520, 200, 300, "dark"),
                                   (40, 800, 160, 200, "dark"), (1560, 800, 160, 200, "dark")]:
        s.append(foliage(rr, cx, cy, rx, ry, tone))
    # distant flowering shrubs on a soft lawn
    s.append('<path fill="#A9C38C" d="M-20,640C300,622 600,630 800,634C1000,630 1300,622 1620,640V1000H-20Z"/>')
    for (cx, cy, rx, ry) in [(260, 640, 230, 62), (630, 652, 140, 40), (970, 652, 140, 40), (1340, 640, 230, 62)]:
        s.append(foliage(rr, cx, cy, rx, ry, "light"))
        s.append(blooms(rr, cx, cy - 10, rx * .85, ry * .6, int(rx / 5), SOFT_FLOWERS, 3, 6))
    s.append("</g></svg>")
    return "".join(s)

def old_trunk(x, side, seed):
    """A big old garden tree near the edge: the trunk disappears into its own canopy."""
    rr = random.Random(seed)
    sx = side
    d = (f"M{x - 48*sx},1000C{x - 40*sx},820 {x - 30*sx},560 {x - 30*sx},380C{x - 30*sx},300 {x - 26*sx},220 {x - 20*sx},150"
         f"L{x + 18*sx},150C{x + 22*sx},230 {x + 30*sx},300 {x + 32*sx},380C{x + 34*sx},560 {x + 42*sx},820 {x + 52*sx},1000Z")
    s = [f'<path fill="none" stroke="#4E3D30" stroke-width="20" stroke-linecap="round" d="M{x + 20*sx},420C{x + 70*sx},360 {x + 120*sx},320 {x + 190*sx},280"/>',
         f'<path fill="none" stroke="#4E3D30" stroke-width="12" stroke-linecap="round" d="M{x - 10*sx},330C{x - 50*sx},280 {x - 70*sx},230 {x - 90*sx},190"/>',
         f'<path fill="#5A4636" d="{d}"/>',
         f'<path fill="none" stroke="#7A634F" stroke-width="5" stroke-linecap="round" d="M{x - 18*sx},990C{x - 14*sx},800 {x - 8*sx},560 {x - 8*sx},300" opacity=".7"/>',
         f'<path fill="none" stroke="#3E3026" stroke-width="5" stroke-linecap="round" d="M{x + 26*sx},990C{x + 22*sx},800 {x + 20*sx},560 {x + 22*sx},320" opacity=".6"/>']
    for _ in range(9):
        y = rr.uniform(460, 960)
        s.append(f'<path fill="none" stroke="#3E3026" stroke-width="2" stroke-linecap="round" d="M{n(x - 26*sx + rr.uniform(-6, 6))},{n(y)}q{n(sx*rr.uniform(8, 18))},{n(rr.uniform(-6, 6))} {n(sx*rr.uniform(20, 40))},{n(rr.uniform(-4, 4))}" opacity=".55"/>')
    # its canopy, dark underneath and catching light on top
    s.append(foliage(rr, x + 40 * sx, 180, 250, 190, "dark") + foliage(rr, x + 190 * sx, 270, 170, 110, "mid") + foliage(rr, x + 70 * sx, 110, 170, 90, "mid")
             + foliage(rr, x + 150 * sx, 200, 110, 70, "light"))
    s.append(foliage(rr, x - 10 * sx, 940, 80, 90, "dark"))
    return "".join(s)

def bench(x, base, sc):
    slats = "".join(f'<rect fill="#9A6A42" x="-70" y="{-44 + k*10}" width="140" height="7" rx="2"/>' for k in range(3))
    return (f'<g transform="translate({x} {base}) scale({sc})"><ellipse cx="0" cy="4" rx="84" ry="8" fill="#1b2a1a" opacity=".2"/>'
            f'<path stroke="#3B3430" stroke-width="5" fill="none" d="M-62,0V-30M62,0V-30M-56,-2L-50,-22M56,-2L50,-22"/>{slats}'
            '<rect fill="#A8774C" x="-74" y="-22" width="148" height="9" rx="2"/><rect fill="#8A5C38" x="-74" y="-14" width="148" height="4"/>'
            '<path stroke="#3B3430" stroke-width="4" fill="none" d="M-72,-22C-80,-30 -78,-40 -70,-40M72,-22C80,-30 78,-40 70,-40"/></g>')


def rose_bush(rr, cx, cy, rx, ry, rose_ids, n_roses):
    s = [foliage(rr, cx, cy, rx, ry, "mid"), foliage(rr, cx - rx*.1, cy - ry*.25, rx*.7, ry*.55, "light")]
    for _ in range(n_roses):
        a = rr.uniform(0, 2 * math.pi)
        d = math.sqrt(rr.random())
        x, y = cx + math.cos(a) * rx * d * .9, cy + math.sin(a) * ry * d * .8 - ry * .12
        s.append(use(rr.choice(rose_ids), x, y, rr.uniform(0, 90), rr.uniform(.45, .85)))
    for _ in range(n_roses):
        a = rr.uniform(0, 2 * math.pi)
        d = math.sqrt(rr.random())
        x, y = cx + math.cos(a) * rx * d * .95, cy + math.sin(a) * ry * d * .9
        s.append(f'<ellipse fill="{rr.choice(["#C8486A", "#E7A3B6", "#F4EBDD"])}" cx="{n(x)}" cy="{n(y)}" rx="2.8" ry="4" transform="rotate({rr.randint(-30, 30)} {n(x)} {n(y)})"/>')
    return "".join(s)

def garden_mid():
    rr = random.Random(302)
    s = ['<svg class="gmid" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><g filter="url(#paint)">']
    # lawn with dappled light
    s.append('<g class="glawn"><path fill="#86AD62" d="M-20,672C300,654 600,662 800,668C1000,662 1300,654 1620,672V1000H-20Z"/>')
    for _ in range(26):
        x, y = rr.uniform(0, 1600), rr.uniform(690, 980)
        sc = .5 + (y - 660) / 500
        s.append(f'<ellipse fill="#B4D083" opacity=".55" cx="{n(x)}" cy="{n(y)}" rx="{n(rr.uniform(30, 80)*sc)}" ry="{n(rr.uniform(6, 14)*sc)}"/>')
    for _ in range(14):
        x, y = rr.uniform(0, 1600), rr.uniform(700, 980)
        s.append(f'<ellipse fill="#6A9449" opacity=".45" cx="{n(x)}" cy="{n(y)}" rx="{n(rr.uniform(40, 110))}" ry="{n(rr.uniform(8, 16))}"/>')
    # a soft path winding away on the left
    s.append('<path fill="#E5DABC" d="M-20,1000C120,900 300,820 400,760C460,724 500,700 560,684L586,688C540,704 500,728 450,770C350,850 210,930 120,1000Z"/>'
             '<path fill="#F3EBD3" opacity=".7" d="M60,990C180,900 320,820 420,762C470,734 510,712 560,694L566,696C520,716 480,740 432,772C330,840 200,920 100,990Z"/></g>')
    # old trees framing the garden
    s.append(f'<g class="trL">{old_trunk(120, 1, 11)}</g><g class="trR">{old_trunk(1480, -1, 12)}</g>')
    # rose bushes and flowering shrubs either side
    s.append('<g class="bu" style="--d:0s">' + use("fx", 300, 700, -4, 1.2) + use("fx", 340, 706, 6, 1.0) + rose_bush(rr, 300, 720, 210, 110, ["roP", "roP", "roW", "roA"], 34) + '</g>')
    s.append('<g class="bu" style="--d:.15s">' + use("fx", 1290, 704, 4, 1.15) + use("fx", 1250, 708, -6, .95) + rose_bush(rr, 1300, 724, 220, 116, ["roW", "roP", "roA", "roW"], 34) + '</g>')
    s.append('<g class="bu" style="--d:.3s">' + rose_bush(rr, 520, 770, 110, 60, ["roA", "roW"], 12) + '</g>')
    s.append('<g class="bu" style="--d:.4s">' + rose_bush(rr, 1080, 774, 110, 60, ["roP", "roW"], 12) + '</g>')
    s.append('<g class="gextra">' + bench(1390, 806, .9) + rabbit(560, 846, 1.1) + rabbit(1040, 852, 1.0) + '</g>')
    s.append("</g></svg>")
    return "".join(s)


def bough(side, seed):
    """Overhanging leaves and climbing roses from the top corners."""
    rr = random.Random(seed)
    s = [f'<svg class="bough" viewBox="0 0 640 620" aria-hidden="true"><g filter="url(#paint)">']
    s.append('<path fill="none" stroke="#4E3D30" stroke-width="18" stroke-linecap="round" d="M-30,30C120,40 260,70 400,40C470,26 540,40 640,16"/>'
             '<path fill="none" stroke="#4E3D30" stroke-width="9" stroke-linecap="round" d="M140,46C170,120 150,220 200,300M330,60C360,110 350,170 380,220"/>')
    for (cx, cy, rx, ry, tone) in [(70, 50, 170, 100, "dark"), (260, 60, 170, 70, "mid"), (470, 30, 170, 50, "mid"), (40, 230, 100, 170, "mid"),
                                   (190, 230, 80, 90, "light"), (380, 160, 70, 60, "light"), (140, 60, 120, 50, "light")]:
        s.append(foliage(rr, cx, cy, rx, ry, tone))
    for (x, y, k) in [(40, 150, 6), (120, 130, 5), (210, 120, 6), (300, 100, 4), (190, 300, 4), (60, 340, 5), (380, 220, 3), (480, 70, 3)]:
        for _ in range(k):
            s.append(use(rr.choice(["roP", "roP", "roW", "roA"]), x + rr.uniform(-30, 30), y + rr.uniform(-24, 24), rr.uniform(0, 90), rr.uniform(.45, .8)))
    for x in (30, 90, 170, 250, 350, 430):
        L = rr.uniform(120, 260)
        s.append(f'<path fill="none" stroke="#4F7050" stroke-width="1.6" d="M{x},60C{x + 10},{60 + L*.4} {x - 10},{60 + L*.7} {x + 4},{60 + L}"/>')
        for t in frange(.2, 1, .16):
            s.append(use(rr.choice(["lfB", "lfC"]), x + rr.uniform(-6, 6), 60 + L * t, rr.uniform(40, 140), .2))
        s.append(use("roW", x + 4, 60 + L, 0, .38))
    s.append("</g></svg>")
    return "".join(s)

def seam_sprigs():
    """Leaves and flowers poking out between the pages of the closed, upright book: along both page edges and the middle."""
    rr = random.Random(404)
    s = []
    for side in (-1, 1):
        y = 150 + (0 if side > 0 else 40)
        while y < 540:
            ex = 600 + side * (652 - 600 + (y - 60) / 530 * 44)
            out_a = 0 if side > 0 else 180
            s.append(use(rr.choice(["lfB", "lfC", "lfA"]), ex - side * 8, y, out_a + side * rr.uniform(-28, 18), rr.uniform(.32, .44)))
            s.append(use(rr.choice(["lfB", "lfC"]), ex - side * 8, y + 6, out_a + side * rr.uniform(20, 40), rr.uniform(.24, .32)))
            pick = rr.random()
            if pick < .4:
                s.append(use(rr.choice(["roP", "roW", "roA"]), ex + side * rr.uniform(16, 24), y + rr.uniform(-4, 4), rr.uniform(0, 90), rr.uniform(.42, .52)))
            elif pick < .7:
                s.append(use(rr.choice(["dsW", "dsP"]), ex + side * rr.uniform(18, 26), y - 4, rr.uniform(0, 60), .4))
            else:
                s.append(use("lv2", ex - side * 6, y + 4, side * rr.uniform(60, 80), .44))
            y += rr.uniform(78, 110)
    for y in (230, 380, 500):
        s.append(use(rr.choice(["dsW", "roW"]), 600, y, rr.uniform(0, 60), .3))
    return "".join(s)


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


# ---------------------------------------------------------------- featured books: The Gospel Series (Vessel Books)
# Covers in books/ are the right half (front cover) of each full wrap, at 480 and 960 wide.
# Each Amazon link was checked against its product title on Dec 12, 2026.
SERIES = "https://www.amazon.com/dp/B0FN7XZLYY?binding=paperback"
FEATURED = [
    dict(slug="matthew", name="Matthew", vol="I", asin="B0FG7H8XLQ", c="#DCB1BC", cd="#8E4058", t=-.8,
         line="The Gospel of the promised King.", flowers="red and pink roses"),
    dict(slug="mark", name="Mark", vol="II", asin="B0FNL7HP56", c="#518E6D", cd="#2F6B4C", t=.6,
         line="The Gospel of the Servant who came to give His life.", flowers="white roses and eucalyptus"),
    dict(slug="luke", name="Luke", vol="III", asin="B0FTWVQBR2", c="#8C9FC3", cd="#475E92", t=-.5,
         line="The Gospel of the Savior who came to seek and to save the lost.", flowers="blue hydrangeas and bluebells"),
    dict(slug="john", name="John", vol="IV", asin="B0FTXBPDLY", c="#F6E09E", cd="#7A5808", t=.8,
         line="The Gospel of the Word made flesh.", flowers="yellow roses and a butterfly"),
]


def featured_books():
    out = []
    for i, b in enumerate(FEATURED):
        url = f"https://www.amazon.com/dp/{b['asin']}"
        pot = ""
        if i == 0:
            pot = f'<span class="pot pot-l" aria-hidden="true">{shelf_pot(31, "l")}</span>'
        elif i == len(FEATURED) - 1:
            pot = f'<span class="pot pot-r" aria-hidden="true">{shelf_pot(32, "r")}</span>'
        out.append(f'''<li class="bk" style="--c:{b["c"]};--cd:{b["cd"]};--t:{b["t"]}deg">
<div class="bk-stage">{pot}<span class="bk-niche" aria-hidden="true"></span><span class="bk-book"><picture><source type="image/webp" srcset="books/{b["slug"]}-480.webp 480w, books/{b["slug"]}-960.webp 960w" sizes="(max-width:860px) 44vw, 240px"><img src="books/{b["slug"]}-480.jpg" srcset="books/{b["slug"]}-480.jpg 480w, books/{b["slug"]}-960.jpg 960w" sizes="(max-width:860px) 44vw, 240px" width="960" height="1232" loading="lazy" decoding="async" alt="Cover of Holy Bible Word Search, The Gospel Series, Volume {b["vol"]}, {b["name"]}, with {b["flowers"]}."></picture><span class="bk-tag" aria-hidden="true">Shop on Amazon</span></span></div>
<div class="bk-meta"><span class="bk-vol">Vol. {b["vol"]}</span><h3>{b["name"]}</h3><p>{b["line"]}</p>
<a class="bk-link" href="{url}" target="_blank" rel="noopener">Shop {b["name"]}<span class="vh"> on Amazon</span>{ICON_ARROW}</a></div>
</li>''')
    return "\n".join(out)


def shelf_pot(seed, side):
    """A small terracotta pot with a rose bush that sits on the end of the book shelf.
    The pot stands on y=200; trailing leaves fall over the shelf edge on the side that faces the books."""
    rr = random.Random(seed)
    roses = ["roP", "roP", "roW", "roP"] if side == "l" else ["roA", "roW", "roA", "roW"]
    inner = 1 if side == "l" else -1
    s = ['<svg viewBox="0 0 200 200" overflow="visible" aria-hidden="true"><g filter="url(#paint)">']
    # stems
    tops = []
    for _ in range(6):
        tx, ty = 100 + rr.uniform(-52, 52), 70 + rr.uniform(-26, 30)
        tops.append((tx, ty))
        s.append(f'<path class="s-l1" stroke-width="3" d="M{n(100 + rr.uniform(-8, 8))},150Q{n((100 + tx) / 2 + rr.uniform(-10, 10))},{n((150 + ty) / 2 + 16)} {n(tx)},{n(ty)}"/>')
    # leaves: dark at the back, light at the front
    pts = []
    for _ in range(34):
        a, r = rr.uniform(0, 2 * math.pi), math.sqrt(rr.random())
        pts.append((100 + math.cos(a) * r * 64, 104 + math.sin(a) * r * 46))
    pts.sort(key=lambda p: p[1])
    for k, (x, y) in enumerate(pts):
        lid = "lfA" if k < 12 else ("lfB" if k < 24 else "lfC")
        s.append(use(lid, x, y, rr.uniform(0, 360), rr.uniform(.3, .46)))
    # trailing stem over the shelf edge, toward the books
    sx0 = 100 + inner * 44
    tr = [(sx0 + inner * t * 34, 150 + t * t * 92) for t in frange(0, 1, .125)]
    s.append('<path class="s-l2" stroke-width="2.2" d="M' + " ".join(f"{n(x)},{n(y)}" for x, y in tr) + '"/>')
    for k, (x, y) in enumerate(tr[1:]):
        s.append(use(rr.choice(["lfB", "lfC"]), x, y, (20 if inner > 0 else 160) + rr.uniform(-40, 40) + (k % 2) * (70 * -inner), rr.uniform(.2, .28)))
    # roses
    for k, (x, y) in enumerate(sorted(tops, key=lambda p: p[1])):
        s.append(use(roses[k % len(roses)], x, y, rr.uniform(0, 90), rr.uniform(.72, .95)))
    # the pot
    s.append('<ellipse class="soil" cx="100" cy="151" rx="46" ry="6"/>'
             '<path class="tc" d="M58,158H142L133,200H67Z"/>'
             '<path class="tc2" opacity=".45" d="M58,158H142L141,164H59Z"/>'
             '<path fill="#fff" opacity=".16" d="M70,166H80L76,196H72Z"/>'
             '<rect class="tc2" x="52" y="146" width="96" height="14" rx="3"/>'
             '<rect fill="#fff" opacity=".18" x="56" y="148" width="88" height="3" rx="1.5"/>')
    s.append("</g></svg>")
    return "".join(s)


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
        "@@G_BACK@@": garden_back(),
        "@@G_MID@@": garden_mid(),
        "@@CENTER@@": centerpiece_svg(),
        "@@FRONT@@": eden_border(),
        "@@BOUGH_L@@": bough(-1, 5),
        "@@BOUGH_R@@": bough(1, 6),
        "@@FRINGE1@@": fringe_svg(15),
        "@@FRINGE2@@": fringe_svg(16),
        "@@GARLAND@@": garland_svg(17),
        "@@PACKETS@@": packets(),
        "@@FEATURED@@": featured_books(),
        "@@SERIES@@": SERIES,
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
