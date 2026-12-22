"""Render offline, accessible SVG figures and inspectable CSVs from the verified exercises."""
from argparse import ArgumentParser
import csv
from html import escape
from io import StringIO
from pathlib import Path
import sys
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.field_data import LABELS, POLICIES, ROLES, reports  # noqa: E402
from tools.state_trace import trace, writer_steps  # noqa: E402
from punctuated.contracts import require  # noqa: E402

OUT = ROOT / "docs/figures"
INK, PAPER, MUTED, LINE = "#0b3033", "#fcf9f0", "#405d5d", "#c8d3ca"
TEAL, MINT, FIRE, RUST = "#006858", "#d7efe5", "#ff6336", "#a23317"
SANS = "Arial, 'Liberation Sans', sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', monospace"
SERIF = "Georgia, 'Liberation Serif', 'Times New Roman', serif"
NAMES = ("Tree Ring · Names", "Tree Ring · Destinations", "AnTT · Equality", "Python · JSON reader")
METHODS = ("Previous", "Team rule", "Solo retry", "Feedback", "Copy all")


def tables():
    data = reports()
    choices, turns = [], []
    for n, (name, index, *_) in enumerate(LABELS, 1):
        batch = data[name]["rounds"][index]
        run = dict(round=n, workload=name)
        for case in batch["validation"]:
            key = case["task"]["id"]
            actions = batch["choices"][key]
            require(actions["candidate"] == actions["solo"] == actions["feedback"],
                    "The tie changed. Revisit figure captions")
            choices.append(dict(**run, case=key, target=target(case), **actions,
                                observation_sha256=case["evidence"]["row_sha256"]))
        s = batch["comparison"]["candidate"]
        require(len(s["wins"]) == 2 and not s["losses"], "The first-choice gains changed")
        answers = batch["teaching"]["session"]["answers"]
        for row in batch["train"]:
            key = row["task"]["id"]
            for role in ROLES:
                a = answers[key][role]
                turns.append(dict(**run, case=key, role=role, method="team" if role in ROLES[:2] else "solo",
                                  choice=a["choice"], target=target(row), input_tokens=a["input"],
                                  output_tokens=a["output"], elapsed_ms=a["elapsed_ms"]))
    require(len(choices) == 16 and len(turns) == 64, "Revisit the exercise sizes")
    require([r["case"] for r in choices if r["candidate"] != r["target"]] == ["c08"]
            and all(r[pol] != r["target"] for r in choices if r["case"] == "c08" for pol in POLICIES),
            "The Unicode result changed")
    return choices, turns, trace()


def target(case):
    action, = [key for key, ok in case["outcomes"].items() if ok]
    return action


def as_csv(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


class Figure:
    """One static graphic, with a separate layout for narrow screens."""
    def __init__(self, narrow, height, title, desc, background=PAPER):
        self.w, self.margin = (360, 16) if narrow else (960, 36)
        self.inner = self.w - self.margin * 2
        self.h = height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {height}" '
            f'width="{self.w}" height="{height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>', f'<desc id="desc">{escape(desc)}</desc>']
        self.box(0, 0, self.w, height, background)

    def box(self, x, y, w, h, color):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def text(self, x, y, s, size=14, fill=INK, weight=400, font=SANS, anchor="start", spacing=0):
        self.parts.append(
            f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{spacing}">{escape(s)}</text>')

    def path(self, d, color, width=1.5):
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
                          'stroke-linejoin="round" stroke-linecap="round"/>')

    def mark(self, x, y, ok, diameter):
        self.parts.append(f'<g transform="translate({x} {y}) scale({diameter / 20})">')
        if ok:
            self.parts.append(f'<circle r="9" fill="{TEAL}"/>')
            self.path("M-4 0l2.5 2.7L4-3", "#ffffff", 2)
        else:
            self.path("M-4.5 -4.5L4.5 4.5M-4.5 4.5L4.5 -4.5", RUST, 2.6)
        self.parts.append("</g>")

    def folio(self, number, tag, narrow, dark=True):
        size, y = (10.5, 27) if narrow else (13, 35)
        color = PAPER if dark else INK
        self.box(self.margin, y-10, 10, 10, FIRE)
        self.text(self.margin+19, y, "PUNCTUATED LEARNING", size, color, 700, MONO, spacing=1)
        self.text(self.w-self.margin, y, f"{number} / {tag}", size, color, 400, MONO, "end")

    def finish(self):
        svg = "\n".join([*self.parts, "</svg>", ""])
        ElementTree.fromstring(svg)
        return svg


def score_plot(rows, narrow):
    title = "Two more correct choices in every round"
    desc = ("Against the previous policy, the team gained two correct first choices in each constructed "
            "round. Solo retry and feedback alone took the same actions. All five missed Unicode case C08. ")
    for i, label in enumerate(NAMES, 1):
        group = [r for r in rows if r["round"] == i]
        desc += label + ". " + ", ".join(
            f"{name} {sum(r[key] == r['target'] for r in group)} of {len(group)}"
            for key, name in zip(POLICIES, METHODS, strict=True)) + ". "
    f = Figure(narrow, 1115 if narrow else 789, title, desc)
    m = f.margin
    f.box(0, 0, f.w, 155 if narrow else 146, INK)
    f.folio("02", "FIRST CHOICE", narrow)
    if narrow:
        f.text(m, 60, "Two more correct choices", 28, PAPER, font=SERIF, spacing=-0.65)
        f.text(m, 93, "in every round", 28, PAPER, font=SERIF, spacing=-0.65)
        f.text(m, 119, "Solo retry and feedback alone matched the team", 13, MINT)
        f.text(m, 138, "on all 16 later cases in these controlled exercises.", 13, MINT)
    else:
        f.text(m, 88, title, 46, PAPER, font=SERIF, spacing=-1)
        f.text(m, 121, "Solo retry and feedback alone matched the team on all 16 later cases in these controlled exercises.",
               17, MINT)
    y = 177 if narrow else 174
    f.mark(m+8, y, True, 18)
    f.text(m+23, y+5, "Correct", 13 if narrow else 15)
    x = m+(91 if narrow else 107)
    f.mark(x, y, False, 18)
    f.text(x+14, y+5, "Miss", 13 if narrow else 15)
    f.text(f.w-m, y+5, "One mark per case" if narrow else "Each column follows one case across five policies",
           12 if narrow else 14, MUTED, anchor="end")
    width = f.inner if narrow else (f.inner-54)//2
    for i, label in enumerate(NAMES):
        x = m if narrow else m+(i % 2)*(width+54)
        y = 203+i*211 if narrow else 207+i//2*251
        group = [r for r in rows if r["round"] == i+1]
        f.box(x, y, width, 1, MUTED)
        f.text(x, y+25, label, 17 if narrow else 20, INK, 700, spacing=-0.4)
        advance, pitch = (36, 27) if narrow else (45, 32)
        left = x+(95 if narrow else 123)+(5-len(group))*advance//2
        right = x+width-4
        baseline = y+(49 if narrow else 55)
        f.text(x+5, baseline, "POLICY", 11.5 if narrow else 13, MUTED, font=MONO)
        f.text(right, baseline, "SCORE", 11.5 if narrow else 13, MUTED, font=MONO, anchor="end")
        for j, case in enumerate(group):
            f.text(left+advance*j, baseline, case["case"].upper(), 11.5 if narrow else 13,
                   MUTED, font=MONO, anchor="middle")
        for k, (policy, name) in enumerate(zip(POLICIES, METHODS, strict=True)):
            cy = baseline+pitch-4+k*pitch
            if k == 1:
                f.box(x, cy-pitch//2, width, pitch, MINT)
                f.box(x, cy-pitch//2, 3, pitch, TEAL)
            f.text(x+7, cy+5, name, 13 if narrow else 15.5, INK, 700 if k == 1 else 400)
            outcomes = [r[policy] == r["target"] for r in group]
            for j, ok in enumerate(outcomes):
                f.mark(left+advance*j, cy, ok, 18 if narrow else 21)
            f.text(right, cy+5, f"{sum(outcomes)}/{len(group)}", 14 if narrow else 16,
                   INK, 700 if k == 1 else 400, MONO, "end")
    f.box(m, f.h-66, f.inner, 1, LINE)
    if narrow:
        f.text(m, f.h-43, "C08  ·  All five missed the Unicode fault.", 14, RUST, 700)
        f.text(m, f.h-18, "Source   choices.csv  /  constructed cases", 11, MUTED, font=MONO)
    else:
        f.text(m, f.h-26, "C08  ·  All five policies missed the Unicode fault.", 16, RUST, 700)
        f.text(f.w-m, f.h-26, "Source   docs/figures/choices.csv", 13, MUTED, font=MONO, anchor="end")
    return f.finish()


def teaching_plot(turns, narrow):
    totals = {}
    for role in ROLES:
        group = [row for row in turns if row["role"] == role]
        require(len(group) == 16 and len({r["case"] for r in group}) == 16, "Changed teaching set")
        hits = sum(row["choice"] == row["target"] for row in group)
        tokens = sum(row["input_tokens"]+row["output_tokens"] for row in group)
        totals[role] = (hits, tokens)
    require(max(x[0] for x in totals.values()) < 8, "Revisit the teaching summary")
    title = "Each role missed more than half its cases"
    desc = "All roles saw the same 16 teaching cases. " + " ".join(
        f"{role.title()} chose correctly {n} times and used {t:,} input plus output tokens."
        for role, (n, t) in totals.items())
    desc += " Both methods took 32 turns. Feedback alone needed no teaching calls."
    f = Figure(narrow, 831 if narrow else 667, title, desc, INK)
    m = f.margin
    f.folio("03", "TEACHING", narrow)
    if narrow:
        f.text(m, 60, "Each role missed more", 28, PAPER, font=SERIF, spacing=-.7)
        f.text(m, 94, "than half its cases", 28, PAPER, font=SERIF, spacing=-.7)
        f.text(m, 121, "Each role saw the same 16 teaching cases.", 13.5, MINT)
        f.text(m, 140, "Only later cases counted in the final scores.", 13.5, MINT)
    else:
        f.text(m, 89, title, 44, PAPER, font=SERIF, spacing=-1)
        f.text(m, 121, "Each role saw the same 16 teaching cases. Only later cases counted in the final scores.",
               17, MINT)
    f.box(m, 165 if narrow else 154, f.inner, 1, "#537072")
    for i, (method, roles) in enumerate((("Team", ROLES[:2]), ("Solo", ROLES[2:]))):
        x = m if narrow else m + 468*i
        w = f.inner if narrow else 420
        y = 198+i*233 if narrow else 195
        f.text(x, y, method, 21 if narrow else 25, PAPER, 700)
        ntokens = sum(totals[r][1] for r in roles)
        f.text(x+w, y, f"32 calls  /  {ntokens:,} tokens", 12 if narrow else 15,
               MINT, font=MONO, anchor="end")
        f.text(x, y+25, "Correct choices out of 16", 13 if narrow else 15, "#cae1db")
        width = (w-15*3)/16
        for j, role in enumerate(roles):
            ny = y+60+(82 if narrow else 92)*j
            n, tokens = totals[role]
            label = dict(builder="Builder", challenger="Challenger", solo="First pass", retry="Retry")[role]
            f.text(x, ny, label, 15 if narrow else 17, PAPER, 700)
            f.text(x+w, ny, f"{n}/16", 16 if narrow else 18, PAPER, 700, MONO, "end")
            for k in range(16):
                f.box(x+(width+3)*k, ny+9, width, 19 if narrow else 22,
                      ("#79e2c5" if i==0 else "#ff9368") if k<n else "#406264")
            f.text(x, ny+45 if narrow else ny+49, f"{tokens:,} tokens", 12 if narrow else 13,
                   "#cae1db", font=MONO)
    f.box(m, f.h-(192 if narrow else 220), f.inner, 1, "#537072")
    if narrow:
        f.text(m, 669, "What the learner kept", 22, PAPER, font=SERIF)
        body = ["One verified example can support a rule.",
                "The learner checks where the action works",
                "and which earlier successes it must keep.",
                "Feedback alone tied both methods on later",
                "cases with zero teaching calls."]
        for i, s in enumerate(body):
            f.text(m, 694+i*19, s, 13.5, MINT)
        f.text(m, 798, "One model. Tokens include input and output.", 12, MINT)
        f.text(m, 817, "Source   teaching.csv  /  64 model turns", 11, MINT, font=MONO)
    else:
        f.text(m, 495, "What the learner kept", 31, PAPER, font=SERIF)
        f.text(m, 530, "One verified example can support a rule. The learner checks where the action works", 17, MINT)
        f.text(m, 555, "and which earlier successes it must keep. Feedback alone tied both methods on later", 17, MINT)
        f.text(m, 580, "cases with zero teaching calls.", 17, MINT)
        f.text(m, 633, "Tokens include input and output. One local model played all four roles.", 14, MINT)
        f.text(f.w-m, 633, "Source   docs/figures/teaching.csv", 13, MINT, font=MONO, anchor="end")
    return f.finish()


def state_plot(records, narrow):
    left = [r for r in records if r["route"] == "release"]
    right = [r for r in records if r["route"] == "dismiss"]
    require(len(left) == len(right) == 10 and all(
        {k: a[k] for k in a if k != "route"} == {k: b[k] for k in b if k != "route"}
        for a, b in zip(left[:5], right[:5], strict=True)), "Unexpected branch point")
    title = "Review alone leaves the old rule in charge"
    desc = ("Two local, controlled parser runs. Each step reopens the pilot and checks dispatch. "
            + " ".join(f"{r['route']}, {r['step']} to {r['after']}, {r['quoted_input']}."
                       for r in records))
    f = Figure(narrow, 1084 if narrow else 813, title, desc)
    m = f.margin
    f.folio("04", "STATE TRACE", narrow, dark=False)
    if narrow:
        f.text(m, 60, "Review alone leaves the", 28, font=SERIF, spacing=-.6)
        f.text(m, 94, "old rule in charge", 28, font=SERIF, spacing=-.6)
        f.text(m, 121, "Two parser runs. After every step we reopened", 13, MUTED)
        f.text(m, 140, "the store and tested the same quoted row.", 13, MUTED)
    else:
        f.text(m, 88, title, 44, font=SERIF, spacing=-1)
        f.text(m, 123, "Two parser runs. After every step we reopened the store and tested the same quoted row.",
               17, MUTED)
    labels = {"init": "Start notes", "configure": "Set up parsers", "third miss": "Third miss",
              "freeze": "Freeze proposal", "review": "Review passes", "approve": "Approve",
              "contract change": "Format changes", "rollback": "Roll back",
              "withdraw validation": "Withdraw a case", "stale approval refused": "Approval refused",
              "dismiss": "Dismiss proposal", "stop": "Stop", "reset": "Reset"}
    summaries = {"csv": "CSV", "literal": "Literal", "held": "Held"}
    pitch = 34 if narrow else 38
    step_width = 328 if narrow else 421

    def chain(x, y, rows):
        last = x+step_width-4
        middle = x + (148 if narrow else 196)
        for t, pos, align in (("EVENT", x+22, "start"), ("PHASE", middle, "start"), ("ACTION", last, "end")):
            f.text(pos, y, t, 11 if narrow else 12, MUTED, 400, MONO, align, 1)
        y += pitch-4
        f.path(f"M{x+5} {y}v{pitch*(len(rows)-1)}", "#78958b")
        for k, row in enumerate(rows):
            cy = y+k*pitch
            hold = row["quoted_input"] == "held"
            color = RUST if hold else TEAL
            if row["step"] in ("review", "approve", "dismiss"):
                f.box(x+14, cy-14, step_width-14, 28, MINT)
            if hold:
                f.box(x, cy-5, 10, 10, RUST)
            else:
                f.parts.append(f'<circle cx="{x+5}" cy="{cy}" r="5.5" fill="{TEAL}"/>')
            f.text(x+22, cy+5, labels[row["step"]], 13.5 if narrow else 16)
            f.text(middle, cy+5, row["after"], 13 if narrow else 15, INK, font=MONO)
            f.text(last, cy+5, summaries[row["quoted_input"]], 13.5 if narrow else 16, color, 700,
                   anchor="end")
    if narrow:
        origin, y, branches = m, 174, (390, 668)
    else:
        origin, y, branches = (f.w-step_width)//2, 169, (440, 440)
        # The line out of the last shared observation branches into two independent replays.
        end_y = y+pitch*5-4
        f.path(f"M{origin+5} {end_y+8}V393H{m+18}V414M{origin+5} 393H{f.w-m-step_width+18}V414",
               INK, 1.5)
        for ax in (m+18, f.w-m-step_width+18):
            f.path(f"M{ax-5} 409l5 5 5 -5", INK)
    chain(origin, y, left[:5])
    for j, (head, branch) in enumerate((("Approve the rule", left), ("Withdraw evidence", right))):
        bx = m if narrow or j == 0 else f.w-m-step_width
        by = branches[j]
        f.box(bx, by-11, step_width, 38, INK)
        f.text(bx+12, by+14, "AB"[j], 16, "#ff9368", 700, MONO)
        f.text(bx+37, by+14, head, 16 if narrow else 18, PAPER, 700)
        if narrow:
            f.text(bx+step_width-10, by+13, "from shadow", 11.5, MINT, font=MONO, anchor="end")
        chain(bx, by+54, branch[5:])
    foot = 929 if narrow else 723
    f.box(m, foot, f.inner, 1, LINE)
    if narrow:
        for j, txt in enumerate(("A · Rollback could not fix the changed format.",
                                 "B · Dismissal left a valid parent rule in place.",
                                 "A reset starts a new epoch with empty training.",
                                 "Held means the worker dispatched no action.")):
            f.text(m, foot+27+j*23, txt, 13.5, INK, 700 if j < 2 else 400)
        f.text(m, f.h-22, "Source   transitions.csv  /  fixed teachers", 11, MUTED, font=MONO)
    else:
        f.text(m, foot+32, "Rollback could not fix a changed format. Dismissal left a valid parent rule in place.",
               17, INK, 700)
        f.text(m, foot+65, "Held means no action ran. Reset starts an empty training set.", 14, MUTED)
        f.text(f.w-m, foot+65, "Fixed teachers   /   transitions.csv", 13, MUTED, font=MONO, anchor="end")
    return f.finish()


def timeline(rows, narrow):
    """Draw an event-indexed staircase. Every jump is an observed release, never a fit."""
    require([r["case"] for r in rows] == [f"w{i:02d}" for i in range(1, 17)]
            and [r["case"] for r in rows if r["decision"] == "approve"] == ["w07", "w16"]
            and [r["case"] for r in rows if r["decision"] == "freeze"] == ["w04", "w11"],
            "Revisit the writer chronology")
    title = "Sixteen decisions. Two policy changes."
    desc = ("In a replay of controlled Tree Ring writer changes, the worker had no extra rules on W01–W07 "
            "and one on W08–W16. The learner froze proposals after W04 and W11. Operator approval "
            "after W07 and W16 activated the rules. The second rule had no further new cases.")
    f = Figure(narrow, 675 if narrow else 504, title, desc)
    m = f.margin
    f.folio("01", "TREE RING", narrow, dark=False)
    if narrow:
        f.text(m, 60, "Sixteen decisions.", 29, font=SERIF, spacing=-.5)
        f.text(m, 95, "Two policy changes.", 29, font=SERIF, spacing=-.5)
        f.text(m, 123, "The worker kept its policy during shadow tests.", 13.5, MUTED)
        f.text(m, 142, "Each approval added one rule.", 13.5, MUTED)
    else:
        f.text(m, 90, title, 48, font=SERIF, spacing=-1.25)
        f.text(m, 126, "The worker kept its policy during shadow tests. Each approval added one rule.",
               18, MUTED)
    accent = "#c4431d"

    def dot(x, y, kind):
        if kind == "approve":
            f.box(x-6, y-6, 12, 12, accent)
        else:
            fill = PAPER if kind == "shadow" else TEAL
            f.parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{fill}" stroke="{TEAL}" stroke-width="2.5"/>')

    for index, (kind, label) in enumerate((("stasis", "Teaching case"), ("shadow", "Shadow test"),
                                           ("approve", "Approval"))):
        x = (23, 149, 262)[index] if narrow else (479, 646, 797)[index]
        y = 174
        dot(x, y, kind)
        f.text(x+14, y+5, label, 12.5 if narrow else 15)
    if not narrow:
        f.text(m, 179, "LEARNED RULES", 13, MUTED, 700, MONO, spacing=1)

    def lane(group, bottom, first, last, pitch, rise):
        start = 46 if narrow else 91
        end = start+pitch*len(group)
        for n in range(first, last+1):
            y = bottom-(n-first)*rise
            f.text(m+6, y+5, str(n), 15 if narrow else 17, INK, 700, MONO, "middle")
            f.box(start-pitch//2, y, end-start+pitch//2, 1, LINE)
        for i, r in enumerate(group):
            x = start+i*pitch
            y = bottom-(r["active_rules"]-first)*rise
            after = bottom-(r["rules_after"]-first)*rise
            stop = x+pitch//2
            start_x = x if i and group[i-1]["decision"] == "approve" else x-pitch//2
            f.path(f"M{start_x} {y}H{stop}", TEAL, 3)
            dot(x, y, r["phase"])
            if r["decision"] == "approve":
                require(y-after == rise, "One step per release")
                f.path(f"M{stop} {y}V{after}", accent, 3.5)
                f.path(f"M{stop} {after}H{x+pitch}", TEAL, 3)
                dot(stop, after, "approve")
                if not narrow:
                    label = ("Check supplied names", "Check project isolation")[r["round"]-1]
                    f.text(stop+12 if i == 6 else stop-12, after-16, label, 16, RUST, 700,
                           anchor="start" if i == 6 else "end")
            f.text(x, bottom+31, r["case"][1:] if narrow else r["case"].upper(),
                   12.5 if narrow else 13.5, MUTED, font=MONO, anchor="middle")
    if narrow:
        for i, label in enumerate(("Supplied names", "Project isolation")):
            group = [r for r in rows if r["round"] == i+1]
            y = 218+i*173
            f.text(m, y, label, 16, INK, 700)
            f.text(f.w-m, y, "LEARNED RULES", 11, MUTED, font=MONO, anchor="end")
            lane(group, y+104, i, i+1, 32, 70)
        f.box(m, 548, f.inner, 1, LINE)
        f.text(m, 573, "Controlled writer edits, in case order.", 14, INK, 700)
        f.text(m, 596, "Proposals froze after W04 and W11. The second", 13, MUTED)
        f.text(m, 615, "release came after the final new case.", 13, MUTED)
        f.text(m, 652, "Source   writer.csv  /  sandbox replay", 11, MUTED, font=MONO)
    else:
        lane(rows, 381, 0, 2, 50, 77)
        f.box(m, 440, f.inner, 1, LINE)
        f.text(m, 468, "Proposals froze after W04 and W11. The second release followed the final new case.", 15, INK)
        f.text(m, 491, "Replayed controlled changes to the Tree Ring Memory writer.", 13, MUTED)
        f.text(f.w-m, 491, "Source   docs/figures/writer.csv", 12, MUTED, font=MONO, anchor="end")
    return f.finish()


def build():
    choices, turns, steps = tables()
    writer = writer_steps()
    files = {"choices.csv": as_csv(choices), "teaching.csv": as_csv(turns),
             "transitions.csv": as_csv(steps), "writer.csv": as_csv(writer)}
    for name, plot, data in (("first-choices", score_plot, choices), ("teaching", teaching_plot, turns),
                             ("state", state_plot, steps), ("policy", timeline, writer)):
        for narrow, suffix in ((False, ""), (True, "-mobile")):
            files[f"{name}{suffix}.svg"] = plot(data, narrow)
    return files


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare all generated files byte for byte")
    check = parser.parse_args().check
    if not check:
        OUT.mkdir(exist_ok=True)
    for name, contents in build().items():
        target_path = OUT / name
        if check:
            require(target_path.read_bytes() == contents.encode("utf-8"),
                    f"Stale figure or table {name}. Rebuild with python3 -B tools/figures.py")
        else:
            target_path.write_bytes(contents.encode("utf-8"))
    print("Checked 16 later decisions, 64 teaching turns and two ten-step parser traces.")


if __name__ == "__main__":
    main()
