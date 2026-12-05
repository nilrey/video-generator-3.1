"""Точки привязки top, bottom, left, right по нарисованному контуру предмета."""
import numpy as np

from .mat import C

# новое: стороны и их положение на рамке в долях от (ширина, высота) относительно центра
SIDES = {"top": (0, -0.5), "bottom": (0, 0.5), "left": (-0.5, 0), "right": (0.5, 0)}
MIN_A = 200   # плотнее этого значения считается рисунком (тени и свечение слабее)
PAD = 40      # поля слоя, как при рендере
_cache = {}


def _key(spec, p):
    """Ключ кеша: функция рисования и собственные параметры предмета (числа округляются до 0.1)."""
    vals = []
    for n in sorted(spec["params"]):
        v = p.get(n)
        vals.append(round(v, 1) if isinstance(v, float) else repr(v))
    return (spec["draw"], tuple(vals))


def _first(line):
    """Номер первого плотного пикселя на луче; 0 (край рамки), если луч прошел мимо рисунка."""
    hit = np.flatnonzero(line >= MIN_A)
    return int(hit[0]) if hit.size else 0


def side_pts(spec, p):
    """Смещения четырех точек от центра предмета без учета scale: {сторона: (dx, dy)}."""
    key = _key(spec, p)
    if key not in _cache:
        w, h = spec["size"]
        lay = C(w + 2 * PAD, h + 2 * PAD, 1.0, -PAD, -PAD)
        spec["draw"](lay, dict(p), 0.0)  # чистый рисунок: без glow, alpha и scale
        a = np.asarray(lay.im.getchannel("A"))
        col = a[PAD:PAD + h, PAD + w // 2]  # вертикаль через центр
        row = a[PAD + h // 2, PAD:PAD + w]  # горизонталь через центр
        _cache[key] = {
            "top": (0, -h / 2 + _first(col[:h // 2])),
            "bottom": (0, h / 2 - _first(col[h // 2:][::-1])),
            "left": (-w / 2 + _first(row[:w // 2]), 0),
            "right": (w / 2 - _first(row[w // 2:][::-1]), 0),
        }
    return _cache[key]