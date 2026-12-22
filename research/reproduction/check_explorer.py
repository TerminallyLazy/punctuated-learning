"""Optional headless UI checks. The local server only exposes this research folder."""

import argparse
import json
import shutil
from math import isclose
from pathlib import Path

from playwright.sync_api import sync_playwright

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("--screenshots", type=Path)
cli.add_argument("--chromium", default=shutil.which("chromium"))
options = cli.parse_args()
if options.screenshots:
    options.screenshots.mkdir(parents=True, exist_ok=True)
root = Path(__file__).resolve().parent.parent


def load(p):
    return json.loads((root / "reproduction" / "results" / p).read_text())


import functools
import http.server
import threading

server = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
)
threading.Thread(target=server.serve_forever, daemon=True).start()
f = f"http://127.0.0.1:{server.server_port}/peer_explorer.html"

with sync_playwright() as engine:
    b = engine.chromium.launch(executable_path=options.chromium)
    page = b.new_page(viewport={"width": 1360, "height": 900}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(f)
    assert not errors, errors
    page.wait_for_selector('[data-ready="yes"]', timeout=4000)
    for w in (1440, 820, 720, 390, 360, 320):
        page.set_viewport_size({"width": w, "height": 920})
        if options.screenshots:
            page.screenshot(path=str(options.screenshots / f"width{w}.png"), full_page=True)
        assert page.evaluate("document.body.scrollWidth <= innerWidth"), w
        assert page.locator("#readout strong").text_content() == "12 of 116 primary misses"
    costs = load("shadow_trial.json")
    for seq in costs["immediate"]["timelines"]:
        for carry in (True, False):
            page.select_option("#order", seq)
            page.locator("#carry").set_checked(carry)
            schemes = [
                "immediate",
                "two_misses",
                "periodic_banked" if carry else "periodic_expiring",
            ]
            expected_rows = [costs[k]["timelines"][seq] for k in schemes]
            assert page.locator("#attempts .number").all_text_contents() == [
                str(v) for row in expected_rows for v in row["proposals"]
            ]
            assert page.locator("#attempts .end").all_text_contents() == ["Score"] + [
                str(row["followup"]) + " / 12" for row in expected_rows
            ]
            assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.click("#all")
    assert page.locator("#pairScore").inner_text() == "12 / 12"
    assert (
        page.locator("#pairSpend").inner_text() == "8"
        and page.locator("#soloSpend").inner_text() == "6"
    )
    assert "0110" in page.locator("#learning").inner_text()
    page.reload()
    assert page.locator("#pairScore").inner_text() == "12 / 12"
    page.click("#reset")
    assert page.locator("#pairScore").inner_text() == "Deferred"
    assert page.locator("#pairSpend").inner_text() == "0"
    for state in range(16):
        visible = page.evaluate(
            "n=>{setExamples(n);return [...document.querySelectorAll('#rules span:not(.out)')].map(s=>s.textContent)}",
            state,
        )
        assert len(visible) == 2 ** (4 - state.bit_count()) and "0110" in visible
        assert all(all(t[i] == "0110"[i] for i in range(4) if state & (1 << i)) for t in visible)
    page.set_viewport_size({"width": 1024, "height": 820})
    assert "90.55%" in page.locator("#margin").text_content()
    assert "$6.61" in page.locator("#cost").text_content()
    page.locator("details").nth(1).locator("summary").click()
    page.locator("#accuracy").focus()
    page.keyboard.press("End")
    assert "+12.00" in page.locator("#margin").text_content()
    page.keyboard.press("Home")
    assert "−115.00" in page.locator("#margin").text_content()
    page.click('[data-cat="01"]')
    assert page.locator("#links a").count() == 12
    page.click("#swap")
    assert page.locator('[data-cat="01"] b').inner_text() == "115"
    page.click("#more")
    assert page.locator("#links a").count() == 48
    page.select_option("#block", "10")
    page.select_option("#rho", "0.5")
    page.locator("#err").focus()
    page.keyboard.press("ArrowRight")
    page.reload()
    assert (
        page.locator("#block").input_value() == "10" and page.locator("#err").input_value() == "6"
    )
    assert page.locator("#b").input_value() == "1" and page.locator("#a").input_value() == "8"
    assert page.locator("#rho").input_value() == "0.5"
    page.goto(f + "#a=1&b=1&c=wrong&r=0&n=33&p=500")
    page.wait_for_timeout(30)
    assert page.locator("#b").input_value() == "8" and page.locator("#block").input_value() == "25"
    allpairs = page.evaluate("""()=>{const counts=[];for(let i=0;i<11;i++) for(let j=0;j<11;j++)if(i!==j){
 $('a').value=String(i);$('b').value=String(j);compare();counts.push([...document.querySelectorAll('#cats b')].map(t=>+t.textContent))
 }return counts}""")
    for actual, row in zip(allpairs, load("peers.json")["matrix"], strict=True):
        expected = [row[k] for k in ("both", "only_primary", "only_peer", "neither")]
        assert actual == expected, (actual, expected)
    for k, v in load("replay.json").items():
        page.select_option("#block", k)
        assert page.locator(".spend").all_text_contents() == [
            "$" + format(i, ".2f") for i in load("economics.json")["timing"][k].values()
        ]
        assert page.locator("#timing b").all_text_contents() == [
            format(j["expected"], ".2f") for j in v["policies"].values()
        ]
    for r, values in load("alarms.json").items():
        for key, n, p in [
            ("stable_100", 100, 0.05),
            ("persistent_10", 10, 0.25),
            ("persistent_20", 20, 0.25),
        ]:
            for name, mode in [("draft", True), ("blocks", False)]:
                q = page.evaluate("arr=>probability(...arr)", [n, p, float(r), mode])
                assert isclose(q, values[key][name], abs_tol=1.0e-11)
    print(
        "110 ordered pairs, three budgets with prices, 18 risks, 16 lesson states, 12 scheduling scenarios, selection controls and six widths passed. Errors",
        errors,
    )
    assert not errors
    b.close()
server.shutdown()
server.server_close()
