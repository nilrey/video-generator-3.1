import math
from ..core import obj, P
from .. import mat


def _mix(a, b, f):
    f = max(0.0, min(1.0, f))
    return tuple(int(round(a[i] + (b[i] - a[i]) * f)) for i in range(3))


@obj("weight_knob", "Ручка-регулятор веса сети: цветная дуга доли вины и стрелка направления поправки",
     ["knob", "network", "indicator"], (260, 300),
     params={
         "blame": P("num", 0.5, 0, 1, anim=True, desc="доля вины веса за ошибку, длина и яркость красной дуги"),
         "direction": P("choice", "up", choices=["up", "down"], anim=True,
                        desc="куда нужно сдвинуть вес: вверх или вниз"),
         "label": P("str", "w1", anim=True, desc="короткая подпись веса, до 6 символов"),
     },
     anchors={"left": (-130, -20), "right": (130, -20), "top": (0, -150), "bottom": (0, 150)})
def draw(c, p, t):
    col = mat.tc(p["theme"])
    W, H = 260, 300
    b = max(0.0, min(1.0, p["blame"]))
    cx, cy = 130, 130
    r = 62
    ra = 84

    # темная панель
    mat.grad_rrect(c, mat.box(4, 4, W - 4, H - 4), 18,
                   [(0, (36, 42, 54)), (1, (16, 19, 26))])
    c.rrect(mat.box(4, 4, W - 4, H - 4), 18, outline=mat.rgba((120, 132, 154), 150), w=2)

    # дрожание при большой вине
    shake = max(0.0, (b - 0.65) / 0.35)
    kx = cx + math.sin(t * 47.0) * 2.2 * shake
    ky = cy + math.cos(t * 53.0) * 1.6 * shake

    # дуга: фон и заливка
    start = -225.0
    sweep = 270.0
    steps = 54

    def pt(f, rad):
        a = math.radians(start + sweep * f)
        return (cx + math.cos(a) * rad, cy + math.sin(a) * rad)

    for i in range(steps):
        f0 = i / steps
        f1 = (i + 1) / steps
        c.line([pt(f0, ra), pt(f1, ra)], mat.rgba((90, 102, 126), 110), 9)

    blue = (60, 130, 255)
    red = (255, 60, 60)
    bright = 0.65 + 0.35 * b
    for i in range(steps):
        f0 = i / steps
        if f0 >= b:
            break
        f1 = min((i + 1) / steps, b)
        k = _mix(blue, red, (f0 + f1) / 2.0)
        k = tuple(min(255, int(v * bright + 30 * b)) for v in k)
        c.line([pt(f0, ra), pt(f1, ra)], mat.rgba(k, 255), 9)

    if b > 0.05:
        tip = pt(b, ra)
        c.glow(mat.box_c(tip[0], tip[1], 24, 24),
               lambda s: s.circle(tip, 7, fill=mat.rgba(red, 255)),
               rad=12, gain=b, sharp=False)

    # ручка
    mat.shadow(c, mat.box_c(kx, ky + 6, 2 * r, 2 * r), r, 8, 10, 130)
    mat.grad_rrect(c, mat.box_c(kx, ky, 2 * r, 2 * r), r,
                   [(0, (122, 128, 140)), (0.5, (86, 92, 104)), (1, (46, 50, 58))])
    n = 36
    for i in range(n):
        a = 2 * math.pi * i / n
        x0 = kx + math.cos(a) * (r - 2)
        y0 = ky + math.sin(a) * (r - 2)
        x1 = kx + math.cos(a) * (r - 9)
        y1 = ky + math.sin(a) * (r - 9)
        c.line([(x0, y0), (x1, y1)], mat.rgba((18, 20, 26), 200), 2)
        a2 = a + math.pi / n
        x2 = kx + math.cos(a2) * (r - 2)
        y2 = ky + math.sin(a2) * (r - 2)
        x3 = kx + math.cos(a2) * (r - 8)
        y3 = ky + math.sin(a2) * (r - 8)
        c.line([(x2, y2), (x3, y3)], mat.rgba((190, 198, 212), 120), 1)
    c.circle((kx, ky), r, outline=mat.rgba((200, 208, 222), 200), w=2)

    # верхняя грань
    fr = r - 14
    mat.grad_rrect(c, mat.box_c(kx, ky, 2 * fr, 2 * fr), fr,
                   [(0, (70, 76, 88)), (1, (34, 38, 46))])
    c.circle((kx, ky), fr, outline=mat.rgba((160, 168, 182), 160), w=1)
    c.shade_circle((kx - 16, ky - 20), 11, mat.rgba((255, 255, 255), 70))

    # метка положения на ручке
    a = math.radians(start + sweep * b)
    c.line([(kx + math.cos(a) * (fr - 6), ky + math.sin(a) * (fr - 6)),
            (kx + math.cos(a) * (r - 6), ky + math.sin(a) * (r - 6))],
           mat.rgba(mat.lite(col, 0.5), 255), 3)

    # подпись веса
    if p["label"]:
        c.fit_text((kx, ky), p["label"][:6], 26, mat.rgba((240, 244, 250), 255), 56)

    # стрелка направления
    ay = 247
    c.rrect(mat.box_c(cx, ay, 70, 64), 10, fill=(22, 26, 34),
            outline=mat.rgba((120, 132, 154), 140), w=1)
    up = [(cx, ay - 25), (cx + 24, ay + 1), (cx + 9, ay + 1), (cx + 9, ay + 25),
          (cx - 9, ay + 25), (cx - 9, ay + 1), (cx - 24, ay + 1)]
    if p["direction"] == "down":
        pts = [(x, 2 * ay - y) for (x, y) in up]
    else:
        pts = up
    c.poly(pts, fill=mat.lite(col, 0.2), outline=mat.rgba(mat.lite(col, 0.6), 230), w=1)
    c.glow(mat.box_c(cx, ay, 60, 60),
           lambda s: s.poly(pts, fill=mat.rgba(col, 255)),
           rad=10, gain=0.6, sharp=False)
