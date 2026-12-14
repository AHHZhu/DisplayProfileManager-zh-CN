#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge legacy v1.3.0 dictionary with freshly extracted v2.3.3 strings.

Writes:
  zh-CN/strings.json        unified dict { "meta": ..., "strings": {en: zh} }
  zh-CN/tools/untranslated.txt  English strings still needing translation
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DICT = ROOT / "zh-CN" / "strings.json"
EXT = ROOT / "zh-CN" / "tools" / "extracted.json"

legacy = json.loads(DICT.read_text(encoding="utf-8"))
old = {}
for section in ("baml", "us"):
    old.update(legacy.get(section, {}))

extracted = json.loads(EXT.read_text(encoding="utf-8"))
all_strings = set()
for group in extracted.values():
    for values in group.values():
        all_strings.update(values)

missing = sorted(s for s in all_strings if not old.get(s))

strings = dict(old)
for s in missing:
    strings[s] = ""

new = {
    "meta": {
        "project": "Display Profile Manager",
        "version": "2.3.3",
        "language": "zh-CN",
        "note": "构建时由 zh-CN/tools/apply.py 精确替换 .xaml 属性与 .cs 字符串字面量；只翻译 UI 可见文本。",
    },
    "strings": dict(sorted(strings.items())),
}
DICT.write_text(json.dumps(new, ensure_ascii=False, indent=2), encoding="utf-8")

out = ROOT / "zh-CN" / "tools" / "untranslated.txt"
out.write_text("\n".join(missing), encoding="utf-8")

print("existing translations:", len(old))
print("extracted strings:", len(all_strings))
print("already covered:", len(all_strings) - len(missing))
print("need translation:", len(missing))
print("total dict entries:", len(strings))
print("->", out)
