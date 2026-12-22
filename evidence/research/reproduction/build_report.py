"""Make the field report with reportlab, using the local outcome files for charts."""

import json
import os
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

BASE = Path(__file__).resolve().parent


def read(key):
    return json.loads((BASE / "results" / f"{key}.json").read_text())


PEERS = read("peers")
REPLAY = read("replay")["25"]
PRICE = read("economics")
ALERT = read("alarms")
LAB = read("lesson_lab")
POWER = read("planning")
u = {
    "archive": "https://github.com/SWE-bench/experiments/tree/40f164d5b8f1d249bf95a6df8b74b577fd8e519d/evaluation/verified",
    "dates": "https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified/tree/c104f840cc67f8b6eec6f759ebc8b2693d585d4a",
    "audit": "https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/",
    "check": "https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs/core-checker.md",
    "antt": "https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt",
    "a0": "https://github.com/agent0ai/a0lite/tree/9e1744df7e551e7b6285a642825a338b761d918b",
    "pipe": "https://github.com/agent0ai/a0lite/blob/9e1744df7e551e7b6285a642825a338b761d918b/a0lite/plugins/a0lite/pipe/extensions/pipe.py",
    "llm": "https://github.com/agent0ai/a0lite/blob/9e1744df7e551e7b6285a642825a338b761d918b/a0lite/extensions/llm.py#L334-L350",
    "dgm": "https://proceedings.iclr.cc/paper_files/paper/2026/file/aa5f5e6eb6f613ec412f1d948dfa21a5-Paper-Conference.pdf",
    "gepa": "https://proceedings.iclr.cc/paper_files/paper/2026/file/0e9e708b6f48e14fd0ac29e167413f76-Paper-Conference.pdf",
    "stream": "https://proceedings.neurips.cc/paper_files/paper/2024/file/c189915371c4474fe9789be3728113fc-Paper-Datasets_and_Benchmarks_Track.pdf",
    "hold": "https://proceedings.neurips.cc/paper_files/paper/2015/file/bad5f33780c42f2588878a9d07405083-Paper.pdf",
    "rccda": "https://proceedings.neurips.cc/paper_files/paper/2025/file/e3d1b6d954a204267fd334cbaf9cd4af-Paper-Conference.pdf",
    "kim": "https://www.nature.com/articles/s42256-026-01268-y",
    "regol": "https://proceedings.mlr.press/v267/regol25a.html",
    "gersick": "https://web.mit.edu/curhan/www/docs/Articles/15341_Readings/Group_Dynamics/Gersick_1988_Time_and_transition.pdf",
    "masks": "https://aclanthology.org/2026.findings-emnlp.1453/",
    "evo": "https://aclanthology.org/2026.findings-emnlp.2344/",
}
u["trace"] = "https://aclanthology.org/2026.emnlp-main.758/"
u["contra"] = "https://arxiv.org/abs/2608.22533v2"
for k, n in {
    "bio": 8232582,
    "hunt": 18003931,
    "voje": 27748958,
    "breaks": 30104371,
    "teams": 24556770,
    "aar": 32852990,
}.items():
    u[k] = f"https://pubmed.ncbi.nlm.nih.gov/{n}/"
for k, n in {
    "univ": "2605.16719",
    "baciak": "2603.14664",
    "wang": "2607.12227v3",
    "he": "2610.14662",
    "delta": "2610.22466",
    "janus": "2606.31121",
    "sage": "2606.03544",
    "social": "2609.38516v2",
    "student": "2611.13144",
    "team": "2605.29790v2",
    "fgse": "2611.14326",
    "skills": "2605.23899",
    "serve": "2610.07792",
    "guard": "2610.38392",
    "xfer": "2610.19581",
}.items():
    u[k] = "https://arxiv.org/abs/" + n

fontroot = Path(os.environ.get("REPORT_FONT_ROOT", "/usr/share/fonts/truetype"))
for name, path in [
    ("Sans", "noto/NotoSans-Regular.ttf"),
    ("Bold", "noto/NotoSans-Bold.ttf"),
    ("Ital", "noto/NotoSans-Italic.ttf"),
    ("BoldItal", "noto/NotoSans-BoldItalic.ttf"),
    ("Serif", "liberation/LiberationSerif-Regular.ttf"),
    ("SerifB", "liberation/LiberationSerif-Bold.ttf"),
    ("Mono", "liberation/LiberationMono-Regular.ttf"),
    ("MonoB", "liberation/LiberationMono-Bold.ttf"),
    ("Math", "dejavu/DejaVuSans.ttf"),
]:
    fm.registerFont(TTFont(name, str(fontroot / path)))
fm.registerFontFamily("Sans", normal="Sans", bold="Bold", italic="Ital", boldItalic="BoldItal")
fm.registerFontFamily("Serif", normal="Serif", bold="SerifB", italic="Serif", boldItalic="SerifB")

W, H = 612, 792
M, R = 48, 564
F = R - M
ink = "#122F2C"
teal = "#006452"
rust = "#A23915"
mint = "#DEF1E8"
paper = "#FAF9F4"
white = "#FFFFFF"
sand = "#F8E6D8"
lead = "#344E4C"
dim = "#496361"
blue = "#365C70"
faint = "#DDE4DE"
gray = "#B6C9C3"
linecol = "#A8BCB4"

os.environ.setdefault("SOURCE_DATE_EPOCH", "1797846784")
c = canvas.Canvas(
    str(BASE.parent / "field_report.pdf"), pagesize=(W, H), pageCompression=1, invariant=1
)
c.setTitle("Can a team teach one agent to work alone?")
c.setAuthor("Research notebook")
c.setSubject("A falsifiable design for punctuated improvement and peer learning")
c.setCreator("Field report / ReportLab")


def box(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - h, w, h, fill=1, stroke=0)


def line(x, y, x2, y2, color=linecol, weight=0.65):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    c.line(x, H - y, x2, H - y2)


def dot(x, y, r, color):
    c.setFillColor(HexColor(color))
    c.circle(x, H - y, r, fill=1, stroke=0)


def text(x, y, s, size=11, font="Sans", color=ink, align="left", limit=None):
    s = str(s)
    width = fm.stringWidth(s, font, size)
    if limit and width > limit + 0.5:
        raise ValueError((page, s, round(width), limit))
    x -= {"left": 0, "right": width, "center": width / 2}[align]
    if x < 12 or x + width > W - 12:
        raise ValueError((page, s, x, x + width))
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    c.drawString(x, H - y, s)
    return width


def par(y, s, x=M, w=F, size=10.5, leading=15.6, color=ink, font="Sans", maxh=None):
    style = ParagraphStyle(
        "p",
        fontName=font,
        fontSize=size,
        leading=leading,
        textColor=HexColor(color),
        spaceBefore=0,
        spaceAfter=0,
        splitLongWords=0,
        allowWidows=False,
        allowOrphans=False,
    )
    paragraph = Paragraph(s, style)
    _, h = paragraph.wrap(w, 1000)
    if maxh and h > maxh + 0.1:
        print("CHECK HEIGHT", page, int(y), round(h), maxh, s[:38])
    paragraph.drawOn(c, x, H - y - h)
    return y + h


def lab(x, y, s, color=teal):
    return text(x, y, s.upper(), 9.3, "MonoB", color)


def sub(y, s):
    text(M, y, s, 18.2, "SerifB", ink, limit=F)


def note(y, s, h=66, tone=mint, size=10.5):
    box(M, y, F, h, tone)
    box(M, y, 3, h, rust if tone == sand else teal)
    par(y + 11, s, x=M + 14, w=F - 28, size=size, leading=15.1, maxh=h - 18)


def link(k, label):
    return (
        '<link href="' + escape(u[k]) + '" color="' + teal + '"><u>' + escape(label) + "</u></link>"
    )


def page_start(n, tag, title=None, summary=None):
    global page
    page = n
    c.bookmarkPage("p" + str(n))
    c.addOutlineEntry(title or "Can a team teach one agent to work alone?", "p" + str(n), level=0)
    box(0, 0, W, H, paper)
    lab(M, 34, "Punctuated learning   /   " + tag, ink)
    text(R, 34, "21 DEC 2026", 9.3, "MonoB", ink, "right")
    line(M, 47, R, 47, ink, 1.4)
    if title:
        text(M, 89, title, 29.4, "Serif", ink, limit=F)
    if summary:
        par(105, summary, size=11.6, leading=17.3, color=lead, maxh=53)
    line(M, 747, R, 747, linecol, 0.75)
    text(M, 765, "RESEARCH NOTES    /    BEFORE INDEPENDENT REVIEW", 8.4, "MonoB", dim)
    text(R, 765, f"{n:02}    /    13", 9, "MonoB", ink, "right")
    c.linkRect("Cover", "p1", (M, H - 775, 305, H - 751), relative=0, thickness=0)


def end(s=None):
    if s:
        par(701, s, size=8.7, leading=12.0, color=dim, maxh=37)
    c.showPage()


def table(y, widths, headers, rows, rh=39, align=None, em=(), fs=10.1, header=26):
    assert abs(sum(widths) - F) < 0.1
    if align is None:
        align = ["left"] * len(widths)
    box(M, y, F, header, ink)
    x = M
    for name, w, a in zip(headers, widths, align, strict=True):
        text(
            x + 9 if a == "left" else x + w - 9,
            y + 17,
            name.upper(),
            8.7,
            "MonoB",
            white,
            a,
            limit=w - 16,
        )
        x += w
    y += header
    for i, row in enumerate(rows):
        h = rh[i] if isinstance(rh, list) else rh
        box(M, y, F, h, mint if i in em else (white if i % 2 == 0 else "#F0F3ED"))
        x = M
        for j, (s, w, a) in enumerate(zip(row, widths, align, strict=True)):
            bold = j == 0 or i in em
            if a == "right":
                text(
                    x + w - 9,
                    y + h / 2 + 3.6,
                    str(s),
                    fs,
                    "Bold" if bold else "Sans",
                    ink,
                    "right",
                    limit=w - 17,
                )
            else:
                size = fs if j else fs - 0.1
                style = ParagraphStyle(
                    "cell",
                    fontName="Bold" if bold else "Sans",
                    fontSize=size,
                    leading=fs + 3.35,
                    textColor=HexColor(ink),
                    splitLongWords=0,
                )
                p = Paragraph(str(s), style)
                _, height = p.wrap(w - 18, 1000)
                if height > h - 6:
                    print("CHECK CELL", page, y, height, h, str(s)[:30])
                p.drawOn(c, x + 9, H - y - (height + h) / 2 + 1.2)
            x += w
        line(M, y + h, R, y + h, faint, 0.55)
        y += h
    return y


def item(y, i, title, body, x=M, w=F, h=58):
    lab(x, y + 3, i, rust)
    text(x + 32, y + 4, title, 11.1, "Bold", ink, limit=w - 32)
    par(y + 11, body, x=x + 32, w=w - 32, color=lead, size=10.25, leading=14.6, maxh=h - 20)


def goto(x, y, num, title, w):
    lab(x, y, str(num).zfill(2), rust)
    text(x + 20, y, title, 9.0, "Bold", teal, limit=w - 20)
    c.linkRect(title, "p" + str(num), (x, H - y - 5, x + w, H - y + 13), relative=0, thickness=0)


page_start(1, "Research design")
lab(M, 80, "A testable proposal for self-improving agents")
text(M, 136, "Can a team teach one agent", 43, "Serif", ink, limit=F)
text(M, 184, "to work alone?", 43, "Serif", ink, limit=F)
par(
    210,
    "Keep one worker on the job. Invite a peer to expose a mistake the worker can learn to avoid. Remove the peer, then test the worker on a new case.",
    size=14.0,
    leading=20.5,
    color=lead,
    maxh=65,
)
box(M, 289, F, 166, ink)
lab(M + 16, 311, "How a release would change", mint)
text(R - 15, 311, "ILLUSTRATION", 8.4, "MonoB", mint, "right")
for y, title in [(344, "Observe"), (381, "Experiment"), (420, "Serve")]:
    text(M + 16, y, title, 10, "Bold", white)
    line(158, y - 4, R - 18, y - 4, "#41625E", 0.6)
for i in range(29):
    dot(
        161 + i * 13.65,
        340,
        2.3 if i not in (3, 12, 20) else 3.4,
        "#EBA47B" if i in (3, 12, 20) else "#9AC8B7",
    )
for x, length, label in [(195, 48, "Discard"), (316, 75, "Admit"), (429, 65, "Defer")]:
    box(x, 372, length, 10, "#82CDB0" if label == "Admit" else "#ECA478")
    text(x + length / 2, 366, label, 8.5, "Sans", white, "center")
line(158, 423, 391, 423, "#AFD9C8", 2.9)
line(391, 423, 391, 406, "#AFD9C8", 2.9)
line(391, 406, R - 18, 406, "#AFD9C8", 2.9)
text(159, 441, "Version 1", 9, "MonoB", mint)
text(408, 424, "Version 2", 9, "MonoB", mint)
sub(489, "The first result argues for restraint")
par(
    503,
    "Across 11 archived runs on 500 coding tasks, the strongest run missed <b>116</b>. Other runs covered <b>57</b> of those misses. That identifies cases worth studying. It says nothing about whether a peer can teach the next worker.",
    maxh=49,
)
par(
    566,
    "In a separate proof exercise, a pair learned a rule that passed <b>12 of 12</b> follow-ups. A solo retry learned it with fewer proposals. A built-in tactic passed all twelve without training. On these tasks I would keep the built-in tactic.",
    maxh=52,
)
line(M, 632, R, 632)
goto(M, 655, 2, "How to teach", 129)
goto(177, 655, 3, "Observed results", 136)
goto(313, 655, 7, "Proof exercise", 122)
goto(435, 655, 11, "The pilot", 129)
end(
    "Scope  /  A proposed design, published evidence, an archive replay and small executable checks. The first real workload remains open. No live model was trained, no service was deployed and no independent EGM review has taken place."
)

page_start(
    2,
    "Teaching protocol",
    "The smallest useful lesson",
    "A good teacher can supply the case that breaks a method. The recipient should first get a chance to repair its own method without copying the teacher’s solution.",
)
lab(M, 174, "One input, two contracts")
table(
    188,
    [172, 103, 99, 142],
    ["Required behavior", "Input", "Result", "Use this method"],
    [
        ["Keep first occurrence", "[b, a, b]", "[b, a]", "Preserve order"],
        ["Sort unique values", "[b, a, b]", "[a, b]", "Sort values"],
        ["Order unspecified", "[b, a, b]", "Unknown", "Abstain or clarify"],
    ],
    rh=36,
    em=(0,),
)
par(
    335,
    "The proposed sorting edit passed the original example, [a, b, a, c]. It failed <b>238 of 363</b> nonempty lists of lengths one through five over three symbols. A standard operation that keeps first occurrences passed all 363.",
    size=10.35,
    leading=15.1,
    maxh=46,
)
sub(409, "The handoff")
item(
    433,
    "01",
    "Commit independently",
    "Use the same public problem. Each worker submits a result and a checkable prediction before either sees the other’s attempt.",
)
item(
    490,
    "02",
    "Challenge the first decision that matters",
    "An external evaluator confirms a small counterexample. Give it to the recipient. Reserve the donor procedure for an experimental comparison.",
)
item(
    548,
    "03",
    "Require a case where the change would be wrong",
    "The recipient states when to act, when to abstain and what would disprove the rule. Even a losing worker can supply an exception worth preserving.",
)
item(
    607,
    "04",
    "Start a fresh session without the teacher",
    "Lock the proposed rule. Measure wins, losses and cost on later cases. Remove that rule in a paired comparison to see whether it mattered.",
)
end(
    "Local test  /  check_notes.py and results/example.json. The pasted verifier hands the entire task to the worker, including the expected answer. An echo passed both rows. Keep reference outcomes outside the worker’s input."
)

page_start(
    3,
    "Archived observations",
    "Where could a peer help?",
    "Eleven public runs used the same 500 SWE-bench Verified task IDs. Each run recorded one attempt per task. These outcomes let us locate disagreements and set an upper bound on answer selection.",
)
lab(M, 182, "Observed coverage across all eleven runs")
x = M
for val, col in [
    (PEERS["n_unanimous_pass"], teal),
    (500 - PEERS["n_unanimous_pass"] - PEERS["n_unanimous_fail"], blue),
    (PEERS["n_unanimous_fail"], rust),
]:
    w = F * val / 500
    box(x, 197, w - 0.8, 36, col)
    text(x + w / 2, 220, str(val), 12.1, "Bold", white, "center")
    x += w
for x, col, t in [
    (M, teal, "All passed  ·  42.2%"),
    (240, blue, "Mixed results  ·  46.0%"),
    (435, rust, "All failed  ·  11.8%"),
]:
    box(x, 248, 7, 7, col)
    text(x + 13, 255, t, 9.45, "Sans", ink)
sub(296, "The top score and the lowest reported cost")
par(
    308,
    "The pair was chosen after seeing the data. Claude 4.5 Opus (high) solved 384 tasks. GPT 5 mini solved 281. The overlap explains why a second opinion is hard to use.",
    maxh=35,
)
sel = PEERS["selected"]
table(
    358,
    [204, 93, 105, 114],
    ["Primary outcome", "Peer passed", "Peer failed", "Total"],
    [
        ["Primary passed", sel["both"], sel["only_primary"], 384],
        ["Primary failed", sel["only_peer"], sel["neither"], 116],
        ["Total", 281, 219, 500],
    ],
    rh=33,
    align=["left", "right", "right", "right"],
    em=(1,),
)
note(
    505,
    "<b>A selector has to win at least 116 of the 127 split decisions.</b> Choosing the primary every time already gets 115 right. Even an infallible choice between these two answers would add only 12 wins, raising coverage from 76.8% to 79.2%.",
    h=69,
)
par(
    591,
    "Across the ten peers, a single peer covered 11 to 25 of the primary’s misses. All ten combined covered 57. The other 59 call for a different approach or a check of the task and grader.",
    maxh=48,
)
par(
    652,
    "Another try by the same model might also cover some misses. Public test defects, contamination and 231 Django tasks limit generalization.",
    size=9.6,
    leading=13.9,
    color=dim,
    maxh=31,
)
end(
    "Sources  /  "
    + link("archive", "Published outcomes, 17 February 2026 cohort")
    + " and "
    + link("audit", "benchmark audit")
    + ". All 110 ordered pairs are in peer_pairs.csv. Two entries for one model record zero cost. The meaning of those entries is uncertain."
)

page_start(
    4,
    "Retrospective replay",
    "Feedback changes the comparison",
    "A known failure is easier to target than a future one. I used the archived outcomes to compare six ways to spend 20 peer inspections. A hit means the primary failed and the peer passed.",
)
lab(M, 174, "Expected hits in 20 inspections")
text(R, 174, "PEER COST", 9.3, "MonoB", teal, "right")
rows = [
    ("Random case", "uniform"),
    ("Middle case", "middle"),
    ("After 2+ misses in four", "after_two_misses"),
    ("First known miss", "review_a_miss"),
    ("Random known miss", "uniform_miss"),
    ("First clustered miss", "cluster_miss"),
]
for i, (label, k) in enumerate(rows):
    y = 223 + 27 * i + (28 if i >= 3 else 0)
    if i in (0, 3):
        text(
            M,
            y - 23,
            "Before the current outcome" if i == 0 else "With outcome feedback",
            10.0,
            "Bold",
            lead,
        )
    n = REPLAY["policies"][k]["expected"]
    text(M, y, label, 10.2, "Sans", ink)
    box(203, y - 10, 240, 10, faint)
    box(203, y - 10, 240 * n / 6, 10, blue if i < 3 else teal)
    text(483, y, f"{n:.2f}", 10.4, "Bold", ink, "right")
    text(R, y, "$" + format(PRICE["timing"]["25"][k], ".2f"), 10.3, "Sans", lead, "right")
for n in (0, 2, 4, 6):
    x = 203 + n * 40
    line(x, 395, x, 400, linecol)
    text(x, 413, str(n), 8.5, "Mono", dim, "center")
par(
    425,
    "The scale runs from zero to six expected hits. Peer prices use recorded case costs. The primary has already run. Equal inspection counts consumed different budgets.",
    size=9.3,
    leading=13.2,
    color=dim,
    maxh=28,
)
note(
    468,
    "<b>The fairer comparison is between two known misses.</b> Favoring clusters over uniform sampling added 0.22 expected hits and $0.92. The 95% block bootstrap interval for added hits ran from -0.84 to +1.31. The data leave either rule in contention.",
    h=70,
)
sub(574, "How to read the replay")
par(
    588,
    "Order tasks by creation date. In each block of 25, observe the first four and choose one of the remaining 21. A cluster requires at least two misses in the prior four. Average all 110 ordered pairs. Resample whole paired blocks 10,000 times.",
    maxh=50,
)
par(
    648,
    "This is a synthetic ordering with shared projects and one observation per model. It measures opportunities. No worker changed during replay.",
    color=dim,
    size=9.6,
    leading=13.9,
    maxh=31,
)
end(
    "Sources  /  "
    + link("archive", "Published outcomes and prices")
    + " and "
    + link("dates", "task creation times")
    + ". See replay.py and economics.py for the exact fallback rules, block sizes 10, 25 and 50 and comparisons with equal information."
)

page_start(
    5,
    "Decision to investigate",
    "The alert fires too often",
    "The draft triggers when the last four runs average below 85% passing. With two checks per run, that takes just two failures in eight. Overlapping windows give a stable worker many chances to trigger.",
)
lab(M, 180, "Calculated chance of at least one alert")


def rate(v):
    return f"{v * 100:.1f}%"


def ar(label, rho, key):
    r = ALERT[rho][key]
    return [label, rate(r["draft"]), rate(r["blocks"])]


table(
    194,
    [268, 124, 124],
    ["Assumed conditions", "Rolling rule", "Block rule"],
    [
        ar("Stable at 5% failure, 100 runs", "0.0", "stable_100"),
        ar("Same, within-run correlation 0.5", "0.5", "stable_100"),
        ar("25% failure for 10 runs", "0.0", "persistent_10"),
        ar("25% failure for 20 runs", "0.0", "persistent_20"),
    ],
    rh=33,
    align=["left", "right", "right"],
    em=(0,),
)
par(
    366,
    "The block rule sounds if at least five of 20 checks fail in one non-overlapping block. It cuts false alarms but responds more slowly. Both calculations assume independent runs. Neither is a recommended production threshold.",
    size=10,
    leading=14.7,
    maxh=46,
)
sub(447, "What would pay for an investigation?")
par(
    461,
    "Estimate the value of future wins, subtract the harm from regressions and the added cost per case, then account for the chance that the search yields a useful release. Compare this with the entire one-time search and verification bill.",
    maxh=49,
)
box(M, 526, F, 80, mint)
lab(M + 13, 546, "Hypothetical example  /  break-even at 600 eligible cases")
text(
    M + 13,
    569,
    "0.5 × (0.10 × $4  -  0.02 × $8  -  $0.04) = $0.10 per case",
    10.25,
    "MonoB",
    ink,
    limit=F - 26,
)
text(
    M + 13,
    591,
    "$60 search cost  /  $0.10 expected saving  =  600 cases",
    10.25,
    "Mono",
    ink,
    limit=F - 26,
)
par(
    621,
    "Here the chance of a usable release is 50%. If released, 10% of cases gain $4, 2% lose $8 and each case costs four cents extra. Doubling the harm to $16 moves break-even to 3,000 cases. Prohibited actions remain outside this calculation.",
    maxh=56,
)
end(
    "Method  /  alarms.py sums the probability of each surviving error history up to the first alert. It excludes other triggers. Cost framing draws on "
    + link("regol", "Regol et al., ICML 2025")
    + " and "
    + link("rccda", "Piaseczny et al., NeurIPS 2025")
    + ". The example is a proposal."
)

page_start(
    6,
    "Research synthesis",
    "Which claims survive scrutiny?",
    "Evidence for stable periods, group interaction and agent improvement answers different questions. None sets the right schedule for this workload. The strongest prior work narrows the experiment.",
)


def evidence(y, tag, head, body):
    lab(M, y, tag)
    text(M, y + 22, head, 15.3, "SerifB", ink, limit=F)
    par(y + 31, body, size=10.0, leading=14.35, color=lead, maxh=60)
    line(M, y + 95, R, y + 95, faint)


evidence(
    174,
    "Biology and observed frontiers",
    "A flat score can hide change",
    link("hunt", "Hunt")
    + " found directional change best fit only 5% of fossil sequences in a three-model comparison. "
    + link("voje", "Voje")
    + " showed that stasis can hide considerable movement. "
    + link("univ", "Yin & Wang")
    + " studied frontier records across nine domains. Observations about record jumps cannot identify an optimal update policy.",
)
evidence(
    282,
    "Human teams",
    "Preserve independence long enough to see differences",
    link("breaks", "Bernstein, Shore & Lazer")
    + " randomized human trios. Intermittent contact kept the discovery advantage of isolation and the high average performance of constant contact. "
    + link("teams", "Burgess et al.")
    + " motivate a common problem, specific commitments and simultaneous reporting. Test these mechanisms with agents.",
)
evidence(
    390,
    "Agent search",
    "The supplied greedy baseline is misidentified",
    "In "
    + link("dgm", "Darwin Gödel Machine, Table 1")
    + ", full search scored 50.0%, greedy best-parent search 39.7% and latest functional agent 23.0%. The 200-task evaluation reused 60 screening tasks. "
    + link("wang", "Wang et al., Table 3")
    + " report a 63.2% mean both before and after evolution on disjoint Terminal-Bench tasks.",
)
evidence(
    498,
    "Direct transfer evidence  /  preprints",
    "Teaching can help one recipient and hurt another",
    link("student", "Liu & Wu")
    + " report 86.46% for recipient-aware teaching, 81.04% for generic teaching and 75.00% for no skill on five generated suites. Arithmetic favored generic teaching. "
    + link("skills", "Huang et al.")
    + " report negative effects in 25% of extractor-recipient entries. Approve a rule only where it earns its place.",
)
par(
    620,
    "<b>What is worth testing here?</b> Use a pretest to identify workers that can already perform the missing action. Compare a peer’s practice example with a worked solution in both groups. A prompt to use an existing skill might be all some recipients need.",
    maxh=57,
)
end(
    "Reading note  /  The linked articles include peer-reviewed research and recent preprints. These figures come from distinct experiments. Each comparison is local to its own tasks, models and evaluation. See page 13 for competing evidence."
)

page_start(
    7,
    "Bounded learning exercise",
    "The teacher leaves the room",
    "I built the AnTT proof checker and gave a tiny learner two allowed actions. It could preserve the direction of an equality or reverse it. Four checked examples narrowed the possible rules.",
)
lab(M, 173, "How many rules still fit?")
for i, (v, title) in enumerate(
    zip(LAB["compatible_rules"], ["Start", "1 case", "2 cases", "3 cases", "4 cases"], strict=True)
):
    x = M + i * 106
    box(x, 188, 92, 64, mint if i == 4 else faint)
    text(x + 46, 220, v, 25, "SerifB", teal if i == 4 else ink, "center")
    text(x + 46, 240, title, 9.0, "MonoB", dim, "center")
    if i < 4:
        line(x + 92, 220, x + 106, 220, teal, 1.3)
par(
    270,
    "Given x = y, the goal f(x) = f(y) keeps the same direction. The goal f(y) = f(x) reverses it. Both source and target have two possible orders, so four binary choices describe a rule. The learner locked its rule before reading the follow-up results.",
    maxh=49,
)
lab(M, 343, "Twelve related goals  /  one to three nested functions")


def scores(name, action, proposals):
    return [name, proposals, str(LAB["passes"][action]) + " / 12"]


table(
    357,
    [256, 139, 121],
    ["Strategy", "Teaching proposals", "Follow-up passes"],
    [
        scores("Always preserve", "local", 0),
        scores("Always reverse", "copy", 0),
        scores("Pair, then recipient alone", "learned", 8),
        scores("Solo retry, then use the rule", "self_retry_then_freeze", 6),
        scores("Built-in tactic cc", "static", 0),
    ],
    rh=31,
    align=["left", "right", "right"],
    em=(4,),
)
note(
    559,
    "<b>Keep the built-in tactic for this family.</b> The pair and the solo learner derived the same rule. Both beat blind copying. Neither beat the existing tool on success, and the tool needed no teaching.",
    h=68,
)
par(
    644,
    "The grammar, actions and goal families were hand-built. All twelve reuse the four taught feature combinations. These checks demonstrate the mechanism and its limits. No language model learned the rule.",
    size=9.7,
    leading=13.5,
    color=dim,
    maxh=41,
)
end(
    "Local exercise  /  lesson_lab.py uses 48 distinct "
    + link("antt", "AnTT")
    + " checks, including rejected terms. Proposals count logical training attempts, excluding verification and build cost. Counts replay the same verdicts across strategies."
)

page_start(
    8,
    "Scheduling exercise",
    "When review slots expire",
    "A triggered burst appeared to beat a scheduled review. The difference disappeared when the scheduled reviewer could carry its unused allowance forward. The four proof cases make the confound visible.",
)
lab(M, 177, "One order  /  extra attempts after each original outcome")
schedule = read("shadow_trial")


def trow(name, key):
    q = schedule[key]["timelines"]["PPFF"]
    return [name, *q["proposals"], str(q["followup"]) + " / 12"]


table(
    191,
    [183, 59, 59, 59, 59, 97],
    ["Review policy", "Pass", "Pass", "Fail", "Fail", "Follow-up"],
    [
        trow("Immediately after a miss", "immediate"),
        trow("Burst after two misses", "two_misses"),
        trow("Periodic, slot expires", "periodic_expiring"),
        trow("Periodic, slot carries over", "periodic_banked"),
    ],
    rh=34,
    align=["left", "right", "right", "right", "right", "right"],
    em=(3,),
    fs=9.9,
)
par(
    370,
    "The worker uses its original rule on all four cases. Periodic review gets one extra attempt after the second case and another after the fourth. When the first two cases pass, there is nothing to revisit at the first review.",
    maxh=49,
)
par(
    430,
    "With only one retry left, the learner cannot resolve the two failures. Two candidate rules still fit. It keeps its original behavior. Carrying the unused slot forward lets the learner check both misses at the end.",
    maxh=50,
)
note(
    494,
    "<b>Across all 24 orders</b>, immediate and triggered review both identified one rule in 24. Periodic review did so in 20 with expiring allowances and 24 with rollover. All three methods tied under the flexible budget.",
    h=69,
)
sub(600, "Successes can tell a teacher where to stop")
par(
    613,
    "Retaining only failures left four possible rules in every order. The two successful cases specified when to leave the worker alone. That result follows from this table’s four independent choices. In a real job, test whether retaining protected cases actually prevents losses.",
    size=10.2,
    leading=14.75,
    maxh=63,
)
end(
    "Mechanism test  /  shadow_trial.py reorders the same four examples. There are six pass/fail patterns and four orders of each. They are dependent permutations. No policy is released and no comparison here estimates a live learning rate."
)

page_start(
    9,
    "Verifier and harness",
    "Both checkers accepted a wrong goal",
    "I changed the target from reversing an equality to preserving it. The theorem name stayed the same. AnTT and its second checker accepted the easier theorem. Both answers were valid proofs of their respective statements.",
)
lab(M, 180, "Observed results  /  local AnTT build")
table(
    196,
    [183, 84, 87, 162],
    ["Trial", "First exit", "Core exit", "Release implication"],
    [
        ["Cache disabled", 0, 1, "No target object to check"],
        ["Fresh cache, original", 0, 0, "Statement matches"],
        ["Fresh cache, other proof", 0, 0, "Statement matches"],
        ["Fresh cache, easier goal", 0, 0, "Reject changed statement"],
    ],
    rh=35,
    align=["left", "right", "right", "left"],
    em=(3,),
    fs=9.6,
)
par(
    378,
    "The evaluator must own the target, imports and trusted dependencies. Accept a restricted proof body. Compare the statement and dependency fingerprints with a reviewed reference. These stayed fixed for another valid proof and changed for the easier statement.",
    size=10.25,
    leading=14.8,
    maxh=60,
)
box(M, 445, F, 84, ink)
lab(M + 13, 465, "Illustrative commands inside the trusted fixture", mint)
for i, s in enumerate(
    [
        'export ANTT_CACHE_DIR="$(mktemp -d)"',
        'antt check src && antt-core --show trial.reverse "$ANTT_CACHE_DIR" &&',
        'antt-core --hashes --show trial.reverse "$ANTT_CACHE_DIR"',
    ]
):
    text(M + 13, 484 + 16 * i, s, 9.4, "Mono", white, limit=F - 26)
par(
    540,
    "A normal directory check wrote four objects to a new cache. The cache-disabled run wrote zero. Diagnostic mode accepted holes with exit 0. Require a clean report, complete proofs and a trusted statement. Check each process separately and stop on error.",
    size=9.9,
    leading=14.15,
    maxh=46,
)
sub(615, "The a0lite process also needs an external judge")
par(
    628,
    "With the real CLI and a scripted local provider, a permitted text turn and a forbidden tool attempt both exited 0. The event stream distinguished them. Reject errors and incomplete turns, deny proposal tools and impose an external time limit. Use operating-system isolation in addition to isolated settings.",
    size=10.15,
    leading=14.4,
    maxh=60,
)
end(
    "Primary sources  /  "
    + link("antt", "AnTT 3237c14")
    + " is an unmaintained research preview. Its "
    + link("check", "second check")
    + " shares assumptions with the first. "
    + link("pipe", "a0lite pipe 9e1744d")
    + " emits JSON lines. The "
    + link("llm", "provider loop")
    + " can retry indefinitely. Local scripts are included."
)

page_start(
    10,
    "System design",
    "One live worker, separate experiments",
    "Deploy a fixed release. Give each attempt a fresh session and a narrow task. Keep the evaluator, permissions, budget meter and release authority outside every component allowed to learn.",
)


def node(x, y, w, title, bg=mint, fg=ink):
    box(x, y, w, 43, bg)
    text(x + w / 2, y + 26, title, 10.15, "Bold", fg, "center", limit=w - 10)


def arrow(x1, x2, y):
    line(x1, y, x2, y, teal, 1.1)
    s = 1 if x2 > x1 else -1
    line(x2 - s * 5, y - 4, x2, y, teal, 1.1)
    line(x2 - s * 5, y + 4, x2, y, teal, 1.1)


def down(x, y1, y2):
    line(x, y1, x, y2, teal, 1.1)
    line(x - 4, y2 - 5, x, y2, teal, 1.1)
    line(x + 4, y2 - 5, x, y2, teal, 1.1)


lab(M, 178, "Serving  /  release stays fixed")
for x, title in [(48, "Pin release R"), (233, "a0lite worker"), (418, "External evaluator")]:
    node(x, 192, 146, title, ink, white)
arrow(194, 233, 213.5)
arrow(379, 418, 213.5)
down(491, 235, 286)
lab(M, 272, "Investigation  /  no effect on live answers")
for x, title in [
    (418, "Redacted outcomes"),
    (233, "Solo and peer trials"),
    (48, "Freeze one rule"),
]:
    node(x, 286, 146, title)
arrow(418, 379, 307.5)
arrow(233, 194, 307.5)
down(121, 329, 380)
lab(235, 366, "Release  /  separate authority")
for x, title in [(48, "Sealed comparison"), (233, "Limited rollout"), (418, "Admit or restore")]:
    node(x, 380, 146, title, sand)
arrow(194, 233, 401.5)
arrow(379, 418, 401.5)
item(
    457,
    "01",
    "A worker can propose only a small, typed change",
    "Permit a decision rule, scoped instruction or reference to an approved helper. Store the parent, recipients, exclusions, required versions, evidence, expiry and cost limit. Treat peer text as untrusted input.",
    h=75,
)
item(
    535,
    "02",
    "The experiment has a budget and an end",
    "Reserve the worst-case cost. Deduplicate repeated incidents. Preserve independent attempts and any independently verified exceptions. Keep credentials, hidden tests and release controls out of reach.",
    h=75,
)
item(
    612,
    "03",
    "The release can be unwound",
    "Start with a read-only shadow run. Require an authorized release owner. Admit limited traffic only if the parent is still current. On a breach, stop assignments, restore the old release and index, and invalidate derived caches.",
    h=80,
)
end(
    "Proposed deployment boundary  /  "
    + link("a0", "a0lite")
    + " is the only agent harness. A separate trusted dispatcher and isolated execution environment still need implementation and threat review. No live release path was created."
)

page_start(
    11,
    "Pilot design",
    "What did the peer contribute?",
    "Choose one recurring job with a credible external outcome. Split the workload by time and source family before extracting lessons. Keep related variants together. Expose only training and development cases during search.",
)
lab(M, 180, "First experiment  /  same recipient, feedback and total budget")
table(
    195,
    [155, 189, 172],
    ["Condition", "What changes", "What it tests"],
    [
        [
            "Static solo",
            "Use the strongest existing tool and a fixed worker.",
            "How much the task already gives us.",
        ],
        [
            "Solo learning",
            "Retry and keep a local rule derived from own failures.",
            "The value of self-repair and extra computation.",
        ],
        [
            "Peer challenge only",
            "Add one verified counterexample. Withhold the peer’s procedure.",
            "Whether a peer selects better practice cases.",
        ],
        [
            "Scoped lesson",
            "Add a bounded procedure and a nearby exception.",
            "Whether sending a method beats the challenge alone.",
        ],
        [
            "Lesson removed",
            "Disable only the new artifact during paired follow-up.",
            "Whether the added content is doing the work.",
        ],
        [
            "Live collaboration",
            "Let two workers help at test time. Charge both.",
            "How much depends on continued assistance.",
        ],
    ],
    rh=[46, 48, 52, 49, 48, 47],
    fs=9.6,
    em=(2,),
)
sub(544, "Make the comparison hard to win")
par(
    558,
    "Select the strongest solo alternative on development. For each arm, isolate histories, indexes and random seeds. Pair fresh tasks across arms, repeat independently trained streams and preserve failed attempts in the cost ledger.",
    maxh=50,
)
par(
    619,
    "Freeze the entire candidate before the exam. Withhold exam feedback. Test future cases, familiar tasks, protected lookalikes and new families separately. If a result changes a decision about the next candidate, retire that exam.",
    maxh=56,
)
end(
    "Method  /  "
    + link("hold", "Dwork et al., NeurIPS 2015")
    + " on adaptive reuse. "
    + link("evo", "Gao et al., Findings of EMNLP 2026")
    + " on ability transfer. "
    + link("serve", "ServeLearnBench, preprint")
    + " on serving windows. Limit a small pilot to static, solo and one peer condition."
)

page_start(
    12,
    "Release criteria",
    "A small pilot can find a bad design",
    "For a binary outcome, count challenger-only wins and parent-only losses. Divide the difference by all paired tasks, including ties. Report the costs of training and serving, delays and damage by protected group.",
)
lab(M, 174, "Illustrative power  /  10% wins, 5% losses, 85% ties")
table(
    188,
    [156, 160, 200],
    ["Independent pairs", "Detection power", "Upper harm rate if zero seen"],
    [
        [str(n), rate(POWER[str(n)]["power"]), f"{POWER[str(n)]['upper_zero_harm'] * 100:.2f}%"]
        for n in (30, 100, 250, 500)
    ],
    rh=31,
    align=["left", "right", "right"],
    em=(0,),
)
par(
    351,
    "Thirty cases would detect this five-point gain only about 2% of the time under the stated model. With zero observed harms, they still allow an underlying harm rate near 9.5%. Repeated tasks and shared lessons can reduce the effective sample further.",
    size=10.05,
    leading=14.2,
    maxh=45,
)
sub(431, "Set the decision before the exam")
item(
    455,
    "01",
    "Release only if the result is useful and affordable",
    "Require the lower confidence bound to exceed a predefined worthwhile gain, positive value after all costs, protected groups within their loss limits and no prohibited action. Continue with a monitored trial.",
    h=73,
)
item(
    529,
    "02",
    "Reject a dominated or unsafe change",
    "Stop on compromised evaluation, a prohibited action or a cheaper tool that matches performance. Repair infrastructure faults before attributing a failure to the worker.",
    h=71,
)
item(
    591,
    "03",
    "Defer when uncertainty is still too large",
    "Keep the parent and collect an independent wave. Use whole streams or task families as the resampling unit. Guard against repeated looks and candidate selection.",
    h=71,
)
par(
    655,
    "<b>Next test only if teaching pays.</b> Compare continuous, periodic, random and triggered searches at matched spend. Hold rollout timing fixed. Then vary rollout timing separately.",
    size=9.9,
    leading=14.3,
    color=teal,
    maxh=31,
)
end(
    "Planning calculation  /  planning.py uses a one-sided exact paired sign test at 0.025 against zero gain. Harm rates use a separate one-sided 95% bound with zero observed events. Recalculate these scenarios for the intended job."
)

page_start(
    13,
    "Evidence map",
    "The strongest reasons to be skeptical",
    "The studies below point to rival explanations for an apparent breakthrough. Each link opens the primary source. The companion evidence ledger includes the source methods, limitations and full local calculations.",
)


def refrow(y, title, s):
    text(M, y, title, 11.0, "Bold", ink, limit=F)
    par(y + 8, s, size=9.95, leading=14.4, color=lead, maxh=45)
    line(M, y + 63, R, y + 63, faint)


refrow(
    177,
    "The pattern could be an artifact of the metric.",
    link("bio", "Gould & Eldredge")
    + " describe biological change. "
    + link("gersick", "Gersick")
    + " studied human project deadlines. "
    + link("baciak", "Baciak et al.")
    + " model institutional selection. None compares release policies on a fixed task stream.",
)
refrow(
    252,
    "A better score could reflect search effort or test reuse.",
    link("delta", "Ding et al.")
    + " analyze overfitting and extra inference cost. "
    + link("he", "He")
    + " tests whether modifications repaired the particular failures that prompted them. Both are preprints. "
    + link("gepa", "GEPA, ICLR 2026")
    + " offers a narrower prompt-search alternative.",
)
refrow(
    327,
    "The value of a peer depends on who is receiving the lesson.",
    link("kim", "Kim et al., Nature Machine Intelligence")
    + " link coordination benefit to baseline ability. "
    + link("sage", "SAGE")
    + " and "
    + link("social", "Jha et al.")
    + " use different budgets for social learning. Count inspection, copying, selection, solving and evaluation.",
)
refrow(
    402,
    "Another attempt by the same worker could be enough.",
    link("contra", "ContraMem, Table 3")
    + " reports 77.5% with three models vs 70.0% with three same-model attempts on three abilities. "
    + link("trace", "Trace2Skill, Table 1")
    + " finds that the value of successful and failed examples varies with the starting skill. Both studies deliver processed lessons.",
)
refrow(
    477,
    "A plausible rule can work on practice cases and fail elsewhere.",
    link("fgse", "Tang et al.")
    + " test temporary lessons on transfer, exceptions and old tasks. "
    + link("masks", "MASkills")
    + " examines validation and rollback. "
    + link("guard", "So et al.")
    + " show how layered protections can erode despite passing evaluations.",
)
refrow(
    552,
    "The update rate might be specific to the environment.",
    link("janus", "Janus")
    + " reports update rates of 12% and 72.4% for the same memory approach on different tasks. "
    + link("aar", "Keiser & Arthur")
    + " study debriefing in humans. These sources motivate comparisons without prescribing thresholds.",
)
note(
    634,
    "<b>The missing evidence is local.</b> Identify one recurring job, a verifiable win on a fresh case and the kind of regression that must prevent release.",
    h=54,
)
end(
    "Review scope  /  Targeted reading of primary studies, conference papers, preprints and source code through 21 December 2026. No pooled effect estimate. The archive and controlled tests are exploratory. Cover and section links are clickable."
)
c.save()
