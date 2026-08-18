# クレジット / Credits

## 地表レイヤーの画像データ

このリポジトリに同梱している地図画像（`web/data/` および `v1/earth_one_year.html`
に埋め込まれたベースマップ）は、**NASA Earth Observations (NEO)** が公開していた
月別全球ラスタから生成しています。

- 出典: NASA Earth Observations (NEO) — https://neo.gsfc.nasa.gov/
  （2026-09-01 にサービス停止。移行先: NASA Worldview / GIBS / Giovanni / AppEEARS）
- NASA が公開するこれらの画像はパブリックドメインですが、**帰属表示（attribution）が
  求められます**。本ツールの画面フッターと本ファイルで出典を明記しています。
- NASA の画像利用ポリシー: https://earthobservatory.nasa.gov/image-use-policy

### 使用データセットと元センサー

| レイヤー | NEO データセット ID | 元プロダクト / センサー |
|---|---|---|
| 植生指数 NDVI | `MOD_NDVI_M` | MODIS / Terra |
| 降水量 | `GPM_3IMERGM` | GPM IMERG |
| 地表温度（昼） | `MOD_LSTD_M` | MODIS / Terra |
| 積雪 | `MOD10C1_M_SNOW` | MODIS / Terra |
| 日射量 | `CERES_INSOL_M` | CERES |
| 葉面積指数 LAI | `MOD15A2_M_LAI` | MODIS / Terra |
| トゥルーカラー | `BlueMarbleNG` | Blue Marble: Next Generation (MODIS) |

同梱の `web/data/` は、上記を同月で複数年平均した「平年値」（`scripts/prepare.py`）です。
色スケールは表示用のため、**数値としては引用できません**（数値が必要な場合は元プロダクトへ）。

## 太陽の計算

`web/solar.js` の赤緯・均時差は NOAA の太陽位置計算に基づく標準的な近似式です。

## コード

ソースコード（HTML / JavaScript / Python / シェル）は MIT ライセンス。`LICENSE` を参照。
