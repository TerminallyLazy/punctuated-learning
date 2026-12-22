"""Reproduce issues in the pasted example. No pasted code is executed."""

import ast
import json
import os
import re
import subprocess
import sys
from itertools import product
from math import comb
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)


def note_blocks(path):
    text = Path(path).read_text(encoding="utf-8")
    results = []
    blocks = list(re.finditer(r"^```python\n(.*?)^```", text, re.MULTILINE | re.DOTALL))
    for b in blocks:
        start = text[: b.start()].count("\n") + 2
        status = {"start": start}
        try:
            ast.parse(b[1])
        except SyntaxError as e:
            status.update(error=e.msg, line=start + e.lineno - 1)
        results.append(status)
    # Verify literals only. Do not import code from the document.
    tree = ast.parse(blocks[0][1])
    assignment = next(
        s for s in tree.body if isinstance(s, ast.Assign) and s.targets[0].id == "TASKS"
    )
    tasks = ast.literal_eval(assignment.value)
    assert [t["id"] for t in tasks] == ["sum_even", "dedupe"]
    assert all("expected" in t for t in tasks)
    assert "solve_task(task)" in blocks[0][1]
    return results, tasks


def run(tasks):
    assert tasks[1]["input"] == ["a", "b", "a", "c"]

    def echo_agent(task):
        return {"output": task["expected"], "tokens": 0}

    echo = sum(echo_agent(dict(t))["output"] == t["expected"] for t in tasks)
    # The agent is handed the entire task. The comparison uses the same field.
    ordering = tasks[1]["input"]
    assert sorted(set(ordering)) == tasks[1]["expected"]
    cases = [p for n in range(1, 6) for p in product("abc", repeat=n)]

    def ref(xs):
        return [v for j, v in enumerate(xs) if v not in xs[:j]]

    sortpass = sum(sorted(set(x)) == ref(x) for x in cases)
    stablepass = sum(list(dict.fromkeys(x)) == ref(x) for x in cases)
    ans = []
    for i in range(100):
        # Trusted constant program, with the example's data, to vary Python hash order.
        out = subprocess.check_output(
            [sys.executable, "-c", 'print("".join(list(set(["a","b","a","c"]))))'],
            env={**os.environ, "PYTHONHASHSEED": str(i)},
            text=True,
        )
        ans.append(out.strip())
    # Each row is the fraction right on *two* tests. A four-row mean below .85
    # requires at least two errors. The alternative one-task interpretation needs one.
    rates = {}
    for tests in (1, 2):
        k = 4 * tests
        rates[tests] = {}
        for err in (0.01, 0.05, 0.10):
            rates[tests][err] = sum(
                comb(k, e) * err**e * (1 - err) ** (k - e)
                for e in range(k + 1)
                if (k - e) / k < 0.85
            )
    return {
        "echo_passes": echo,
        "sort_passes_seed": True,
        "total_lists": len(cases),
        "sorted_distinct_passes": sortpass,
        "stable_passes": stablepass,
        "python": sys.version.split()[0],
        "hash_seeds": 100,
        "seeds_passing": ans.count("abc"),
        "per_window_probability_iid": rates,
    }


if __name__ == "__main__":
    # The standalone fixture permits reruns without distributing the original file.
    if len(sys.argv) > 1:
        syntax, tasks = note_blocks(sys.argv[1])
        (OUT / "syntax.json").write_text(json.dumps(syntax, indent=2) + "\n")
        print(syntax)
    else:
        tasks = [
            {"id": "sum_even", "input": [1, 2, 3, 4, 6], "expected": 12},
            {"id": "dedupe", "input": ["a", "b", "a", "c"], "expected": ["a", "b", "c"]},
        ]
    report = run(tasks)
    (OUT / "example.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)
