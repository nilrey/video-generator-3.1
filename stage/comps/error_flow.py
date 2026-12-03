"""Композиция error_flow: ошибка на выходе течет вниз по связям и делится между нейронами по долям."""
from ..core import comp, P
from .base import base_args, mk, lk, ev

PRM = base_args("ef")
PRM["width"] = P("num", 3, 2, 3, desc="число нейронов в нижнем слое")
SH = (0.9, 0.3, 0.6, 0.3, 0.8, 0.5, 0.7, 0.4)  # доли ошибки на связях: яркость и размер пакетов


@comp("error_flow", "Индикатор ошибки сверху, от него вниз по связям течет ошибка и делится между нейронами по долям", PRM,
      {"err": "слово, на котором появляется ошибка", "back": "слово, на котором ошибка идет к первому слою",
       "split": "слово, на котором ошибка делится по связям", "share": "слово, на котором появляется подпись доли"})
def build(a, w):
    """loss_meter сверху, два нейрона, ниже width нейронов; связи несут поток ошибки вниз."""
    Wd, p, dy = int(round(a["width"])), a["pfx"], a["dy"]
    top = [150, 390]
    bot = [150, 390] if Wd == 2 else [100, 270, 440]
    objs = [mk(p + "k", "badge", 270, 118 + dy, {"scale": 0.8, "label": "ошибка на выходе"}),
            mk(p + "m", "loss_meter", 270, 215 + dy, {"scale": 0.7, "value": 0.85, "pulse": 1, "label": "ошибка"}),
            mk(p + "d", "badge", 270, 725 + dy, {"scale": 0.8, "label": "доля на вес"})]
    evs = [ev(w["err"], p + "m", {"alpha": 1}), ev(w["err"], p + "k", {"alpha": 1}),
           ev(w["share"], p + "d", {"alpha": 1})]
    for i, x in enumerate(top):
        objs.append(mk("%st%d" % (p, i), "sum_node", x, 410 + dy, {"scale": 0.5, "level": 0.2, "label": ""}))
        objs.append(lk("%slt%d" % (p, i), p + "m.bottom", "%st%d.top" % (p, i)))
        evs.append(ev(w["back"], "%st%d" % (p, i), {"alpha": 1, "level": 0.9}, 0.6))
        evs.append(ev(w["back"], "%slt%d" % (p, i), {"progress": 1, "flow": 0.9}, 0.8))
    n = 0
    for j, x in enumerate(bot):
        objs.append(mk("%sb%d" % (p, j), "sum_node", x, 610 + dy, {"scale": 0.5, "level": 0.2, "label": ""}))
        evs.append(ev(w["split"], "%sb%d" % (p, j), {"alpha": 1}, 0.5))
        for i in range(len(top)):
            lid = "%slb%d%d" % (p, i, j)
            objs.append(lk(lid, "%st%d.bottom" % (p, i), "%sb%d.top" % (p, j)))
            evs.append(ev(w["split"], lid, {"progress": 1, "flow": SH[n % len(SH)]}, 0.7, 0.08 * n))
            n += 1
    return {"objects": objs, "events": evs}