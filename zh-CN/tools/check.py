#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pre-build sanity checks for the zh-CN localization layer."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
DICT = ROOT / "zh-CN" / "strings.json"
UPDATE_FILE = ROOT / "DisplayProfileManager" / "Integration" / "GitHubUpdateChecker.cs"

data = json.loads(DICT.read_text(encoding="utf-8"))
strings = data.get("strings")
assert isinstance(strings, dict), "strings.json 缺少 strings 对象"
assert len(strings) >= 400, f"词典条目过少：{len(strings)}"

bad = [k for k, v in strings.items() if not isinstance(k, str) or not isinstance(v, str)]
assert not bad, f"词典含非字符串条目：{bad[:5]}"

assert UPDATE_FILE.exists(), "找不到 GitHubUpdateChecker.cs"
src = UPDATE_FILE.read_text(encoding="utf-8-sig")
assert "exytral/DisplayProfileManager" in src, (
    "更新源已是中文版地址；若这是二次构建，请确认检查逻辑")

print(f"检查通过：词典 {len(strings)} 条，已翻译 "
      f"{sum(1 for v in strings.values() if v)} 条")
