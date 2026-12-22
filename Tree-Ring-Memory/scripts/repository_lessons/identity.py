"""Extension of the continuity probe. Vary only the explicit write-side project label for each name."""

import tempfile

from checks import Fixture

NAMES = ("Delta-Repo", "Acme Tools", "Café.7")
KEY = "inferred_project"


def single(cli, name, explicit):
    with tempfile.TemporaryDirectory(prefix="tree-ring-identity-") as tmp:
        f = Fixture(tmp, cli)
        f.cwd = f.cwd.rename(f.tmp / name)
        f.root = f.cwd / ".tree-ring"
        f.init()

        def add(message, operation, project):
            args = ["--project", project] if project else []
            return f.ok(
                "remember",
                message,
                "--event-type",
                "lesson",
                "--scope",
                "project",
                *args,
                "--agent-profile",
                "worker-a",
                "--workflow-id",
                "earlier",
                "--session-id",
                "earlier-session",
                "--operation-id",
                operation,
                "--source-ref",
                "fixture://" + operation,
            )

        saved = add("Juniper uses amber widgets.", "same", name if explicit else None)
        add("Cobalt widgets stay outside.", "other", "unrelated")
        report = f.ok(
            "integrations",
            "preflight",
            "--harness",
            "codex",
            "--agent-profile",
            "worker-a",
            "--workflow-id",
            "later",
            "--session-id",
            "later-session",
        )
        assert report["state"] == "active" and "Cobalt" not in report["context"]
        label = saved.get("project")
        shape = "missing" if label is None else "literal" if label == name else "alias"
        return {
            "name": name,
            "explicit": explicit,
            "saved_as": shape,
            "found": "Juniper uses amber widgets." in report["context"],
            "decoy_hidden": True,
        }


def check_inferred(cli):
    details = [single(cli, name, False) for name in NAMES]
    states = {row["found"] for row in details}
    # A new mixed case needs its own description. Do not infer a cause.
    if states == {True} and all(row["saved_as"] != "missing" for row in details):
        return {"ok": True, "observed": "inferred_notes_returned", "details": details}
    if states == {False} and all(row["saved_as"] == "missing" for row in details):
        return {"ok": False, "observed": "project_label_missing", "details": details}
    return {"ok": None, "observed": "unclassified_project_result", "details": details}
