import math
from ..core import obj, P
from .. import mat


@obj("gradient_arrow", "Изогнутая стрелка с градиентом от красного к синему и бегущими частицами",
     ["arrow", "flow", "indicator"], (360, 260),
     params={
         "progress": P("num", 1.0, 0.0, 1.0, anim=True, desc="степень прорисовки стрелки, 0-1"),
         "flow": P("num", 0.6, 0.0, 1.0, anim=True, desc="интенсивность бегущих частиц, 0-1"),
         "reverse": P("bool", False, anim=True, desc="направление частиц: False к голове, True к хвосту"),
     },
     anchors={"head": (150, -100), "tail": (-150, 100)})
def draw(c, p, t):
    col = mat.tc(p["theme"])
    pr = p["progress"]
    fl = p["flow"]
    rev = p["reverse"]

    # Кривая Безье: хвост внизу-слева, голова вверху-справа
    p0 = (50.0, 200.0)
    p1 = (60.0, 70.0)
    p2 = (300.0, 190.0)
    p3 = (310.0, 70.0)

    def bez(s):
        u = 1.0 - s
        x = u * u * u * p0[0] + 3 * u * u * s * p1[0] + 3 * u * s * s * p2[0] + s * s * s * p3[0]
        y = u * u * u * p0[1] + 3 * u * u * s * p1[1] + 3 * u * s * s * p2[1] + s * s * s * p3[1]
        return (x, y)

    # Красный -> синий градиент
    red = (230, 60, 60)
    blue = (60, 110, 230)

    def mix(k):
        return (int(red[0] + (blue[0] - red[0]) * k),
                int(red[1] + (blue[1] - red[1]) * k),
                int(red[2] + (blue[2] - red[2]) * k))

    # Дорожка стрелки (тень)
    n = 40
    pts = [bez(i / n) for i in range(n + 1)]
    mat.shadow(c, mat.box_xywh(40, 60, 290, 160), 20, 8, 12, 100)

    # Прорисовка: сколько сегментов показать
    shown = max(1, int(round(n * pr)))
    seg = 6
    for i in range(shown):
        s0 = i / n
        s1 = (i + 1) / n
        a0 = bez(s0)
        a1 = bez(s1)
        colr = mix((s0 + s1) * 0.5)
        # широкая основа
        c.line([a0, a1], mat.rgba(colr, 255), seg + 2)
        # светлая сердцевина
        c.line([a0, a1], mat.rgba(mat.lite(colr, 0.35), 255), max(2, seg - 3))

    # Свечение по всей видимой части
    if pr > 0.05:
        def glow_fn(sub):
            for i in range(shown):
                a0 = bez(i / n)
                a1 = bez((i + 1) / n)
                sub.line([a0, a1], mat.rgba(mix(i / n), 255), seg)
        c.glow(mat.box_xywh(40, 60, 290, 160), glow_fn, rad=10, gain=0.7 * pr, sharp=False)

    # Голова стрелки (треугольник)
    if pr > 0.85:
        head = bez(1.0)
        prev = bez(0.96)
        dx = head[0] - prev[0]
        dy = head[1] - prev[1]
        ln = math.hypot(dx, dy) or 1.0
        ux, uy = dx / ln, dy / ln
        # перпендикуляр
        px, py = -uy, ux
        hw = 14.0
        hl = 26.0
        tip = (head[0] + ux * 6, head[1] + uy * 6)
        b1 = (head[0] - ux * hl + px * hw, head[1] - uy * hl + py * hw)
        b2 = (head[0] - ux * hl - px * hw, head[1] - uy * hl - py * hw)
        c.glow(mat.box_xywh(head[0] - 30, head[1] - 30, 60, 60),
               lambda s: s.poly([tip, b1, b2], fill=mat.rgba(blue, 255)),
               rad=12, gain=0.9, sharp=False)
        c.poly([tip, b1, b2], fill=blue)
        c.poly([tip, b1, b2], outline=mat.rgba(mat.lite(blue, 0.5), 220), w=2)

    # Бегущие частицы
    if fl > 0.02:
        cnt = 5
        for i in range(cnt):
            base = (t * 0.35 + i / cnt) % 1.0
            s = (1.0 - base) if rev else base
            if s > pr:
                continue
            pos = bez(s)
            cr = 3.5 + 3.0 * fl
            pc = mix(s)
            bright = mat.lite(pc, 0.5)
            c.glow(mat.box_c(pos[0], pos[1], cr * 4, cr * 4),
                   lambda sub, pp=pos, rr=cr, cc=bright: sub.circle(pp, rr, fill=mat.rgba(cc, 255)),
                   rad=8, gain=0.8 * fl, sharp=False)
            c.circle(pos, cr, fill=bright)

    # Точки-анкоры
    tail_pt = bez(0.0)
    mat.led(c, tail_pt, 4, mat.dark(red, 0.2), pr > 0.05)
    head_pt = bez(1.0)
    mat.led(c, head_pt, 4, mat.dark(blue, 0.2), pr > 0.85)