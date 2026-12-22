"""Build one self-contained, keyboard-readable field notebook from the public runs."""
from html import escape as h
import argparse
from base64 import b64encode
from pathlib import Path
import sys
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.field_data import LABELS, POLICIES, ROLES, reports  # noqa: E402
from examples.antt.measure import GOALS, fixture  # noqa: E402

BASE = "https://github.com/TerminallyLazy/punctuated-learning"


def cell(choice, targets):
    correct = choice in targets
    return f'<span class="choice {"right" if correct else "wrong"}">' + (
        ("✓ " if correct else "× ") + h(choice or "hold")) + "</span>"


def marks(values, highlight=False):
    total = sum(values)
    dots = "".join(f'<i class="{("hit" if v else "miss")}">{"✓" if v else "×"}</i>' for v in values)
    return f'<td class="{"focal" if highlight else ""}"><strong>{total}/{len(values)}</strong>' + (
        f'<span aria-hidden="true" class="strip">{dots}</span></td>')


def visuals():
    """The walkthrough includes offline CSV downloads and two sizes per graphic."""
    root = ROOT / "docs/figures"

    def uri(path, mime):
        return f"data:{mime};base64," + b64encode(path.read_bytes()).decode("ascii")

    for i, (stem, csv, title) in enumerate((
        ("policy", "writer", "When did the Tree Ring policy change?"),
        ("first-choices", "choices", "Where did the five policies disagree?"),
        ("teaching", "teaching", "What did each role contribute?"),
        ("state", "transitions", "When does a worker withhold its action?"),
    ), 1):
        path = root / f"{stem}.svg"
        alt = ElementTree.parse(path).findtext("{http://www.w3.org/2000/svg}desc")
        yield f"""
<details class="figure" id="figure-{i}">
 <summary>{h(title)}</summary>
 <picture>
  <source media="(max-width: 720px)" srcset="{uri(root / (stem+'-mobile.svg'), 'image/svg+xml')}">
  <img width="960" src="{uri(path, 'image/svg+xml')}" alt="{h(alt)}">
 </picture>
 <a download="{csv}.csv" href="{uri(root / (csv+'.csv'), 'text/csv')}">Save the data · {csv}.csv</a>
</details>"""


def section(data, index, label, caption, desc, serial):
    batch = data["rounds"][index]
    rule, stats = batch["rule"], batch["comparison"]
    summaries, names = [], []
    evidence = []
    totals = {k: [] for k in POLICIES}
    for stage, cases in (("Teaching", batch["train"]), ("Validation", batch["validation"])):
        training = stage == "Teaching"
        for trial in cases:
            t = trial["task"]
            key = t["id"]
            allowed = [k for k, ok in trial["outcomes"].items() if ok]
            assert len(allowed) == 1
            target = allowed[0]
            if training:
                votes = batch["teaching"]["session"]["answers"][key]
                answers = [(role.title(), votes[role]["choice"]) for role in ROLES]
            else:
                names.append(key)
                choices = batch["choices"][key]
                for tag in POLICIES:
                    totals[tag].append(choices[tag] == target)
                titles = ("Previous", "Team", "Solo retry", "Feedback only", "Copy everywhere")
                answers = [(title, choices[tag]) for title, tag in zip(titles, POLICIES, strict=True)]
            obs = trial["observation"]
            if "repeats" in obs:
                seen = obs["repeats"][0]
                assert seen == obs["repeats"][1]
                detail = "Both runs agreed. " + " · ".join(
                    f"{name} stored {v['label']!s}, note " + ("visible" if v["visible"] else "hidden")
                    for name, v in seen.items())
            elif "runs" in obs:
                detail = (f"Only {target} detected the change in both runs. "
                          "All three tests passed twice on the original and twice after restoration.")
                if key == "c08":
                    detail += " The changed reader discarded non-ASCII characters in Málaga."
            else:
                n = int(key[1:])
                _, _, terms = fixture(n, *GOALS[n - 1])
                detail = " · ".join(f"{name} {terms[name]} ({v['verdict']})"
                                    for name, v in obs["trials"].items())
            answer = "".join(f'<div><dt>{h(name)}</dt><dd>{cell(c, allowed)}</dd></div>' for name, c in answers)
            evidence.append(f"""
<details class="case" id="case-{key}">
 <summary><span class="id">{key.upper()}</span><span>{h(t["summary"])}</span>
 <span class="verdict">{h(target)}</span></summary>
 <div class="drawer"><div class="meta">{stage} · {h(" / ".join(t["signals"]))}</div>
 <dl>{answer}</dl><p>{h(detail)}</p>
 <p class="ref">Evidence row <code>{trial['evidence']['row_sha256']}</code></p></div>
</details>""")
    for k in ("candidate", "solo", "feedback", "copy"):
        assert sum(totals[k]) == stats[k]["correct"]
    assert sum(totals["parent"]) == stats["candidate"]["parent"]
    score = "".join(marks(v, k == "candidate") for k, v in totals.items())
    heading = {"tree_ring": "Tree Ring", "antt": "AnTT", "coding": "Python"}[data["name"]]
    summaries.append(f'<tr><th scope="row"><a href="#round-{serial}">{h(label)}</a><small>{heading} · {len(names)} cases</small></th>{score}</tr>')
    proof = batch["certificate"]
    timing = "  ·  ".join(f'{key.title()} {c["calls"]} calls / {c["input"]+c["output"]:,} tokens'
                          for key, c in batch["costs"].items())
    selected = batch["selected"]
    prior = batch["prior"]
    history = ""
    if prior["total"]:
        assert not prior["losses"] and not prior["conflicts"]
        history = (f'<p class="costs">Before approval the local pilot also replayed {prior["total"]} '
                   f'earlier cases. It preserved {len(prior["preserved"])} successes. These checks '
                   'contributed no new wins and are separate from the AnTT proof below.</p>')
    proof_text = h(batch["program"])
    block = f"""
<section class="round" id="round-{serial}" aria-labelledby="title-{serial}">
  <div class="tag">0{serial} &nbsp; / &nbsp; {heading} &nbsp; · &nbsp; {h(label)}</div>
  <h2 id="title-{serial}">{h(caption)}</h2>
  <p class="lede">{h(desc)}</p>
  <div class="rule"><span>When</span> <b>{h(" + ".join(rule["all"]))}</b> <span>choose</span>
    <b>{h(rule["action"])}</b> <span class="note">Contributed by {h(" and ".join(selected["taught_by"]))}</span></div>
  <div class="meta keyline"><span>4 teaching cases &nbsp; / &nbsp; {len(names)} later cases</span><span>Verified action</span></div>
{''.join(evidence[:4])}
  <div class="boundary"><span>Rule frozen</span> &nbsp; Later tasks run without a teacher</div>
{''.join(evidence[4:])}
{history}
  <p class="costs">{timing}</p>
  <details class="receipt"><summary>See the AnTT program and kernel receipt</summary>
    <div class="drawer"><p>Both declarations passed with zero holes and zero axioms. The theorem covers the supplied Boolean observations and witnesses. The host computes the input matches.</p>
     <p>Statement <code>{proof["theorems"]["release.approve"]["statement"]}</code></p>
     <pre>{proof_text}</pre></div>
  </details>
  <a class="back" href="#scores">↑ Back to results</a>
</section>"""
    return "".join(summaries), block


def build():
    datasets = reports()
    rows, sections = zip(*(section(datasets[k], j, title, caption, note, n)
                           for n, (k, j, title, caption, note) in enumerate(LABELS, 1)), strict=True)
    template = (ROOT / "tools/field_notes.template.html").read_text()
    return (template.replace("%%ROWS%%", "".join(rows)).replace("%%FIGURES%%", "".join(visuals()))
            .replace("%%SECTIONS%%", "".join(sections)).replace("%%URL%%", BASE))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check that the page matches the examples")
    path = ROOT / "docs/learning-lab.html"
    if parser.parse_args().check:
        if not path.is_file() or path.read_text(encoding="utf-8") != build():
            raise SystemExit("Stale walkthrough. Run python3 tools/field_notes.py.")
    else:
        path.write_text(build(), encoding="utf-8")
