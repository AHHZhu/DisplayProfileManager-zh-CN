#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build-time localizer for Display Profile Manager (zh-CN).

Design goals:
  * Never modify upstream source files in git -- invoked by CI right before build.
  * XAML: only translatable display attributes; skip bindings/markup extensions.
  * C#:   only string literals on lines that look like UI text, with an
          explicit guard against internal identifiers/paths/log calls.
  * Also rewrites the update-check URLs to this zh-CN fork.
  * Idempotent: running twice changes nothing.

Usage:
  python zh-CN/tools/apply.py            # apply
  python zh-CN/tools/apply.py --verify   # report only, do not write
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "DisplayProfileManager"
DICT = ROOT / "zh-CN" / "strings.json"

VERIFY = "--verify" in sys.argv

XAML_ATTRS = ("Content", "Text", "Header", "ToolTip", "Title",
              "PlaceholderText", "Label", "Caption", "Description")
XAML_ATTR_RE = re.compile(r"\b(" + "|".join(XAML_ATTRS) + r")\s*=\s*\"([^\"]*)\"")

CS_STRING_RE = re.compile(r'(?<!\\)"((?:[^"\\]|\\.)*)"')
UI_HINT = re.compile(
    r"(MessageBox|Show\s*\(|Header\s*=|Content\s*=|Text\s*=|ToolTip|"
    r"Status|Notify|Toast|Title\s*=|Label|Message\b|MenuItem|"
    r"ContentDialog|InfoBar|AccessKey)", re.I)
INTERNAL_HINT = re.compile(
    r"(Path\.Combine|_logger|Log\.|const\s+string|nameof\(|Environment\.|"
    r"Directory\.|File\.|Assembly\.|GetType\(|typeof\(|JsonConvert|"
    r"Serialize|Deserialize|nameof)"
    , re.I)

UPDATE_OLD = "exytral/DisplayProfileManager"
UPDATE_NEW = "AHHZhu/DisplayProfileManager-zh-CN"
UPDATE_FILE = SRC / "Integration" / "GitHubUpdateChecker.cs"

# Exact, whole-file replacements that the UI-context filter cannot reach but
# MUST be localized for functional correctness:
#   - window title used by FindWindow must match the translated XAML Title
#   - tray tooltip prefix shown to the user
FORCE_CS = {
    "DisplayProfileManager/Application/SingleInstanceCoordinator.cs": {
        '"Display Profile Manager"': '"显示配置管理器"',
    },
    "DisplayProfileManager/UI/Tray/TrayIcon.cs": {
        '"Display Profile Manager - "': '"显示配置管理器 - "',
    },
    "DisplayProfileManager/UI/Windows/SettingsWindow.xaml.cs": {
        # "查看版本" link must open the zh-CN releases, not the English upstream
        "https://github.com/exytral/DisplayProfileManager/releases":
            "https://github.com/AHHZhu/DisplayProfileManager-zh-CN/releases",
    },
    "DisplayProfileManager/Profiles/ProfileDraftFactory.cs": {
        # Description of the auto-created profile; the NAME "Default" is
        # deliberately NOT translated (it is a persisted profile identifier).
        '"Default system profile created automatically"':
            '"自动创建的默认系统配置"',
    },
    "DisplayProfileManager/UI/ViewModels/ProfileViewModel.cs": {
        '"display" : "displays"': '"个显示器" : "个显示器"',
    },
}

# Files where C# string literals are UI-facing. Everything else is skipped
# entirely, so internal tokens elsewhere can never be touched.
CS_ALLOW = (
    "UI/Windows/", "UI/Controls/", "UI/Tray/", "App.xaml.cs",
    "Displays/Models/", "Application/AboutInfoProvider.cs",
    "Integration/AutoStartService.cs", "Integration/NamedPipeIpcTransport.cs",
    "Wallpapers/",
)


def read(path: Path):
    raw = path.read_bytes()
    return raw.decode("utf-8-sig"), raw.startswith(b"\xef\xbb\xbf")


def write(path: Path, text: str, bom: bool):
    data = text.encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    path.write_bytes(data)


def load_mapping():
    data = json.loads(DICT.read_text(encoding="utf-8"))
    return {k: v for k, v in data["strings"].items() if v and v != k}


def replace_xaml(text: str, mapping: dict):
    count = [0]

    def repl(m):
        attr, raw = m.group(1), m.group(2)
        key = raw.strip()
        zh = mapping.get(key)
        if not zh or "{" in raw or "}" in raw:
            return m.group(0)
        lead = raw[:len(raw) - len(raw.lstrip())]
        trail = raw[len(raw.rstrip()):]
        count[0] += 1
        return f'{attr}="{lead}{zh}{trail}"'

    return XAML_ATTR_RE.sub(repl, text), count[0]


def replace_literal(m, mapping, count):
    key = m.group(1)
    # Unescape only for dictionary lookup; C# source keeps its original escapes.
    lookup = key.replace('\\"', '"').replace("\\\\", "\\").strip()
    zh = mapping.get(lookup)
    if not zh or "{" in lookup or "}" in lookup:
        return m.group(0)
    zh_cs = zh.replace('"', '\\"').replace("\n", "\\n").replace("\r", "")
    count[0] += 1
    return '"' + zh_cs + '"'


def replace_cs(text: str, mapping: dict):
    count = [0]
    out = []
    for line in text.splitlines(keepends=True):
        if UI_HINT.search(line) and not INTERNAL_HINT.search(line):
            out.append(CS_STRING_RE.sub(
                lambda m: replace_literal(m, mapping, count), line))
        else:
            out.append(line)
    return "".join(out), count[0]


def main():
    mapping = load_mapping()
    total = 0
    files_changed = 0

    for path in sorted(SRC.rglob("*.xaml")):
        text, bom = read(path)
        new, n = replace_xaml(text, mapping)
        if n:
            total += n
            files_changed += 1
            print(f"XAML {n:3d}  {path.relative_to(ROOT)}")
            if not VERIFY:
                write(path, new, bom)

    for path in sorted(SRC.rglob("*.cs")):
        rel = path.relative_to(ROOT).as_posix()
        if not rel.startswith("DisplayProfileManager/") or not any(
                rel.endswith(suffix) or ("/" + suffix) in rel for suffix in CS_ALLOW):
            continue
        text, bom = read(path)
        new, n = replace_cs(text, mapping)
        if n:
            total += n
            files_changed += 1
            print(f"C#   {n:3d}  {rel}")
            if not VERIFY:
                write(path, new, bom)

    # Forced exact replacements (functional correctness, outside UI filter)
    for rel, pairs in FORCE_CS.items():
        path = ROOT / rel
        if not path.exists():
            continue
        text, bom = read(path)
        new = text
        n = 0
        for old, new_val in pairs.items():
            c = new.count(old)
            if c:
                new = new.replace(old, new_val)
                n += c
        if n:
            total += n
            files_changed += 1
            print(f"FORCE {n:3d}  {rel}")
            if not VERIFY:
                write(path, new, bom)

    # Update source -> zh-CN fork
    text, bom = read(UPDATE_FILE)
    n = text.count(UPDATE_OLD)
    if n:
        new = text.replace(UPDATE_OLD, UPDATE_NEW)
        total += n
        files_changed += 1
        print(f"URL  {n:3d}  GitHubUpdateChecker.cs")
        if not VERIFY:
            write(UPDATE_FILE, new, bom)

    print(f"\n{'VERIFY' if VERIFY else 'APPLIED'}: {total} replacements "
          f"across {files_changed} files")
    if VERIFY and total == 0:
        print("Nothing to translate. Source may already be localized.")


if __name__ == "__main__":
    main()
