#!/usr/bin/env python3
"""把 .ttc（TrueType Collection）拆成單一字型檔，可順便轉 woff2。

瀏覽器的 @font-face / FontFace 對 .ttc 支援很差，字體站想預覽華康這類
.ttc 字體，必須先拆成 .ttf。

用法：
    python3 split-ttc.py              # 掃描目前資料夾，全部 .ttc → .ttf
    python3 split-ttc.py Chinese      # 只處理指定資料夾（可多個）
    python3 split-ttc.py --woff2      # 拆完順便轉 .woff2，並刪掉 .ttf
    python3 split-ttc.py --dry-run    # 只看會產生什麼，不動檔案
    python3 split-ttc.py --delete-ttc # 拆完刪掉原始 .ttc

需要：pip install fonttools brotli
"""

import os
import sys

from fontTools.ttLib import TTCollection

SKIP_DIRS = {".git", ".github", ".vscode", "node_modules", "__pycache__", "_site"}


def safe(name: str) -> str:
    """把字型名稱裡不適合當檔名的字元換掉。"""
    for ch in '\\/:*?"<>|':
        name = name.replace(ch, "-")
    return name.strip() or "font"


def split_one(path: str, to_woff2: bool, dry: bool, delete_ttc: bool) -> int:
    stem = os.path.splitext(os.path.basename(path))[0]
    folder = os.path.dirname(path)

    if dry:
        print(f"[dry] {path}")
        return 1

    coll = TTCollection(path, lazy=False)
    print(f"{path}：內含 {len(coll.fonts)} 個字型")
    for i, font in enumerate(coll.fonts):
        try:
            family = safe(font["name"].getDebugName(1) or f"{stem}-{i + 1}")
        except Exception:
            family = f"{stem}-{i + 1}"

        if to_woff2:
            out = os.path.join(folder, f"{family}.woff2")
            font.flavor = "woff2"
        else:
            out = os.path.join(folder, f"{family}.ttf")

        if os.path.exists(out):
            out = os.path.join(folder, f"{family}-{i + 1}{os.path.splitext(out)[1]}")
        font.save(out)
        print(f"  → {out}")

    if delete_ttc:
        os.remove(path)
        print(f"  已刪除 {path}")
    return len(coll.fonts)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    to_woff2 = "--woff2" in flags
    dry = "--dry-run" in flags
    delete_ttc = "--delete-ttc" in flags

    roots = args or ["."]
    total_files = total_fonts = 0

    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in sorted(filenames):
                if fn.lower().endswith(".ttc"):
                    total_files += 1
                    total_fonts += split_one(os.path.join(dirpath, fn), to_woff2, dry, delete_ttc)

    print(f"\n完成：{total_files} 個 .ttc，共 {total_fonts} 個字型")
    print("下一步：python3 generate-manifest.py")


if __name__ == "__main__":
    main()
