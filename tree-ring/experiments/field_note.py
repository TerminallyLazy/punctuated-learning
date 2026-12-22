"""Build the field note from the checked results, using local, embedded fonts."""

import json
import math
import os
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

BASE = Path(__file__).resolve().parents[1]
FONT = Path("/usr/share/fonts/truetype")
for name, file in {
    "regular": "open-sans/OpenSans-Regular.ttf",
    "strong": "open-sans/OpenSans-Semibold.ttf",
    "bold": "open-sans/OpenSans-Bold.ttf",
    "serif": "liberation/LiberationSerif-Regular.ttf",
    "slant": "liberation/LiberationSerif-Italic.ttf",
    "mono": "liberation/LiberationMono-Regular.ttf",
    "label": "liberation/LiberationMono-Bold.ttf",
}.items():
    pdfmetrics.registerFont(TTFont(name, str(FONT / file)))


def load(name):
    return json.loads((BASE / "results" / f"{name}.json").read_text())


W, H = 612, 792
L, R = 45, 567
M = R - L
forest = "#144A42"
ink = "#132E2A"
sub = "#445D56"
teal = "#1B7260"
fog = "#E2EEE6"
rust = "#963E24"
peach = "#F5E5D9"
orange = "#F5B679"
paper = "#FCFBF6"
white = "#FFFFFF"
line = "#CDD9D0"
light = "#DAEBDE"
sections = [
    "The decision",
    "Two clocks",
    "Write policy",
    "Storage",
    "Retrieval",
    "Compression",
    "Withdrawal",
    "Teaching",
    "Pilot",
]
links = {
    "cls": "https://pubmed.ncbi.nlm.nih.gov/27315762/",
    "temporal": "https://arxiv.org/abs/2501.13956",
    "segments": "https://pubmed.ncbi.nlm.nih.gov/28383955/",
    "source": "https://pubmed.ncbi.nlm.nih.gov/9415926/",
    "timem": "https://aclanthology.org/2026.findings-acl.1091/",
    "lme": "https://proceedings.iclr.cc/paper_files/paper/2025/file/d813d324dbf0598bbdc9c8e79740ed01-Paper-Conference.pdf",
    "corpus": "https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/tree/98d7416c24c778c2fee6e6f3006e7a073259d48f",
    "tree": "https://github.com/TerminallyLazy/Tree-Ring-Memory/tree/ce54b040748427509064b8a03e4b2533999cfe6d",
    "host": "https://github.com/agent0ai/a0lite/tree/aa2de23cd864334f21992e3c3800eb288ee7d34a",
    "compact": "https://github.com/agent0ai/a0lite/blob/aa2de23cd864334f21992e3c3800eb288ee7d34a/a0lite/extensions/compact.py",
    "middle": "https://aclanthology.org/2024.tacl-1.9/",
    "forget": "https://aclanthology.org/2026.findings-acl.1337/",
    "team": "https://aclanthology.org/2026.emnlp-main.1194/",
    "rrf": "https://dl.acm.org/doi/10.1145/1571941.1572114",
    "prune": "https://arxiv.org/abs/2601.00821v3",
    "ico": "https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/a-guide-to-the-data-protection-principles/storage-limitation/",
    "persist": "https://raw.githubusercontent.com/mlresearch/v306/main/assets/pulipaka26a/pulipaka26a.pdf",
}


def width(t, f, s):
    return pdfmetrics.stringWidth(str(t), f, s)


def word(x, y, t, f="regular", s=11, col=ink, align="left", bound=0):
    t = str(t)
    length = width(t, f, s)
    x -= length * (1 if align == "right" else 0.5 if align == "center" else 0)
    assert x >= 15 and x + length <= W - 15 and 0 < y < H - 10, (n, x, y, length, t)
    if bound:
        assert length <= bound, (n, t, length, bound)
    c.setFont(f, s)
    c.setFillColor(HexColor(col))
    c.drawString(x, H - y, t)
    return x + length


def rect(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - h, w, h, stroke=0, fill=1)


def rule(x, y, x1, y1, color=line, weight=0.65):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    c.line(x, H - y, x1, H - y1)


def dot(x, y, r, color):
    c.setFillColor(HexColor(color))
    c.circle(x, H - y, r, fill=1, stroke=0)


def paragraph(x, y, t, w=M, s=11.3, lead=16.6, f="regular", col=ink, limit=6):
    buf = ""
    lines = []
    for u in t.split():
        a = (buf + " " + u).strip()
        if width(a, f, s) > w and buf:
            lines.append(buf)
            buf = u
        else:
            buf = a
    if buf:
        lines.append(buf)
    assert len(lines) <= limit, (n, len(lines), limit, t)
    for row in lines:
        word(x, y, row, f, s, col, bound=w + 0.1)
        y += lead
    return y


def tag(x, y, t, col=forest):
    word(x, y, t.upper(), "label", 9.3, col)


def title(t, subline):
    word(L, 99, t, "serif", 35, ink, bound=M)
    paragraph(L, 128, subline, s=12.1, lead=17.5, col=sub, limit=3)


def smaller(y, title, body, high=0):
    word(L, y, title, "strong", 13.2, forest, bound=M)
    bottom = paragraph(L, y + 21, body, s=11.1, lead=16.4, limit=5)
    if high:
        assert bottom < high + 15, (n, bottom, high, title)


def banner(y, label, text, height=83):
    rect(L, y, M, height, fog)
    rect(L, y, 3, height, teal)
    tag(L + 16, y + 20, label)
    bottom = paragraph(L + 16, y + 41, text, M - 32, s=10.8, lead=15.3, col=ink, limit=4)
    assert bottom - 12 < y + height - 4, (n, bottom, y + height)


def hyperlink(x, y, title, ref, col=forest, f="strong", s=8.8):
    end = word(x, y, title, f, s, col)
    rule(x, y + 2, end, y + 2, col, 0.45)
    area = (x, H - y - 3, end, H - y + s + 1)
    if isinstance(ref, int):
        c.linkRect("", f"p{ref}", area, relative=0, thickness=0)
    else:
        c.linkURL(links[ref], area, relative=0, thickness=0)
    return end


def start(page):
    global n
    n = page
    rect(0, 0, W, H, paper)
    c.bookmarkPage(f"p{n}")
    c.addOutlineEntry(sections[n - 1], f"p{n}", level=0)
    if n > 1:
        tag(L, 38, "Tree Ring Memory   /   Research note")
        word(R, 38, f"{n:02d}   /   {sections[n - 1].upper()}", "label", 9.3, forest, "right")
        rule(L, 52, R, 52)


def finish(sources):
    x = L
    for text, k in sources:
        x = hyperlink(x, 728, text, k) + 18
    assert x - 18 <= R + 1, (n, x, sources)
    rule(L, 741, R, 741)
    word(L, 760, "LOCAL EXPERIMENT   /   21 DEC 2026", "mono", 8.4, sub)
    if n > 1:
        hyperlink(289, 760, "Index", 1, col=sub, s=8.6)
    word(R, 760, f"{n:02d}  /  {len(sections):02d}", "label", 9, forest, "right")
    c.showPage()


def grid(y, widths, headers, rows, *, row_h=28, accent=(), left=(0,), size=10.5):
    assert sum(widths) == M
    rect(L, y, M, 25, ink)
    for j, row in enumerate([headers, *rows]):
        x = L
        y0 = y if j == 0 else y + 25 + (j - 1) * row_h
        if j:
            if j - 1 in accent:
                rect(x, y0, M, row_h, fog)
            elif j % 2 == 1:
                rect(x, y0, M, row_h, "#F3F4EF")
            rule(x, y0 + row_h, R, y0 + row_h)
        for i, (t, w) in enumerate(zip(row, widths, strict=True)):
            font = "strong" if (j == 0 or i == 0 or j - 1 in accent) else "regular"
            word(
                x + 9 if i in left else x + w - 9,
                y0 + (16.6 if not j else row_h / 2 + 3.7),
                t,
                font,
                9.2 if j == 0 else size,
                white if not j else ink,
                "left" if i in left else "right",
                w - 16,
            )
            x += w
    return y + 25 + len(rows) * row_h


def ring(x, y, rad):
    for i in range(1, 14):
        r = rad * i / 13
        p = c.beginPath()
        for j in range(181):
            a = math.tau * j / 180
            noise = (
                1
                + 0.043 * math.sin(3 * a + 0.12 * i)
                + 0.024 * math.sin(6 * a + 0.17 * i)
                + 0.009 * math.sin(15 * a + 0.22 * i)
            )
            point = (x + r * math.cos(a) * noise, H - y + 0.92 * r * math.sin(a) * noise)
            (p.moveTo if j == 0 else p.lineTo)(*point)
        p.close()
        c.setLineWidth(1.25 if i in (4, 9, 13) else 0.6)
        c.setStrokeColor(HexColor(orange if i == 9 else "#83B8A8"))
        c.drawPath(p, stroke=1, fill=0)
    rule(x, y, x + rad * 0.7, y - rad * 0.8, orange, 1.1)
    dot(x, y, 3.7, orange)
    dot(x + rad * 0.46, y - rad * 0.526, 4.4, orange)


def cover():
    start(1)
    rect(0, 0, W, 330, ink)
    tag(L, 42, "Tree Ring Memory    /    Field note 02", light)
    word(R, 42, "21 DEC 2026", "label", 9.5, light, "right")
    rule(L, 57, R, 57, "#528076")
    ring(478, 172, 90)
    word(L, 124, "A memory can", "serif", 42, paper)
    word(L, 174, "outlive permission.", "serif", 42, paper, bound=337)
    paragraph(
        L,
        217,
        "What should an agent remember, for how long, and when should it refuse to use what it knows?",
        312,
        13.6,
        19.7,
        "regular",
        light,
        3,
    )
    tag(L, 304, "Longitudinal recall    /    Context compression    /    Team learning", orange)
    word(L, 374, "An old chat kept a copy.", "serif", 29, ink)
    paragraph(
        L,
        399,
        "Tree Ring stopped returning a withdrawn project fact. A resumed a0lite chat still sent an old copy to the scripted provider. Even a newly written summary could repeat it. The host has to check permission before resuming or summarizing.",
        M,
        11.5,
        17,
        limit=4,
    )
    rule(L, 462, R, 462)
    word(L, 491, "What I would build", "strong", 14.1, forest)
    paragraph(
        L,
        513,
        "Keep existing rings for organization. Date changing claims explicitly. Use semantic search to find candidates, then verify the exact source and its permitted use. Fix a false fact immediately. Test a shared rule on unfamiliar work before releasing it.",
        M,
        11.35,
        16.8,
        limit=4,
    )
    rect(L, 585, M, 96, fog)
    tag(L + 16, 606, "Inside this note")
    for i, t in enumerate(
        [
            "Resolve two dates",
            "Decide what stays",
            "Allocate storage",
            "Find the right source",
            "Test a shorter display",
            "Withdraw old copies",
            "Test a peer lesson",
            "Run a pilot",
        ]
    ):
        x = L + 16 + (i % 3) * 169
        y = 628 + (i // 3) * 18
        word(x, y, f"{i + 2:02d}", "mono", 9, teal)
        hyperlink(x + 19, y, t, i + 2, s=9.6)
    word(
        L,
        705,
        "Local branch and synthetic host trials. No production deployment or independent review.",
        "regular",
        9.1,
        sub,
        bound=M,
    )
    finish([("Tree Ring base", "tree"), ("A0 Lite host", "host"), ("Public data", "corpus")])


def dates():
    start(2)
    title(
        "Which schedule applied?",
        "A change took effect on February 1. The agent learned about it on February 3. Both dates matter when someone asks about February 2.",
    )
    rect(L, 178, M, 195, "#EFF3EB")
    tag(L + 14, 201, "Atlas digest   /   January to April 2025")

    def x(d):
        return 151 + 4.23 * d

    for d, name in [(0, "Jan 1"), (31, "Feb 1"), (59, "Mar 1"), (90, "Apr 1")]:
        rule(x(d), 231, x(d), 333, "#B6C5B8", 0.8)
        word(x(d), 349, name, "mono", 9, sub, "center")
    for i, (label, a, b, date) in enumerate(
        [
            ("Monday", 0, 31, 1),
            ("Tuesday", 31, 59, 33),
            ("Wednesday", 59, 90, 60),
            ("Thursday", 68, 78, 70),
        ]
    ):
        y = 244 + 26 * i
        word(L + 15, y + 3, label, "strong", 10, ink)
        rule(x(0), y, x(90), y, "#CCDACF")
        rect(x(a), y - 5, x(b) - x(a), 10, rust if i == 3 else teal)
        dot(x(date), y, 4.2, paper)
        dot(x(date), y, 2.1, ink)
    for start_y, end_y in [(222, 261), (279, 333)]:
        rule(x(32), start_y, x(32), end_y, rust, 1.2)
    word(x(32), 218, "Feb 2", "label", 9.2, rust, "center")
    paragraph(
        L,
        390,
        "A bar spans the effective period. A dot marks arrival. The Thursday report overlaps the Wednesday schedule. The diagram is an operator view of fictional records.",
        M,
        9.45,
        13.5,
        col=sub,
        limit=2,
    )
    grid(
        433,
        [112, 118, 292],
        ["Ask about", "Known through", "Controller result"],
        [
            ["February 2", "February 2", "No evidence. January ended before the target date."],
            ["February 2", "February 3", "Tuesday. The new report is available."],
            ["March 15", "March 16", "Conflict. Two records apply at the same time."],
            ["February 2", "After withdrawal", "Withhold. A past cutoff cannot restore consent."],
        ],
        left=(0, 1, 2),
        accent=(1,),
        size=10.0,
        row_h=29,
    )
    banner(
        600,
        "One comparison, one snapshot",
        "With a March 8 cutoff, February 2 and March 5 resolve to Tuesday and Wednesday. The command returns both sources under one budget or withholds the pair. The two dates alone cannot establish what happened in between or why.",
        94,
    )
    finish(
        [
            ("Temporal graphs / Zep, preprint", "temporal"),
            ("Forgetting evaluation / ACL 2026", "forget"),
            ("Local results / p. 9", 9),
        ]
    )


def writes():
    start(3)
    title(
        "What deserves to stay?",
        "Start with a future decision and the smallest source that could change it. A model guess can be useful during a task without becoming a permanent fact.",
    )
    tag(L, 184, "Illustrative defaults for a low-risk pilot")
    labels = [
        (
            "Secret or prohibited use",
            "Keep out of durable memory, indexes and logs. Use an approved secret manager when the task requires one.",
        ),
        (
            "Working notes",
            "Keep in task memory. Drop at completion. A deliberate temporary handoff can last up to seven days, ending earlier when its purpose ends.",
        ),
        (
            "Personal preference",
            "Save only by explicit choice in a user-controlled store. Review after 90 days or on correction. Never promote it to a project by default.",
        ),
        (
            "Changing project fact",
            "Use an exact project and property. In a pilot, review by the next expected change or within 30 days. Set an approved expiry of at most 90 days.",
        ),
        (
            "Failure and exception",
            "Keep a permitted, minimal case in restricted development storage. Review at the next evaluation or 30 days, whichever comes first.",
        ),
        (
            "Team procedure",
            "Keep an owner, scope, tests and release revision. Recheck on dependency change or within 90 days. Suspend after a critical regression.",
        ),
    ]
    for i, (label, desc) in enumerate(labels):
        y = 200 + i * 56
        rule(L, y, R, y)
        word(L, y + 19, label, "strong", 10.55, forest, bound=152)
        paragraph(207, y + 16, desc, 360, 10.05, 13.4, limit=3)
    rule(L, 536, R, 536)
    paragraph(
        L,
        554,
        "These times are proposed test settings. Owner instructions, consent, purpose and applicable obligations govern the actual lifetime. Repeated retrieval never renews it.",
        M,
        9.6,
        13.4,
        col=sub,
        limit=3,
    )
    banner(
        601,
        "Use the repository’s existing lifecycle",
        "Ordinary eligible notes move outward at seven days, then inward after four complete UTC weeks following the creation week. Source links survive. A dated observation has explicit deadlines. Age alone cannot decide truth or permission.",
        95,
    )
    finish(
        [
            ("Human learning systems / 2016", "cls"),
            ("Event boundaries / 2017", "segments"),
            ("Storage limitation / ICO", "ico"),
        ]
    )


def storage():
    start(4)
    title(
        "Age alone loses evidence.",
        "The cleaned LongMemEval-S benchmark includes constructed histories. Count a question only when every message marked as evidence remains intact.",
    )
    data = load("retention")
    tag(L, 181, "Blanket cutoff   /   470 answerable questions")
    word(L, 204, "Keep", "strong", 9.4, sub)
    word(403, 204, "Complete", "strong", 9.4, sub, "right")
    word(477, 204, "Text kept", "strong", 9.4, sub, "right")
    word(R, 204, "Updates", "strong", 9.4, sub, "right")
    for i, row in enumerate(data["all"]):
        y = 225 + 23 * i
        label = f"{row['days']} days" if row["days"] else "All history"
        if i == 0:
            label = "Same day"
        color = rust if i == 1 else teal
        word(L, y + 3, label, "strong", 10.1, ink)
        rect(114, y - 4.7, 211, 9, line)
        rect(114, y - 4.7, 211 * row["all_marked"] / 470, 9, color)
        word(403, y + 3, str(row["all_marked"]) + " / 470", "label", 9.7, color, "right")
        word(477, y + 3, f"{row['fraction_characters']:.1%}", "mono", 9.4, sub, "right")
        word(
            R,
            y + 3,
            str(data["by_type"]["knowledge-update"][i]["all_marked"]) + " / 72",
            "mono",
            9.4,
            sub,
            "right",
        )
    paragraph(
        L,
        366,
        "Bars show how often all marked messages survived. Text is measured in source characters. Updates are the 72 knowledge-change questions. A sufficient subset might still permit a correct answer.",
        M,
        9.45,
        13.4,
        col=sub,
        limit=3,
    )
    tag(L, 415, "Equal fast storage   /   32,768 pieces before the question")
    rows = load("storage")["sizes"]["32768"]
    names = [
        "Newest turn first",
        "Rotate through sessions",
        "Rotate through age groups",
        "User messages first",
        "Rotate ages, then user first",
    ]
    grid(
        431,
        [227, 94, 94, 107],
        ["Order", "Stored / 470", "Sent / 470", "Assistant / 56"],
        [
            [name, x["surviving"], x["read"], x["by_type"]["single-session-assistant"]["read"]]
            for name, x in zip(names, rows.values(), strict=True)
        ],
        row_h=24,
        accent=(2,),
    )
    paragraph(
        L,
        595,
        "Stored counts complete evidence in the cache. Sent counts complete evidence after a 2,048-piece hybrid search. The last column isolates assistant-focused questions.",
        M,
        9.45,
        13.3,
        col=sub,
        limit=3,
    )
    paragraph(
        L,
        645,
        "Age rotation barely changed the total. Prioritizing user messages looked strong in part because 832 of 886 marked messages came from users. It sent complete support for just 17 of 56 assistant questions. Protect decision-critical sources regardless of speaker.",
        M,
        11.05,
        16.5,
        limit=4,
    )
    finish(
        [
            ("LongMemEval / ICLR 2025", "lme"),
            ("Cleaned data snapshot", "corpus"),
            ("Temporal hierarchies / TiMem", "timem"),
        ]
    )


def search():
    start(5)
    title(
        "A session hit can hide a miss.",
        "A search can locate the right conversation and skip the one message that changes the decision. Score the source that reaches the reader.",
    )
    data = load("retrieval")["budgets"]["2048"]
    tag(L, 180, "Coverage   /   2,048 WordPieces   /   470 questions")
    dot(L + 4, 203, 3.5, teal)
    word(L + 14, 206, "All marked messages", "strong", 9.6, ink)
    rect(188, 199.5, 7, 7, rust)
    word(202, 206, "All listed sessions", "strong", 9.6, ink)
    word(494, 206, "Messages", "strong", 9.5, teal, "right")
    word(R, 206, "Sessions", "strong", 9.5, rust, "right")
    for i, (k, label) in enumerate(
        zip(
            data,
            [
                "Newest first",
                "BM25",
                "MiniLM",
                "Hybrid",
                "Short semantic key",
                "Short hybrid",
                "Diverse sessions",
            ],
            strict=True,
        )
    ):
        y = 231 + i * 25
        row = data[k]
        a, b = row["all_turns"], row["all_sessions"]
        if i == 3:
            rect(L - 5, y - 12, M + 10, 24, fog)
        word(L, y + 3.2, label, "strong", 10.05, ink)
        x = 173
        rule(x, y, 422, y, "#D4DBD4", 1.5)
        xa = x + (422 - x) * a / 470
        xb = x + (422 - x) * b / 470
        offset = 4.2 if abs(xb - xa) < 8 else 0
        rule(xa, y - offset, xb, y + offset, "#75877E", 1.5)
        rect(xb - 3.4, y + offset - 3.4, 6.8, 6.8, rust)
        dot(xa, y - offset, 3.9, teal)
        word(494, y + 3.3, a, "label", 10.5, teal, "right")
        word(R, y + 3.3, b, "label", 10.5, rust, "right")
    word(173, 403, "0", "mono", 8.7, sub, "center")
    word(422, 403, "470", "mono", 8.7, sub, "center")
    paragraph(
        L,
        427,
        "Both metrics use the same selected messages. Session credit can come from any turn in a listed session. They are evidence scores. The experiment did not ask a model to answer these 470 questions.",
        M,
        9.6,
        13.6,
        col=sub,
        limit=3,
    )
    smaller(
        485,
        "The useful difference was 21 questions.",
        "Combining BM25 and semantic ranks gained 36 and lost 15 against BM25. The paired difference was +4.5 percentage points. Its descriptive 95% bootstrap interval was +1.7 to +7.4 for this question mix. Shortening semantic keys from 254 to 46 pieces cost the hybrid 30 complete hits.",
        high=580,
    )
    banner(
        600,
        "Where broad coverage misled",
        "Taking one match per session first found all listed sessions for 445 questions, yet kept all marked messages for 164. Including the nearby exchange brought that to 206 in a follow-up. Simple hybrid search still reached 358.",
        96,
    )
    finish(
        [
            ("Rank fusion / SIGIR 2009", "rrf"),
            ("Benchmark / ICLR 2025", "lme"),
            ("Verbatim retrieval / preprint", "prune"),
        ]
    )


def reading():
    start(6)
    title(
        "Can it read the exception?",
        "The same evidence can produce different decisions when the display changes. The hardest case asks the reader to distinguish a rule from an exception.",
    )
    tag(L, 180, "First test   /   One weekday per record   /   Qwen2.5 0.5B")
    rows = load("reader")["arms"]
    grid(
        196,
        [204, 106, 117, 95],
        ["Display", "Weekday / 30", "Abstention / 30", "Input tokens"],
        [
            [
                label,
                rows[k]["answered_correct"],
                rows[k]["abstained_correct"],
                f"{rows[k]['input']:,}",
            ]
            for k, label in [
                ("history", "Available history"),
                ("latest", "Newest only"),
                ("resolved", "Resolved JSON"),
                ("compact", "Shorter display"),
            ]
        ],
        row_h=24,
        accent=(3,),
    )
    paragraph(
        L,
        336,
        "The compact display kept the exact statement, dates and source reference. I added it after seeing the original errors. The model could have copied the only weekday. These 60 related cases do not establish a format advantage.",
        M,
        10.8,
        15.7,
        limit=4,
    )
    rect(L, 397, M, 67, ink)
    word(
        L + 14,
        421,
        "“The usual pickup station is Elm. For parade days, the pickup station is Pine.”",
        "slant",
        13.4,
        paper,
        bound=M - 26,
    )
    word(
        L + 14,
        446,
        "Test both questions. Which station on a regular day? Which on a parade day?",
        "regular",
        10.7,
        light,
        bound=M - 26,
    )
    tag(L, 493, "Follow-up   /   Both answers right for the same record")
    results = load("exceptions")
    grid(
        508,
        [140, 99, 139, 144],
        ["Reader", "Full JSON", "Statement last", "Statement first"],
        [
            [
                f"Qwen2.5 {key}",
                *[str(item["arms"][k]["pairs"]) + " / 16" for k in ("full", "compact", "first")],
            ]
            for key, item in results.items()
        ],
        row_h=26,
        accent=(1,),
    )
    paragraph(
        L,
        608,
        "Across 16 new sources the larger reader got 14 pairs right with the statement last, and 10 when it came first. The smaller reader got five and six. The shorter statement-last display used 36% fewer input tokens than full JSON.",
        M,
        11.0,
        16.3,
        limit=4,
    )
    paragraph(
        L,
        669,
        "The larger model also missed two of eight empty controls. Have the host stop when evidence is missing. Use verified fields for actions with consequences.",
        M,
        10.9,
        15.9,
        "strong",
        forest,
        limit=3,
    )
    finish(
        [
            ("Reader position / TACL 2024", "middle"),
            ("A0 Lite 0.19", "host"),
            ("Verification / p. 9", 9),
        ]
    )


def erasure():
    start(7)
    title(
        "Redaction can miss a copy.",
        "I saved a fictional project decision in Tree Ring and opened three a0lite chats. After redaction the database withheld the fact. Earlier copies took another path.",
    )
    tag(L, 182, "What the scripted provider could see after withdrawal")
    d = load("withdrawal")["provider_saw"]
    rows = [
        ("after_new", "Open a new chat"),
        ("after_resume", "Reopen an old chat"),
        ("after_resume_compacted", "Reopen a saved summary"),
        ("after_late_compaction", "Summarize the old chat now"),
        ("after_gate", "Retire the old chat and restart"),
        ("after_gate_compacted", "Retire the summary and restart"),
    ]
    grid(
        201,
        [246, 118, 158],
        ["Route", "New attachment", "Previous context"],
        [
            [
                label,
                *["Present" if d[k][col] else "Absent" for col in ("new_record", "prior_record")],
            ]
            for k, label in rows
        ],
        row_h=26,
        accent=(4, 5),
    )
    paragraph(
        L,
        402,
        "The test script copied the fictional decision during real host compaction. This demonstrates a possible failure. It cannot estimate its frequency. No real user records were involved.",
        M,
        9.7,
        13.7,
        col=sub,
        limit=3,
    )
    smaller(
        455,
        "Check before summarizing.",
        "When I compacted an old chat after redaction, the summarizer could still read the withdrawn fact. A filter applied only to the final answer would be too late.",
        high=515,
    )
    smaller(
        541,
        "Retire the affected sessions first.",
        "A separate controller invalidated three chat IDs before withdrawal. It permitted a new conversation with current evidence. Both replacements excluded the old text. This requires every route into a chat to enforce the same check.",
        high=609,
    )
    banner(
        624,
        "What remains unresolved",
        "Saved files still exist. Control the copies in transcripts, prompts, indexes, exports, lessons and backups. Recheck permission before inference and before acting. Never restore an old permission along with an older behavior release.",
        85,
    )
    finish(
        [
            ("A0 Lite compaction source", "compact"),
            ("Persistence risks / ICML 2026", "persist"),
            ("Forgetting / ACL 2026", "forget"),
        ]
    )


def teach():
    start(8)
    title(
        "A lesson supplied a wrong answer.",
        "What material should protect a fragile parcel? With no record to consult, a small reader answered “yellow”. The same color appeared in a lesson about shipment labels.",
    )
    tag(L, 185, "New questions   /   16 pairs, 8 empty controls per display")
    paragraph(
        L,
        208,
        "I saved two examples that both readers solved and two that only the larger reader solved. I gave these sets separately to the smaller reader. The two sets had identical length. The larger reader was absent during the test.",
        M,
        10.8,
        15.6,
        limit=4,
    )
    d = load("lessons")["arms"]
    labels = {
        "bare": "Small reader alone",
        "own": "Own examples",
        "peer": "Peer examples",
        "rule": "Written rule",
        "diagnosis": "Peer plus warning",
        "larger": "Larger reader alone",
    }
    grid(
        264,
        [195, 115, 111, 101],
        ["Display", "Both right / 16", "Refused / 8", "Input tokens"],
        [[labels[k], v["pairs"], v["gap"], f"{v['input']:,}"] for k, v in d.items()],
        row_h=23,
        accent=(2,),
    )
    paragraph(
        L,
        446,
        "Each pair asks about a default and an exception in one source. Refusal is appropriate on the eight empty controls. Qwen2.5 0.5B read the first five displays, 1.5B the last. Each row covers 40 fresh chats.",
        M,
        9.5,
        13.3,
        col=sub,
        limit=3,
    )
    word(L, 505, "Change the color. Keep the question.", "serif", 24.5, ink, bound=M)
    paragraph(
        L,
        529,
        "Changing the first color in the lesson changed none of six replies without evidence. Changing the last changed all six. Two copied “pink”. I selected these cases after observing the error, so they cannot tell us how often it happens.",
        M,
        10.9,
        15.9,
        limit=4,
    )
    paragraph(
        L,
        587,
        "With a valid source, the answer stayed “paper” even when the exception required foam. Stability alone would have missed the error.",
        M,
        10.9,
        15.8,
        limit=3,
    )
    banner(
        618,
        "Reject the lesson",
        "Keep the examples as tests. Require current evidence before asking the reader. Vary irrelevant details in every proposed lesson and check both sides of the rule. A peer should beat the best affordable solo alternative on new work.",
        82,
    )
    finish(
        [
            ("Multi-agent memory / EMNLP 2026", "team"),
            ("Source monitoring / 1997", "source"),
            ("Release study / p. 9", 9),
        ]
    )


def pilot():
    start(9)
    title(
        "Start with one decision.",
        "Pick one recurring project question with an identifiable owner, a history of revisions and a clear reason to stop reusing an old answer.",
    )
    items = [
        (
            "Select a reversible pilot.",
            "Use a read-only task such as a project review schedule. Agree on the permitted audience, review date and what would make a remembered statement unsafe to use.",
        ),
        (
            "Separate the tests.",
            "Measure what was saved, what the search found, what was still valid and what the reader understood. Require both sides of a conditional rule. Track mistaken answers and needless refusals separately.",
        ),
        (
            "Keep the release stable.",
            "Change facts or withdraw consent immediately. For a shared behavior change, compare a peer lesson against a solo retry on new cases. Keep the same evidence snapshot, model, permissions and total cost.",
        ),
        (
            "Test timing last.",
            "Only if peer transfer holds up, compare triggered reviews with continuous and scheduled updates. Let scheduled reviews carry unused budget forward. Count mistakes during adaptation, cost and time to recover.",
        ),
    ]
    for i, (t, body) in enumerate(items):
        y = 188 + 92 * i
        word(L, y + 3, f"{i + 1:02d}", "serif", 24, teal)
        word(L + 52, y, t, "strong", 12.6, forest)
        paragraph(L + 52, y + 19, body, M - 52, 10.95, 15.8, limit=4)
        rule(L, y + 71, R, y + 71)
    tag(L, 564, "Verification and boundaries")
    paragraph(
        L,
        586,
        "Local commit c51ec74 on Tree Ring base ce54b04 passed 627 Rust tests. The lab replays 2,352 date and scope combinations. A0 Lite 0.10.1 and 0.11.3 passed the packaged probe. On 0.19 the old test failed. A port using separate processes passed 32 scenarios. This does not certify the host.",
        M,
        10.55,
        15.3,
        limit=5,
    )
    paragraph(
        L,
        663,
        "The model trials used local quantized readers, separate from scripted plugin checks. The human analogy motivates tests. It cannot establish retention periods. Independent team benefit and the advantage of punctuated releases are still unproven.",
        M,
        10.15,
        14.6,
        col=sub,
        limit=4,
    )
    finish(
        [
            ("Source repository", "tree"),
            ("Host at tested revision", "host"),
            ("Human learning review", "cls"),
        ]
    )


def build():
    global c
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1797854400")
    c = Canvas(
        str(BASE / "field_note.pdf"), pagesize=(W, H), pageCompression=1, invariant=1, lang="en"
    )
    c.setTitle("Tree Ring Memory | A memory can outlive permission")
    c.setAuthor("Codex research notebook")
    c.setSubject("Evidence, longitudinal recall, withdrawal and team learning")
    for fn in (cover, dates, writes, storage, search, reading, erasure, teach, pilot):
        fn()
    c.save()


if __name__ == "__main__":
    build()
