#!/usr/bin/env python3
"""極限統合表 xlsx から beatoraja 用 data.json / header.json を生成する。

使い方: python3 scripts/build.py <xlsx> [出力先ディレクトリ(既定: .)]
必要: pip install openpyxl
"""
import json, re, sys, collections
from pathlib import Path
import openpyxl

NAME = "極限統合表"
SYMBOL = "極"
KEYWORDS = {"本体", "差分", "DL", "同梱"}
HEX32 = re.compile(r"[0-9a-f]{32}")
HEX64 = re.compile(r"[0-9a-f]{64}")


def link(cell):
    """ハイパーリンク優先、なければセル文字列がURLならそれ。"""
    if cell.hyperlink and cell.hyperlink.target:
        return cell.hyperlink.target
    v = cell.value
    if isinstance(v, str) and re.match(r"https?://", v.strip()):
        return v.strip()
    return None


def main(xlsx, out="."):
    out = Path(out)
    wb = openpyxl.load_workbook(xlsx)
    ws = wb.worksheets[0]  # 先頭シート(ログシートは無視)
    head = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
    col = {h: i for i, h in enumerate(head) if h}
    src_cols = ["発狂難易度表", "st", "集", "重発狂", "腕", "dl", "dy"]

    data, seen, dup, bad = [], set(), 0, 0
    levels = set()
    for r in ws.iter_rows(min_row=2):
        lv = r[col["Lv"]].value
        title = r[col["title"]].value
        h = str(r[col["md5"]].value or "").strip().lower()
        if not lv or not title or not h:
            continue
        m = re.fullmatch(r"極(-?\d+)", str(lv).strip())
        if not m:
            bad += 1
            continue
        level = m.group(1)
        if h in seen:
            dup += 1
            continue
        seen.add(h)
        e = {"level": level, "title": str(title)}
        if HEX32.fullmatch(h):
            e["md5"] = h
        elif HEX64.fullmatch(h):
            e["sha256"] = h
        else:
            bad += 1
            continue
        body = r[col["本体"]]
        bv = body.value
        if isinstance(bv, str) and bv.strip() not in KEYWORDS and not re.match(r"https?://", bv.strip()):
            e["artist"] = bv.strip()
        u = link(body)
        if u:
            e["url"] = u
        ud = link(r[col["差分"]])
        if ud:
            e["url_diff"] = ud
        src = []
        for c in src_cols:
            v = r[col[c]].value if c in col else None
            if v in (None, ""):
                continue
            v = str(v).strip()
            # 数字だけなら表の記号を付ける(発狂=★)
            src.append(("★" if c == "発狂難易度表" else c) + v if re.fullmatch(r"-?\d+", v) else v)
        if src:
            e["comment"] = " / ".join(src)
        levels.add(int(level))
        data.append(e)

    data.sort(key=lambda e: (int(e["level"]), e["title"].lower()))
    header = {
        "name": NAME,
        "symbol": SYMBOL,
        "data_url": "data.json",
        "level_order": [str(i) for i in sorted(levels)],
    }
    (out / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "header.json").write_text(json.dumps(header, ensure_ascii=False, indent=2), encoding="utf-8")
    cnt = collections.Counter(e["level"] for e in data)
    print(f"{len(data)} 譜面 (重複スキップ {dup}, 不正行 {bad})")
    print(" ".join(f"{SYMBOL}{k}:{cnt[k]}" for k in header["level_order"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
