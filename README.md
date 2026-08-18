# earth-year — 一年の気候帯移動ビューア

正距円筒図法の世界地図の上で、**一年の変化を連続的に**見せる授業用ビューア。
太陽の幾何（計算）と地表の実データ（NASA NEO 月別ラスタ）を重ね、
**太陽のピーク（夏至）に対して気候の応答（雨帯・緑）が1〜2ヶ月遅れる位相遅れ**を、
ホフメラー図で目に見える形にする。中学・高校の地理／理科向け。

**▶ ライブ: https://revivals47.github.io/earth-year/**

![一年の日照と植生の連続変化（季節モード・観測緯度0°）](docs/demo.gif)

- **v1** … `v1/earth_one_year.html`（太陽レイヤーのみ・地表は静止画）
- **v2** … `web/index.html`（地表レイヤー＝実データ＋位相遅れホフメラー図。本命）

## 動かし方

`file://` で開くと `fetch` が CORS で死ぬので、必ずローカルサーバ経由で開く。

```bash
cd web
python3 -m http.server 8000
# → http://localhost:8000/ をブラウザで開く
```

依存ゼロ・ビルド工程なし。素の HTML + ES modules + Canvas 2D。オフラインで完結する。

## 操作

| 操作 | 動作 |
|---|---|
| Space | 再生 / 停止 |
| ← → | ±1日 |
| 季節だけ / 自転あり | 太陽の表示モード |
| 地表レイヤー | 表示するデータセット（植生/降水/…）と濃さ |
| 経度帯（ホフメラー） | アフリカ / アジア / 南米 / 全経度 |

`prefers-reduced-motion` を尊重（自動再生しない）。スマホ幅でも縦に積んで見られる。

## データの用意（NASA NEO）

> **NEO は 2026-09-01 に停止。** それ以降は取得不可（移行先は Worldview / GIBS / Giovanni / AppEEARS）。

```bash
# 1. 取得（遅いので時間に余裕を。全7種×10年で3〜4時間）
DATASETS="MOD_NDVI_M GPM_3IMERGM MOD_LSTD_M MOD10C1_M_SNOW CERES_INSOL_M MOD15A2_M_LAI" \
  YEARS="2015 2016 2017 2018 2019 2020 2021 2022 2023 2024" \
  scripts/neo_grab.sh
DATASETS="BlueMarbleNG" YEARS="2004" scripts/neo_grab.sh   # トゥルーカラーは2004年基準

# 2. 前処理（同月を複数年平均した平年値の JPEG + manifest.json）
python3 scripts/prepare.py --src neo --dst web/data --width 1440 --nodata 0,0,0
```

`web/data/manifest.json` に載ったデータセットが、そのまま v2 のレイヤー選択に出る。

### 確認済みの事実（2026-08-18 実機）

- NEO 到達可・命名は `<DATASET>_<YYYY>-<MM>.PNG`。画像は 3600×1800（2:1）・パレットPNG・**凡例焼き込みなし**。
- **欠測色は黒 `0,0,0`**（NDVI の海など）。`prepare.py --nodata 0,0,0` で平均から除外する。
- サーバは遅い（実測 ~87KB/s、1枚 ≈ 14秒）。

## 設計上の約束

- 画面に出る気候の情報は**必ず NEO のラスタ由来**。気候帯の位置を式や記憶でハードコードしない。
- ホフメラー図の「帯」は実データの東西平均そのもの。太陽の計算結果を「気候帯の位置」と呼ばない。
- NEO の csv / geotiff.float の数値は表示用スケールからの近似。**数値として引用しない。**

## 太陽の式

`web/solar.js`（NOAA の太陽位置式。赤緯 誤差 0.1°程度、均時差 1分弱）。触ったら必ず自己テストを通す:

```bash
cd web && node solar.js   # 全項目 ok が出れば OK
```

## ライセンス・クレジット

- **コード**（HTML / JavaScript / Python / シェル）: MIT ライセンス（`LICENSE`）。
- **地図データ**（`web/data/`・`v1` の埋め込み地図）: **NASA Earth Observations (NEO)** 由来。
  パブリックドメインだが**帰属表示が必要**。出典・使用データセットは `CREDITS.md` を参照。
  NEO は 2026-09-01 に停止するため、同梱の平年値データが実質的に貴重な保存版になっている。
