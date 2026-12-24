"""Extract from the frozen Geofabrik Nigeria extract (one dated file; checksum in provenance). Two independent parts:
 ag      cultivated-land features (landuse=farmland|farmyard|allotments|orchard|greenhouse_horticulture|plant_nursery,
         leisure=garden) -> data/processed/national/osm_ag.csv (centroid, area_m2)
 mapping building and highway ways counted on a 0.002-degree grid by first node
         -> data/processed/national/osm_mapping_grid.csv.gz
Run each: uv run --python 3.12 --with osmium --with shapely --with pandas python scripts/extract_osm_national.py ag|mapping
"""
import math, sys, time
import numpy as np, osmium, pandas as pd, shapely
from osmium.filter import KeyFilter
SRC = "data/external/national/nigeria.osm.pbf"; OUT = "data/processed/national/"
KINDS = {"farmland", "farmyard", "allotments", "orchard", "greenhouse_horticulture", "plant_nursery"}
kind = lambda t: t["landuse"] if t.get("landuse") in KINDS else ("garden" if t.get("leisure") == "garden" else None)
t0 = time.time(); print("snapshot", osmium.io.Reader(SRC).header().get("osmosis_replication_timestamp"), flush=True)
if sys.argv[1] == "ag":
    rows = []; wkb = osmium.geom.WKBFactory(); M = 111194.93
    F = KeyFilter("landuse", "leisure")   # C++-side: only tagged objects reach Python
    for o in osmium.FileProcessor(SRC).with_areas(F).with_filter(F):
        k = kind(o.tags)
        if not k: continue
        if o.is_node(): rows.append(("node", o.id, k, o.lat, o.lon, 0.0))
        elif o.is_area():
            try: g = shapely.from_wkb(bytes.fromhex(wkb.create_multipolygon(o)))
            except Exception as e: print("skip", o.id, e); continue
            c = g.centroid; rows.append(("way" if o.from_way() else "relation", o.orig_id(), k, c.y, c.x, g.area*M*M*math.cos(math.radians(c.y))))
    d = pd.DataFrame(rows, columns=["type", "id", "kind", "lat", "lon", "area_m2"]).round({"lat": 6, "lon": 6, "area_m2": 1})
    d.to_csv(OUT+"osm_ag.csv", index=False); print(d.groupby(["type", "kind"]).size(), "duplicates", d.duplicated(["type", "id"]).sum())
else:
    X0, Y0, S = 2.0, 4.0, 0.002; NX, NY = 6500, 5000
    nb = np.zeros(NX*NY, np.int32); nh = np.zeros(NX*NY, np.int32); bad = 0
    for o in osmium.FileProcessor(SRC).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)).with_filter(KeyFilter("building", "highway")):
        n = o.nodes[0].location if len(o.nodes) else None
        if n is None or not n.valid(): bad += 1; continue
        i, j = int((n.lon-X0)/S), int((n.lat-Y0)/S)
        if 0 <= i < NX and 0 <= j < NY:
            if "building" in o.tags: nb[j*NX+i] += 1
            if "highway" in o.tags: nh[j*NX+i] += 1
    q = np.flatnonzero(nb+nh)
    pd.DataFrame({"lon": X0+S*(q % NX+.5), "lat": Y0+S*(q//NX+.5), "buildings": nb[q], "highways": nh[q]}).round(4).to_csv(OUT+"osm_mapping_grid.csv.gz", index=False)
    print("buildings", nb.sum(), "highways", nh.sum(), "no location", bad)
print("seconds", round(time.time()-t0))
