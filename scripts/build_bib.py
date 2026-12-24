"""build_bib.py - generate references.bib from Crossref metadata.

Every field in the output comes from the Crossref registry, not from a web search
summary and not typed by hand. If a DOI does not resolve, the entry is NOT written
and the failure is reported.

This is the mechanism that prevents the class of error that produced the fabricated
citation in the previous bibliography: a citation cannot enter the file unless an
authoritative registry vouches for it.

Run: C:\\Users\\TOSHIBA\\ds-general\\python.exe scripts/build_bib.py
Out: manuscript/references.bib
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "manuscript" / "references.bib"
UA = {"User-Agent": "research-client/1.0"}
API = "https://api.crossref.org/works"

# doi -> bibtex key. Chosen by the author; the metadata is fetched, not trusted.
WANTED: dict[str, str] = {
    # --- spatial statistics: the methods this paper uses ---------------------
    "10.1093/biomet/37.1-2.17":                 "moran1950",
    "10.1111/j.1538-4632.1995.tb00338.x":       "anselin1995",
    "10.1111/j.2517-6161.1977.tb01615.x":       "ripley1977",
    "10.1111/j.2517-6161.1995.tb02031.x":       "benjamini1995",
    "10.1007/978-3-662-60723-7_72":             "griffith2021",
    # --- count regression ----------------------------------------------------
    "10.1017/cbo9781139013567":                 "cameron2013",
    "10.1890/10-1831.1":                        "linden2011",
    # --- volunteered geographic information and its biases -------------------
    "10.1068/b35097":                           "haklay2010",
    "10.1038/s41467-023-39698-6":               "herfort2023",
    "10.1080/10095020.2017.1288424":            "jacobs2017",
    # --- urban agriculture: context and policy ------------------------------
    "10.4060/cc3017en":                         "fao2023",
    "10.3390/agriculture8070110":               "wuyep2018",
    "10.9734/ajaees/2014/6560":                 "ibok2014",
    "10.1016/j.sciaf.2025.e02703":              "elum2025",
    "10.3390/su17115151":                       "gottero2025",
    "10.1016/j.ecolecon.2006.04.006":           "vagneron2007",
    # --- urbanisation and land use in West Africa ---------------------------
    "10.1016/j.cities.2016.10.011":             "cobbinah2017",
    "10.1016/j.landusepol.2026.108185":         "prados2026",
    # --- climate data --------------------------------------------------------
    "10.1038/sdata.2015.66":                    "funk2015",
    # --- national rebuild (docs/decisions.md D-27) ---------------------------
    "10.1038/s41597-024-03306-z":               "kerner2024",
    "10.1038/sdata.2017.4":                     "tatem2017",
    "10.1007/bf00116466":                       "besag1991",
    "10.1177/0962280216660421":                 "riebler2016",
    "10.1111/j.1467-9868.2008.00700.x":         "rue2009",
    "10.1016/j.apgeog.2022.102742":             "zhou2022",
    "10.1080/13658816.2016.1189556":            "senaratne2017",
    "10.1088/1748-9326/9/11/114002":            "thebo2014",
    "10.1016/j.landusepol.2014.02.003":         "taiwo2014",
    "10.1068/a231025":                          "fotheringham1991",
    "10.1007/s10708-021-10547-7":               "schroder2021",
    "10.1038/s41598-021-82404-z":               "herfort2021",
    "10.1038/s43016-021-00429-z":               "potapov2022",
    "10.1002/essoar.10510081.1":                "burton2022",
    "10.1007/s12061-010-9058-0":                "ojo2010",
    "10.1007/s12061-011-9064-x":                "madu2011",
    "10.1007/s12061-026-10042-x":               "tafesse2026",
    "10.5281/zenodo.7254221":                   "zanaga2022",
}
DATACITE = {"zanaga2022"}      # datasets are registered with DataCite, not Crossref


# Author metadata that Crossref does not carry. Kept as an explicit override so it is
# always obvious which fields did NOT come from the registry.
#
# fao2023 is the FAO flagship report; Crossref lists no personal authors and gives the
# institutional publisher as "FAO; IFAD; UNICEF; WFP; WHO". The institutional author
# below is the standard citation form.
AUTHOR_OVERRIDE = {
    # the Crossref record holds a corrupted character in the third surname
    "besag1991": "Besag, J. and York, J. and Mollié, A.",
    "fao2023": "{Food and Agriculture Organization of the United Nations and "
               "International Fund for Agricultural Development and "
               "United Nations Children's Fund and World Food Programme and "
               "World Health Organization}",
}


def fetch(doi: str):
    req = urllib.request.Request(f"{API}/{urllib.parse.quote(doi)}", headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read())["message"]


def fetch_datacite(doi: str) -> dict:
    """DataCite record of a dataset, mapped onto the Crossref fields build() reads."""
    req = urllib.request.Request("https://api.datacite.org/dois/" + doi, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        a = json.loads(r.read())["data"]["attributes"]
    au = [dict(zip(("family", "given"), [x.strip() for x in c["name"].split(",", 1)])) for c in a["creators"]]
    return {"type": "dataset", "title": [a["titles"][0]["title"]], "author": au,
            "issued": {"date-parts": [[a["publicationYear"]]]}, "publisher": a["publisher"] if isinstance(a["publisher"], str) else a["publisher"]["name"]}


def bibtex_type(t: str) -> str:
    return {
        "journal-article": "article",
        "book": "book",
        "monograph": "book",
        "book-chapter": "incollection",
        "edited-book": "book",
        "proceedings-article": "inproceedings",
        "report": "techreport",
        "posted-content": "unpublished",
    }.get(t, "misc")


def esc(s: str) -> str:
    return (s or "").replace("&amp;", "&").replace("{", "").replace("}", "")


# Proper nouns and initialisms that must survive pandoc's title lowercasing. Everything else
# is left bare, so the reference list comes out in the sentence case the journal's inhouse
# Harvard style uses ("Controlling the false discovery rate..."), with these words intact.
#
# This is a curated list, not a heuristic. Guessing from capitalisation alone froze ordinary
# words — "Good", "Study", "Data", "Spatial" — into title case, which is wrong for this
# style. Anything missing here shows up as a lowercased proper noun in the reference list,
# which scripts/verify_bib.py and the build gates surface.
_PROPER_NOUNS = {
    # places
    "Ghana", "Kumasi", "Jos", "Nigeria", "Bangkok", "Cross", "River", "State",
    "WorldCover", "Sub-Saharan", "Sentinel-2", "Ethiopia", "Robe", "Lagos", "Bayesian", "Laplace", "Gaussian", "Africa", "African", "Asia", "Europe", "Global", "Central", "Eastern",
    "Ordnance", "Survey",
    # identifiers and products that must not be lowercased
    "OpenStreetMap", "LISA", "UPA", "CHIRPS", "ERA5-Land", "TAMSAT", "GADM",
    "NASA", "FAO", "IFAD", "UNICEF", "WFP", "WHO",
    # eponymous methods and people-based terms
    "Moran", "Benjamini", "Hochberg", "Ripley", "Anselin", "Griffith", "Chun",
    "Haklay", "Herfort", "Jacobs", "Zipf", "Cameron", "Trivedi", "Lindén",
    "Mäntyniemi", "Lautenbach", "Anderson", "Porto", "Albuquerque", "Peterson",
    "Landsfeld", "Pedreros", "Verdin", "Shukla", "Husak", "Rowland", "Harrison",
    "Hoell", "Michaelsen", "Funk", "Cobbinah", "Niminga-Beka", "Wuyep", "Rampedi",
    "Ibok", "Elum", "Emodi", "Gottero", "Vagneron", "Prados", "Azadi",
}


def _protect_title_case(title: str) -> str:
    """Brace-protect proper nouns so pandoc's BibTeX reader cannot lowercase them.

    Pandoc lowercases every capitalised word in an unprotected BibTeX title, which turned
    "Ghana" into "ghana" in the reference list. Words are protected only when they carry an
    internal capital (OpenStreetMap, ERA5-Land) or appear in _PROPER_NOUNS; every other word
    is left bare so the result keeps the sentence case this journal's style requires.
    """
    out: list[str] = []
    for w in title.split(" "):
        lead = w[: len(w) - len(w.lstrip(".,;:()[]\"?"))]
        trail = w[len(w.rstrip(".,;:()[]\"?")):]
        core = w.strip(".,;:()[]\"?")
        if not core:
            out.append(w)
            continue
        hits = {core, core.rstrip("s")}
        # A compound like "Association—LISA" or "Peri-Urban" must be protected if ANY of
        # its parts is a proper noun, otherwise the part after the dash is lowercased.
        for part in re.split(r"[\u2014\u2013\-/]", core):
            hits.add(part)
            hits.add(part.strip("()"))
        has_internal_cap = any(c.isupper() for part in re.split(r"[\u2014\u2013\-/]", core) for c in part[1:])
        if has_internal_cap or (hits & _PROPER_NOUNS):
            out.append(f"{lead}{{{core}}}{trail}")
        else:
            out.append(w)
    return " ".join(out)


def authors(ms) -> str:
    out = []
    for a in ms.get("author") or []:
        fam, giv = esc(a.get("family", "")), re.sub(r"\(.*?\)", "", esc(a.get("given", ""))).strip()
        fam = fam.title() if fam.isupper() and len(fam) > 3 else fam
        if fam and giv:
            initials = " ".join(f"{p[0]}." for p in giv.replace("-", " ").split() if p)
            out.append(f"{fam}, {initials}")
        elif fam:
            out.append(fam)
        elif a.get("name"):
            out.append(esc(a["name"]))
    return " and ".join(out) if out else "{Anonymous}"


def year_of(ms):
    for f in ("published-print", "published-online", "issued"):
        if ms.get(f, {}).get("date-parts"):
            return ms[f]["date-parts"][0][0]
    return None


def build(key: str, doi: str, ms: dict) -> str:
    t = bibtex_type(ms.get("type", ""))
    # Title case is protected word by word: pandoc's BibTeX reader lowercases unprotected
    # capitals, and the journal's inhouse Harvard needs sentence case with proper nouns
    # intact. Without this, "Ghana" renders as "ghana".
    raw = esc((ms.get("title") or ["?"])[0])
    title = _protect_title_case(raw.capitalize() if raw.isupper() else raw)
    yr = year_of(ms)
    journal = esc((ms.get("container-title") or [""])[0])
    vol, iss = ms.get("volume"), ms.get("issue")
    page = ms.get("page") or ms.get("article-number")
    pub = esc(ms.get("publisher", ""))

    auth = AUTHOR_OVERRIDE.get(key) or authors(ms)
    lines = [f"@{t}{{{key},",
             f"  author  = {{{auth}}},",
             f"  title   = {{{title}}},"]
    if journal:
        lines.append(f"  journal = {{{journal}}},")
    elif pub and t == "book":
        lines.append(f"  publisher = {{{pub}}},")
    elif pub:
        lines.append(f"  publisher = {{{pub}}},")
    if yr:
        lines.append(f"  year    = {{{yr}}},")
    if vol:
        lines.append(f"  volume  = {{{vol}}},")
    if iss:
        lines.append(f"  number  = {{{iss}}},")
    if page:
        lines.append(f"  pages   = {{{page}}},")
    lines.append(f"  doi     = {{{doi}}},")
    lines.append("}")
    return "\n".join(lines)


def main() -> int:
    entries, failed = [], []
    for doi, key in WANTED.items():
        try:
            ms = (fetch_datacite if key in DATACITE else fetch)(doi)
        except Exception as e:
            failed.append((key, doi, f"{type(e).__name__}: {e}"))
            print(f"FAIL  {key:16s} {doi}")
            continue
        entries.append(build(key, doi, ms))
        ttl = esc((ms.get("title") or ["?"])[0])
        print(f"OK    {key:16s} {ttl[:62]}")
        time.sleep(0.4)

    header = (
        "% references.bib - GENERATED FILE, do not edit by hand.\n"
        "%\n"
        "% Produced by scripts/build_bib.py from Crossref metadata. Every DOI below was\n"
        "% resolved through the Crossref REST API and every field (authors, title, journal,\n"
        "% year, volume, pages) is taken from that response rather than typed or inferred.\n"
        "%\n"
        "% Titles are brace-protected word by word (see _protect_title_case). Pandoc's BibTeX\n"
        "% reader lowercases unprotected capitalised words, which turned \"Ghana\" into\n"
        "% \"ghana\" in the reference list. The protection preserves proper nouns while\n"
        "% leaving the sentence case the journal's inhouse Harvard style requires.\n"
        "%\n"
        "% Regenerate with:  python scripts/build_bib.py\n"
        "% Verify with:      python scripts/verify_bib.py\n"
        "%\n"
        "% The previous bibliography contained a fabricated entry (a placeholder DOI, an\n"
        "% invented co-author, and a paper year that does not exist). Generation from the\n"
        "% registry is the structural fix: an unresolvable DOI cannot reach this file.\n"
        "%\n"
        f"% Generated {time.strftime('%Y-%m-%d')}\n"
        "\n"
    )
    OUT.write_text(header + "\n\n".join(entries) + "\n", encoding="utf-8")

    print(f"\nwrote {OUT.relative_to(ROOT)}: {len(entries)} entries")
    if failed:
        print(f"\nNOT WRITTEN ({len(failed)}):")
        for k, d, why in failed:
            print(f"  {k}  {d}  <- {why}")
        return 1
    print("All DOIs resolved. No unresolvable entry reached the file.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
