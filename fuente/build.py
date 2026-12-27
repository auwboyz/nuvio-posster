#!/usr/bin/env python3
"""Genera las portadas de terror (1000x1500) a partir de dibujos vectoriales propios.
Uso: python3 build.py [salida] [nombre ...]"""
import math, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
W, H = 1000, 1500
R = random.Random()

def p(pts, fill, extra=""):
    return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)}Z" fill="{fill}" {extra}/>'
def path(d, fill, extra=""): return f'<path d="{d}" fill="{fill}" {extra}/>'
def circ(x, y, r, fill, extra=""): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'
def ell(x, y, a, b, fill, extra=""): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{fill}" {extra}/>'
def rect(x, y, w, h, fill, extra=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'
def line(pts, col, w, extra=""):
    return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def g(s, tr="", extra=""): return f'<g transform="{tr}" {extra}>{s}</g>'
def fog(y, op=.35, col="#fff", h=60):
    return "".join(ell(R.randint(0, W), y+R.randint(-30, 30), R.randint(300, 560), h*R.uniform(.5, 1), col, f'opacity="{op*R.uniform(.4,1):.2f}" filter="url(#b40)"') for _ in range(6))
def ridge(y, amp, fill, rough=6, seed=1):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(4)]
    pts = [(0, H)]
    for x in range(0, W+1, 10):
        pts.append((x, y + amp*(math.sin(x/190+ph[0])*.6 + math.sin(x/83+ph[1])*.3) + r.uniform(-rough, rough)))
    return p(pts+[(W, H)], fill)
def pine(x, y, h, fill):
    w = h*.2; L, Rr = [], []; n = 9
    for i in range(n):
        t = i/n; a = (t+.12)*w*1.15
        L += [(x-a*R.uniform(.8, 1.15), y-h+h*(t+1/n)*.95), (x-a*.45, y-h+h*(t+1/n)*.93)]
        Rr += [(x+a*R.uniform(.8, 1.15), y-h+h*(t+1/n)*.95), (x+a*.45, y-h+h*(t+1/n)*.93)]
    return p([(x, y-h)]+Rr+[(x+w*.1, y+20), (x-w*.1, y+20)]+L[::-1], fill)
def pines(y, lo, hi, fill, step=48, gap=None):
    s = ""; x = -20
    while x < W+30:
        if not gap or not gap[0] < x < gap[1]: s += pine(x, y+R.randint(0, 24), R.randint(lo, hi), fill)
        x += R.randint(int(step*.5), int(step*1.4))
    return s
def tree(x, y, ln, ang, w, fill, depth=8, spread=.42):
    if depth == 0 or ln < 6: return ""
    x2, y2 = x+math.cos(ang)*ln, y+math.sin(ang)*ln
    m = ((x+x2)/2+R.uniform(-.09, .09)*ln, (y+y2)/2+R.uniform(-.09, .09)*ln)
    s = line([(x, y), m, (x2, y2)], fill, max(w, 1.6))
    for k in range(2 if R.random() < .72 else 3):
        s += tree(x2, y2, ln*R.uniform(.66, .84), ang+(-1 if k % 2 == 0 else 1)*R.uniform(.15, spread*1.7), w*.66, fill, depth-1, spread)
    return s
def stars(n, ymax, col="#fff"):
    return "".join(circ(R.randint(0, W), R.randint(0, ymax), R.uniform(.8, 2.4), col, f'opacity="{R.uniform(.3,.9):.2f}"') for _ in range(n))
def bat(x, y, s, fill, rot=0):
    d = "M0 -6 L5 -16 L9 -7 C30 -34 62 -36 100 -20 C84 -12 78 2 78 14 C66 2 54 2 46 14 C38 4 26 6 20 18 C14 12 6 14 0 24 C-6 14 -14 12 -20 18 C-26 6 -38 4 -46 14 C-54 2 -66 2 -78 14 C-78 2 -84 -12 -100 -20 C-62 -36 -30 -34 -9 -7 L-5 -16Z"
    return g(path(d, fill), f"translate({x} {y}) rotate({rot}) scale({s})")
def man(x, y, h, fill, coat=True):
    """Figura de pie, vista de espaldas; y = suelo."""
    k = h/200
    d = "M0 -200 C13 -200 19 -190 18 -177 C17 -167 12 -161 10 -157 C24 -152 36 -146 39 -132 L46 -72 C47 -64 38 -62 36 -70 L30 -112 L34 -44 L20 -44 L19 0 L4 0 L1 -44 L-1 -44 L-4 0 L-19 0 L-20 -44 L-34 -44 L-30 -112 L-36 -70 C-38 -62 -47 -64 -46 -72 L-39 -132 C-36 -146 -24 -152 -10 -157 C-12 -161 -17 -167 -18 -177 C-19 -190 -13 -200 0 -200Z"
    return g(path(d, fill), f"translate({x} {y}) scale({k})")
def cloak(x, y, h, fill):
    k = h/200
    return g(path("M0 -200 C16 -198 24 -182 22 -164 C34 -150 40 -120 44 -80 L58 0 L-58 0 L-44 -80 C-40 -120 -34 -150 -22 -164 C-24 -182 -16 -198 0 -200Z", fill), f"translate({x} {y}) scale({k})")

# ---------- escenas: cada una recibe (cielo1, cielo2, luz, tinta) ----------
def peliculas(a, b, c, k):
    s = rect(120, 250, 760, 460, c, 'filter="url(#b40)" opacity=".7"') + rect(140, 270, 720, 420, c)
    s += p([(140, 690), (860, 690), (1100, 1500), (-100, 1500)], c, 'opacity=".16"')
    s += man(500, 1010, 520, k)
    for i, y in enumerate((930, 1060, 1210)):
        w = 116+i*34; x0 = 500-w*5.5+(i % 2)*w/2; col = ("#4a0c10", "#2c070b", k)[i]
        for j in range(12):
            x = x0+j*w
            s += f'<rect x="{x+5:.0f}" y="{y}" width="{w-10}" height="420" rx="{w*.27:.0f}" fill="{col}"/>'
    return s
def series(a, b, c, k):
    def tv(x, y, w, h, scr, inner=""):
        t = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="{k}"/>'
        t += f'<rect x="{x+26}" y="{y+26}" width="{w*.72:.0f}" height="{h-52}" rx="34" fill="{scr}"/>' + inner
        for i in range(2): t += circ(x+w*.88, y+60+i*62, 19, a) + rect(x+w*.88-2.5, y+46+i*62, 5, 18, k)
        for i in range(5): t += rect(x+w*.82, y+h-90+i*13, w*.12, 5, a)
        return t
    s = ell(470, 760, 520, 420, c, 'opacity=".35" filter="url(#b40)"')
    door = rect(300, 640, 240, 330, "#0b1a1c") + p([(385, 690), (470, 672), (470, 962), (385, 940)], c) + man(432, 945, 190, k)
    s += line([(420, 470), (330, 300)], k, 9)+line([(440, 470), (560, 280)], k, 9)+circ(330, 300, 11, k)+circ(560, 280, 11, k)
    s += tv(265, 460, 400, 0+140, "#17383a")
    st = "".join(rect(R.randint(292, 540), R.randint(490, 565), R.randint(6, 26), 4, c, f'opacity="{R.uniform(.2,.9):.2f}"') for _ in range(110)); s += st
    s += tv(170, 590, 620, 430, c)
    s += f'<clipPath id="sc"><rect x="196" y="616" width="446" height="378" rx="34"/></clipPath><g clip-path="url(#sc)">' + rect(196, 616, 446, 378, c) + p([(300, 690), (540, 690), (540, 994), (300, 994)], k) + p([(330, 994), (330, 715), (455, 745), (455, 994)], "#24595a") + circ(438, 875, 8, c) + "".join(rect(196, y, 446, 3, k, 'opacity=".16"') for y in range(616, 996, 10)) + '</g>'
    s += rect(0, 1020, W, 480, k) + p([(196, 1020), (642, 1020), (880, 1500), (-40, 1500)], c, 'opacity=".13"')
    return s
def slasher(a, b, c, k):
    blade = "M500 1180 C410 1010 385 820 385 640 L385 250 L615 250 L615 1010 C590 1080 550 1140 500 1180Z"
    s = f'<clipPath id="bl"><path d="{blade}"/></clipPath>' + path(blade, c, 'filter="url(#b40)" opacity=".5"')
    s += f'<g clip-path="url(#bl)">' + rect(300, 200, 400, 1000, c) + circ(530, 420, 74, "#fff8e6")
    s += p([(380, 800), (420, 770), (470, 780), (620, 740), (620, 1200), (380, 1200)], a)
    s += p([(440, 778), (440, 650), (430, 650), (505, 570), (580, 650), (570, 650), (570, 778)], k) + rect(548, 585, 18, 60, k) + rect(478, 680, 22, 34, c)+rect(518, 680, 22, 34, c)+rect(494, 732, 24, 46, k)
    s += "".join(pine(x, 800, h, k) for x, h in ((402, 190), (598, 230)))
    s += rect(385, 250, 26, 900, "#fff", 'opacity=".35"') + '</g>'
    s += f'<rect x="372" y="222" width="256" height="40" rx="10" fill="#1a0506"/><rect x="408" y="-60" width="184" height="290" rx="34" fill="{k}"/>'
    s += "".join(circ(500, y, 15, c) for y in (40, 160))
    return s
def sobrenatural(a, b, c, k):
    s = stars(120, 800) + ridge(1010, 26, "#120d2b", seed=4) + p([(390, 1010), (610, 1010), (860, 1500), (120, 1500)], c, 'opacity=".5" filter="url(#b12)"')
    s += rect(370, 480, 260, 540, c, 'filter="url(#b40)"') + rect(372, 470, 256, 552, k) + rect(394, 492, 212, 530, "#fffbe8")
    s += p([(394, 492), (300, 440), (300, 1082), (394, 1022)], "#1c1440") + circ(318, 780, 8, c)
    s += man(505, 1022, 300, k)
    for x, y, z in ((190, 640, 1.2), (806, 520, 1.5), (770, 860, .9), (150, 900, .8), (270, 330, .7), (690, 300, .55), (880, 720, .6)):
        n = 7; q = [(math.cos(i*6.283/n)*46*R.uniform(.7, 1.15), math.sin(i*6.283/n)*34*R.uniform(.7, 1.15)) for i in range(n)]
        s += g(p(q, k)+p([q[-3], q[-2], q[-1], (0, -4)], "#7a5cc0", 'opacity=".55"'), f"translate({x} {y}) scale({z})")+rect(x-1.5, y+50*z, 3, 60*z, c, 'opacity=".35"')
    return s + fog(1060, .18, c)
def zombis(a, b, c, k):
    s = circ(500, 560, 330, c, 'filter="url(#b40)" opacity=".5"') + circ(500, 560, 290, c)
    s += ridge(900, 30, "#26331a", seed=2)
    for x, y, r, z in ((130, 900, -9, 1), (300, 870, 5, .8), (720, 868, -6, .85), (880, 900, 10, 1.05)):
        s += g(path("M-52 0 L-52 -110 C-52 -178 52 -178 52 -110 L52 0Z", "#1a2412"), f"translate({x} {y}) rotate({r}) scale({z})")
    s += ridge(1010, 26, k, seed=7)
    hand = "M-30 260 L-24 70 C-40 40 -48 10 -46 -14 L-74 -52 C-80 -64 -66 -74 -57 -64 L-34 -36 L-42 -112 C-42 -126 -24 -128 -22 -114 L-12 -48 L-8 -136 C-7 -150 11 -150 11 -136 L11 -48 L26 -122 C29 -135 46 -131 44 -118 L32 -40 L58 -88 C65 -99 79 -91 74 -80 L46 0 C44 30 36 50 28 70 L34 260Z"
    for x, y, r, z in ((500, 850, 4, 1.55), (270, 960, -16, 1.05), (745, 950, 17, 1.12), (120, 1050, -8, .8), (890, 1060, 12, .78)): s += g(path(hand, k), f"translate({x} {y}) rotate({r}) scale({z})")
    return s + fog(1080, .16, c)
def vampiros(a, b, c, k):
    s = circ(560, 500, 360, c, 'filter="url(#b40)" opacity=".55"') + circ(560, 500, 310, c)
    s += p([(180, 1500), (250, 1120), (330, 1010), (380, 880), (450, 820), (690, 820), (740, 900), (800, 1000), (870, 1140), (930, 1500)], k)
    def tower(x, y, w, h, roof): return rect(x, y-h, w, h+40, k)+p([(x-12, y-h), (x+w/2, y-h-roof), (x+w+12, y-h)], k)
    s += tower(440, 840, 70, 260, 150)+tower(520, 840, 110, 180, 110)+tower(640, 840, 58, 330, 170)+tower(392, 900, 50, 160, 100)+tower(712, 920, 46, 150, 90)+tower(572, 840, 44, 330, 130)
    for x, y in ((468, 640), (660, 560), (586, 560), (556, 720)): s += f'<path d="M{x} {y+34} V{y+10} a8 10 0 0 1 16 0 V{y+34}Z" fill="{c}"/>'
    for x, y, z, r in ((230, 330, 1.5, -14), (350, 520, .7, 8), (820, 260, .8, 14), (150, 620, .62, -4), (880, 610, .95, -12), (700, 220, .45, 0), (430, 250, .5, 10)): s += bat(x, y, z, k, r)
    return s + ridge(1180, 40, k, seed=5) + fog(1090, .13, c)
def casas(a, b, c, k):
    s = circ(690, 420, 190, c, 'filter="url(#b40)" opacity=".5"') + circ(690, 420, 150, c) + ridge(1010, 40, "#1b2436", seed=9)
    s += p([(0, 1500), (0, 1130), (260, 1010), (520, 960), (760, 1000), (1000, 1100), (1000, 1500)], k)
    h = rect(330, 700, 380, 300, k)+p([(306, 706), (400, 560), (640, 560), (734, 706)], k)+rect(330, 520, 120, 480, k)+p([(312, 524), (390, 330), (468, 524)], k)
    h += p([(540, 706), (620, 520), (700, 706)], k)+rect(588, 480, 32, 110, k)+rect(384, 300, 12, 50, k)+rect(300, 880, 440, 14, k)
    for x in (310, 520, 726): h += rect(x, 880, 12, 120, k)
    s += h
    for x, y, w, hh, on in ((372, 580, 36, 66, 1), (372, 740, 36, 70, 0), (500, 740, 40, 74, 0), (604, 630, 32, 52, 0), (604, 740, 40, 74, 0)):
        s += rect(x, y, w, hh, "#ffd36b" if on else "#26324a") + rect(x+w/2-2, y, 4, hh, k) + rect(x, y+hh/2-2, w, 4, k)
    s += rect(372, 580, 36, 66, "#ffd36b", 'filter="url(#b12)" opacity=".7"')
    R.seed(12); s += tree(150, 1090, 190, -1.45, 26, k) + g(tree(900, 1080, 130, -1.7, 18, k))
    for x in range(20, 1000, 56): s += p([(x, 1170), (x, 1086), (x+8, 1066), (x+16, 1086), (x+16, 1170)], k)
    return s + rect(0, 1116, W, 9, k) + fog(1060, .16, c)
def posesion(a, b, c, k):
    s = ell(500, 760, 520, 560, c, 'filter="url(#b40)" opacity=".85"')
    d = "M500 1190 L160 1190 C180 960 260 800 380 740 C350 700 340 640 346 590 C300 560 236 480 246 330 C290 430 350 480 398 486 C430 456 466 446 500 446 C534 446 570 456 602 486 C650 480 710 430 754 330 C764 480 700 560 654 590 C660 640 650 700 620 740 C740 800 820 960 840 1190Z"
    s += path(d, "#3a0d05", 'opacity=".92"') + ell(440, 610, 26, 11, c, 'transform="rotate(14 440 610)"') + ell(560, 610, 26, 11, c, 'transform="rotate(-14 560 610)"')
    s += rect(0, 1160, W, 340, k)
    s += g(path("M0 -170 C18 -170 26 -156 25 -140 C24 -128 18 -120 12 -115 C34 -108 46 -90 48 -60 L58 -14 L74 0 L-74 0 L-58 -14 L-48 -60 C-46 -90 -34 -108 -12 -115 C-18 -120 -24 -128 -25 -140 C-26 -156 -18 -170 0 -170Z", k), "translate(500 1168) scale(1.25)")
    for x in (250, 330, 670, 750): s += rect(x-9, 1104, 18, 60, "#e9d9b8")+ell(x, 1088, 8, 17, "#ffe9a6")+circ(x, 1088, 40, "#ffb347", 'filter="url(#b12)" opacity=".55"')
    return s
def brujas(a, b, c, k):
    s = stars(70, 600) + circ(500, 400, 200, c) + circ(585, 365, 178, a)
    s += fog(930, .3, "#ff8a2a", 90)
    R.seed(5)
    for x, l, an in ((60, 210, -1.35), (940, 220, -1.8), (230, 140, -1.6), (790, 140, -1.52)): s += tree(x, 1120, l, an, l*.13, k)
    s += circ(500, 1000, 230, "#ff8a2a", 'filter="url(#b40)" opacity=".75"')
    for q, col in ((1, "#ff7a1f"), (.66, "#ffc14a"), (.36, "#fff2c4")): s += g(path("M0 0 C-110 -40 -110 -150 -50 -220 C-54 -170 -24 -160 -18 -190 C-10 -250 10 -290 40 -330 C32 -270 60 -240 82 -190 C110 -120 100 -40 0 0Z", col), f"translate(500 1090) scale({q})")
    s += ridge(1085, 12, k, seed=3)
    s += cloak(270, 1130, 330, k)+cloak(735, 1135, 345, k)+cloak(120, 1170, 390, k)+cloak(880, 1175, 400, k)
    for x, r in ((400, 18), (500, 0), (600, -18), (450, -30), (555, 32)): s += g(rect(-70, -9, 140, 18, k), f"translate({x} 1096) rotate({r})")
    return s
def lobos(a, b, c, k):
    s = stars(60, 600) + circ(520, 540, 370, c, 'filter="url(#b40)" opacity=".5"') + circ(520, 540, 330, c)
    for x, y, r in ((400, 450, 46), (640, 620, 64), (600, 380, 28), (430, 680, 34)): s += circ(x, y, r, "#000", 'opacity=".07"')
    s += pines(1010, 120, 250, "#23405a", 40)
    s += p([(0, 1500), (0, 1130), (200, 1060), (330, 985), (440, 960), (720, 965), (790, 1020), (760, 1100), (830, 1240), (1000, 1330), (1000, 1500)], k)
    wolf = ("M676 262 C660 282 640 302 622 320 C608 326 598 332 590 342 C566 338 540 344 514 362 C532 368 546 378 556 392 C540 424 520 466 498 510 "
            "C462 580 424 650 404 730 C386 800 384 870 404 926 C360 944 316 934 284 906 C264 896 246 908 254 928 C276 970 336 990 410 986 L548 986 C552 968 536 958 512 954 "
            "C530 930 548 896 556 862 C568 850 582 846 590 850 C598 892 602 940 604 986 L656 986 C658 970 648 960 638 956 C640 900 646 830 658 766 C680 716 686 650 672 590 "
            "C660 540 652 500 654 462 C660 440 668 424 672 406 C688 384 700 352 706 318 C694 322 682 332 670 346 C668 326 674 304 684 284 C688 272 684 262 676 262Z")
    s += g(path(wolf, k)+line([(470, 600), (452, 560)], k, 10)+line([(436, 660), (414, 626)], k, 10), "translate(28 -18)")
    return s + fog(1080, .15, c)
def criaturas(a, b, c, k):
    s = circ(500, 430, 230, c, 'filter="url(#b40)" opacity=".55"') + circ(500, 430, 185, c)
    def tent(x, y, h, bend, w):
        L, Rr, cups = [], [], ""
        for i in range(41):
            t = i/40; cx = x+bend*math.sin(t*2.7)*h*.34 + bend*t*t*h*.12*math.sin(t*6); cy = y-h*t*(1-.10*t)
            ww = w*(1-t)**.75+3; L.append((cx-ww, cy)); Rr.append((cx+ww, cy))
            if 3 < i < 37 and i % 2 == 0: cups += ell(cx-bend*ww*.62, cy, ww*.24, ww*.2, "#2f7f7a")
        return p(L+Rr[::-1], k)+cups
    s += tent(130, 1180, 830, 1, 74)+tent(880, 1180, 900, -1, 80)+tent(330, 1160, 480, -1, 46)+tent(700, 1160, 430, 1, 42)
    def sea(y, col, sd):
        pts = [(0, H)]+[(x, y+18*math.sin(x/46+sd)+9*math.sin(x/19+sd*2)) for x in range(0, W+1, 8)]+[(W, H)]; return p(pts, col)
    s += sea(1050, "#0f4a4d", 1)
    s += path("M430 1040 L590 1040 L566 1078 L452 1078Z", k)+rect(506, 900, 6, 142, k)+p([(516, 906), (516, 1024), (572, 1024)], "#e8dcc0")+circ(486, 1012, 11, k)+rect(477, 1020, 18, 24, k)
    return s+sea(1085, "#0a3236", 2.4)+sea(1150, k, 4)
def psicologico(a, b, c, k):
    head = "M330 1190 C340 1120 336 1060 300 1000 C220 900 200 780 214 660 C236 470 390 350 560 360 C720 370 820 480 826 620 C828 670 822 700 836 740 L884 838 C892 858 880 868 856 872 L846 876 C850 896 856 910 846 924 C852 938 848 950 838 958 C846 1000 828 1034 780 1034 C740 1034 706 1030 690 1050 C672 1080 680 1130 700 1190Z"
    s = path(head, c, 'filter="url(#b40)" opacity=".5"') + path(head, c)
    s += f'<clipPath id="hd"><path d="{head}"/></clipPath><g clip-path="url(#hd)">'
    cx, cy = 520, 690
    for i in range(9, 0, -1):
        w = i*52; s += g(rect(-w/2, -w/2, w, w, k if i % 2 else c), f"translate({cx} {cy}) rotate({i*11})")
    s += '</g>' + g(man(0, 0, 74, "#d6402b"), f"translate({cx} {cy+36})")
    return s + rect(0, 1186, W, 320, k)
def footage(a, b, c, k):
    s = ell(500, 780, 330, 420, c, 'filter="url(#b40)" opacity=".75"') + ell(500, 860, 210, 300, "#f3ffe6", 'filter="url(#b40)" opacity=".7"')
    R.seed(3)
    for x, w, col in ((390, 26, "#2f4a2e"), (610, 30, "#2f4a2e"), (300, 44, "#1c301e"), (720, 48, "#1c301e"), (150, 80, k), (870, 92, k), (30, 70, k)):
        s += p([(x-w/2, 1200), (x-w*.38, 0), (x+w*.38, 0), (x+w/2, 1200)], col)
        for _ in range(4):
            y = R.randint(200, 760); d = R.choice((-1, 1)); s += line([(x, y), (x+d*w*1.6, y-50), (x+d*w*2.4, y-120)], col, w*.13)
    s += man(505, 1010, 250, k) + ridge(1010, 16, k, seed=8)
    f = "#eafbe0"
    for x, y, dx, dy in ((80, 90, 1, 1), (920, 90, -1, 1), (80, 1150, 1, -1), (920, 1150, -1, -1)): s += line([(x+dx*90, y), (x, y), (x, y+dy*90)], f, 7)
    s += circ(136, 150, 17, "#ff3b30") + f'<text x="168" y="167" font-family="DejaVu Sans Mono" font-weight="bold" font-size="48" fill="{f}">REC</text><text x="866" y="167" text-anchor="end" font-family="DejaVu Sans Mono" font-weight="bold" font-size="42" fill="{f}">03:33:07</text>'
    s += line([(470, 620), (530, 620)], f, 4)+line([(500, 590), (500, 650)], f, 4)
    return s + "".join(rect(0, y, W, 2, "#000", 'opacity=".13"') for y in range(0, 1200, 7))
def folk(a, b, c, k):
    s = "".join(g(p([(-24, -300), (24, -300), (90, -1300), (-90, -1300)], c, 'opacity=".28"'), f"translate(500 600) rotate({i*20})") for i in range(18))
    s += circ(500, 600, 250, c) + ridge(960, 26, "#7a3410", seed=6)
    s += line([(500, 1200), (500, 430)], k, 26)+line([(210, 610), (790, 610)], k, 22)
    s += p([(420, 590), (580, 590), (640, 960), (590, 930), (560, 985), (515, 935), (470, 990), (440, 930), (365, 965)], k)
    s += p([(420, 585), (225, 588), (205, 700), (250, 660), (290, 712), (330, 660), (440, 700)], k)+p([(580, 585), (775, 588), (795, 700), (750, 660), (710, 712), (670, 660), (560, 700)], k)
    s += ell(500, 500, 62, 78, "#e7c98f")+circ(478, 492, 12, k)+circ(522, 492, 12, k)+line([(474, 532), (526, 532)], k, 5)+"".join(line([(x, 524), (x, 540)], k, 4) for x in (482, 494, 506, 518))
    for m in (1, -1): s += g(line([(24, -60), (70, -140), (62, -240)], k, 15)+line([(68, -140), (140, -190), (150, -262)], k, 12)+line([(66, -190), (28, -250)], k, 10)+line([(108, -168), (172, -170)], k, 9), f"translate(500 500) scale({m} 1)")
    R.seed(8)
    for ly, col, n in ((1010, "#a85418", 90), (1090, "#5c2509", 80), (1180, k, 80)):
        for _ in range(n):
            x = R.randint(-10, W+10); t = R.uniform(-26, 26); h = R.randint(120, 200)
            s += line([(x, ly+h), (x+t*.4, ly+40), (x+t, ly-10)], col, 5)+ell(x+t, ly-22, 7, 24, col, f'transform="rotate({t*.8:.0f} {x+t:.0f} {ly-22})"')
    return s
def espacial(a, b, c, k):
    s = stars(260, 1300) + circ(690, 1000, 560, c, 'filter="url(#b40)" opacity=".8"') + circ(700, 1015, 545, "#04060d")
    s += g(ell(0, 0, 900, 90, "none", f'stroke="{c}" stroke-width="7" opacity=".55"')+ell(0, 0, 980, 108, "none", f'stroke="{c}" stroke-width="3" opacity=".4"'), "translate(640 1040) rotate(-16)")
    s += path("M392 560 C420 700 250 760 160 660 C60 560 120 330 60 180 C40 110 20 60 -20 30", "none", 'stroke="#d8e4ff" stroke-width="6" stroke-linecap="round"')
    w = "#d8e4ff"; d = "#8296c4"
    z = f'<rect x="-66" y="-70" width="132" height="150" rx="34" fill="{d}"/><rect x="-52" y="-62" width="104" height="140" rx="38" fill="{w}"/>' + circ(0, -104, 58, w) + ell(4, -102, 42, 38, k)
    z += path("M-26 -120 C-14 -136 12 -138 26 -126", "none", f'stroke="{c}" stroke-width="7" stroke-linecap="round"')
    z += line([(-50, -36), (-118, -72), (-160, -30)], w, 38)+line([(50, -36), (112, 10), (170, -26)], w, 38)+line([(-26, 70), (-46, 146), (-112, 186)], w, 44)+line([(26, 70), (58, 140), (44, 216)], w, 44)
    z += rect(-26, -10, 52, 34, d)+circ(-10, 7, 6, "#ff4d3a")+circ(10, 7, 6, k)
    return s + g(z, "translate(430 520) rotate(24) scale(1.12)")
# --- festivales
def sitges(a, b, c, k):
    s = circ(300, 420, 150, c, 'filter="url(#b40)" opacity=".5"')+circ(300, 420, 120, c)+rect(0, 900, W, 600, "#123a5c")
    s += "".join(rect(300-w/2+R.randint(-26, 26), y, w, 6, c, 'opacity=".6"') for y, w in ((y, R.randint(40, 220)) for y in range(912, 1150, 17)))
    s += p([(1000, 1500), (1000, 820), (760, 812), (520, 830), (480, 880), (440, 960), (400, 1020), (420, 1500)], k)
    s += rect(560, 640, 330, 190, k)+p([(545, 642), (725, 540), (905, 642)], k)+rect(560, 430, 96, 400, k)+rect(548, 420, 120, 18, k)+rect(572, 360, 72, 66, k)+p([(566, 364), (608, 290), (650, 364)], k)+line([(608, 290), (608, 250)], k, 5)+line([(594, 264), (622, 264)], k, 5)
    s += rect(850, 520, 70, 310, k)+p([(842, 524), (885, 450), (928, 524)], k)
    for x, y in ((590, 470), (590, 560), (874, 570)): s += f'<path d="M{x} {y+46} V{y+14} a16 17 0 0 1 32 0 V{y+46}Z" fill="{c}"/>'
    s += circ(725, 690, 30, c)+circ(725, 690, 12, k)
    for i, y in enumerate((880, 934, 1000)): s += "".join(rect(0, 0, 0, 0, k) for _ in ())
    for x, y, z, r in ((140, 600, .5, 8), (430, 280, .55, -10), (420, 560, .36, 6)): s += bat(x, y, z, k, r)
    return s+ridge(1190, 22, k, seed=3)
def fantasticfest(a, b, c, k):
    s = circ(500, 900, 420, c, 'filter="url(#b40)" opacity=".85"') + circ(500, 900, 250, "#fff0c0")
    R.seed(4)
    for i in range(150):
        t = R.random(); x = 500+(R.gauss(0, 1)*(40+t*300))+math.sin(t*5)*130; y = 900-t*840; s += bat(round(x), round(y), round(.12+t*.42*R.uniform(.5, 1.1), 2), k, R.randint(-28, 28))
    s += rect(0, 930, W, 60, k)+"".join(rect(x, 900, 8, 34, k) for x in range(10, 1000, 38))+rect(0, 896, W, 9, k)
    for x in (0, 330, 660): s += f'<path d="M{x-40} 990 H{x+380} V1500 H{x+300} V1150 a130 130 0 0 0 -260 0 V1500 H{x-40}Z" fill="{k}"/>'
    return s
def fantasia(a, b, c, k):
    s = stars(90, 700)
    for i in range(5):
        y = 230+i*62; s += path(f"M-50 {y+90} C200 {y-140} 380 {y+190} 620 {y} S900 {y-90} 1060 {y+60}", "none", f'stroke="{c}" stroke-width="{70-i*8}" opacity="{.5-.07*i:.2f}" filter="url(#b12)"')
    s += path("M0 900 C180 760 330 690 520 720 C700 740 860 800 1000 900 V1500 H0Z", "#1d3a56")
    s += line([(470, 712), (470, 560)], k, 9)+line([(430, 604), (510, 604)], k, 9)
    R.seed(9); x = -10
    while x < W:
        w = R.randint(60, 120); h = R.randint(130, 420); y = 1130-h; s += rect(x, y, w+1, h+200, k)
        for yy in range(y+22, 1100, 34):
            for xx in range(x+12, x+w-14, 24):
                if R.random() < .27: s += rect(xx, yy, 10, 15, "#ffe08a")
        x += w
    s += ridge(1120, 14, "#cfe4f2", 3, seed=2)
    return s+"".join(circ(R.randint(0, W), R.randint(0, 1200), R.uniform(2, 6), "#fff", f'opacity="{R.uniform(.4,.95):.2f}"') for _ in range(170))
def frightfest(a, b, c, k):
    s = ell(560, 470, 330, 330, c, 'filter="url(#b40)" opacity=".7"')+p([(520, 470), (600, 470), (930, 1150), (190, 1150)], c, 'opacity=".33" filter="url(#b12)"')
    for x, w, h in ((0, 150, 760), (150, 110, 620), (860, 150, 800), (770, 95, 640)):
        s += rect(x, 1150-h, w, h, "#1c1f3a")+p([(x-6, 1150-h), (x+w/2, 1090-h), (x+w+6, 1150-h)], "#1c1f3a")+rect(x+w*.6, 1060-h, 20, 80, "#1c1f3a")
    s += rect(552, 520, 16, 640, k)+rect(536, 1080, 48, 80, k)+p([(516, 392), (604, 392), (586, 520), (534, 520)], k)+p([(526, 402), (594, 402), (579, 510), (541, 510)], "#fff6cf")+p([(504, 394), (560, 340), (616, 394)], k)
    s += man(350, 1165, 420, k)+path("M350 640 C230 640 170 716 160 780 C190 758 216 758 240 780 C268 756 300 756 326 780 L350 766 C376 754 402 756 428 780 C456 756 486 756 512 780 C524 768 536 772 540 780 C530 716 470 640 350 640Z", k)+line([(350, 620), (350, 960), ], k, 8)
    return s+rect(0, 1150, W, 350, k)+fog(1120, .28, c)
def morbido(a, b, c, k):
    s = ""
    R.seed(6)
    def flor(x, y, r, col):
        t = ""
        for q, cc in ((1, col), (.72, "#ffa322"), (.42, "#ffd35c")):
            t += "".join(ell(0, -r*q*.62, r*q*.3, r*q*.42, cc, f'transform="rotate({i*30+q*15:.0f})"') for i in range(12))
        return g(t+circ(0, 0, r*.2, "#7a2a08"), f"translate({x} {y})")
    s += ell(500, 640, 400, 430, c, 'filter="url(#b40)" opacity=".45"')
    s += path("M500 270 C300 270 190 400 196 570 C200 680 246 740 300 780 C320 800 316 850 326 900 C332 940 352 960 390 960 L610 960 C648 960 668 940 674 900 C684 850 680 800 700 780 C754 740 800 680 804 570 C810 400 700 270 500 270Z", "#f6ead2")
    for x in (370, 630):
        s += "".join(circ(x+104*math.cos(i*math.pi/6), 600+104*math.sin(i*math.pi/6), 25, "#d5277a" if i % 2 else "#1f9e96") for i in range(12))+circ(x, 600, 92, k)+circ(x, 600, 20, c)
    s += path("M500 690 C470 730 456 766 474 782 C486 790 496 780 500 764 C504 780 514 790 526 782 C544 766 530 730 500 690Z", k)
    s += path("M340 850 C440 890 560 890 660 850", "none", f'stroke="{k}" stroke-width="9" stroke-linecap="round"')+"".join(line([(x, 846+(1-abs(x-500)/160)*26-20), (x, 846+(1-abs(x-500)/160)*26+34)], k, 7) for x in range(372, 640, 32))
    s += g("".join(ell(0, -46, 17, 36, "#d5277a", f'transform="rotate({i*45})"') for i in range(8))+circ(0, 0, 20, "#ffb52e"), "translate(500 420)")
    for m in (1, -1): s += g(path("M60 0 C110 -40 170 -30 190 20 C160 -4 130 0 116 24", "none", 'stroke="#1f9e96" stroke-width="10" stroke-linecap="round"'), f"translate(500 400) scale({m} 1)")
    for x, y, r in ((70, 1010, 130), (250, 1060, 120), (430, 1050, 105), (600, 1065, 120), (780, 1040, 125), (940, 1010, 130), (150, 1160, 120), (350, 1170, 110), (530, 1170, 110), (700, 1170, 115), (880, 1160, 120)): s += flor(x, y, r, "#f27a12")
    return s
# --- continentes
def norteamerica(a, b, c, k):
    s = stars(110, 600)+circ(720, 330, 100, c)+pines(850, 200, 380, "#1d4a4c", 44)+fog(850, .3, c)+pines(960, 180, 330, "#10302f", 60, (300, 690))
    s += p([(330, 960), (330, 800), (300, 804), (490, 660), (680, 804), (650, 800), (650, 960)], k)+rect(570, 660, 36, 100, k)+rect(380, 840, 62, 54, "#ffcf66")+rect(409, 840, 4, 54, k)+rect(380, 865, 62, 4, k)+rect(500, 830, 74, 130, "#ffcf66")+man(537, 960, 112, k)
    s += circ(480, 890, 150, "#ffb347", 'filter="url(#b40)" opacity=".35"')+rect(0, 958, W, 560, "#0d2a2c")
    s += "".join(rect(380+R.randint(-20, 20), y, R.randint(40, 190), 5, "#ffcf66", 'opacity=".55"') for y in range(974, 1130, 15))
    return s+pine(60, 1230, 860, k)+pine(945, 1230, 980, k)
def latinoamerica(a, b, c, k):
    s = circ(500, 470, 270, c, 'filter="url(#b40)" opacity=".55"')+circ(500, 470, 225, c)
    for i in range(7): w = 760-i*88; s += rect(500-w/2, 960-i*62, w, 64, k if i % 2 else "#0d2a18")
    s += rect(420, 470, 160, 120, k)+rect(400, 456, 200, 20, k)+rect(474, 510, 52, 80, "#ffb02e")+p([(452, 1010), (478, 588), (522, 588), (548, 1010)], "#2b5a2f")+"".join(rect(450+(1010-y)*.06, y, 100-(1010-y)*.12, 4, k) for y in range(596, 1010, 15))
    def leaf(x, y, l, r, col):
        t = path(f"M0 0 C{l*.25} {-l*.22} {l*.7} {-l*.2} {l} 0 C{l*.7} {l*.13} {l*.25} {l*.13} 0 0Z", col)+line([(0, 0), (l*.95, 0)], "#1d4a26", 4); return g(t, f"translate({x} {y}) rotate({r})")
    R.seed(2)
    for x, y in ((0, 1180), (1000, 1180), (180, 1240), (820, 1240), (500, 1280)):
        for r in range(-170, 0, 22): s += leaf(x, y, R.randint(240, 390), r+R.randint(-7, 7), k if R.random() < .6 else "#0f3219")
    for x, y in ((210, 1010), (790, 1030)): s += ell(x-17, y, 11, 8, "#ffd84a")+ell(x+17, y, 11, 8, "#ffd84a")+rect(x-18.5, y-7, 3, 14, k)+rect(x+15.5, y-7, 3, 14, k)
    return s
def europa(a, b, c, k):
    s = circ(500, 520, 330, c, 'filter="url(#b40)" opacity=".5"')
    col = "#3a3f58"
    s += rect(300, 620, 400, 440, col)+p([(290, 624), (500, 430), (710, 624)], col)
    for x in (250, 650):
        s += rect(x, 430, 100, 640, col)+p([(x-8, 434), (x+50, 150), (x+108, 434)], col)+"".join(p([(x+q-9, 434), (x+q, 372), (x+q+9, 434)], col) for q in (4, 96))
        s += f'<path d="M{x+30} 640 V500 Q{x+30} 470 {x+50} 452 Q{x+70} 470 {x+70} 500 V640Z" fill="{c}"/>'
    s += circ(500, 670, 76, c)+"".join(line([(500, 670), (500+76*math.cos(i*math.pi/6), 670+76*math.sin(i*math.pi/6))], col, 6) for i in range(12))+circ(500, 670, 26, col)
    s += f'<path d="M430 1060 V900 Q430 830 500 780 Q570 830 570 900 V1060Z" fill="{k}"/>'
    R.seed(21); s += fog(1010, .5, c, 80)+tree(40, 1180, 165, -1.45, 28, k)+tree(965, 1180, 165, -1.72, 28, k)
    s += ridge(1110, 18, k, seed=4)
    for x, z in ((300, .8), (420, .55), (620, .6), (720, .85)): s += g(rect(-9, -120, 18, 130, k)+rect(-40, -92, 80, 17, k), f"translate({x} 1125) rotate({R.randint(-9,9)}) scale({z})")
    for x, y, z in ((430, 260, .42), (560, 330, .3), (820, 230, .5)): s += bat(x, y, z, k)
    return s
def asia(a, b, c, k):
    s = circ(500, 470, 320, c)+fog(800, .4, "#fff", 90)
    y = 960
    for i in range(5):
        w = 420-i*58; hh = 74; s += rect(500-w*.33, y-hh, w*.66, hh+4, k)+path(f"M{500-w*.62} {y-hh-2} Q{500-w*.4} {y-hh-14} {500-w*.3} {y-hh-46} H{500+w*.3} Q{500+w*.4} {y-hh-14} {500+w*.62} {y-hh-2} Q500 {y-hh-16} {500-w*.62} {y-hh-2}Z", k)
        s += "".join(rect(q-7, y-hh+20, 14, 34, "#ffd27a") for q in (500-w*.17, 500, 500+w*.17)); y -= hh+42
    s += line([(500, y), (500, y-110)], k, 9)+"".join(ell(500, y-30-i*18, 16-i*2, 5, k) for i in range(4))
    R.seed(3)
    for x, w in ((60, 34), (135, 24), (905, 36), (835, 24), (965, 22)):
        s += "".join(f'<rect x="{x-w/2}" y="{q+3}" width="{w}" height="142" rx="6" fill="{k}"/>' for q in range(-20, 1300, 148))
        for _ in range(9):
            q = R.randint(60, 900); d = 1 if x < 500 else -1; s += g(path("M0 0 C30 -16 90 -14 130 10 C90 14 30 14 0 0Z", k), f"translate({x} {q}) rotate({(R.randint(-10,50)) if d==1 else 180-R.randint(-10,50)})")
    s += ridge(1010, 16, k, seed=5)
    s += man(300, 1022, 190, k)+line([(334, 926), (372, 912)], k, 7)+line([(372, 912), (372, 930)], k, 4)+circ(372, 954, 60, "#ffb347", 'filter="url(#b12)" opacity=".6"')+ell(372, 954, 20, 25, "#ffd27a")
    return s
def africa(a, b, c, k):
    s = circ(500, 640, 390, c, 'filter="url(#b40)" opacity=".5"')+circ(500, 640, 335, c)
    s += path("M430 1080 C452 960 446 860 420 760 C400 700 350 660 300 640 L312 622 C370 640 420 668 452 712 C448 640 420 580 392 540 L410 530 C446 570 474 628 486 690 C494 620 492 560 484 500 L506 498 C518 560 520 630 520 690 C536 630 566 574 604 534 L620 546 C590 590 562 650 556 716 C590 670 640 636 700 620 L708 638 C650 664 604 706 584 766 C560 860 556 960 578 1080Z", k)
    R.seed(14)
    for x, y, an in ((306, 632, -2.7), (400, 536, -2.0), (495, 500, -1.57), (612, 540, -1.1), (704, 630, -.45)): s += tree(x, y, 74, an, 15, k, 6, .5)
    s += ridge(1050, 18, k, seed=11)
    hy = "M0 0 L6 -56 C-2 -84 4 -112 26 -124 L16 -150 L34 -140 L46 -156 L52 -134 C64 -126 74 -112 88 -100 L82 -86 L58 -84 C70 -78 120 -70 160 -52 C182 -42 190 -20 192 0 L178 0 L166 -32 L150 -30 L146 0 L132 0 L130 -36 L48 -44 L36 0 L22 0 L22 -40 L14 0Z"
    for x, y, z, m in ((800, 1052, 1.1, -1), (165, 1060, .95, 1)): s += g(path(hy, k)+circ(52, -112, 4.5, "#ffe25a"), f"translate({x} {y}) scale({z*m} {z})")
    return s+"".join(line([(x, 1100), (x+R.randint(-10, 10), 1100-R.randint(30, 90))], k, 4) for x in range(0, 1000, 9))
def oceania(a, b, c, k):
    s = circ(500, 330, 210, c, 'filter="url(#b40)" opacity=".5"')+circ(500, 330, 165, c)
    s += rect(0, 540, W, 960, "url(#deep)")+"".join(rect(500-w/2+R.randint(-30, 30), y, w, 5, c, 'opacity=".5"') for y, w in ((y, R.randint(330, 620)) for y in range(552, 620, 14)))
    rock = "#0a2f40"
    s += path("M262 560 C250 700 270 800 330 880 C350 910 352 960 366 1010 C380 1050 420 1070 500 1070 C580 1070 620 1050 634 1010 C648 960 650 910 670 880 C730 800 750 700 738 560Z", rock)
    s += path("M318 740 C330 690 440 690 456 750 C462 810 420 846 378 840 C336 832 312 790 318 740Z", k)+path("M682 740 C670 690 560 690 544 750 C538 810 580 846 622 840 C664 832 688 790 682 740Z", k)
    s += circ(394, 770, 34, "#8ff5e0", 'filter="url(#b12)" opacity=".8"')+circ(606, 770, 34, "#8ff5e0", 'filter="url(#b12)" opacity=".8"')+circ(394, 770, 13, "#e6fff8")+circ(606, 770, 13, "#e6fff8")
    s += path("M500 820 C478 850 466 890 484 900 C494 904 498 892 500 884 C502 892 506 904 516 900 C534 890 522 850 500 820Z", k)+"".join(rect(x, 960, 9, 84, k) for x in range(400, 602, 32))+rect(392, 996, 216, 8, k)
    s += "".join(line([(x, 1070), (x+R.randint(-30, 30), 1180), (x+R.randint(-40, 40), 1300)], rock, 12) for x in range(400, 610, 40))
    s += path("M240 566 C300 520 380 506 500 504 C620 506 700 520 760 566Z", k)
    def palm(x, y, h, t):
        q = line([(x, y), (x+t*.35, y-h*.5), (x+t, y-h)], k, 15)
        for r in (-170, -140, -100, -55, -20, 14, 165): q += g(path("M0 0 C40 -34 100 -30 140 18 C100 0 50 6 0 12Z", k), f"translate({x+t} {y-h}) rotate({r}) scale({h/300+.25})")
        return q
    s += palm(430, 520, 260, -50)+palm(560, 520, 190, 46)+man(500, 512, 84, k)
    s += path("M0 560 "+" ".join(f"Q{x+25} {544 if i%2 else 576} {x+50} 560" for i, x in enumerate(range(0, 1000, 50)))+" V572 H0Z", "#bfeee9", 'opacity=".75"')
    return s+"".join(circ(R.randint(120, 880), R.randint(640, 1200), R.uniform(3, 9), "none", 'stroke="#8ff5e0" stroke-width="2" opacity=".5"') for _ in range(34))

def streaming(dentro):
    """Sala a oscuras con otra de las escenas en la pantalla."""
    def f(a, b, c, k):
        fn, _, a2, b2, c2 = P[dentro]
        s = ell(500, 560, 620, 470, b2, 'filter="url(#b40)" opacity=".75"')+ell(500, 1010, 560, 150, c2, 'filter="url(#b40)" opacity=".25"')
        s += f'<rect x="96" y="196" width="808" height="566" rx="20" fill="{k}"/><linearGradient id="in" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a2}"/><stop offset=".72" stop-color="{b2}"/></linearGradient>'
        s += f'<svg x="116" y="216" width="768" height="516" viewBox="0 {Y0.get(dentro, 330)} 1000 672" preserveAspectRatio="xMidYMid slice"><rect width="1000" height="1500" fill="url(#in)"/>{fn(a2, b2, c2, k)}</svg>'
        s += rect(440, 762, 120, 46, k)+rect(250, 806, 500, 16, k)+rect(0, 860, W, 14, k)+rect(60, 874, 880, 120, "#0f0c10")
        s += f'<rect x="150" y="1010" width="700" height="330" rx="70" fill="{k}"/><rect x="90" y="1070" width="120" height="300" rx="50" fill="{k}"/><rect x="790" y="1070" width="120" height="300" rx="50" fill="{k}"/>'
        for x, z in ((410, 1), (585, .9)): s += ell(x, 960, 50*z, 62*z, k)+f'<rect x="{x-86*z}" y="{1000}" width="{172*z}" height="150" rx="60" fill="{k}"/>'
        return s
    return f
Y0 = {"generos/criaturas": 460, "generos/casas-embrujadas": 300, "generos/terror-espacial": 270, "generos/hombres-lobo": 240, "generos/brujas": 520, "generos/zombis": 370, "generos/vampiros": 230, "generos/found-footage": 420}
STREAM = [("shudder", "SHUDDER", "generos/criaturas"), ("netflix", "NETFLIX", "generos/casas-embrujadas"), ("prime-video", "PRIME|VIDEO", "generos/terror-espacial"), ("hbo-max", "HBO|MAX", "generos/hombres-lobo"),
          ("hulu", "HULU", "generos/brujas"), ("peacock", "PEACOCK", "generos/zombis"), ("paramount", "PARAMOUNT+", "generos/vampiros"), ("apple-tv", "APPLE|TV", "generos/found-footage")]
INK = "#0a0708"
P = {  # carpeta/archivo: (escena, título, cielo arriba, cielo abajo, luz)
 "novedades/peliculas": (peliculas, "PELÍCULAS", "#1c0507", "#5c1015", "#ffe9c9"),
 "novedades/series": (series, "SERIES", "#07181a", "#1c5355", "#a8f0dc"),
 "generos/slasher": (slasher, "SLASHER", "#6d0a10", "#b3151b", "#f2e6d2"),
 "generos/sobrenatural": (sobrenatural, "SOBRE|NATURAL", "#120a35", "#4a2f8c", "#ffeaa3"),
 "generos/zombis": (zombis, "ZOMBIS", "#1f2a10", "#6b7f2a", "#dbe67a"),
 "generos/vampiros": (vampiros, "VAMPIROS", "#1d0410", "#5a0b22", "#e2263a"),
 "generos/casas-embrujadas": (casas, "CASAS|EMBRUJADAS", "#0f1830", "#4c6488", "#e6edf5"),
 "generos/posesion": (posesion, "POSESIÓN", "#1a0502", "#4a1206", "#f0792a"),
 "generos/brujas": (brujas, "BRUJAS", "#160d26", "#4a2450", "#f7e3b5"),
 "generos/hombres-lobo": (lobos, "HOMBRES|LOBO", "#0b1a2b", "#3e6a8c", "#f1efd9"),
 "generos/criaturas": (criaturas, "CRIATURAS", "#04282c", "#17706c", "#f2e3a8"),
 "generos/psicologico": (psicologico, "PSICOLÓGICO", "#c7bfae", "#a79c86", "#f7f2e4"),
 "generos/found-footage": (footage, "FOUND|FOOTAGE", "#0a150c", "#2c4a2b", "#a9cf8f"),
 "generos/terror-folk": (folk, "TERROR|FOLK", "#d4661a", "#f0a53a", "#ffe08a"),
 "generos/terror-espacial": (espacial, "TERROR|ESPACIAL", "#050817", "#141d44", "#5f8bff"),
 "festivales/sitges": (sitges, "SITGES", "#0d2740", "#e0703a", "#ffe3b0"),
 "festivales/fantastic-fest": (fantasticfest, "FANTASTIC|FEST", "#3b0f3d", "#d8452b", "#ff9b3d"),
 "festivales/fantasia": (fantasia, "FANTASIA", "#071427", "#1c4060", "#5ff0c0"),
 "festivales/frightfest": (frightfest, "FRIGHTFEST", "#0d0f26", "#3b3f70", "#ffe28a"),
 "festivales/morbido": (morbido, "MÓRBIDO", "#3a0a4a", "#7a1560", "#ff9ad0"),
 "continentes/norteamerica": (norteamerica, "NORTE|AMÉRICA", "#071e2b", "#2f7a74", "#dff3e6"),
 "continentes/latinoamerica": (latinoamerica, "LATINO|AMÉRICA", "#4a1230", "#e0602a", "#ffd257"),
 "continentes/europa": (europa, "EUROPA", "#1a1c2e", "#7c86a8", "#dfe4f0"),
 "continentes/asia": (asia, "ASIA", "#e9dcc4", "#d9b99a", "#d2281f"),
 "continentes/africa": (africa, "ÁFRICA", "#8c1f0c", "#f08a24", "#ffd860"),
 "continentes/oceania": (oceania, "OCEANÍA", "#0a2540", "#2f8fa8", "#ffe6b3"),
}
P.update({f"streaming/{n}": (streaming(d), t, "#0b090d", "#17131b", "#fff") for n, t, d in STREAM})
from PIL import ImageFont
FONT = subprocess.run(["fc-match", "-f", "%{file}", "Anton"], capture_output=True, text=True).stdout
def title(t, ink):
    ls = t.split("|"); f = ImageFont.truetype(FONT, 100)
    sz = [min(840/f.getlength(l)*100, 250 if len(ls) == 1 else 172) for l in ls]
    if len(ls) > 1: sz = [min(sz)]*len(ls)
    y = 1428; out = ""
    for l, z in list(zip(ls, sz))[::-1]:
        out = f'<text x="76" y="{y:.0f}" font-family="Anton" font-size="{z:.0f}" fill="{ink}">{l}</text>'+out; y -= z*(1.2 if any(q in l for q in "ÁÉÍÓÚ") else 1.04)
    return out
def svg(key):
    fn, t, a, b, c = P[key]; R.seed(key)
    body = fn(a, b, c, INK)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".72" stop-color="{b}"/></linearGradient>
<linearGradient id="foot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}" stop-opacity="0"/><stop offset=".45" stop-color="{INK}" stop-opacity=".94"/><stop offset="1" stop-color="{INK}"/></linearGradient>
<linearGradient id="deep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1590a0"/><stop offset=".6" stop-color="#062b40"/></linearGradient>
<filter id="b40" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="40"/></filter><filter id="b12" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="12"/></filter></defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>{body}<rect y="1030" width="{W}" height="470" fill="url(#foot)"/>{title(t, "#f6ecd9")}</svg>'''
def render(key, out, s):
    q = os.path.join(out, key); os.makedirs(os.path.dirname(q), exist_ok=True)
    tmp = q+".tmp.png"
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-o", tmp], input=s.encode(), check=True)
    im = cv2.imread(tmp); os.remove(tmp)
    n = np.random.default_rng(7).normal(128, 11, (H, W)).clip(0, 255).astype(np.uint8)
    n = cv2.cvtColor(cv2.GaussianBlur(n, (3, 3), 0), cv2.COLOR_GRAY2BGR)
    im = cv2.addWeighted(im, 1, n, .9, -115)           # grano de papel impreso
    cv2.imwrite(q+".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 90]); return im
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "portadas"
    keys = [k for k in P if not sys.argv[2:] or any(a in k for a in sys.argv[2:])]
    ss = [svg(k) for k in keys]
    with ThreadPoolExecutor(2) as ex: ims = list(ex.map(lambda z: render(z[0], out, z[1]), zip(keys, ss)))
    n = min(7, len(ims)); rows = math.ceil(len(ims)/n); w, h = 280, 420
    sheet = np.full((rows*(h+16)+16, n*(w+16)+16, 3), 14, np.uint8)
    for i, im in enumerate(ims):
        y, x = 16+(i//n)*(h+16), 16+(i % n)*(w+16); sheet[y:y+h, x:x+w] = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(out, "vista-previa.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
