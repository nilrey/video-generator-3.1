"""Пакет stage: постановка сцен из объектов (движок, материалы, библиотека объектов, композиции).
Публичный интерфейс: Stage (сцена), check_params (проверка), lint_scene (связность), manifest_text (манифест для LLM), obj, comp и P (регистрация)."""
from .core import Stage, REG, COMPS, obj, comp, P, check_params, expand, expand_ok, manifest, manifest_text, event_time, find_word
from . import mat
from . import objects  # регистрирует встроенные объекты
from . import comps  # изменено: регистрирует композиции
from .lint import lint_scene  # изменено: проверка связности