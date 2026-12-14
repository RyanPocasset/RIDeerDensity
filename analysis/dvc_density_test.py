#!/usr/bin/env python3
"""
dvc_density_test.py - does deer-vehicle collision (DVC) data carry deer-density signal in Rhode Island?

Modes
  town     Reproduces the town-level test from public data: RIDEM DVC-by-town tables (2022, 2023),
           the URI 2025 aerial-survey density model rebuilt on NLCD 2021, and FHWA HPMS 2024 traffic.
  segment  The test to run once you have located collisions (RIDOT 'Animal'-coded crashes, DEM dispatch
           or salvage records with coordinates): collisions per road segment ~ deer density + traffic
           + speed limit + town, with segment length as exposure.

Usage
  python dvc_density_test.py town
  python dvc_density_test.py segment --crashes deer_crashes.csv [--lon-col lon --lat-col lat]
                                     [--density aerial_grid.tif] [--snap-m 30] [--include-local]

  --crashes   CSV with lon/lat columns (WGS84), or any vector file geopandas reads (points).
  --density   Any single-band deer-density raster in deer/km2 (e.g. URI's 1-km prediction grid).
              Default: the published aerial-survey model rebuilt on NLCD 2021 (see build_density).
Downloads are cached in ./dvc_cache beside this script, or in $DVC_CACHE.
Needs: numpy pandas scipy geopandas rasterio statsmodels requests pypdfium2
"""
import argparse, os, re, sys
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, rasterio, requests
from rasterio.features import rasterize
from rasterio.transform import Affine
import statsmodels.formula.api as smf
from scipy import stats

CACHE = Path(os.environ.get("DVC_CACHE", Path(__file__).resolve().parent / "dvc_cache")); CACHE.mkdir(parents=True, exist_ok=True)
HPMS = "https://geo.dot.gov/server/rest/services/Hosted/HPMS_FULL_RI_2024/FeatureServer/0/query"
DEM = {"2022-23": "https://dem.ri.gov/sites/g/files/xkgbur861/files/2023-08/deerharv22-3.pdf",
       "2023-24": "https://dem.ri.gov/sites/g/files/xkgbur861/files/2024-08/deerharv23-4-summary.pdf"}
# URI 2025 aerial infrared survey, Table 5 (best-fit negative binomial model); survey unit read as 250 m x 250 m
COEF = dict(b0=-1.980, ag=1.719, forest=1.241, resid=0.586); A_UNIT_KM2 = 0.0625
URBAN9 = ["Providence","Pawtucket","North Providence","Newport","Woonsocket","East Providence","West Warwick","Cranston","Warwick"]

def get(url, name, check=None):
    p = CACHE / name
    if not p.exists():
        r = requests.get(url, timeout=300); r.raise_for_status()
        if check and not r.content.startswith(check): sys.exit(f"unexpected content from {url}")
        p.write_bytes(r.content)
    return p

def towns():
    p = get("https://www2.census.gov/geo/tiger/TIGER2023/COUSUB/tl_2023_44_cousub.zip", "tl_2023_44_cousub.zip", b"PK")
    t = gpd.read_file(f"zip://{p}"); return t[t.NAME != "County subdivisions not defined"].to_crs(5070).reset_index(drop=True)

def hpms():
    p = CACHE / "hpms_ri_2024.gpkg"
    if not p.exists():
        flds = "objectid,route_id,f_system,urban_id,facility_type,through_lanes,aadt,speed_limit"
        parts, off = [], 0
        while True:
            r = requests.get(HPMS, params={"where": "1=1", "outFields": flds, "orderByFields": "objectid", "resultOffset": off,
                                           "resultRecordCount": 2000, "outSR": 4326, "f": "geojson"}, timeout=300)
            r.raise_for_status(); feats = r.json().get("features", [])
            if not feats: break
            parts.append(gpd.GeoDataFrame.from_features(feats, crs=4326)); off += len(feats)
            if len(feats) < 2000: break
        gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=4326).to_file(p, driver="GPKG")
    h = gpd.read_file(p).to_crs(5070)
    for c in ["f_system", "urban_id", "facility_type", "aadt", "speed_limit"]: h[c] = pd.to_numeric(h[c], errors="coerce")
    h["len_km"] = h.geometry.length / 1000
    return h

def nlcd(tw):
    p = CACHE / "nlcd2021_ri.tif"
    if not p.exists():
        x0, y0, x1, y1 = tw.total_bounds; pad = 3000
        params = [("service", "WCS"), ("version", "2.0.1"), ("request", "GetCoverage"), ("coverageId", "mrlc_download__NLCD_2021_Land_Cover_L48"),
                  ("subset", f"X({x0-pad},{x1+pad})"), ("subset", f"Y({y0-pad},{y1+pad})"), ("format", "image/geotiff")]
        r = requests.get("https://www.mrlc.gov/geoserver/mrlc_download/wcs", params=params, timeout=600); r.raise_for_status()
        p.write_bytes(r.content)
    return p

def build_density(tw, exclude_developed=True):
    """URI aerial-survey NB model on NLCD 2021 fractions in 240-m units. Forest=41,42,43,90; Ag=81,82; Residential=22,23.
    Masks water-majority units, units outside RI and (optionally, as the report did) 960-m cells >70% developed."""
    with rasterio.open(nlcd(tw)) as s: a, tf, crs = s.read(1), s.transform, s.crs
    B, C = 8, 32; H, W = (a.shape[0]//C)*C, (a.shape[1]//C)*C; a = a[:H, :W]
    fr = lambda cl, k: np.isin(a, cl).astype("float32").reshape(H//k, k, W//k, k).mean(axis=(1, 3))
    eta = COEF["b0"] + COEF["ag"]*fr([81, 82], B) + COEF["forest"]*fr([41, 42, 43, 90], B) + COEF["resid"]*fr([22, 23], B)
    tfB = tf * Affine.scale(B, B)
    inside = rasterize(((g, 1) for g in tw.geometry), out_shape=eta.shape, transform=tfB, fill=0, dtype="uint8") > 0
    ok = inside & (fr([11], B) < 0.5) & (fr([0], B) < 0.5)
    if exclude_developed: ok &= ~np.kron(fr([21, 22, 23, 24], C) > 0.70, np.ones((C//B, C//B), bool))
    return np.where(ok, np.exp(eta) / A_UNIT_KM2, np.nan).astype("float32"), tfB, crs

def load_density(path, tw):
    if path is None: return build_density(tw, exclude_developed=False)
    with rasterio.open(path) as s: return s.read(1).astype("float32"), s.transform, s.crs

def sample(D, tf, crs, pts):
    pts = pts.to_crs(crs); inv = ~tf
    c, r = zip(*[inv * (p.x, p.y) for p in pts]); r, c = np.floor(r).astype(int), np.floor(c).astype(int)
    out = np.full(len(r), np.nan); ok = (r >= 0) & (r < D.shape[0]) & (c >= 0) & (c < D.shape[1]); out[ok] = D[r[ok], c[ok]]
    return out

def roads(h, tw, D, tf, crs):
    """Federal-aid mainline segments (f_system 1-6, facility 1-2) with AADT imputed by class x urban/rural median, plus locals."""
    mid = gpd.GeoSeries(h.geometry.interpolate(0.5, normalized=True), crs=5070)
    h = h.assign(D=sample(D, tf, crs, mid), rural=h.urban_id == 99999)
    j = gpd.sjoin(gpd.GeoDataFrame(geometry=mid, crs=5070), tw[["NAME", "geometry"]], how="left", predicate="within")
    h["town"] = j[~j.index.duplicated()].NAME.values
    main = h[(h.f_system <= 6) & h.facility_type.isin([1, 2])].copy()
    med = main[main.aadt > 0].groupby(["f_system", "rural"]).aadt.median()
    main["aadt_imp"] = np.where(main.aadt > 0, main.aadt, [med.get(k, np.nan) for k in zip(main.f_system, main.rural)])
    main["vmt"] = main.aadt_imp * main.len_km
    return main, h[h.f_system == 7].copy()

def dem_tables():
    import pypdfium2 as pdfium
    txt = {s: [pg.get_textpage().get_text_range() for pg in pdfium.PdfDocument(get(u, f"deerharv_{s}.pdf", b"%PDF"))] for s, u in DEM.items()}
    def table(pages, head):
        t = next(p for p in pages if head in p and "Barrington" in p); d = {}
        for line in t.splitlines():
            m = re.match(r"^([A-Z][A-Za-z .]+?)\s+([\d,\s]+)$", line.strip())
            if m and m.group(1).strip() not in ("Total", "Unknown"): d[m.group(1).strip()] = int(m.group(2).split()[-1].replace(",", ""))
        return pd.Series(d)
    dvc = table(txt["2022-23"], "Table 4").rename("dvc_2022").to_frame().join(table(txt["2023-24"], "Table 4").rename("dvc_2023"), how="outer")
    harv = table(txt["2022-23"], "Table 2").add(table(txt["2023-24"], "Table 2"), fill_value=0).rename("harv_2yr")
    return dvc.join(harv, how="outer")

def nb(f, d): return smf.negativebinomial(f, d).fit(disp=0, maxiter=500)
def report(m, base, key, label):
    ci = m.conf_int().loc[key]; lr = 2*(m.llf - base.llf)
    print(f"{label:48s} n={int(m.nobs):5d}  elasticity={m.params[key]:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]  LR chi2={lr:.1f} p={stats.chi2.sf(lr, 1):.1e}  dAIC={m.aic-base.aic:.1f}")

def town_test(density=None):
    tw = towns(); h = hpms(); D, tf, crs = load_density(density, tw)
    main, loc = roads(h, tw, D, tf, crs)
    wm = lambda d: np.nansum(d.D*d.vmt) / d.vmt[d.D.notna()].sum()
    t = pd.DataFrame({"vmt": main.groupby("town").vmt.sum()/1e6, "local_km": loc.groupby("town").len_km.sum(), "D_road": main.groupby("town").apply(wm),
                      "land_km2": tw.set_index("NAME").ALAND/1e6}).join(dem_tables())
    t["dvc_2yr"] = t.dvc_2022 + t.dvc_2023; t["harv_km2"] = t.harv_2yr/2/t.land_km2
    d = t[t.dvc_2yr.notna()].assign(lvmt=lambda x: np.log(x.vmt), lloc=lambda x: np.log(x.local_km), lD=lambda x: np.log(x.D_road), lH=lambda x: np.log(x.harv_km2))
    base = nb("dvc_2yr ~ lvmt + lloc", d)
    print(f"Town-level test, {len(d)} towns, DVCs 2022+2023 = {int(d.dvc_2yr.sum())}")
    print(f"exposure-only model: VMT elasticity {base.params['lvmt']:.2f}, local-road-km elasticity {base.params['lloc']:.2f}")
    report(nb("dvc_2yr ~ lvmt + lloc + lD", d), base, "lD", "aerial-model density along roads")
    nu = d.drop(index=[x for x in URBAN9 if x in d.index]); report(nb("dvc_2yr ~ lvmt + lloc + lD", nu), nb("dvc_2yr ~ lvmt + lloc", nu), "lD", "  same, without the 9 most urban towns")
    dh = d[np.isfinite(d.lH)]; report(nb("dvc_2yr ~ lvmt + lloc + lH", dh), nb("dvc_2yr ~ lvmt + lloc", dh), "lH", "harvest density (towns with harvest)")
    return d

def segment_test(crashes, density=None, lon="lon", lat="lat", snap_m=30.0, include_local=False, local_aadt=500.0):
    tw = towns(); h = hpms(); D, tf, crs = load_density(density, tw)
    main, loc = roads(h, tw, D, tf, crs)
    if include_local:
        loc = loc.assign(aadt_imp=local_aadt, speed_limit=np.nan); main = pd.concat([main, loc], ignore_index=True)
    main = gpd.GeoDataFrame(main[(main.len_km > 0.01) & main.D.notna() & (main.aadt_imp > 0)].reset_index(drop=True), crs=5070)
    if str(crashes).lower().endswith(".csv"):
        c = pd.read_csv(crashes); pts = gpd.GeoDataFrame(c, geometry=gpd.points_from_xy(c[lon], c[lat]), crs=4326).to_crs(5070)
    else:
        pts = gpd.read_file(crashes).to_crs(5070)
    j = gpd.sjoin_nearest(pts[["geometry"]], main[["geometry"]], how="left", max_distance=snap_m, distance_col="snap_m")
    matched = j.index_right.dropna().astype(int)
    print(f"{len(pts)} collisions; {matched.index.nunique()} snapped to a modeled segment within {snap_m:.0f} m")
    main["n"] = matched.value_counts().reindex(main.index, fill_value=0).values
    main = main[main.town.notna()].copy()
    keep = main.groupby("town").n.transform("sum") > 0          # towns with no collisions carry no within-town information
    print(f"dropping {main.loc[~keep, 'town'].nunique()} town(s) with no snapped collisions"); main = main[keep].copy()
    main["lD"] = np.log(main.D); main["la"] = np.log(main.aadt_imp); main["la"] -= main.la.mean(); main["la2"] = main.la**2
    main["llen"] = np.log(main.len_km)
    main["spd"] = pd.cut(main.speed_limit, [0, 30, 40, 50, 90], labels=["<=30", "35-40", "45-50", "55+"]).cat.add_categories(["unknown"]).fillna("unknown")
    import statsmodels.api as sm
    f_full, f_base = "n ~ lD + la + la2 + C(spd) + C(town)", "n ~ la + la2 + C(spd) + C(town)"
    pois = smf.glm(f_full, main, family=sm.families.Poisson(), offset=main.llen).fit()
    mu, y = pois.mu, main.n.values
    alpha = max(np.sum((y - mu)**2 - y) / np.sum(mu**2), 1e-6)   # Cameron-Trivedi auxiliary regression for NB2 dispersion
    fam = sm.families.NegativeBinomial(alpha=alpha)
    full = smf.glm(f_full, main, family=fam, offset=main.llen).fit()
    base = smf.glm(f_base, main, family=fam, offset=main.llen).fit()
    ci = full.conf_int().loc["lD"]; lr = 2*(full.llf - base.llf)
    print(f"segment-level: deer density (town fixed effects)   segments={int(full.nobs)}  collisions={int(y.sum())}  NB alpha={alpha:.3f}")
    print(f"  elasticity on density = {full.params['lD']:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]  LR chi2={lr:.1f} p={stats.chi2.sf(lr, 1):.1e}")
    print(f"  traffic terms (log AADT centred): la={full.params['la']:.2f}, la2={full.params['la2']:.2f}  (negative la2 = risk peaks then falls with traffic)")
    return main, full

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["town", "segment"]); ap.add_argument("--crashes"); ap.add_argument("--density")
    ap.add_argument("--lon-col", default="lon"); ap.add_argument("--lat-col", default="lat"); ap.add_argument("--snap-m", type=float, default=30.0)
    ap.add_argument("--include-local", action="store_true", help="add local roads at a nominal AADT (HPMS has almost none for them)")
    a = ap.parse_args()
    if a.mode == "town": town_test(a.density)
    else:
        if not a.crashes: ap.error("segment mode needs --crashes")
        segment_test(a.crashes, a.density, a.lon_col, a.lat_col, a.snap_m, a.include_local)
