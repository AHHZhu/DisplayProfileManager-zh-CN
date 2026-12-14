#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract translatable UI strings from DisplayProfileManager source.

Read-only. Emits zh-CN/tools/extracted.json grouped by kind/file.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "DisplayProfileManager"

XAML_ATTRS = ("Content", "Text", "Header", "ToolTip", "Title",
              "PlaceholderText", "Label", "Caption", "Description")
XAML_ATTR_RE = re.compile(r"\b(" + "|".join(XAML_ATTRS) + r")\s*=\s*\"([^\"]*)\"")

CS_STRING_RE = re.compile(r'(?<!\\)"((?:[^"\\]|\\.)*)"')
UI_HINT = re.compile(
    r"(MessageBox|Show\s*\(|Header\s*=|Content\s*=|Text\s*=|ToolTip|"
    r"Status|Notify|Toast|Title\s*=|Label|Message\b|MenuItem|"
    r"ContentDialog|InfoBar|AccessKey)", re.I)

SKIP = re.compile(r"^[\\/]|^http|^\{|^&#x|^$|^\s*$|^[a-z][a-z0-9_]{3,}$")


def clean(s: str) -> str:
    return (s.replace('\\"', '"').replace("\\\\", "\\")
             .replace("\\n", "\n").replace("\\r", "")).strip()


def is_ui_text(s: str) -> bool:
    if not s or len(s) < 2 or len(s) > 400:
        return False
    if "{" in s or "}" in s:
        return False
    if SKIP.match(s):
        return False
    if not re.search(r"[A-Za-z]", s):
        return False
    return True


def extract_xaml():
    out = {}
    for f in sorted(SRC.rglob("*.xaml")):
        vals = []
        for m in XAML_ATTR_RE.finditer(f.read_text(encoding="utf-8")):
            v = clean(m.group(2))
            if is_ui_text(v):
                vals.append(v)
        if vals:
            out[str(f.relative_to(ROOT))] = sorted(set(vals))
    return out


def extract_cs():
    out = {}
    for f in sorted(SRC.rglob("*.cs")):
        vals = []
        for line in f.read_text(encoding="utf-8").splitlines():
            if not UI_HINT.search(line):
                continue
            for m in CS_STRING_RE.finditer(line):
                v = clean(m.group(1))
                if is_ui_text(v):
                    vals.append(v)
        if vals:
            out[str(f.relative_to(ROOT))] = sorted(set(vals))
    return out


if __name__ == "__main__":
    data = {"xaml": extract_xaml(), "cs": extract_cs()}
    out = ROOT / "zh-CN" / "tools" / "extracted.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("XAML files:", len(data["xaml"]),
          "strings:", sum(len(v) for v in data["xaml"].values()))
    print("CS   files:", len(data["cs"]),
          "strings:", sum(len(v) for v in data["cs"].values()))
    print("->", out)
