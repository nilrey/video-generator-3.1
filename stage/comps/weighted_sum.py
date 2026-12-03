"""Композиция weighted_sum: входы умножаются на веса и складываются в узле суммы."""
from ..core import comp, P
from .base import base_args, mk, lk, ev

PRM = base_args("ws")
PRM["names"] = P("str", "рост,вес,цвет", desc="названия входов через запятую, от 2 до 3, до 14 символов каждое")
WTS = (0.8, 0.3, 0.6)


@comp("weighted_sum", "Входные данные умножаются на веса и складываются в узле суммы, получается результат", PRM,
      {"inputs": "слово, на котором появляются входы", "mult": "слово, на котором входы умножаются на веса",
       "sum": "слово, на котором появляется сумма", "result": "слово, на котором выдается результат"})
def build(a, w):
    """Файлы-входы слева, бейджи весов на связях, узел суммы справа, результат под ним."""
    nm = [x.strip()[:14] for x in a["names"].split(",") if x.strip()][:3]
    if len(nm) < 2:
        raise ValueError("композиция weighted_sum: нужно от 2 до 3 названий входов в names")
    p, cy = a["pfx"], 440 + a["dy"]
    n = len(nm)
    objs = [mk(p + "s", "sum_node", 360, cy, {"scale": 0.9, "level": 0.2, "label": "сумма"}),
            mk(p + "r", "badge", 360, cy + 150, {"scale": 0.8, "label": "результат"}),
            lk(p + "lr", p + "s.bottom", p + "r.top")]
    evs = [ev(w["sum"], p + "s", {"alpha": 1, "level": 0.9}, 0.6),
           ev(w["result"], p + "lr", {"progress": 1, "flow": 0.9}, 0.5),
           ev(w["result"], p + "r", {"alpha": 1}, 0.5, 0.3)]
    for i, name in enumerate(nm):
        y = cy + (i - (n - 1) / 2) * 125
        objs.append(mk("%sf%d" % (p, i), "file", 90, y, {"scale": 0.9, "kind": "data", "label": name}))
        objs.append(mk("%sw%d" % (p, i), "badge", 201, (y + cy) / 2, {"scale": 0.55, "label": "x%.1f" % WTS[i]}))
        objs.append(lk("%sl%d" % (p, i), "%sf%d.right" % (p, i), p + "s.left"))
        evs.append(ev(w["inputs"], "%sf%d" % (p, i), {"alpha": 1}, 0.5, 0.15 * i))
        evs.append(ev(w["mult"], "%sw%d" % (p, i), {"alpha": 1}, 0.4, 0.15 * i))
        evs.append(ev(w["mult"], "%sl%d" % (p, i), {"progress": 1, "flow": WTS[i]}, 0.6, 0.15 * i))
    return {"objects": objs, "events": evs}