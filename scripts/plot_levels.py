"""Draw province-level and commune-level maps after the 2025 merger.

The national maps show the mainland only, so the Hoang Sa and Truong Sa
archipelagos do not stretch the frame. Those geometries remain in the data.
"""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
MAINLAND_EAST_LIMIT = 110.6


def mainland(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    parts = gdf.explode(index_parts=True).reset_index(drop=True)
    centers = parts.geometry.representative_point()
    return parts[centers.x < MAINLAND_EAST_LIMIT].copy()


def main() -> None:
    provinces = gpd.read_file(ROOT / "data" / "processed" / "provinces.gpkg")
    commune_path = ROOT / "data" / "processed" / "communes.gpkg"
    if commune_path.exists():
        communes = gpd.read_file(commune_path)
    else:
        communes = gpd.read_parquet(ROOT / "data" / "processed" / "communes.parquet")

    provinces_m = mainland(provinces).to_crs(3405)
    communes_m = mainland(communes).to_crs(3405)
    OUT.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 10.2), dpi=150)
    provinces_m.plot(ax=axes[0], column="code", cmap="tab20", edgecolor="#333333", linewidth=0.4)
    axes[0].set_title("Cấp tỉnh, thành phố (34)", fontsize=13)
    axes[0].set_axis_off()
    communes_m.plot(ax=axes[1], facecolor="#f4efe6", edgecolor="#8a7764", linewidth=0.1)
    provinces_m.boundary.plot(ax=axes[1], edgecolor="#1f3b57", linewidth=0.65)
    axes[1].set_title("Cấp xã, phường, đặc khu (3.321)", fontsize=13)
    axes[1].set_axis_off()
    fig.suptitle("Ranh giới hành chính Việt Nam sau sáp nhập", fontsize=16)
    fig.tight_layout()
    fig.savefig(OUT / "00_hai_cap.png", bbox_inches="tight", facecolor="white")
    plt.close()

    fig, ax = plt.subplots(figsize=(8.2, 11), dpi=160)
    provinces_m.plot(ax=ax, column="code", cmap="tab20", edgecolor="#333333", linewidth=0.45)
    labels = provinces_m.dissolve(by="code").reset_index()
    for _, row in labels.iterrows():
        point = row.geometry.representative_point()
        ax.text(point.x, point.y, row["name"], ha="center", va="center", fontsize=5.4)
    ax.set_axis_off()
    ax.set_title("Cấp tỉnh, thành phố sau sáp nhập\n34 đơn vị", fontsize=14)
    fig.savefig(OUT / "01_cap_tinh.png", bbox_inches="tight", facecolor="white")
    plt.close()

    fig, ax = plt.subplots(figsize=(8.2, 11), dpi=160)
    communes_m.plot(ax=ax, facecolor="#f4efe6", edgecolor="#7a6a58", linewidth=0.12)
    provinces_m.boundary.plot(ax=ax, edgecolor="#1f3b57", linewidth=0.7)
    ax.set_axis_off()
    ax.set_title("Cấp xã, phường, đặc khu sau sáp nhập\n3.321 đơn vị", fontsize=14)
    fig.savefig(OUT / "02_cap_xa.png", bbox_inches="tight", facecolor="white")
    plt.close()

    can_tho_communes = communes[communes["province_code"] == "92"].to_crs(3405)
    can_tho = provinces[provinces["code"] == "92"].to_crs(3405)
    fig, ax = plt.subplots(figsize=(9.2, 9.2), dpi=160)
    can_tho_communes.plot(ax=ax, column="code", cmap="Pastel1", edgecolor="#555555", linewidth=0.45)
    can_tho.boundary.plot(ax=ax, edgecolor="#1f3b57", linewidth=1.4)
    for _, row in can_tho_communes.iterrows():
        point = row.geometry.representative_point()
        ax.text(point.x, point.y, row["name"], ha="center", va="center", fontsize=4.6)
    ax.set_axis_off()
    ax.set_title(f"Thành phố Cần Thơ: cấp xã, phường\n{len(can_tho_communes)} đơn vị", fontsize=14)
    fig.savefig(OUT / "03_can_tho_cap_xa.png", bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"Wrote figures to {OUT}")


if __name__ == "__main__":
    main()
