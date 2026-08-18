// 太陽の幾何。earth_one_year.html で使ってるのと同じ式をモジュールに切り出したもの。
// 近似式は NOAA の太陽位置計算に基づく。赤緯は誤差 0.1°程度、均時差は 1分弱の精度。
//
// 時間の単位は「年内通日 t」（0 = 1月1日 00:00 UTC、小数部が UTC の時刻）。
// 1年 = 365.25 日として扱う。閏年は個別に扱ってない（この用途なら影響は無視できる）。

export const D2R = Math.PI / 180;
export const R2D = 180 / Math.PI;

export function solar(t) {
  const doy = Math.floor(t);
  const hour = (t - doy) * 24;
  const g = (2 * Math.PI / 365.25) * (doy + (hour - 12) / 24);

  const decl =
      0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g)
    - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g)
    - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);

  // 均時差（分）
  const eqt = 229.18 * (
      0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g)
    - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));

  let sublon = -15 * (hour + eqt / 60 - 12);
  sublon = ((sublon + 180) % 360 + 360) % 360 - 180;

  return { decl, eqt, sublat: decl * R2D, sublon };
}

/** その緯度・その赤緯での昼の長さ（時間）。極夜は 0、白夜は 24。 */
export function dayLength(latDeg, decl) {
  const x = -Math.tan(latDeg * D2R) * Math.tan(decl);
  if (x <= -1) return 24;
  if (x >= 1) return 0;
  return (2 * Math.acos(x) * R2D) / 15;
}

/** 太陽高度の cos（= cos 天頂角）。負なら地平線下。 */
export function cosZenith(latDeg, lonDeg, s) {
  const lat = latDeg * D2R;
  const H = (lonDeg - s.sublon) * D2R;
  return Math.sin(lat) * Math.sin(s.decl)
       + Math.cos(lat) * Math.cos(s.decl) * Math.cos(H);
}

/** 一日平均した日射の相対量（0〜約0.42）。経度に依らないので緯度だけで決まる。 */
export function dailyMeanInsolation(latDeg, decl) {
  const lat = latDeg * D2R;
  const x = Math.max(-1, Math.min(1, -Math.tan(lat) * Math.tan(decl)));
  const H0 = Math.acos(x);
  return (H0 * Math.sin(lat) * Math.sin(decl)
        + Math.cos(lat) * Math.cos(decl) * Math.sin(H0)) / Math.PI;
}

/** 白夜／極夜が始まる緯度（±）。赤緯が0なら90°=どこにも無い。 */
export function polarCapLat(s) {
  return 90 - Math.abs(s.sublat);
}

// --- 自己テスト:  node solar.js  ------------------------------------------
if (typeof process !== 'undefined' && /solar\.m?js$/.test(process.argv?.[1] ?? '')) {
  const chk = [];
  const near = (name, got, want, tol) => {
    const ok = Math.abs(got - want) <= tol;
    chk.push(ok);
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: ${got.toFixed(3)} (期待 ${want}±${tol})`);
  };
  // 夏至(6/21≒doy171)と冬至(12/21≒doy355)で赤緯が±23.44°付近に来るか
  near('夏至の赤緯', solar(171.5).sublat, 23.44, 0.3);
  near('冬至の赤緯', solar(355.5).sublat, -23.44, 0.3);
  // 春分・秋分で赤緯≒0
  near('春分の赤緯', solar(79.5).sublat, 0, 0.5);
  near('秋分の赤緯', solar(265.5).sublat, 0, 0.5);
  // 赤道は年中ほぼ12時間
  near('赤道の昼(夏至)', dayLength(0, solar(171.5).decl), 12, 0.1);
  // 北極圏は夏至に白夜、冬至に極夜
  near('北緯70°の昼(夏至)', dayLength(70, solar(171.5).decl), 24, 0.01);
  near('北緯70°の昼(冬至)', dayLength(70, solar(355.5).decl), 0, 0.01);
  // 均時差は 11月初旬に +16分ちょい、2月中旬に -14分ほど
  near('均時差(11/3頃)', solar(306.5).eqt, 16.4, 1.0);
  near('均時差(2/11頃)', solar(41.5).eqt, -14.2, 1.0);
  // 緯度35°の昼の長さ
  near('北緯35°の昼(夏至)', dayLength(35, solar(171.5).decl), 14.5, 0.2);

  const bad = chk.filter(v => !v).length;
  console.log(bad ? `\n${bad}件こけた` : '\n全部通った');
  if (bad) process.exit(1);
}
