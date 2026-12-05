"""add_line_numbers.py - put continuous line numbers into a rendered DOCX.

Why this exists
---------------
*Food Security* makes line numbering mandatory: "It is mandatory to use line numbering for
the manuscript. If a manuscript does not have line numbers it will be returned to the author."

Quarto/pandoc's docx writer emits no line numbering, and Word's UI setting for it is stored
in the section properties, not in the styles. So every render silently drops it -- the same
class of problem that `normalize_docx_meta.py` exists to solve.

What it changes
---------------
  word/document.xml   inserts <w:lnNumType .../> into every <w:sectPr>

Per the OOXML schema CT_SectPr, the child order is:
  footnotePr, endnotePr, type, pgSz, pgMar, paperSrc, pgBorders, lnNumType, pgNumType,
  cols, formProt, ...
so the element is inserted immediately before <w:cols>, which is where Word itself puts it.
Nothing else is touched, so the format, figure and author-block gates stay valid.

Usage
-----
    python scripts/add_line_numbers.py                    # all rendered docx
    python scripts/add_line_numbers.py --check            # report only, exit 1 if absent
    python scripts/add_line_numbers.py path\\to\\file.docx

Run AFTER scripts/fix_docx_trp.py and scripts/normalize_docx_meta.py, both of which rewrite
the container and would otherwise undo this pass. Idempotent.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

DEFAULT_TARGETS = [
    Path("manuscript/manuscript.docx"),
    Path("manuscript/manuscript-anonymised.docx"),
    Path("manuscript/supplementary.docx"),
]

LN_ELEMENT = '<w:lnNumType w:countBy="1" w:restart="continuous" w:distance="360"/>'
DOC_PART = "word/document.xml"


def inject(xml: str) -> tuple[str, int]:
    """Insert lnNumType inside every <w:sectPr>. Returns (xml, sections_touched)."""
    if "lnNumType" in xml:
        return xml, 0

    touched = 0

    def repl(m: re.Match[str]) -> str:
        nonlocal touched
        body = sect_inject(m.group(2))
        if body != m.group(2):
            touched += 1
        return m.group(1) + body + m.group(3)

    new = re.sub(r"(<w:sectPr\b[^>]*>)(.*?)(</w:sectPr>)", repl, xml, flags=re.S)
    return new, touched


def sect_inject(body: str) -> str:
    """Place lnNumType at the schema-correct spot inside a sectPr body."""
    if "lnNumType" in body:
        return body
    # CT_SectPr order: ... pgMar, paperSrc, pgBorders, lnNumType, pgNumType, cols, ...
    for anchor in ("<w:pgNumType", "<w:cols", "<w:formProt", "<w:docGrid"):
        if anchor in body:
            return body.replace(anchor, LN_ELEMENT + anchor, 1)
    return body + LN_ELEMENT


def process(path: Path, check_only: bool) -> bool:
    if not path.exists():
        print(f"  skip (missing)  {path}")
        return True
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        if DOC_PART not in names:
            print(f"  FAIL (no {DOC_PART})  {path}")
            return False
        original = zf.read(DOC_PART).decode("utf-8")
        entries = [(item, zf.read(item.filename)) for item in zf.infolist()]

    # The archive is closed above; Windows refuses to move a file that is still open.
    if "lnNumType" in original:
        print(f"  ok (already numbered)  {path}")
        return True
    if check_only:
        print(f"  FAIL (no line numbers)  {path}")
        return False

    updated, touched = inject(original)
    if updated == original or touched == 0:
        print(f"  FAIL (could not inject)  {path}")
        return False

    tmpdir = Path(tempfile.mkdtemp())
    out = tmpdir / path.name
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item, data in entries:
            if item.filename == DOC_PART:
                data = updated.encode("utf-8")
            zout.writestr(item, data)
    shutil.move(str(out), str(path))
    shutil.rmtree(tmpdir, ignore_errors=True)
    print(f"  numbered {touched} section(s)  {path}")
    return True


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="report only; exit 1 if not numbered")
    ap.add_argument("files", nargs="*", help="docx paths (default: the three rendered files)")
    args = ap.parse_args(argv[1:])

    targets = [Path(p) for p in args.files] if args.files else DEFAULT_TARGETS
    ok = True
    for t in targets:
        try:
            ok = process(t, args.check) and ok
        except Exception as e:  # noqa: BLE001 - report and continue
            print(f"  ERROR {t}: {type(e).__name__}: {e}")
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
