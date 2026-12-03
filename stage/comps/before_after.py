"""Композиция before_after: два состояния одного индикатора рядом с подписями до и после."""
from ..core import comp, P
from .base import base_args, mk, lk, ev

PRM = base_args("ba")
PRM.update({"v_from": P("num", 0.85, 0, 1, desc="значение до"),
            "v_to": P("num", 0.25, 0, 1, desc="значение после"),
            "label": P("str", "нагрузка", desc="подпись индикатора, до 14 символов"),
            "left": P("str", "до", desc="подпись левого состояния"),
            "right": P("str", "после", desc="подпись правого состояния")})


@comp("before_after", "Два индикатора рядом: состояние до и после, правый меняется на глазах", PRM,
      {"left": "слово, на котором появляется состояние до", "right": "слово, на котором появляется состояние после",
       "change": "слово, на котором значение справа меняется"})
def build(a, w):
    """Левый и правый индикаторы с бейджами, между ними дуговая связь."""
    p, cy = a["pfx"], 440 + a["dy"]
    objs = [mk(p + "a", "gauge", 135, cy, {"scale": 1.2, "value": a["v_from"], "label": a["label"][:14]}),
            mk(p + "c", "gauge", 405, cy, {"scale": 1.2, "value": a["v_from"], "label": a["label"][:14]}),
            mk(p + "ta", "badge", 135, cy - 110, {"scale": 0.8, "label": a["left"]}),
            mk(p + "tc", "badge", 405, cy - 110, {"scale": 0.8, "label": a["right"]}),
            lk(p + "l", p + "a.bottom", p + "c.bottom", 80)]
    evs = [ev(w["left"], p + "a", {"alpha": 1}), ev(w["left"], p + "ta", {"alpha": 1}),
           ev(w["right"], p + "c", {"alpha": 1}), ev(w["right"], p + "tc", {"alpha": 1}),
           ev(w["right"], p + "l", {"progress": 1, "flow": 0.8}, 0.7),
           ev(w["change"], p + "c", {"value": a["v_to"]}, 0.9)]
    return {"objects": objs, "events": evs}