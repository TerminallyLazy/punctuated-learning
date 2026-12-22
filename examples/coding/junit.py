"""Turn independently run JUnit results into verified test-selection feedback."""
import argparse
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from punctuated.contracts import encode, read_json, require, sha
from punctuated.pilot import Pilot


def parse(data, mapping):
    require(0 < len(data) <= 8 * 1024 * 1024, "Unexpected XML size")
    text = data.decode("utf-8")
    require("<!DOCTYPE" not in text.upper() and "<!ENTITY" not in text.upper(), "No XML declarations")
    document = ET.fromstring(text)
    require(document.tag in ("testsuite", "testsuites") and not list(document.iter("error")),
            "Check the build and test setup. A test error is not a measured failure")
    cases = {}
    for test in document.iter("testcase"):
        key = test.get("classname", "") + "#" + test.get("name", "")
        if key not in mapping.values():
            continue
        require(key not in cases and test.find("skipped") is None, "Duplicate or skipped case")
        failures = test.findall("failure")
        require(len(failures) <= 1, "Conflicting failure records")
        cases[key] = bool(failures)
    require(set(cases) == set(mapping.values()), "Missing mapped test")
    return {name: cases[key] for name, key in mapping.items()}


def evaluate(mapping, base, changed, restored):
    require(type(mapping) is dict and len(mapping) >= 2 and
            all(type(v) is str and "#" in v for v in mapping.values()) and
            len(set(mapping.values())) == len(mapping), "Use a unique classname#test for each action")
    recorded, seen = {}, set()
    for stage, paths in (("base", base), ("changed", changed), ("restored", restored)):
        require(len(paths) == 2, "Two fresh executions required at every stage")
        rows = []
        for path in paths:
            require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 8 * 1024 * 1024,
                    "Expected a local regular JUnit report")
            stat = path.stat()
            identity = (stat.st_dev, stat.st_ino)
            require(identity not in seen, "Reused report path or file")
            seen.add(identity)
            data = path.read_bytes()
            rows.append(dict(sha256=sha(data), failed=parse(data, mapping)))
        require(rows[0]["failed"] == rows[1]["failed"], f"Flaky {stage} results")
        if stage != "changed":
            require(not any(rows[0]["failed"].values()), f"Unclean {stage} control")
        recorded[stage] = rows
    return recorded["changed"][0]["failed"], recorded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--id", required=True, help="Previously predicted task ID")
    parser.add_argument("--subject", required=True, help="Unique build or change ID from a trusted runner")
    parser.add_argument("--mapping", type=Path, required=True)
    for name in ("base", "changed", "restored"):
        parser.add_argument("--" + name, type=Path, nargs=2, required=True)
    args = parser.parse_args()
    mapping = read_json(args.mapping)
    outcomes, evidence = evaluate(mapping, args.base, args.changed, args.restored)
    result = Pilot(args.state).feedback(args.id, outcomes, subject=args.subject,
        verifier="junit-paired", evidence=dict(mapping=sha(encode(mapping)), runs=evidence),
        why="A detector must fail twice on the change and pass twice on both controls.")
    print(encode(result).decode().strip())


if __name__ == "__main__":
    main()
