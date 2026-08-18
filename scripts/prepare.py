#!/usr/bin/env python3
"""
NEO の月別 PNG を、ブラウザで滑らかに回せる形に整える。

  入力:  neo/<DATASET>/<DATASET>_<YYYY>-<MM>.PNG   (neo_grab.sh の出力)
  出力:  web/data/<DATASET>/<MM>.jpg  (+ manifest.json)

デフォルトは「月別平年値（climatology）」モード:
  同じ月を全年ぶん平均して12枚にする。単年だと雲や欠測でチラつくので、
  気候帯の年周移動を見せたいなら平均した方が素直に動く。
  --mode series にすると平均せず全月をそのまま並べる。

使い方:
  python3 prepare.py --src neo --dst web/data
  python3 prepare.py --src neo --dst web/data --width 2048 --quality 88
  python3 prepare.py --src neo --dst web/data --mode series --datasets MOD_NDVI_M
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
FNAME = re.compile(r"^(?P<ds>.+)_(?P<year>\d{4})-(?P<month>\d{2})\.(?:PNG|png)$")


def scan(src: Path) -> dict[str, dict[str, list[Path]]]:
    """<dataset> -> <MM> -> [paths]  を作る。"""
    found: dict[str, dict[str, list[Path]]] = defaultdict(lambda: defaultdict(list))
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        m = FNAME.match(p.name)
        if m:
            found[m["ds"]][m["month"]].append(p)
    return found


def load(path: Path, width: int) -> np.ndarray | None:
    """RGB float32 (H, W, 3) にして返す。読めんかったら None。"""
    try:
        im = Image.open(path).convert("RGB")
    except Exception as e:  # 壊れた/途中で切れたダウンロード
        print(f"  ! 読めん: {path.name} ({e})", file=sys.stderr)
        return None
    if im.width != width:
        im = im.resize((width, width // 2), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32)


def mean_stack(paths: list[Path], width: int, nodata: tuple[int, int, int] | None):
    """複数月を平均。nodata 色を指定した場合はその画素を平均から除外する。"""
    acc = None
    cnt = None
    used = 0
    for p in paths:
        a = load(p, width)
        if a is None:
            continue
        if acc is None:
            acc = np.zeros_like(a)
            cnt = np.zeros(a.shape[:2], dtype=np.float32)
        if acc.shape != a.shape:
            print(f"  ! サイズ違い、飛ばす: {p.name} {a.shape}", file=sys.stderr)
            continue
        if nodata is not None:
            valid = ~np.all(np.abs(a - np.array(nodata, np.float32)) < 8, axis=-1)
        else:
            valid = np.ones(a.shape[:2], dtype=bool)
        acc += a * valid[..., None]
        cnt += valid
        used += 1
    if acc is None or used == 0:
        return None, 0
    cnt = np.maximum(cnt, 1)[..., None]
    return (acc / cnt).clip(0, 255).astype(np.uint8), used


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=Path("neo"))
    ap.add_argument("--dst", type=Path, default=Path("web/data"))
    ap.add_argument("--width", type=int, default=1440, help="出力幅。高さは自動で半分")
    ap.add_argument("--quality", type=int, default=86)
    ap.add_argument("--mode", choices=["climatology", "series"], default="climatology")
    ap.add_argument("--datasets", nargs="*", help="省略時は見つかった全部")
    ap.add_argument("--nodata", help="平均から除く色 'R,G,B'（例 '255,255,255'）")
    args = ap.parse_args()

    if not args.src.is_dir():
        print(f"入力が無い: {args.src}", file=sys.stderr)
        return 1

    nodata = tuple(int(v) for v in args.nodata.split(",")) if args.nodata else None
    found = scan(args.src)
    if not found:
        print(f"{args.src} に <DATASET>_YYYY-MM.PNG が見当たらん", file=sys.stderr)
        return 1

    manifest: dict[str, dict] = {"width": args.width, "height": args.width // 2,
                                 "mode": args.mode, "datasets": {}}

    for ds, by_month in sorted(found.items()):
        if args.datasets and ds not in args.datasets:
            continue
        outdir = args.dst / ds
        outdir.mkdir(parents=True, exist_ok=True)
        frames = []
        print(f"[{ds}]")

        if args.mode == "climatology":
            for mm in [f"{i:02d}" for i in range(1, 13)]:
                paths = by_month.get(mm, [])
                if not paths:
                    print(f"  {mm}: 素材なし")
                    continue
                arr, used = mean_stack(paths, args.width, nodata)
                if arr is None:
                    continue
                out = outdir / f"{mm}.jpg"
                Image.fromarray(arr).save(out, quality=args.quality, optimize=True)
                frames.append({"key": mm, "file": f"{ds}/{out.name}", "n_years": used})
                print(f"  {mm}: {used}年ぶんを平均 -> {out.name}")
        else:
            for mm, paths in sorted(by_month.items()):
                for p in sorted(paths):
                    m = FNAME.match(p.name)
                    key = f"{m['year']}-{mm}"
                    a = load(p, args.width)
                    if a is None:
                        continue
                    out = outdir / f"{key}.jpg"
                    Image.fromarray(a.astype(np.uint8)).save(
                        out, quality=args.quality, optimize=True)
                    frames.append({"key": key, "file": f"{ds}/{out.name}", "n_years": 1})
            frames.sort(key=lambda f: f["key"])
            print(f"  {len(frames)}枚")

        if frames:
            manifest["datasets"][ds] = {"frames": frames}

    mpath = args.dst / "manifest.json"
    mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    total = sum(len(d["frames"]) for d in manifest["datasets"].values())
    print(f"\n{total}枚 / {len(manifest['datasets'])}データセット -> {mpath}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
