import math
from ..core import obj, P
from .. import mat


@obj("weight_dial", "Круглый циферблат-манометр: показывает вес от -1 до 1, стрелка отклоняется, шкала меняет цвет",
     ["gauge", "dial", "indicator"], (200, 220),
     params={
         "value": P("num", 0.0, -1, 1, anim=True, desc="вес доли ошибки от -1 до 1, положение стрелки"),
         "pulse": P("num", 0.0, 0, 1, anim=True, desc="яркость вспышки при получении ошибки"),
         "label": P("str", "", anim=True, desc="короткая подпись под циферблатом, до 8 символов"),
     },
     anchors={"top": (0, -110), "bottom": (0, 110)})
def draw(c, p, t):
    col = mat.tc(p["theme"])
    v = p["value"]
    pl = p["pulse"]

    W, H = 200, 220
    cx, cy = 100, 104
    R = 84
    rim = R + 8

    # тень под корпусом
    mat.shadow(c, mat.box_c(cx, cy + 6, 2 * rim, 2 * rim), rim, 10, 12, 130)

    # корпус: темно-синий градиент
    base = mat.dark((40, 62, 110), 0.15)
    mat.grad_rrect(c, mat.box_c(cx, cy, 2 * rim, 2 * rim), rim,
                   [(0, mat.lite(base, 0.28)), (0.55, base), (1, mat.dark(base, 0.55))])

    # металлический ободок
    mat.metal(c, mat.box_c(cx, cy, 2 * rim, 2 * rim), rim)

    # внутренняя темная шкала
    sc_r = R - 4
    c.circle((cx, cy), sc_r, fill=mat.dark((24, 34, 56), 0.25))

    # цвет шкалы: зеленая в норме, красная при большом отклонении
    dev = min(1.0, abs(v))
    norm_col = (70, 210, 110)
    err_col = (235, 70, 60)
    mix = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.9)
    shift = dev * (0.75 + 0.25 * mix)
    arc_col = (
        int(norm_col[0] + (err_col[0] - norm_col[0]) * shift),
        int(norm_col[1] + (err_col[1] - norm_col[1]) * shift),
        int(norm_col[2] + (err_col[2] - norm_col[2]) * shift),
    )

    # подсветка шкалы при отклонении
    glow_amt = 0.25 + 0.75 * dev + 0.4 * pl
    c.glow(mat.box_c(cx, cy, 2 * sc_r, 2 * sc_r),
           lambda s: s.circle((cx, cy), sc_r - 2, fill=mat.rgba(arc_col, 255)),
           rad=16, gain=glow_amt, sharp=False)

    # риски от минуса к плюсу: 11 шт от -1 до 1
    a0 = math.radians(135)
    a1 = math.radians(405)
    n = 11
    for i in range(n):
        f = i / (n - 1)
        ang = a0 + (a1 - a0) * f
        major = (i % 5 == 0)
        ln = 16 if major else 9
        wdt = 3 if major else 2
        r1 = sc_r - 6
        r0 = r1 - ln
        x0 = cx + math.cos(ang) * r0
        y0 = cy + math.sin(ang) * r0
        x1 = cx + math.cos(ang) * r1
        y1 = cy + math.sin(ang) * r1
        if major:
            tcol = mat.rgba(mat.lite(arc_col, 0.5), 255)
        else:
            tcol = mat.rgba((200, 210, 225), 200)
        c.line([(x0, y0), (x1, y1)], tcol, wdt)

    # зоны: отрицательная (левая) синевато-красная, положительная (правая) желтоватая
    # дуга нуля
    az = a0 + (a1 - a0) * 0.5
    zx = cx + math.cos(az) * (sc_r - 2)
    zy = cy + math.sin(az) * (sc_r - 2)
    c.line([(cx + math.cos(az) * (sc_r - 18), cy + math.sin(az) * (sc_r - 18)), (zx, zy)],
           mat.rgba((250, 250, 255), 255), 3)

    # стрелка: ярко-желтая
    # дергание при pulse
    jitter = 0.0
    if pl > 0.01:
        jitter = math.sin(t * 38.0) * 0.09 * pl
    ang = a0 + (a1 - a0) * ((v + 1) / 2.0) + jitter
    ax = cx + math.cos(ang) * (sc_r - 22)
    ay = cy + math.sin(ang) * (sc_r - 22)
    tail_x = cx - math.cos(ang) * 14
    tail_y = cy - math.sin(ang) * 14
    # тень стрелки
    c.line([(tail_x + 2, tail_y + 2), (ax + 2, ay + 2)], mat.rgba((0, 0, 0), 120), 5)
    c.line([(tail_x, tail_y), (ax, ay)], mat.rgba((255, 214, 40), 255), 5)
    c.line([(tail_x, tail_y), (ax, ay)], mat.rgba((255, 248, 180), 160), 2)

    # ось
    c.circle((cx, cy), 10, fill=mat.dark((60, 70, 92), 0.2),
             outline=mat.rgba((220, 230, 245), 220), w=2)
    c.circle((cx, cy), 4, fill=mat.rgba((255, 220, 60), 255))

    # стеклянный блик сверху
    c.shade_circle((cx - 26, cy - 30), 26, mat.rgba((255, 255, 255), 55))

    # цифровая подпись значения в центре-низу
    val_txt = "%+.2f" % v
    c.fit_text((cx, cy + 40), val_txt, 17, mat.rgba(arc_col, 255), 76)

    # подпись под циферблатом
    if p["label"]:
        c.fit_text((cx, H - 16), p["label"][:8], 15,
                   mat.rgba((235, 240, 250), 255), W - 24)