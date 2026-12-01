import math
from ..core import obj, P
from .. import mat


@obj("loss_meter", "Полукруглый индикатор ошибки сети со стрелкой и пульсацией при высоком уровне",
     ["indicator", "meter"], (240, 160),
     params={
         "value": P("num", 0.0, 0, 1, anim=True, desc="уровень ошибки, 0 норма, 1 максимум"),
         "pulse": P("num", 0.0, 0, 1, anim=True, desc="яркость пульсации красным при высокой ошибке"),
         "label": P("str", "", anim=True, desc="подпись над шкалой, до 12 символов"),
     },
     anchors={"top": (0, -80), "bottom": (0, 80)})
def draw(c, p, t):
    col = mat.tc(p["theme"])
    v = p["value"]
    pl = p["pulse"]
    W, H = 240, 160

    cx = W / 2
    cy = 78
    r = 60

    # тень под прибором (внутри рамки с запасом)
    mat.shadow(c, mat.box_c(cx, cy + 2, 2 * r, r + 14), 12, 6, 10, 120)

    # корпус
    body = mat.box_xywh(cx - r - 8, cy - r - 8, 2 * r + 16, r + 18)
    mat.grad_rrect(c, body, 16, [(0, mat.lite(col, 0.15)), (1, mat.dark(col, 0.75))])

    # шкала: дуга от зеленого к красному
    steps = 24
    for i in range(steps):
        a0 = math.pi + (math.pi * i) / steps
        a1 = math.pi + (math.pi * (i + 1)) / steps
        k = i / (steps - 1.0)
        if k < 0.5:
            cc = mat.lite((40, 200, 90), 0.1 + 0.3 * k)
        else:
            cc = mat.dark((230, 70, 50), 0.0 + 0.4 * (k - 0.5))
        pts = [(cx + (r - 4) * math.cos(a0), cy + (r - 4) * math.sin(a0)),
               (cx + (r - 4) * math.cos(a1), cy + (r - 4) * math.sin(a1)),
               (cx + (r - 14) * math.cos(a1), cy + (r - 14) * math.sin(a1)),
               (cx + (r - 14) * math.cos(a0), cy + (r - 14) * math.sin(a0))]
        c.poly(pts, fill=cc)

    # внутренний диск
    disc = mat.box_c(cx, cy, 2 * (r - 18), 2 * (r - 18))
    mat.grad_rrect(c, disc, r - 18, [(0, mat.dark(col, 0.9)), (1, mat.dark(col, 0.55))])

    # стрелка
    ang = math.pi + math.pi * v
    ax = cx + (r - 20) * math.cos(ang)
    ay = cy + (r - 20) * math.sin(ang)
    c.line([(cx, cy), (ax, ay)], mat.rgba(mat.lite(col, 0.6), 255), 4)
    c.circle((cx, cy), 6, fill=mat.lite(col, 0.4))

    # пульсация: обводка корпуса
    if pl > 0.02:
        c.rrect(body, 16, outline=mat.rgba((255, 80, 60), int(80 + 175 * pl)), w=3)

    # крупная цифра ошибки
    err = int(round(v * 100))
    txt = str(err)
    if pl > 0.02:
        c.glow(mat.box_c(cx, cy - 16, 80, 40),
               lambda s: s.circle((cx, cy - 16), 18, fill=mat.rgba((255, 80, 60), 255)),
               rad=10, gain=pl, sharp=False)
    c.fit_text((cx, cy - 16), txt, 30, mat.rgba((245, 248, 252), 255), 80)

    # подпись сверху
    if p["label"]:
        c.fit_text((cx, cy - r + 4), p["label"][:12], 12,
                   mat.rgba((225, 232, 240), 255), 140)