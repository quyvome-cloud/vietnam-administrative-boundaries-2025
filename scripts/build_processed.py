"""Build analysis-ready boundary layers from the source GeoJSON archive.

Reads data/source/vn_provinces_wards_geojson.zip and writes:
  data/processed/provinces.gpkg
  data/processed/provinces.csv
  data/processed/communes.gpkg
  data/processed/communes.parquet
  data/processed/communes.csv

Commune records receive province_code and province_name from the folder
that contains each ward file.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ZIP = ROOT / "data" / "source" / "vn_provinces_wards_geojson.zip"
EXTRACTED = ROOT / "data" / "source" / "geojson"
OUT = ROOT / "data" / "processed"


def extract_source() -> Path:
    if not EXTRACTED.exists():
        with zipfile.ZipFile(SOURCE_ZIP) as zf:
            zf.extractall(ROOT / "data" / "source")
    if not EXTRACTED.exists():
        raise FileNotFoundError(f"Expected extracted GeoJSON at {EXTRACTED}")
    return EXTRACTED


def read_provinces(geojson_root: Path) -> gpd.GeoDataFrame:
    frames = []
    for path in sorted(geojson_root.glob("*/*.geojson")):
        if path.parent.name == "wards":
            continue
        frames.append(gpd.read_file(path))
    provinces = gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs=frames[0].crs)
    cols = ["code", "name", "nameEn", "fullName", "fullNameEn", "codeName", "postalCode", "areaKm2", "geometry"]
    return provinces[cols].sort_values("code").reset_index(drop=True)


def read_communes(geojson_root: Path, provinces: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    frames = []
    for path in sorted(geojson_root.glob("*/wards/*.geojson")):
        frame = gpd.read_file(path)
        frame["province_code"] = path.parts[-3].split("_")[0]
        frames.append(frame)
    communes = gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs=frames[0].crs)
    names = provinces[["code", "fullName"]].rename(
        columns={"code": "province_code", "fullName": "province_name"}
    )
    communes = communes.merge(names, on="province_code", how="left")
    cols = [
        "code", "name", "nameEn", "fullName", "fullNameEn", "codeName",
        "province_code", "province_name", "postalCode", "areaKm2", "geometry",
    ]
    return communes[cols].sort_values(["province_code", "code"]).reset_index(drop=True)


def main() -> None:
    geojson_root = extract_source()
    OUT.mkdir(parents=True, exist_ok=True)
    provinces = read_provinces(geojson_root)
    communes = read_communes(geojson_root, provinces)
    if len(provinces) != 34 or len(communes) != 3321:
        raise SystemExit(f"Unexpected counts: {len(provinces)} provinces, {len(communes)} communes")
    if communes["province_code"].isna().any():
        raise SystemExit("Some communes are missing a province code")

    provinces.to_file(OUT / "provinces.gpkg", layer="provinces", driver="GPKG")
    communes.to_file(OUT / "communes.gpkg", layer="communes", driver="GPKG")
    communes.to_parquet(OUT / "communes.parquet", compression="zstd")
    provinces.drop(columns="geometry").to_csv(OUT / "provinces.csv", index=False)
    communes.drop(columns="geometry").to_csv(OUT / "communes.csv", index=False)
    print(f"Wrote {len(provinces)} provinces and {len(communes)} communes to {OUT}")


if __name__ == "__main__":
    main()
