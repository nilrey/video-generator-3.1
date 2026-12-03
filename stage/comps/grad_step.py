"""Композиция grad_step: вес делает шаг в сторону уменьшения ошибки, индикатор ошибки падает."""
from ..core import comp, P
from .base import base_args, mk, lk, ev

PRM = base_args("gs")
PRM["shift"] = P("num", 0.4, 0.1, 0.6, desc="величина шага: на сколько сдвигается вес")


@comp("grad_step", "Два индикатора: вес сдвигается шагом вниз, ошибка после этого падает", PRM,
      {"start": "слово, на котором появляются индикаторы", "step": "слово, на котором вес делает шаг",
       "drop": "слово, на котором ошибка падает"})
def build(a, w):
    """Индикатор веса слева, индикатор ошибки справа, дуговая связь снизу и подпись шага."""
    p, cy, sh = a["pfx"], 440 + a["dy"], a["shift"]
    objs = [mk(p + "w", "gauge", 135, cy, {"scale": 1.2, "value": 0.8, "label": "вес"}),
            mk(p + "e", "gauge", 405, cy, {"scale": 1.2, "value": 0.85, "label": "ошибка"}),
            lk(p + "l", p + "w.bottom", p + "e.bottom", 80),
            mk(p + "b", "badge", 270, cy + 170, {"scale": 0.8, "label": "шаг спуска"})]
    evs = [ev(w["start"], p + "w", {"alpha": 1}), ev(w["start"], p + "e", {"alpha": 1}, 0.5, 0.2),
           ev(w["step"], p + "w", {"value": round(0.8 - sh, 2)}, 0.8),
           ev(w["step"], p + "l", {"progress": 1, "flow": 0.9}, 0.8),
           ev(w["step"], p + "b", {"alpha": 1}, 0.5),
           ev(w["drop"], p + "e", {"value": round(max(0.05, 0.85 - 1.5 * sh), 2)}, 0.9)]
    return {"objects": objs, "events": evs}