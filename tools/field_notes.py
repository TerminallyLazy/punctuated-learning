"""Build one self-contained, keyboard-readable field notebook from the public runs."""
from html import escape as h
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from punctuated.contracts import read_json  # noqa: E402
from punctuated.demo import exercise, sample  # noqa: E402
from punctuated.learning import choose  # noqa: E402
from examples.antt.measure import GOALS, fixture  # noqa: E402

BASE = "https://github.com/TerminallyLazy/punctuated-learning"
LABELS = [
    ("tree_ring", 0, "Supplied project names", "Test the exact name when a caller supplies it.",
     "Changing the saved label can hide a note from the next workflow. The directory check can still pass."),
    ("tree_ring", 1, "Destination precedence", "Check isolation when destinations compete.",
     "A writer that always prefers the current folder can leak a note from another project. This round starts with the first rule already active."),
    ("antt", 0, "Equality under a map", "Reverse the proof when the endpoints switch.",
     "AnTT checked the goal and both proof terms. Each accepted proof also passed a fresh kernel check. The input signals explicitly encode endpoint order."),
]


def cell(choice, targets):
    correct = choice in targets
    return f'<span class="choice {"right" if correct else "wrong"}">' + (
        ("✓ " if correct else "× ") + h(choice or "hold")) + "</span>"


def marks(values, highlight=False):
    total = sum(values)
    dots = "".join(f'<i class="{("hit" if v else "miss")}">{"✓" if v else "×"}</i>' for v in values)
    return f'<td class="{"focal" if highlight else ""}"><strong>{total}/{len(values)}</strong>' + (
        f'<span aria-hidden="true" class="strip">{dots}</span></td>')


def section(data, index, label, caption, desc, serial):
    batch = data["rounds"][index]
    earlier, rule = data["rules"][:index], batch["rule"]
    cfg, stats = data["config"], batch["comparison"]
    source = read_json(ROOT / "examples" / data["name"] / "measurements.json")
    by_id = {v["id"]: v for v in source["cases"]}
    summaries, names = [], []
    evidence = []
    roles = ("builder", "challenger", "solo", "retry")
    totals = {k: [] for k in ("parent", "candidate", "solo", "feedback", "copy")}
    for stage, cases in (("Teaching", batch["train"]), ("Validation", batch["validation"])):
        training = stage == "Teaching"
        for trial in cases:
            t = trial["task"]
            key = t["id"]
            allowed = [k for k, ok in trial["outcomes"].items() if ok]
            assert len(allowed) == 1
            target = allowed[0]
            parent = choose(cfg, earlier, t)
            new = choose(cfg, earlier + [rule], t)
            if training:
                votes = batch["teaching"]["session"]["answers"][key]
                answers = [(role.title(), votes[role]["choice"]) for role in roles]
            else:
                names.append(key)
                totals["parent"].append(parent == target)
                for k in ("candidate", "solo", "feedback", "copy"):
                    totals[k].append(key in stats[k]["wins"] + stats[k]["preserved"])
                assert totals["candidate"][-1] == (new == target)
                answers = [("Previous", parent), ("Learned", new), ("Copy everywhere", rule["action"])]
            obs = by_id[key]
            if "repeats" in obs:
                seen = obs["repeats"][0]
                assert seen == obs["repeats"][1]
                detail = "Both runs agreed. " + " · ".join(
                    f"{name} stored {v['label']!s}, note " + ("visible" if v["visible"] else "hidden")
                    for name, v in seen.items())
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
    heading = "Tree Ring" if data["name"] == "tree_ring" else "AnTT"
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
    reports = {k: exercise(sample(k)) for k in ("tree_ring", "antt")}
    rows, sections = zip(*(section(reports[k], j, title, caption, note, n)
                           for n, (k, j, title, caption, note) in enumerate(LABELS, 1)), strict=True)
    template = (ROOT / "tools/field_notes.template.html").read_text()
    return template.replace("%%ROWS%%", "".join(rows)).replace("%%SECTIONS%%", "".join(sections)).replace("%%URL%%", BASE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check that the page matches the examples")
    path = ROOT / "docs/learning-lab.html"
    if parser.parse_args().check:
        if not path.is_file() or path.read_text(encoding="utf-8") != build():
            raise SystemExit("Stale walkthrough. Run python3 tools/field_notes.py.")
    else:
        path.write_text(build(), encoding="utf-8")
