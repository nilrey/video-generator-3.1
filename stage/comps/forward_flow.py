"""Композиция forward_flow: сигнал идет слева направо через слои нейронов."""
from ..core import comp, P
from .base import base_args, mk, lk, ev

PRM = base_args("ff")
PRM.update({"layers": P("num", 3, 2, 3, desc="число слоев"),
            "width": P("num", 2, 1, 3, desc="нейронов в каждом слое кроме последнего")})


@comp("forward_flow", "Слои нейронов слева направо, по связям бежит сигнал и зажигает слои по очереди", PRM,
      {"show": "слово, на котором появляются слои", "run": "слово, на котором по связям бежит сигнал"})
def build(a, w):
    """Слои из узлов, связи между соседними слоями, подписи вход и выход."""
    L, Wd, p, dy = int(round(a["layers"])), int(round(a["width"])), a["pfx"], a["dy"]
    xs = [100 + i * 340 / (L - 1) for i in range(L)]
    objs, evs, cols = [], [], []
    for i in range(L):
        n = 1 if i == L - 1 else Wd
        col = []
        for j in range(n):
            oid = "%sn%d%d" % (p, i, j)
            objs.append(mk(oid, "sum_node", xs[i], 440 + dy + (j - (n - 1) / 2) * 140, {"scale": 0.5, "level": 0.3, "label": ""}))
            evs.append(ev(w["show"], oid, {"alpha": 1}, 0.5, 0.15 * i))
            evs.append(ev(w["run"], oid, {"level": 0.9}, 0.5, 0.25 * i))
            col.append(oid)
        cols.append(col)
    for i in range(L - 1):
        for j, oa in enumerate(cols[i]):
            for k, ob in enumerate(cols[i + 1]):
                lid = "%sl%d%d%d" % (p, i, j, k)
                objs.append(lk(lid, oa + ".right", ob + ".left"))
                evs.append(ev(w["run"], lid, {"progress": 1, "flow": 0.9}, 0.6, 0.25 * i))
    yb = 440 + dy + (Wd - 1) / 2 * 140 + 90
    objs.append(mk(p + "bin", "badge", xs[0], yb, {"scale": 0.8, "label": "вход"}))
    objs.append(mk(p + "bout", "badge", xs[-1], yb, {"scale": 0.8, "label": "выход"}))
    evs.append(ev(w["show"], p + "bin", {"alpha": 1}))
    evs.append(ev(w["show"], p + "bout", {"alpha": 1}, 0.5, 0.3))
    return {"objects": objs, "events": evs}