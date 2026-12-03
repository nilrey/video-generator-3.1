"""Ворота для композиций: развертывание с крайними аргументами, проверка схемы, связности и тест-рендер.
Запуск: python -m stage.gate_comp имя [--preview p.png] | --all"""
import json
import sys
import time

from PIL import Image

from . import COMPS, Stage, check_params, lint_scene


def _sets(c):
    """Наборы аргументов: по умолчанию, все минимумы, все максимумы, варианты choice (dy не трогаем)."""
    nums = {n: p for n, p in c["params"].items() if p["kind"] == "num" and n != "dy"}
    out = [{}]
    if nums:
        out += [{n: p["lo"] for n, p in nums.items()}, {n: p["hi"] for n, p in nums.items()}]
    for n, p in c["params"].items():
        if p["kind"] == "choice":
            out += [{n: v} for v in p["choices"]]
    return out


def run(name, preview=None):
    """Проверить композицию name; возвращает отчет-словарь."""
    c = COMPS[name]
    ws = [dict(text="sl%d" % i, start=0.5 * i, end=0.5 * i + 0.4) for i in range(len(c["words"]) + 2)]
    rep = dict(name=name, errors=[], warnings=[], worst_ms=0)
    tiles, worst = [], 0.0
    for over in _sets(c):
        args = dict(over)
        args["words"] = {sl: "sl%d" % i for i, sl in enumerate(c["words"])}
        spec = {"theme": "cyan", "floor": 780, "comp": name, "args": args}
        errs = check_params(spec, ws, {})
        rep["errors"] += ["%s: %s" % (over, e) for e in errs]
        if errs:
            continue
        le, lw, _ = lint_scene({"ill_params": spec, "idea": "тестовая идея для проверки композиции"}, ws, None)
        rep["errors"] += ["%s: %s" % (over, e) for e in le]
        rep["warnings"] += [x for x in lw if x not in rep["warnings"]]
        sc = dict(start=0.0, end=ws[-1]["end"] + 1.0, words=ws)
        stg = Stage(spec, sc, None, 1.0)
        for t in (0.0, sc["end"] * 0.5, sc["end"]):
            t0 = time.time()
            try:
                im = stg.render(t)
            except Exception as ex:
                rep["errors"].append("падение рендера %s: %r" % (over, ex))
                break
            worst = max(worst, time.time() - t0)
        else:
            tiles.append(im.resize((270, 480)))
    rep["worst_ms"] = round(worst * 1000)
    if worst > 1.5:
        rep["errors"].append("кадр дольше 1.5 с на k=1: слишком много связей")
    if tiles and preview:
        sheet = Image.new("RGB", (270 * 4, 480 * ((len(tiles) + 3) // 4)))
        for i, tl in enumerate(tiles):
            sheet.paste(tl, (270 * (i % 4), 480 * (i // 4)))
        sheet.save(preview)
        rep["preview"] = preview
    return rep


if __name__ == "__main__":
    a = sys.argv[1:]
    prev = a[a.index("--preview") + 1] if "--preview" in a else None
    names = list(COMPS) if "--all" in a else [x for x in a if not x.startswith("--") and x != prev][:1]
    reps = [run(n, prev if len(names) == 1 else None) for n in names]
    print(json.dumps(reps, ensure_ascii=False, indent=2))
    sys.exit(1 if any(r["errors"] for r in reps) else 0)