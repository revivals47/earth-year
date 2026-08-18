#!/usr/bin/env bash
#
# neo_grab.sh — NASA Earth Observations (NEO) 月別全球ラスタ一括取得
#
#   NEO は 2026-09-01 に停止。WMS は 2026-08-03 に停止済み。
#   https://neo.gsfc.nasa.gov/blog/2026/06/01/goodbye-neo/
#
# 使い方:
#   ./neo_grab.sh                      # デフォルト（NDVI+降水、2015-2024）
#   YEARS="2020 2021" ./neo_grab.sh
#   DATASETS="MOD_NDVI_M" YEARS=2023 ./neo_grab.sh
#   ./neo_grab.sh --list MOD_NDVI_M    # そのデータセットの中身を見るだけ
#   ./neo_grab.sh --list ''            # データセット一覧
#   KIND=geotiff.float ./neo_grab.sh   # 画像やなく数値が欲しいとき（下の注意参照）
#
set -uo pipefail

HOST="https://neo.gsfc.nasa.gov/archive"
KIND="${KIND:-rgb}"          # rgb | gs | geotiff | geotiff.float | csv
OUT="${OUT:-./neo}"
YEARS="${YEARS:-2015 2016 2017 2018 2019 2020 2021 2022 2023 2024}"

# 気候帯の年周移動を見るのに効くやつ。要らんもんは消す。
DATASETS="${DATASETS:-MOD_NDVI_M GPM_3IMERGM}"
#   MOD_NDVI_M      植生指数（サヘルの緑化/枯れ = 乾燥帯の縁）  2000-02〜
#   GPM_3IMERGM     降水量（ITCZ の南北移動そのもの）          1998〜
#   MOD_LSTD_M      地表温度・昼                               2000〜
#   MOD10C1_M_SNOW  積雪                                       2000〜
#   MCD43C3_M_BSA   アルベド
#   CERES_INSOL_M   日射量（自前の赤緯計算の答え合わせ用）
#   MOD15A2_M_LAI   葉面積指数
#   BlueMarbleNG    Blue Marble 月別トゥルーカラー（命名規則が別。--list で確認）

# --- ディレクトリを覗くだけのモード ---------------------------------------
if [ "${1:-}" = "--list" ]; then
  wget -qO- "$HOST/$KIND/${2:-}/" \
    | grep -oE 'href="[^"?/][^"]*"' | cut -d'"' -f2 | sort -u
  exit 0
fi

command -v wget >/dev/null || { echo "wget が要る"; exit 1; }

fail=0
for ds in $DATASETS; do
  mkdir -p "$OUT/$ds"
  for y in $YEARS; do
    for m in 01 02 03 04 05 06 07 08 09 10 11 12; do
      f="${ds}_${y}-${m}.PNG"
      [ -s "$OUT/$ds/$f" ] && continue
      if wget -q --show-progress --timeout=30 --tries=3 --waitretry=5 \
              -O "$OUT/$ds/$f" "$HOST/$KIND/$ds/$f"; then
        sleep 0.3                      # 相手サーバに優しく
      else
        rm -f "$OUT/$ds/$f"            # 404 の空ファイルを残さない
        echo "  skip: $f (未公開 or 命名規則が違う)"
        fail=$((fail+1))
      fi
    done
  done
  n=$(find "$OUT/$ds" -name '*.PNG' | wc -l)
  echo "== $ds: ${n}枚"
done
echo "取得先: $OUT  (スキップ ${fail}件)"
