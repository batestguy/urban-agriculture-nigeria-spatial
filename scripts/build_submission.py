#!/usr/bin/env python3
"""build_submission.py - render and format the Applied Spatial Analysis and Policy package.

Renders the blinded manuscript, Online Resource 1, title page and cover letter, applies the journal's layout (plain 10-point Times
Roman, automatic page numbers, table rules, figures in the text), clears document properties, and then checks the
blinded files: no author identity in ANY part of the archive, abstract 150-250 words, 4-6 keywords, at most 8,000 words.
Exits non-zero if a check fails.   Run: C:/Users/TOSHIBA/ds-general/python.exe scripts/build_submission.py
"""
import datetime, pathlib, re, subprocess, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.shared import Cm, Pt, RGBColor, Twips
sys.stdout.reconfigure(encoding="utf-8")
M = pathlib.Path(__file__).resolve().parents[1]/"manuscript"; OUT = M/"submission"; OUT.mkdir(exist_ok=True)
FILES = {"manuscript": "manuscript-blinded", "supplementary": "ESM_1", "title-page": "title-page", "cover-letter": "cover-letter"}
BLIND = ("manuscript", "supplementary"); IDENTITY = re.compile(r"bannister|zachary|jerry|batestguy|atbu|tafawa|toshiba|yohanna|0009-0002-3302-9558", re.I)

def el(tag, **a):
    e = OxmlElement(tag)
    for k, v in a.items(): e.set(qn(k.replace("_", ":")), str(v))
    return e

def render(n):
    r = subprocess.run(["quarto", "render", f"{n}.qmd", "--to", "docx"], cwd=M, capture_output=True, text=True, encoding="utf-8", errors="replace", shell=sys.platform == "win32")
    if r.returncode: raise SystemExit(f"{n}: {r.stderr[-1500:]}")

def layout(n):
    d = Document(M/f"{n}.docx")
    for s in d.styles:
        if s.type in (1, 2) and hasattr(s, "font"):
            s.font.name = "Times New Roman"; rp = s.element.get_or_add_rPr(); rf = rp.find(qn("w:rFonts"))
            for k in list(rf.attrib):
                if "Theme" in k: del rf.attrib[k]
            for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(k), "Times New Roman")
            s.font.color.rgb = RGBColor(0, 0, 0)
            nm = s.name.lower(); s.font.size = Pt(14 if nm == "title" else 12 if nm == "heading 1" else 11 if nm.startswith("heading") else 10)
            if s.type == 1: s.paragraph_format.line_spacing = 1.5 if n == "manuscript" else 1.15
    for s in d.sections:
        s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(1.8); s.top_margin = s.bottom_margin = Cm(2.2)
        p = s.footer.paragraphs[0] if s.footer.paragraphs else s.footer.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run()._r
        for e in (el("w:fldChar", w_fldCharType="begin"), el("w:instrText"), el("w:fldChar", w_fldCharType="end")): r.append(e)
        r.find(qn("w:instrText")).text = "PAGE"
    for t in d.tables:
        pr = t._tbl.tblPr; [pr.remove(x) for x in pr.findall(qn("w:tblBorders"))]; b = el("w:tblBorders")
        for k in ("top", "bottom"): b.append(el(f"w:{k}", w_val="single", w_sz=6, w_space=0, w_color="000000"))
        pr.append(b); w = pr.find(qn("w:tblW")); w = w if w is not None else pr.append(el("w:tblW")) or pr.find(qn("w:tblW")); w.set(qn("w:type"), "pct"); w.set(qn("w:w"), "5000")
        # column widths: room for the longest word, then in proportion to the longest cell (at most 30 characters)
        C = [[c.text for c in col.cells] for col in t.columns]; need = [max(max((len(w) for x in c for w in x.split()), default=1)*1.25, min(max(map(len, c)), 30)) + 3.5 for c in C]
        full = 9860; wd = [int(full*x/sum(need)) for x in need]; pr.append(el("w:tblLayout", w_type="fixed")) if pr.find(qn("w:tblLayout")) is None else pr.find(qn("w:tblLayout")).set(qn("w:type"), "fixed")
        for gc, x in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), wd): gc.set(qn("w:w"), str(x))
        for i, row in enumerate(t.rows):
            for c, x in zip(row.cells, wd): c.width = Twips(x)
            tp = row._tr.get_or_add_trPr(); tp.append(el("w:cantSplit"))
            if i == 0 and tp.find(qn("w:tblHeader")) is None: tp.append(el("w:tblHeader"))
            for c in row.cells:
                if i == 0:
                    q = c._tc.get_or_add_tcPr(); x = el("w:tcBorders"); x.append(el("w:bottom", w_val="single", w_sz=4, w_space=0, w_color="000000")); q.append(x)
                for p in c.paragraphs:
                    p.paragraph_format.line_spacing = 1; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
                    if i < min(len(t.rows)-1, 12): p.paragraph_format.keep_with_next = True
                    for r in p.runs: r.font.size = Pt(8.5)
    for p in d.paragraphs:
        if re.match(r"Table S?\d+ ", p.text) or p._p.findall(".//" + qn("w:drawing")): p.paragraph_format.keep_with_next = True
        if p._p.findall(".//" + qn("w:drawing")): p.paragraph_format.line_spacing = 1
    for t in d.tables:
        x = t._tbl.getnext()
        if x is not None and x.tag == qn("w:p"): Paragraph(x, d).paragraph_format.space_before = Pt(8)
    c = d.core_properties; c.author = c.last_modified_by = c.comments = c.keywords = ""; c.created = c.modified = datetime.datetime(2026, 12, 24)
    o = OUT/f"{FILES[n]}.docx"; d.save(o); return o

def text(o): return subprocess.run(["pandoc", str(o), "-t", "plain", "--wrap=none"], capture_output=True, encoding="utf-8").stdout

names = [n for n in FILES if (M/f"{n}.qmd").exists()]
with ThreadPoolExecutor(3) as ex: list(ex.map(render, names))
bad = []
for n in names:
    o = layout(n); print("built", o.relative_to(M.parent), o.stat().st_size)
    if n in BLIND:
        with zipfile.ZipFile(o) as z:
            for i in z.namelist():
                h = set(IDENTITY.findall(z.read(i).decode("utf-8", "ignore") if not i.endswith(".png") else z.read(i).decode("latin-1") if IDENTITY.search(z.read(i)[:2000].decode("latin-1")) else ""))
                if h: bad.append(f"{o.name}: {i} contains {h}")
t = text(OUT/"manuscript-blinded.docx"); a = t.split("Abstract", 1)[1].split("Keywords", 1)[0]; k = t.split("Keywords", 1)[1].split("\n")[0].split("·"); w = len(t.split("Abstract", 1)[1].split("\nReferences", 1)[0].split())
print(f"abstract {len(a.split())} words | keywords {len(k)} | text with tables, before references {w} words")
for ok, m in ((150 <= len(a.split()) <= 250, "abstract length"), (4 <= len(k) <= 6, "keywords"), (w <= 8000, "word limit"), (not re.search(r"\bNA\b|NaN|\?\?|\[@", t), "unresolved value or citation"),
              (not re.search(r"Statements and Declarations|Competing interests|Data availability|Ethics approval", t), "declarations belong in the submission form")):
    if not ok: bad.append(m)
print("ALL CHECKS PASS" if not bad else "FAILED: " + "; ".join(bad)); sys.exit(bool(bad))
