# Vietnam administrative boundaries after the 2025 merger

Boundary data for Vietnam's two administrative levels in force from 1 July 2025:

- Province level: 34 provinces and centrally governed cities.
- Commune level: 3,321 communes, wards, and special zones.

There is no lower level, such as thôn, ấp, or khu phố, in this dataset. The district level was abolished in the 2025 reorganization.

## Source

The geometries come from [vietnamese-provinces-database](https://github.com/ThangLeQuoc/vietnamese-provinces-database), file `json/vn_provinces_wards_geojson.zip`, released under the MIT License. That project derived the boundaries from the [Vietnam Administrative Units Reference Map](https://sapnhap.bando.com.vn).

The original archive is kept unchanged in `data/source/`.

## Layout

```text
data/
  source/
    vn_provinces_wards_geojson.zip   Original GeoJSON, one file per unit
  processed/
    provinces.gpkg                   34 province polygons
    provinces.csv                    Province attributes, no geometry
    communes.parquet                 3,321 commune polygons, with province code
    communes.csv                     Commune attributes, no geometry
    communes.gpkg                    Same commune layer for QGIS; local only
figures/
  00_hai_cap.png                     Province and commune levels side by side
  01_cap_tinh.png                    Province level with names
  02_cap_xa.png                      Commune level, province borders emphasized
  03_can_tho_cap_xa.png              Commune level in Cần Thơ
scripts/
  build_processed.py                 Rebuild the processed layers
  plot_levels.py                     Redraw the figures
```

`communes.gpkg` is about 113 MB, above GitHub's 100 MB file limit, so it is not committed. Run `python scripts/build_processed.py` to create it. The committed `communes.parquet` holds the same geometries and attributes.

## Coordinate system

WGS 84 (EPSG:4326).

## Rebuild

```bash
pip install -r requirements.txt
python scripts/build_processed.py
python scripts/plot_levels.py
```

## License

The boundary data remain under the MIT License of the upstream project. See `LICENSE`.
