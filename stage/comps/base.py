"""Помощники композиций: короткие конструкторы предметов, связей и событий."""
from ..core import P


def base_args(pfx):
    """Общие параметры композиции: префикс id предметов и сдвиг по вертикали."""
    return {"pfx": P("str", pfx, desc="префикс id предметов (a-z0-9_, до 6 символов)"),
            "dy": P("num", 0, -150, 150, desc="сдвиг композиции по вертикали")}


def mk(oid, typ, x, y, params=None):
    """Предмет с центром (x, y); по умолчанию скрыт (alpha 0)."""
    p = {"alpha": 0}
    p.update(params or {})
    return {"id": oid, "type": typ, "at": [x, y], "params": p, "z": 0}


def lk(oid, a, b, bend=0):
    """Связь a -> b (формат id.точка); линия скрыта, пока событие не поднимет progress."""
    return {"id": oid, "type": "link", "z": -1,
            "params": {"from": a, "to": b, "progress": 0, "flow": 0, "bend": bend}}


def ev(word, oid, st, dur=0.5, after=0.0):
    """Событие: на слове word предмет oid меняет параметры из st."""
    e = {"word": word, "obj": oid, "set": st, "dur": dur, "ease": "smooth"}
    if after:
        e["after"] = after
    return e