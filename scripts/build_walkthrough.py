#!/usr/bin/env python3
"""build_walkthrough.py - the captioned walkthrough video of the paper.

Draws the slides with Pillow from the figures in results/national/, then assembles them with ffmpeg:
  urbanag-walkthrough.mp4                   silent master
  urbanag-walkthrough-moi-je-prouve.mp4     same picture with music (only if the local music file is present)
Every number shown must also appear in the text of the finished paper or in results/national/; the script stops otherwise.
Run after scripts/build_submission.py:  C:/Users/TOSHIBA/ds-general/python.exe scripts/build_walkthrough.py
"""
import pathlib, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding="utf-8")
R = pathlib.Path(__file__).resolve().parents[1]; F = R/"results"/"national"
W, H, SEC, FADE, FPS = 1920, 1080, 10.4, 0.6, 30
GREEN, GOLD, PAPER, INK, GREY, CREAM = "#1a3d2b", "#c8963c", "#fafaf7", "#1f2a24", "#55605a", "#e9ede9"
f = lambda s, b=False: ImageFont.truetype(f"C:/Windows/Fonts/georgia{'b' if b else ''}.ttf", s)
SHOWN = []

def put(d, xy, s, font, fill, width=None, lead=1.32, check=True):
    """Draw text wrapped to width; return the y below it."""
    if check: SHOWN.append(s)
    x, y = xy
    for para in s.split("\n"):
        line = ""
        for w in para.split(" "):
            t = (line + " " + w).strip()
            if width and d.textlength(t, font=font) > width and line: d.text((x, y), line, font=font, fill=fill); y += int(font.size*lead); line = w
            else: line = t
        assert not width or d.textlength(line, font=font) <= width, line
        d.text((x, y), line, font=font, fill=fill); y += int(font.size*lead)
    return y

def slide(kicker, caption):
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im); d.rectangle((0, 930, W, H), fill=GREEN); d.rectangle((0, 926, W, 931), fill=GOLD)
    d.text((70, 950), kicker.upper(), font=f(28, True), fill=GOLD); SHOWN.append(caption)
    assert d.textlength(caption, font=f(36)) < W-140, caption
    d.text((70, 994), caption, font=f(36), fill="white"); return im, d

def place(im, src, box):
    """Paste a picture on a white card, fitted inside box."""
    x0, y0, x1, y1 = box; s = min((x1-x0-40)/src.width, (y1-y0-40)/src.height); p = src.resize((int(src.width*s), int(src.height*s)), Image.LANCZOS)
    w, h = p.width+40, p.height+40; x, y = x0+(x1-x0-w)//2, y0+(y1-y0-h)//2; d = ImageDraw.Draw(im)
    d.rectangle((x+8, y+8, x+w+8, y+h+8), fill="#dcdcd4"); d.rectangle((x, y, x+w, y+h), fill="white", outline="#cfcfc6", width=2); im.paste(p, (x+20, y+20))

def big(d, x, y, n, s, width): d.text((x, y), n, font=f(120, True), fill=GREEN); SHOWN.append(n); put(d, (x+4, y+165), s, f(38), INK, width)

maps = Image.open(F/"fig1_maps.png").convert("RGB"); mw, mh = maps.size
panel = lambda c, r: maps.crop((int(mw*(.5*c+.03)), int(mh*(.487*r+.04)), int(mw*(.5*c+.49)), int(mh*(.487*r+(.505 if r else .5)))))
A, B, C, D = panel(0, 0), panel(1, 0), panel(0, 1), panel(1, 1)
fig = lambda n: Image.open(F/n).convert("RGB")
S = []

im = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 10), fill=GOLD)
d.text((90, 120), "MANUSCRIPT  ·  DECEMBER 2026", font=f(30, True), fill=GOLD)
y = put(d, (90, 185), "Can volunteered maps show planners which farmland to protect?", f(66, True), "white", 920); d.rectangle((90, y+20, 280, y+24), fill=GOLD)
y = put(d, (90, y+55), "A national test across Nigeria's local government areas", f(38), CREAM, 900)
put(d, (90, y+35), "Prepared for Applied Spatial Analysis and Policy (Springer)", f(32, True), GOLD, 940, check=False)
put(d, (90, 880), "Jerry Zachary Bannister", f(36), "white"); put(d, (90, 935), "Abubakar Tafawa Balewa University, Bauchi  ·  ORCID 0009-0002-3302-9558", f(26), CREAM, check=False)
place(im, B, (1060, 150, 1860, 930)); S.append(im)

im, d = slide("The question", "what would a planner lose by trusting the volunteered map?")
y = put(d, (160, 170), "Cities are growing over the farmland around them. To protect it, a planner first needs to know where it is.", f(52), INK, 1600)
y = put(d, (160, y+50), "OpenStreetMap is free and covers the whole country, but volunteers map some places far more than others.", f(52), INK, 1600)
put(d, (160, y+50), "If an agency used it to choose where to protect farmland, how much farmland would it miss?", f(52, True), GREEN, 1600); S.append(im)

im, d = slide("The data", "one dated map file, so every area was searched in the same way")
for x, n, t in ((130, "10,482", "farmland features on the volunteered map, December 2026"), (740, "774", "local government areas, the whole country"), (1290, "3", "independent satellite cropland maps to compare with")): big(d, x, 300, n, t, 480)
S.append(im)

im, d = slide("Two different pictures", "left, cropland seen by satellite; right, farmland mapped by volunteers")
place(im, A, (40, 30, 950, 900)); place(im, B, (970, 30, 1880, 900)); S.append(im)

im, d = slide("The blanks", "a blank on the map means unmapped, not that there are no farms")
big(d, 180, 280, "383", "of 774 areas have no mapped farmland at all", 640); big(d, 1010, 280, "39%", "of the country's satellite cropland lies in those areas", 700); S.append(im)

im, d = slide("It follows the roads", "left, mapped roads; right, mapped farmland")
place(im, C, (40, 30, 950, 900)); place(im, B, (970, 30, 1880, 900)); S.append(im)

im, d = slide("How strongly", "one standard deviation more mapped roads goes with 4.4 times as many farmland features")
place(im, fig("fig2_models.png"), (60, 30, 1860, 900)); S.append(im)

im, d = slide("Where the clusters are", "five areas in and around Kano against 185 across the north, and none in common")
place(im, D, (460, 20, 1460, 910)); S.append(im)

im, d = slide("Is the satellite wrong?", "three maps by different teams rank the areas almost identically (0.90 to 0.92)")
d.text((160, 150), "Correlation of mapped farmland with satellite cropland", font=f(48, True), fill=GREEN)
for i, (n, v) in enumerate((("ESA WorldCover 2021", "0.05"), ("Digital Earth Africa 2019", "0.02"), ("Potapov et al. 2019", "0.05"))):
    yy = 280+i*130; d.text((160, yy), n, font=f(46), fill=INK); d.text((1300, yy-12), v, font=f(64, True), fill=GREEN); d.line((160, yy+95, 1560, yy+95), fill="#d5d5cc", width=2); SHOWN.append(v)
put(d, (160, 710), "Zero means no relation. One means a perfect match.", f(38), GREY, 1500, check=False); S.append(im)

im, d = slide("What a planner would lose", "protecting 20% of the land: satellite map 41% of cropland, volunteered map 22%, chance 20%")
place(im, fig("fig3_targeting.png"), (60, 30, 1860, 900)); S.append(im)

im, d = slide("A warning about method", "searching a few cities and calling the rest empty creates a pattern from nothing")
d.text((160, 130), "Clustering score (Moran's I)", font=f(48, True), fill=GREEN)
for i, (n, v) in enumerate((("The whole country searched", "0.22"), ("Five city areas searched, the rest set to zero", "0.30"), ("Farms placed at random in those five city areas", "0.60"))):
    yy = 260+i*135; d.text((160, yy), n, font=f(46), fill=INK); d.text((1500, yy-12), v, font=f(64, True), fill=GREEN); d.line((160, yy+98, 1720, yy+98), fill="#d5d5cc", width=2); SHOWN.append(v)
put(d, (160, 710), "Random farms look the most clustered of all, so the score is measuring the search, not the farms.", f(38), GREY, 1560); S.append(im)

im, d = slide("What it means for planning", "45 areas in five northern states, home to about 11 million people, need mapping first")
for i, (a, b) in enumerate((("Start from satellite cropland", "three independent maps agree closely"), ("Read a blank as unknown", "not as a place without farms"), ("Use volunteered features for local detail", "they can show single fields and gardens"), ("Send new mapping where it changes decisions", "crowded, heavily cropped areas with nothing mapped"))):
    yy = 110+i*195; d.ellipse((160, yy, 240, yy+80), fill=GOLD); d.text((200, yy+40), str(i+1), font=f(44, True), fill="white", anchor="mm"); d.text((290, yy-4), a, font=f(48, True), fill=GREEN); d.text((290, yy+62), b, font=f(36), fill=GREY)
S.append(im)

im, d = slide("Limits", "the results guide choices among areas, not among plots of land")
y = 130
for t in ("Satellites miss small, mixed and shaded plots, especially in the south.", "No field data were collected.", "In the most urban areas the volunteered map does somewhat better than chance.", "The models describe association, not cause."):
    d.rectangle((160, y+16, 180, y+36), fill=GOLD); y = put(d, (220, y), t, f(48), INK, 1500)+50
S.append(im)

im = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 10), fill=GOLD)
y = put(d, (160, 170), "A place nobody has looked at is not a place without farms.", f(72, True), "white", 1600); d.rectangle((160, y+25, 350, y+29), fill=GOLD)
y = put(d, (160, y+80), "Mapped farmland follows mapped roads, not cropland. Start from satellite cropland, then add volunteered detail.", f(44), CREAM, 1560)
put(d, (160, 800), "Prepared for Applied Spatial Analysis and Policy (Springer)", f(36, True), GOLD, check=False)
put(d, (160, 860), "Jerry Zachary Bannister  ·  Abubakar Tafawa Balewa University, Bauchi", f(30), "white", check=False)
put(d, (160, 915), "Map data © OpenStreetMap contributors. Satellite data: ESA WorldCover, Digital Earth Africa, Potapov et al.", f(24), CREAM, check=False); S.append(im)

# number check: every figure on screen must be in the finished paper
txt = subprocess.run(["pandoc", str(R/"manuscript/submission/manuscript-blinded.docx"), "-t", "plain", "--wrap=none"], capture_output=True, encoding="utf-8").stdout
nums = sorted({n.rstrip(".,") for s in SHOWN for n in re.findall(r"\d[\d,.]*", s)}); miss = [n for n in nums if not re.search(rf"(?<![\d.,]){re.escape(n)}(?![\d]|[.,]\d)", txt)]
print("numbers checked:", ", ".join(nums)); assert not miss, f"not in the paper: {miss}"

with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); [s.save(t/f"{i:02d}.png") for i, s in enumerate(S)]
    if "--slides" in sys.argv:
        sheet = Image.new("RGB", (3*800, -(-len(S)//3)*450)); [sheet.paste(s.resize((800, 450), Image.LANCZOS), (i%3*800, i//3*450)) for i, s in enumerate(S)]; sheet.save(sys.argv[sys.argv.index("--slides")+1]); sys.exit()
    n = len(S); total = n*SEC-(n-1)*FADE; inp = []; [inp.extend(["-loop", "1", "-framerate", str(FPS), "-t", str(SEC), "-i", str(t/f"{i:02d}.png")]) for i in range(n)]
    g = []; last = "0:v"
    for i in range(1, n): g.append(f"[{last}][{i}:v]xfade=transition=fade:duration={FADE}:offset={i*(SEC-FADE):.3f}[x{i}]"); last = f"x{i}"
    g.append(f"[{last}]format=yuv420p[v]"); out = R/"urbanag-walkthrough.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(g), "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-tune", "stillimage", "-threads", "4", "-movflags", "+faststart", str(out)], check=True)
music = next(R.glob("tayc*.mp3"), None)
if music:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-i", str(music), "-map", "0:v", "-map", "1:a", "-map_metadata", "-1", "-c:v", "copy", "-af", f"volume=-2dB,afade=t=in:d=3,afade=t=out:st={total-5:.2f}:d=5", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", str(R/"urbanag-walkthrough-moi-je-prouve.mp4")], check=True)
print(f"built: {n} slides, {total:.1f} s, music {'yes' if music else 'no'}")
