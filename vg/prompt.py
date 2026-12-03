"""Сборка промптов для внешней LLM: план серии, раскадровка и сцены (обычный режим и mode=stage)."""
import json

from vg import rules
from vg.ills import REG, names
from vg.paths import PROMPTS
from vg.check import limits_of, prompt_vars, check_story, load_doc
from stage import manifest_text


HIDDEN = {"stage"}  # служебные иллюстрации, не предлагаются в обычных промптах
EX = PROMPTS.parent / "examples" / "good_scenes" / "backprop.json"  # эталонная сцена stage


def visible():
    """Имена иллюстраций, видимых LLM (без служебных, например stage)."""
    return [n for n in names() if n not in HIDDEN]


def table():
    """Markdown-таблица иллюстраций для вставки в промпт."""
    rows = ["| ill | Когда использовать |", "|---|---|"]
    rows += [f"| {n} | {REG[n]['hint']} |" for n in visible()]
    return "\n".join(rows)


def fill(text, extra=None):
    """Подставить переменные {{NAME}} в шаблон промпта."""
    m = {
        "TITLE_MAX": rules.TITLE_MAX, "TAG_MAX": rules.TAG_MAX,
        "WORDS_MIN": rules.WORDS[0], "WORDS_MAX": rules.WORDS[1],
        "SCENES_MIN": rules.SCENES[0], "SCENES_MAX": rules.SCENES[1],
        "MID_MIN": rules.SCENES[0] - 2, "MID_MAX": rules.SCENES[1] - 2,
        "N_ILLS": len(visible()), "ILLS": table(),
    }
    m.update(extra or {})
    for k, v in m.items():
        text = text.replace("{{" + k + "}}", str(v))
    return text


def example():
    """Эталонная сцена stage для образца в промпте (пустая строка, если файла нет)."""
    return EX.read_text(encoding="utf-8") if EX.exists() else ""


def story_of(s, vid):
    """Раскадровка ролика из series/<имя>/story/<id>.json или None; при ошибках в ней ValueError."""
    p = s.root / "story" / f"{vid}.json"
    if not p.exists():
        return None
    doc = load_doc(p)
    errs = check_story(doc)
    if errs:
        raise ValueError(f"раскадровка {p.name}: " + "; ".join(errs))
    return doc


def plan_prompt(s):
    """Промпт плана серии."""
    t = (PROMPTS / "plan.md").read_text(encoding="utf-8")
    return fill(t, {"BRIEF": s.cfg["brief"] or "(не задано)", "COUNT": s.cfg["count"], "LANG": s.cfg["lang"]})


def _task(s, vid, block=""):
    """Блок 'Задача': серия, ролик, его описание и список всех роликов; block вставляется перед финальной фразой."""
    plan = s.plan()
    if plan is None:
        raise FileNotFoundError(f"нет {s.plan_path}: сначала сохраните план серии")
    vids = plan["videos"]
    me = next((v for v in vids if v["id"] == vid), None)
    if me is None:
        raise KeyError(f"в плане нет ролика {vid}")
    others = "\n".join(f"- {v['id']}: {v['title']}" for v in vids)
    return (f"\n\n## Задача\n\nСерия: {s.name}. Язык: {s.cfg['lang']}.\n"
            f"Ролик {vid} из {len(vids)}.\n\n"
            f"Описание этого ролика:\n\n{json.dumps(me, ensure_ascii=False, indent=2)}\n\n"
            f"Все ролики серии (для связок и ссылок вперед):\n{others}\n\n"
            f"{block}Выведи только JSON.\n")


def story_prompt(s, vid):
    """Промпт раскадровки ролика (сюжет без координат); ответ сохраняется в series/<имя>/story/<id>.json."""
    t = (PROMPTS / "stage_story.md").read_text(encoding="utf-8")
    extra = prompt_vars(limits_of(s.cfg))
    extra["MANIFEST"] = manifest_text()
    return fill(t, extra) + _task(s, vid)


def scenes_prompt(s, vid):
    """Промпт сцен одного ролика; при mode=stage берется stage_scenes.md с манифестом, образцом и раскадровкой."""
    stage_mode = s.cfg.get("mode") == "stage"
    block = ""
    if stage_mode:  # изменено: раскадровка становится обязательным источником сюжета
        st = story_of(s, vid)
        if st:
            block = ("## Раскадровка (источник сюжета)\n\n"
                     "Поля key, title, text, idea и flow менять нельзя. Сцены идут в этом же порядке и количестве. "
                     "plan_ill задает ill сцены. Твоя задача: превратить каждую сцену stage в предметы, связи и события, "
                     "которые показывают idea и flow. text копируй в text и tts_text (латиницу и цифры в tts_text запиши словами).\n\n"
                     f"{json.dumps(st, ensure_ascii=False, indent=2)}\n\n")
    task = _task(s, vid, block)
    t = (PROMPTS / ("stage_scenes.md" if stage_mode else "scenes.md")).read_text(encoding="utf-8")
    extra = prompt_vars(limits_of(s.cfg))
    if stage_mode:
        extra["MANIFEST"] = manifest_text()
        extra["EXAMPLE"] = example()  # изменено: образец хорошей сцены
    return fill(t, extra) + task