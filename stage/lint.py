"""Проверка связности сцены stage: связи, подписи, события, пересечения рамок (до озвучки и рендера)."""
import math

from .core import REG, EASE, value, event_time, expand, _defaults

OVERLAP_ERR = False   # True: пересечение рамок считать ошибкой (сейчас предупреждение)
LINK_ERR = False      # True: связь, которая нигде не прорисована, считать ошибкой
ABS = {"weight_box", "gradient_arrow", "input_vector", "loss_meter", "prediction_card", "activation_curve"}
IDEA_MIN = 15         # минимальная длина idea
NEAR = 150.0          # радиус поиска подписи badge
VIS = 0.5             # alpha выше этого значения считается видимым


def _build(spec, prev):
    """Предметы сцены {id: dict(type, init, own)}; own=True у объявленных в этой сцене; None если тип неизвестен."""
    cont = bool(spec.get("continue")) and bool(prev)
    objs = {k: dict(type=v["type"], init=dict(v["init"]), own=False) for k, v in prev.items()} if cont else {}
    for o in spec.get("objects", []):
        typ = o["type"]
        if typ not in REG:
            return None
        cur = objs.get(o["id"])
        init = dict(cur["init"]) if cur else _defaults(typ)
        init.update(o.get("params") or {})
        if "at" in o:
            init["x"], init["y"] = o["at"]
        objs[o["id"]] = dict(type=typ, init=init, own=True)
    return objs


def _events(spec, sc):
    """События: (кривые по (obj, param), моменты времени, моменты стартов, число событий, id с событиями не alpha)."""
    evs, ts, starts, touched, n = {}, set(), set(), set(), 0
    for e in spec.get("events", []):
        try:
            t0 = event_time(e, sc)
        except ValueError:
            continue
        dur = float(e.get("dur", 0.5))
        ease = EASE[e.get("ease", "smooth")]
        n += 1
        ts.update((t0, t0 + dur))
        starts.add(round(t0, 2))
        for pn, v in e["set"].items():
            evs.setdefault((e["obj"], pn), []).append((t0, dur, v, ease))
            if pn != "alpha":
                touched.add(e["obj"])
    for lst in evs.values():
        lst.sort(key=lambda r: r[0])
    return evs, ts, starts, n, touched


def _at(o, oid, evs, t):
    """Значения всех параметров предмета в момент t."""
    return {pn: value(v, evs.get((oid, pn), []), t) for pn, v in o["init"].items()}


def _box(o, p):
    """Рамка предмета (x0, y0, x1, y1) с учетом масштаба."""
    w, h = REG[o["type"]]["size"]
    s = p["scale"]
    return (p["x"] - w * s / 2, p["y"] - h * s / 2, p["x"] + w * s / 2, p["y"] + h * s / 2)


def _inside(a, b):
    """Рамка a целиком лежит внутри рамки b (допуск 2 единицы)."""
    return a[0] >= b[0] - 2 and a[1] >= b[1] - 2 and a[2] <= b[2] + 2 and a[3] <= b[3] + 2


def _hit(a, b):
    """Рамки пересекаются заметно (больше 6 единиц по обеим осям)."""
    return min(a[2], b[2]) - max(a[0], b[0]) > 6 and min(a[3], b[3]) - max(a[1], b[1]) > 6


def lint_scene(sc, words, prev=None):
    """Проверка связности сцены stage. sc: сцена (ill_params, idea), words: слова text,
    prev: состояние предметов прошлой сцены группы. Возвращает (ошибки, предупреждения, состояние в конце сцены)."""
    err, warn = [], []
    spec = expand(sc.get("ill_params") or {})
    objs = _build(spec, prev)
    if objs is None:
        return err, warn, {}
    evs, ts, starts, n_ev, touched = _events(spec, {"start": 0.0, "words": words})
    end = max(ts) if ts else 1.0
    ts.update((0.0, end))
    times = sorted(ts)
    ends = {oid: _at(o, oid, evs, end) for oid, o in objs.items()}

    idea = sc.get("idea")
    if not isinstance(idea, str) or len(idea.strip()) < IDEA_MIN:
        warn.append("нет поля idea (что зритель поймет без звука), минимум %d символов" % IDEA_MIN)

    full = [i for i, o in objs.items() if REG[o["type"]]["full"]]
    if not full:
        warn.append("нет ни одной связи (link): предметы будут стоять отдельно друг от друга")
    linked = set()
    for lid in full:
        for side in ("from", "to"):
            linked.add(str(ends[lid].get(side, "")).partition(".")[0])
        if objs[lid]["own"] and max(_at(objs[lid], lid, evs, t)["progress"] for t in times) <= 0.001:
            (err if LINK_ERR else warn).append("связь %s: progress нигде не поднимается выше 0, линия не появится" % lid)

    vis = {i: any(_at(o, i, evs, t)["alpha"] > VIS for t in times)
           for i, o in objs.items() if not REG[o["type"]]["full"]}
    for oid, o in objs.items():
        if o["own"] and vis.get(oid) and o["type"] != "badge" and oid not in linked and oid not in touched:
            warn.append("предмет %s (%s) виден, но не связан ни с чем и не меняется: уберите или дайте роль" % (oid, o["type"]))

    if n_ev < 2:
        warn.append("меньше двух событий: кадр будет почти статичным")
    elif len(starts) == 1:
        warn.append("все события привязаны к одному моменту: разнесите их по разным словам текста")

    badges = [(ends[i]["x"], ends[i]["y"]) for i, o in objs.items() if o["type"] == "badge" and vis.get(i)]
    for oid, o in objs.items():
        if not (o["own"] and vis.get(oid) and o["type"] in ABS):
            continue
        p = ends[oid]
        has_lab = "label" in REG[o["type"]]["params"] and str(p.get("label") or "").strip()
        near = any(math.hypot(bx - p["x"], by - p["y"]) <= NEAR for bx, by in badges)
        if not has_lab and not near:
            warn.append("предмет %s (%s) без подписи: задайте label или поставьте рядом badge" % (oid, o["type"]))

    seen = set()
    for t in times:
        bx = {}
        for oid, o in objs.items():
            if REG[o["type"]]["full"]:
                continue
            p = _at(o, oid, evs, t)
            if p["alpha"] > VIS:
                bx[oid] = _box(o, p)
        ids = sorted(bx)
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                if (a, b) in seen or _inside(bx[a], bx[b]) or _inside(bx[b], bx[a]):
                    continue
                if _hit(bx[a], bx[b]):
                    seen.add((a, b))
                    (err if OVERLAP_ERR else warn).append("рамки %s и %s пересекаются около %.1f с" % (a, b, t))

    state = {oid: dict(type=o["type"], init=ends[oid]) for oid, o in objs.items()}
    return err, warn, state