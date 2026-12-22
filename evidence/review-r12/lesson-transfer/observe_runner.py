"""Trace the real command entry point. Only the named public test replies can be perturbed."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

if not __debug__:
    raise RuntimeError("Use Python with assertions enabled.")

os.umask(0o077)
trace, target, number, fault, filename, *args = sys.argv[1:]
filename = Path(filename).resolve(strict=True)
number = int(number)
sys.path.insert(0, str(filename.parent))
sys.argv = [str(filename), *args]
events = []
counts = {}
used = 0
real_run = subprocess.run


def watch(frame, event, value):
    code = frame.f_code
    if code.co_filename != str(filename) or event != "call":
        return
    if code.co_name == "capture":
        events.append(["capture", frame.f_locals["selected"]])
    elif code.co_name == "observe":
        events.append(["observe", frame.f_locals["case"]])
    elif code.co_name == "write_trial":
        events.append(["draft", frame.f_locals["report"]["case"], frame.f_locals["previous"]])


def intercept(argv, *a, **kw):
    global used
    command = [str(s) for s in argv]
    if Path(command[0]).name != "tree-ring-lessons":
        return real_run(argv, *a, **kw)
    if any(x in command for x in ("scan", "history", "--allow-unchanged")):
        raise AssertionError("the runner requested a listing or override")
    if "recall" not in command:
        assert "manifest" in command
        return real_run(argv, *a, **kw)
    key = command[command.index("--lesson") + 1]
    assert command[-5:] == ["recall", "--lesson", key, "--bytes", "0"]
    assert "--store" in command
    counts[key] = counts.get(key, 0) + 1
    inject = key == target and counts[key] == number
    if inject:
        used += 1
        if fault in ("suspend", "insert"):
            prefix = command[:-5]
            if fault == "suspend":
                first = next(e for e in events if e[:2] == ["read", key])
                result = real_run(
                    [
                        *prefix,
                        "suspend",
                        "--lesson",
                        key,
                        "--expected",
                        first[3],
                        "--by",
                        "operator",
                        "--reason",
                        "recheck",
                    ],
                    capture_output=True,
                    check=True,
                )
            else:
                draft = Path(trace).parent / "seed" / key
                body = json.loads((draft / "trial.json").read_bytes())
                body.update(source=f"seed/{key}/report.json")
                result = real_run(
                    [*prefix, "record", "--proof", draft / "proof.json"],
                    input=json.dumps(body),
                    text=True,
                    capture_output=True,
                    check=True,
                )
            assert result.returncode == 0
            events.append(["intervening", fault, key])
    result = real_run(argv, *a, **kw)
    assert result.returncode == 0
    row = json.loads(result.stdout)
    assert row["lesson"] == key and row["context"] == "" and row["used_bytes"] == 0
    events.append(["read", key, row["status"], row.get("id"), row["used_bytes"]])
    if not inject or fault in ("suspend", "insert"):
        return result
    if fault == "error":
        result.returncode = 2
        result.stderr = "test read failure"
        result.stdout = ""
        return result
    if fault == "duplicate":
        result.stdout = '{"lesson":"other",' + result.stdout.lstrip()[1:]
        return result
    if fault == "absent_id":
        del row["id"]
    else:
        row.update(
            {
                "wrong_key": {"lesson": "other"},
                "bad_id": {"id": "G" * 64},
                "null_id": {"id": None},
                "short_id": {"id": "a" * 63},
                "missing_with_id": {"status": "missing", "id": None},
                "invalid_status": {"status": "other"},
                "ready": {"status": "ready"},
                "override": {"status": "unchanged_inputs"},
                "text": {"context": "test"},
                "boolean": {"used_bytes": False},
                "nonzero": {"used_bytes": 1},
                "bad_count": {"used_bytes": "0"},
            }[fault]
        )
    result.stdout = json.dumps(row)
    return result


sys.setprofile(watch)
subprocess.run = intercept
try:
    runpy.run_path(str(filename), run_name="__main__")
except (ValueError, RuntimeError) as err:
    allowed = (
        "invalid predecessor response",
        "unusable predecessor",
        "duplicate response field",
        "predecessor changed during capture",
        "test read failure",
    )
    if not used or not any(m in str(err) for m in allowed):
        raise
    events.append(["rejected", next(m for m in allowed if m in str(err))])
    raise SystemExit(73) from None
finally:
    sys.setprofile(None)
    subprocess.run = real_run
    with open(trace, "x") as output:
        json.dump({"events": events, "used": used}, output)
