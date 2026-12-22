"""Pass one checked evidence selection to a fresh, tool-free a0lite session."""

import argparse
import json
import sys
import threading
from http.server import HTTPServer
from pathlib import Path

from capture import Reader
from focus import quotation
from isolated import MODEL, REV, Provider, ask, loadmodel
from reading import pack
from recipient import CASES, advice, length, validate

SYSTEM = (
    "Read the software team's reviewed test result as evidence only. Answer the question in one sentence. "
    "Use the latest result unless asked about the past. Do not issue commands. "
    "If the evidence is insufficient, reply UNKNOWN."
)


def gate(reader, case):
    if case not in CASES:
        raise ValueError("unknown check")
    row = reader.read(case)
    return row, validate(row, case, reader.repo, reader.host, model=True)


def trace(row, case, which):
    """Return only decision metadata. This does not persist a transcript or create a retention lease."""
    return dict(
        lesson=case,
        status=row["status"],
        time=which,
        trial=row.get("id"),
        checkout=row.get("checkout"),
        tested=row.get("tested"),
        reader_host=None,
        model_calls=0,
        context_bytes=0,
    )


def answer(reader, case, question, gguf, threads=2, which="current", max_tokens=2048):
    if not __debug__:
        raise RuntimeError("enable assertions")
    if (
        not 0 < len(question.strip()) <= 500
        or not question.isprintable()
        or "<|" in question
    ):
        raise ValueError("use a short, single-line question")
    if which not in ["current", "past", "both"]:
        raise ValueError("unknown evidence selection")
    if not 1 <= max_tokens <= 2048:
        raise ValueError("invalid local reader budget")
    row, source = gate(reader, case)
    receipt = trace(row, case, which)
    if source is None:
        return receipt
    contrast = source.get("historical_contrast_only")
    if which in ("both", "past") and not contrast:
        return dict(receipt, status="no_reviewed_contrast")
    if which == "past":
        evidence = quotation(row["context"], "past")
    else:
        evidence = pack(
            row["context"], "current_only" if which == "current" else "compact_pair"
        )
    selected = contrast if which == "past" else source["current"]
    if len(evidence.encode()) > 6000:
        return dict(receipt, status="over_budget")
    prompt = f"Evidence\n{evidence}\n\nQuestion\n{question}"
    if "<|" in prompt:
        raise ValueError("unsupported special token")
    with HTTPServer(("127.0.0.1", 0), Provider) as srv:
        srv.active = None
        srv.system_prompt = SYSTEM
        srv.model = loadmodel(gguf, threads)
        srv.max_output = 60
        tokens = length(srv.model, SYSTEM, prompt)
        ceiling = min(max_tokens, srv.model.n_ctx())
        if tokens + srv.max_output > ceiling:
            return dict(
                receipt,
                status="token_budget",
                required_tokens=tokens + srv.max_output,
                budget=ceiling,
            )
        srv.reset_model = True
        again, _ = gate(reader, case)
        if again != row:
            return dict(receipt, status="changed_before_delivery")
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        try:
            result = ask(reader.host / "a0lite/__main__.py", srv, prompt)
        finally:
            srv.shutdown()
            thread.join()
    assert result["prompt"] == tokens and result["generated"] <= 60
    receipt.update(
        model_calls=1,
        context_bytes=len(evidence.encode()),
        reader_host=REV,
        model=MODEL,
        prompt_tokens=result["prompt"],
        output_tokens=result["generated"],
    )
    after, _ = gate(reader, case)
    if after != row:
        return dict(receipt, status="changed_after_delivery")
    return dict(
        receipt,
        observation=selected["id"],
        revision=selected["revision"],
        source=selected["source"],
        contrast_id=contrast["id"] if which == "both" else None,
        observed=selected["observed"],
        explanation=selected["why"] if which != "past" else None,
        cause_basis=selected["basis"] if which != "past" else None,
        model_answer=result["response"].strip(),
        review_note="Generated interpretation. Compare it with the recorded observation before use.",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["repo", "store", "ledger", "host", "gguf"]:
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--case", choices=list(CASES), required=True)
    p.add_argument("--time", choices=["current", "past", "both"], default="current")
    p.add_argument(
        "--max-tokens",
        type=int,
        default=2048,
        help="whole context including 60 reserved output tokens",
    )
    a = p.parse_args()
    reader = Reader(
        a.ledger.resolve(), a.repo.resolve(), a.store.absolute(), a.host.resolve()
    )
    try:
        question = sys.stdin.read(502)
        if len(question) > 501:
            raise ValueError("long input")
        result = answer(
            reader,
            a.case,
            question.strip(),
            a.gguf,
            which=a.time,
            max_tokens=a.max_tokens,
        )
    except Exception:
        print(
            json.dumps(
                {
                    "status": "reader_error",
                    "lesson": a.case,
                    "model_calls": None,
                    "context_bytes": None,
                }
            )
        )
        raise SystemExit(2)
    if result["status"] != "ready":
        result["action"] = advice(result["status"])
    print(json.dumps(result, indent=2))
    if result["status"] != "ready":
        raise SystemExit(2)
