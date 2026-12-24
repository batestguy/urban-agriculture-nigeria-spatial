#!/usr/bin/env python3
"""Write data/raw/provenance-national.json: source, date, checksum, row counts and transform of each national layer."""
import csv, datetime, gzip, hashlib, json, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; E = R/'data/external/national'; P = R/'data/processed/national'
def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
def raw(p): return {'file': p.relative_to(R).as_posix(), 'bytes': p.stat().st_size, 'md5': md5(p), 'file_date': datetime.datetime.fromtimestamp(p.stat().st_mtime).date().isoformat()}
def der(n):
    p = P/n; o = gzip.open if n.endswith('.gz') else open
    with o(p, 'rt', encoding='utf-8', newline='') as f: rows = sum(1 for _ in csv.reader(f)) - 1
    return {'file': p.relative_to(R).as_posix(), 'rows': rows, 'md5': md5(p)}
out = [
 {'source': 'OpenStreetMap, Geofabrik Nigeria extract', 'url': 'https://download.geofabrik.de/africa/nigeria-261223.osm.pbf', 'snapshot_utc': '2026-12-23T21:21:27Z', 'license': 'ODbL 1.0, (c) OpenStreetMap contributors',
  'raw': [raw(E/'nigeria.osm.pbf')], 'transform': 'scripts/extract_osm_national.py ag | mapping', 'derived': [der('osm_ag.csv'), der('osm_mapping_grid.csv.gz')],
  'notes': 'Buildings and highways counted at their first node on a 0.002 degree grid. The extract reaches beyond the border; features outside Nigeria are dropped in 02_assemble.R.'},
 {'source': 'ESA WorldCover 2021 v200', 'doi': '10.5281/zenodo.7254221', 'license': 'CC BY 4.0', 'url': 'see scripts/fetch_worldcover.R',
  'raw': [raw(p) for p in sorted(E.glob('wc_*.tif'))], 'transform': 'scripts/fetch_worldcover.R (published 1:8 overview, about 80 m); class 40 share per LGA in analysis/national/01_covariates.R'},
 {'source': 'Digital Earth Africa cropland extent 2019 (filtered layer)', 'doi': '10.1002/essoar.10510081.1', 'license': 'CC BY 4.0', 'url': 'https://deafrica-services.s3.af-south-1.amazonaws.com/crop_mask/ (tile keys in data/external/national/dea_tiles.txt)',
  'raw': [raw(p) for p in sorted((E/'dea').glob('*.tif'))], 'transform': 'scripts/fetch_deafrica.R (1:8 overview, 80 m); analysis/national/01b_other_cropland.R', 'derived': [der('lga_other_cropland.csv')], 'notes': 'Yauri (Kebbi) has no valid pixels.'},
 {'source': 'GLAD global cropland 2019, 3 km percentage', 'doi': '10.1038/s43016-021-00429-z', 'license': 'free with attribution', 'url': 'https://glad.geog.umd.edu/Potapov/Global_Crop/Data/Global_cropland_3km_2019.tif',
  'raw': [raw(E/'glad_cropland_3km_2019.tif')], 'transform': 'analysis/national/01b_other_cropland.R'},
 {'source': 'WorldPop 2020, 1 km, UN-adjusted', 'url': 'https://data.worldpop.org/', 'license': 'CC BY 4.0',
  'raw': [raw(E/'worldpop.tif')], 'transform': 'analysis/national/01_covariates.R', 'derived': [der('lga_covariates.csv')]},
 {'source': 'GADM v4.1 level 2, Nigeria', 'url': 'https://gadm.org/download_country.html', 'license': 'GADM licence: free for academic and other non-commercial use', 'raw': [raw(R/'data/external/gadm41_NGA_2.shp')]},
 {'source': 'Assembled analysis table', 'transform': 'analysis/national/02_assemble.R', 'derived': [der('lga_analysis.csv')]}]
(R/'data/raw/provenance-national.json').write_text(json.dumps(out, indent=1), encoding='utf-8'); print('written', len(out), 'sources')
