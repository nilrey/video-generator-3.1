# Чек-лист: новая серия (одна страница)

Подготовка один раз: пакет установлен, `python tools/verify_install.py ПУТЬ` без `[FAIL]`.

## Серия

- [ ] `python -m vg new <имя> --count N --brief "описание"`
- [ ] в `series/<имя>/series.json` добавить `"mode": "stage"`
- [ ] план: `python -m vg prompt plan <имя> --out plan_prompt.md` -> LLM -> `series/<имя>/plan.json` (или вручную, образец `examples/single_video/plan.json`)
- [ ] проверить план, id по порядку 01, 02, ...

## Каждый ролик

- [ ] `python -m vg prompt story <имя> 01 --out s.md` -> LLM -> `series/<имя>/story/01.json` -> прочитать и поправить idea и flow
- [ ] `python -m vg prompt scenes <имя> 01 --out p.md`
- [ ] `p.md` -> LLM -> `series/<имя>/scenes/01.json` (чистый JSON)
- [ ] есть `missing`? Для каждого предмета: 
        запись в `prompts/create_object.md` вместо `{MISSING_ITEM}` -> генерация промптов для новых объектов пачкой `python -m stage.newobj series/neuronets_brief/scenes/10.json --out prompts_out` ->
        в LLM по одному -> `stage/objects/<имя>.py` -> 
        `python -m stage.gate stage/objects/<имя>.py --preview p.png` -> посмотреть превью -> 
        добавить имя в `stage/objects/__init__.py` -> `python -m stage.gate stage/objects/weight_box.py --preview stage/objects_preview/weight_box.png --add`
- [ ] `python -m vg check <имя> 01`, исправить ошибки
- [ ] `python -m vg stills <имя> 01`, посмотреть `out/01/stills/sheet.png`
- [ ] `python -m vg all <имя> 01` , сгенерировать видео
- [ ] проверить `series/<имя>/dist/01/`

## Один ролик по готовому примеру

- [ ] `python -m vg new cloud_vs_local --count 1 --brief "Облако или локальный сервер"`
- [ ] `examples/single_video/plan.json` -> `series/cloud_vs_local/plan.json`
- [ ] `examples/single_video/scenes/01.json` -> `series/cloud_vs_local/scenes/01.json`
- [ ] в `series.json` добавить `"mode": "stage"`
- [ ] `check` -> `stills` -> `all`

## Если ошибка

См. таблицу ошибок в `docs/USER_GUIDE.md`, раздел 8.



ЧЕК ЛИСТ ПОСЛЕДНЕЙ ПРАВКИ 
Чек-лист: проект "Что такое Интернет", 10 роликов, английский

Подготовка (один раз)

[ ] python tools/verify_install.py . без [FAIL]
[ ] python -m stage.gate_comp --all без ошибок

Серия

[ ] python -m vg new internet --count 10 --brief "What is the Internet, 10 short videos for beginners"
[ ] В series/internet/series.json: "mode": "stage", "lang": "en" (проверьте, что lang стоит en)
[ ] python -m vg prompt plan internet --out plan_prompt.md
[ ] plan_prompt.md -> LLM -> ответ сохранить как series/internet/plan.json
[ ] Проверить план: 10 роликов, id 01..10 по порядку

Каждый ролик (повторить для 01..10)

[ ] python -m vg prompt story internet 01 --out s01.md
[ ] s01.md -> LLM -> ответ (чистый JSON) сохранить как series/internet/story/01.json
[ ] Прочитать и поправить idea и flow вручную (здесь решается осмысленность кадров)
[ ] python -m vg prompt scenes internet 01 --out p01.md (предупреждения про отсутствие story быть не должно)
[ ] p01.md -> LLM -> ответ (чистый JSON) сохранить как series/internet/scenes/01.json
[ ] Если в ответе есть missing: создать предметы (раздел 6 USER_GUIDE), иначе пропустить
[ ] python -m vg check internet 01, исправить ошибки, прочитать предупреждения
[ ] python -m vg stills internet 01, посмотреть series/internet/out/01/stills/sheet.png
[ ] Если кадр непонятен: править story/01.json, пересобрать p01.md, заново к LLM
[ ] python -m vg all internet 01
[ ] Проверить series/internet/dist/01/

Две особенности для английского:

Подписи (label, badge) и слова событий (word) должны быть английскими и браться из text сцены. Если LLM напишет русские подписи, укажите ей это в ответе на проверке.
Голос: убедитесь, что в series.json выбран английский голос (voice), иначе озвучка пойдет русским синтезатором. Какие голоса доступны в вашей установке Silero, я не вижу.

Ограничение: промпты stage_story.md и stage_scenes.md написаны по-русски, но LLM ответит на языке lang серии. Если на практике смешивает языки, скажите, добавлю в промпт явное правило.

python -m stage.gate_comp --all
python -m vg new internet --count 10 --brief "What is the Internet, 10 short videos for beginners"
python -m vg prompt plan internet --out series\internet\plan_prompt.md
python -m vg prompt story internet 01 --out series\internet\prompts\s01.md
python -m vg prompt scenes internet 01 --out series\internet\prompts\p01.md
python -m vg check internet 01
