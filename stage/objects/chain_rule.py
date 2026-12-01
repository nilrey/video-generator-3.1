import math
from ..core import obj, P
from .. import mat


@obj("chain_rule", "Цепное правило: цепь звеньев-производных загорается слева направо, в конце вспыхивает знак умножения",
     ["math", "chain", "backprop"], (520, 180),
     params={
         "links": P("num", 4, 2, 6, anim=True, desc="число звеньев в цепи, от 2 до 6"),
         "active": P("num", 0.0, 0, 1, anim=True, desc="доля звеньев, подсвеченных по очереди слева направо"),
     },
     anchors={"left": (-250, 0), "right": (250, 0), "top": (0, -90), "bottom": (0, 90)})
def draw(c, p, t):
    col = mat.tc(p["theme"])
    W, H = 520, 180
    n = max(2, min(6, int(round(p["links"]))))
    a = max(0.0, min(1.0, p["active"]))

    amber = (255, 176, 64)
    dim = (74, 88, 110)
    bg = (24, 28, 38)

    def clamp(v):
        return max(0.0, min(1.0, v))

    def mix(c1, c2, k):
        return tuple(int(round(c1[i] + (c2[i] - c1[i]) * k)) for i in range(3))

    # панель-основа на всю рамку
    mat.panel(c, mat.box_xywh(6, 6, W - 12, H - 12), col)

    # геометрия цепи считается из размера рамки и числа звеньев
    pad, g = 40, 12
    d = min(64, (W - 2 * pad - g * (n - 1)) / n)
    r = d / 2
    total = n * d + (n - 1) * g
    x0 = (W - total) / 2
    cy = 112
    centers = [x0 + r + i * (d + g) for i in range(n)]
    ks = [clamp(a * n - i) for i in range(n)]
    m = clamp((a - 0.92) / 0.08)

    # перемычки (под звеньями)
    for i in range(n - 1):
        mx = (centers[i] + centers[i + 1]) / 2
        kk = min(ks[i], ks[i + 1])
        bc = mix((120, 128, 142), amber, kk)
        bar = mat.box_c(mx, cy, g + 14, 9)
        c.rrect(bar, 4, fill=bc, outline=mat.rgba(mat.lite(bc, 0.5), 200), w=1)

    # звенья
    for i in range(n):
        cx = centers[i]
        k = ks[i]
        fc = mix(dim, amber, k)
        mat.shadow(c, mat.box_c(cx, cy + 4, d, d), r, 6, 8, 110)
        mat.grad_rrect(c, mat.box_c(cx, cy, d, d), r,
                       [(0, mat.lite(fc, 0.3)), (1, mat.dark(fc, 0.55))])
        c.circle((cx, cy), r, outline=mat.rgba(mat.lite(fc, 0.5), 220), w=2)
        c.circle((cx, cy), r * 0.62, fill=mat.dark(mix(bg, amber, 0.35 * k), 0.8))
        c.circle((cx, cy), r * 0.62, outline=mat.rgba(col, 230), w=2)
        c.shade_circle((cx - r * 0.45, cy - r * 0.55), r * 0.16, mat.rgba((255, 255, 255), 80))
        c.fit_text((cx, cy), "f%d'" % (i + 1), 18, mat.rgba((236, 242, 250), 255), d * 0.5)

    # свечение активных звеньев
    for i in range(n):
        k = ks[i]
        if k > 0.05:
            cx = centers[i]
            gain = k * (0.7 + 0.15 * math.sin(2.0 * t + i))
            c.glow(mat.box_c(cx, cy, d, d),
                   lambda s, cx=cx: s.circle((cx, cy), r, fill=mat.rgba(amber, 255)),
                   rad=12, gain=gain, sharp=False)

    # единое теплое свечение цепи и знак умножения
    if m > 0.02:
        def whole(s):
            for j in range(n):
                s.circle((centers[j], cy), r, fill=mat.rgba(amber, 255))
            for j in range(n - 1):
                mx2 = (centers[j] + centers[j + 1]) / 2
                s.rrect(mat.box_c(mx2, cy, g + 14, 9), 4, fill=mat.rgba(amber, 255))

        c.glow(mat.box_c(W / 2, cy, total, d), whole, rad=16,
               gain=m * (0.7 + 0.1 * math.sin(3.0 * t)), sharp=False)

        sx, sy = W / 2, 34
        c.circle((sx, sy), 18, fill=mix(bg, mat.dark(amber, 0.4), m))
        c.circle((sx, sy), 18, outline=mat.rgba(amber, int(255 * m)), w=2)
        al = int(255 * m)
        c.line([(sx - 8, sy - 8), (sx + 8, sy + 8)], mat.rgba((255, 224, 160), al), 4)
        c.line([(sx - 8, sy + 8), (sx + 8, sy - 8)], mat.rgba((255, 224, 160), al), 4)
        c.glow(mat.box_c(sx, sy, 36, 36),
               lambda s: s.circle((sx, sy), 18, fill=mat.rgba(amber, 255)),
               rad=10, gain=m * 0.8, sharp=False)