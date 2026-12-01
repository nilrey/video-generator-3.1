import math
import random
from ..core import obj, P
from .. import mat


@obj("error_signal", "Волна красных искр: ошибка расходится по слоям сети от выхода к входу",
     ["effect", "signal"], (420, 300),
     params={
         "intensity": P("num", 0.6, 0, 1, anim=True, desc="яркость и плотность частиц"),
         "spread": P("num", 0.4, 0, 1, anim=True, desc="ширина расхождения волны"),
         "reverse": P("bool", False, anim=True, desc="направление от входа к выходу"),
     },
     anchors={"start": (190, 130), "end": (-190, -130)})
def draw(c, p, t):
    col = mat.tc(p["theme"])
    W, H = 420, 300
    inten = p["intensity"]
    spread = p["spread"]
    rev = 1.0 if p["reverse"] else -1.0

    # базовые цвета: красный и оранжевый от темы
    red = mat.dark(col, 0.15)
    orange = mat.lite(col, 0.35)
    hot = mat.lite(col, 0.7)

    # активность: пульсация
    pulse = 0.75 + 0.25 * math.sin(t * 2.2)

    rnd = random.Random(4242)
    n = 34
    # линия движения волны от выхода (правый низ) к входу (левый верх)
    # параметр прогресса волны
    phase = (t * 0.18) % 1.0

    rad_glow = 10

    def draw_wave(sub):
        for i in range(n):
            # базовое положение вдоль диагонали
            base = i / float(n - 1)
            # сдвиг волны во времени, от выхода к входу или наоборот
            if rev > 0:
                u = (base + phase) % 1.0
            else:
                u = (base - phase) % 1.0
            # координаты вдоль диагонали: правый низ -> левый верх
            x = W * (1.0 - u) + (u - 0.5) * 0
            y = H * (1.0 - u)
            # поперечное расхождение
            lateral = (rnd.random() - 0.5) * (30 + 160 * spread)
            # колыхание
            wob = math.sin(t * 3.0 + i * 1.7) * (4 + 8 * spread)
            ang = math.atan2(-H, -W)
            px = x + math.cos(ang + math.pi / 2) * (lateral + wob)
            py = y + math.sin(ang + math.pi / 2) * (lateral + wob)
            # яркость: в начале волны ярче, к концу тусклее
            fade = 1.0 - 0.75 * u
            bright = fade * (0.35 + 0.65 * inten) * pulse
            if bright < 0.03:
                continue
            r = (2.0 + 5.0 * inten) * (0.5 + 0.5 * fade)
            # выбор цвета
            pick = rnd.random()
            if pick < 0.5:
                cc = red
            elif pick < 0.85:
                cc = orange
            else:
                cc = hot
            # след: короткая линия к предыдущей позиции
            trail = 14 + 22 * inten
            tx = px + math.cos(ang) * trail
            ty = py + math.sin(ang) * trail
            c.line([(px, py), (tx, ty)], mat.rgba(cc, int(80 * bright)), max(1.0, r * 0.6))
            sub.circle((px, py), r, fill=mat.rgba(cc, 255))

    # свечение только при заметной интенсивности
    if inten > 0.08:
        c.glow(mat.box_xywh(0, 0, W, H), draw_wave, rad=rad_glow, gain=0.6 * inten, sharp=False)
    else:
        draw_wave(c)

    # пара крупных искр в конце волны
    for k in range(3):
        uu = (k / 3.0 + phase * 1.3) % 1.0
        xx = W * (1.0 - uu)
        yy = H * (1.0 - uu)
        rr = 1.5 + 3.0 * inten * (1.0 - uu)
        c.shade_circle((xx, yy), rr * 1.8, mat.rgba(hot, int(60 * inten)))
        c.circle((xx, yy), rr, fill=mat.rgba(hot, 255))