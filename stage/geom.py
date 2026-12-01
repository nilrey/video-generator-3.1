"""Проверка геометрии сцены stage: выход за рабочую зону и пересечения рамок видимых предметов в покое."""
from .core import Stage, REG

ZONE = (0, 100, 540, 830)  # рабочая зона кадра: x0, y0, x1, y1
MOVE = ("x", "y", "scale")  # параметры, при изменении которых предмет считается движущимся
TOL = 4  # допуск в логических единицах (касание не считается пересечением)
STEP = 0.1  # шаг выборки времени, секунды


def _box(st, oid, t):
    """Рамка предмета oid в момент t с учетом scale и его прозрачность: (x0, y0, x1, y1, alpha)."""
    p = st.state(oid, t)
    w, h = REG[st.objs[oid]["type"]]["size"]
    sc = p["scale"]
    return (p["x"] - w * sc / 2, p["y"] - h * sc / 2, p["x"] + w * sc / 2, p["y"] + h * sc / 2, p["alpha"])


def _moving(st, oid, t):
    """Идет ли в момент t событие x, y или scale у предмета oid."""
    return any(s0 <= t < s0 + d for pn in MOVE for s0, d, _v, _e in st.ev.get((oid, pn), []))


def geom_check(spec, words, dur, prev=None):
    """Проверить сцену stage; возвращает (список ошибок, Stage сцены для следующей continue-сцены).
    words: слова сцены с относительными временами; dur: оценка длительности сцены; prev: Stage прошлой сцены."""
    st = Stage(spec, dict(start=0.0, end=dur, words=words), prev, 1.0)
    err, seen_out, seen_ov = [], set(), set()
    vis = [o for o in st.objs if not REG[st.objs[o]["type"]]["full"]]
    ts = [i * STEP for i in range(int(dur / STEP) + 1)] + [dur]
    for t in ts:
        bx = {o: _box(st, o, t) for o in vis}
        # выход за рабочую зону (только для неподвижных видимых предметов)
        for o, b in bx.items():
            if o in seen_out or b[4] <= 0.5 or _moving(st, o, t):
                continue
            if b[0] < ZONE[0] - TOL or b[1] < ZONE[1] - TOL or b[2] > ZONE[2] + TOL or b[3] > ZONE[3] + TOL:
                seen_out.add(o)
                err.append("предмет %s (%s) выходит за зону x %d..%d, y %d..%d около %.1f с: рамка (%d, %d, %d, %d); "
                           "уменьшите scale или сдвиньте" % (o, st.objs[o]["type"], *ZONE, t, *[round(v) for v in b[:4]]))
        # пересечения полностью видимых неподвижных предметов
        cur = [o for o in vis if bx[o][4] > 0.9 and not _moving(st, o, t)]
        for i, a in enumerate(cur):
            for b in cur[i + 1:]:
                if (a, b) in seen_ov:
                    continue
                ba, bb = bx[a], bx[b]
                w = min(ba[2], bb[2]) - max(ba[0], bb[0])
                h = min(ba[3], bb[3]) - max(ba[1], bb[1])
                if w > TOL and h > TOL:
                    seen_ov.add((a, b))
                    err.append("рамки %s (%s) и %s (%s) пересекаются около %.1f с: сдвиньте, уменьшите scale "
                               "или уберите ненужный предмет (не включайте его в keep либо alpha 0)"
                               % (a, st.objs[a]["type"], b, st.objs[b]["type"], t))
    return err, st