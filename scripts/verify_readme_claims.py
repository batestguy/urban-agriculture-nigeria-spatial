#!/usr/bin/env python3
"""Check that the numbers README.md states match results/national/. Exits non-zero on any disagreement.

Each value is re-derived from the results files and then looked for in the README, inside the sentence that states it.
Run: python scripts/verify_readme_claims.py
"""
import csv, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]; N = ROOT/"results"/"national"
text = " ".join((ROOT/"README.md").read_text(encoding="utf-8").split())
rows = lambda f: list(csv.DictReader((N/f).open(encoding="utf-8")))
pick = lambda f, **k: next(r for r in rows(f) if all(r[a] == b for a, b in k.items()))
pc = lambda x: f"{100*float(x):.0f}"
ag, cn, un = pick("agreement.csv", **{"class": "All"}), rows("concentration.csv")[0], rows("unmapped_summary.csv")[0]
t = pick("targeting.csv", **{"class": "All", "budget": "0.2"}); hw = pick("model_M2.csv", term="l_hwy"); fr = rows("frame.csv")
claims = {
    "areas and features": f"Across {ag['lgas']} areas, the density of the {int(ag['features']):,} mapped farmland features",
    "correlation with cropland": f"rank correlation of {float(ag['rho_dens_crop']):.2f} with satellite cropland",
    "roads": f"goes with {float(hw['rr']):.1f} times as many features",
    "blank areas": f"{cn['zero']} areas have no mapped farmland, yet they hold {pc(cn['zero_share_crop'])}% of the satellite cropland",
    "volunteered map at 20%": f"capture {pc(t['osm_density'])}% of cropland using the volunteered map",
    "random at 20%": f"{pc(t['random'])}% on average choosing at random",
    "satellite at 20%": f"and {pc(t['satellite'])}% using a satellite map",
    "partial search": f"Moran's *I* of {float(fr[3]['I']):.2f}, against {float(fr[0]['I']):.2f} in the full national data",
    "priority areas": f"We list {un['lgas']} such areas",
}
rr = lambda r: f"{float(r['rr']):.2f} ({float(r['lo']):.2f} to {float(r['hi']):.2f})"
for term, name in {"l_crop": "Satellite cropland share", "l_bld": "Mapped buildings per person", "l_hwy": "Mapped highway density", "l_pop": "Population density"}.items():
    claims[f"model table: {name}"] = f"| {name} | {rr(pick('model_M2.csv', term=term))} | {rr(pick('model_M2_pois.csv', term=term))} |"
for b in ("0.1", "0.2", "0.3"):
    q = pick("targeting.csv", **{"class": "All", "budget": b})
    claims[f"targeting table: {pc(b)}%"] = f"| {pc(b)}% | {pc(q['satellite'])}% | {pc(q['osm_density'])}% | {pc(q['random'])}% ({pc(q['rlo'])} to {pc(q['rhi'])}) |"
bad = [k for k, s in claims.items() if s not in text]
for k, s in claims.items(): print("[FAIL]" if k in bad else "[ok]", k, "->", s)
print(f"{len(claims)-len(bad)} of {len(claims)} README claims match the results"); sys.exit(bool(bad))
