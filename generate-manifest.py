#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""掃描字體資料夾，產生 GitHub Pages 用的 manifest.json。

用法（在 repo 根目錄執行）：
    python3 generate-manifest.py            # 寫入 manifest.json
    python3 generate-manifest.py --dry-run  # 只印出結果，不寫檔

規則：
  - 支援 .ttf / .otf / .woff / .woff2（.ttc 不處理）
  - 分類（group）＝ 檔案所在的資料夾路徑；放在根目錄的歸為「根目錄」
  - 顯示順序由 ORDER 決定，沒列到的資料夾排在後面、依名稱排序
"""

import json
import argparse
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
EXTS = {".ttf", ".otf", ".woff", ".woff2"}
SKIP_DIRS = {".git", ".github", ".vscode", "node_modules", "__pycache__"}

# 想把新分類排到前面，就把它加進這個清單
ORDER = ["Chinese", "TaobaoItems/zh-Hant", "English", "Symbol"]


def group_of(rel: pathlib.Path) -> str:
    parent = rel.parent.as_posix()
    return "根目錄" if parent == "." else parent


def scan() -> list:
    items = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in EXTS:
            continue
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        items.append(
            {
                "file": rel.as_posix(),
                "name": path.stem,
                "group": group_of(rel),
                "size": path.stat().st_size,
            }
        )
    return items


def sort_key(item: dict):
    group = item["group"]
    rank = ORDER.index(group) if group in ORDER else len(ORDER)
    return (rank, group.lower(), item["name"].lower(), item["file"].lower())


def main() -> int:
    parser = argparse.ArgumentParser(description="產生字體 manifest.json")
    parser.add_argument("--dry-run", action="store_true", help="只印出結果，不寫入檔案")
    args = parser.parse_args()

    items = sorted(scan(), key=sort_key)
    payload = json.dumps(items, ensure_ascii=False, indent=2) + "\n"

    if args.dry_run:
        print(payload)
    else:
        (ROOT / "manifest.json").write_text(payload, encoding="utf-8")

    groups = {}
    for item in items:
        groups[item["group"]] = groups.get(item["group"], 0) + 1

    total_mb = sum(item["size"] for item in items) / 1024 / 1024
    print(f"manifest.json：{len(items)} 款字體 / {len(groups)} 個分類 / 共 {total_mb:.1f} MB")
    for group, count in sorted(groups.items(), key=lambda kv: sort_key({"group": kv[0], "name": "", "file": ""})):
        print(f"  - {group}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
