"""Offline interface smoke test. Serve only the generated file on a disposable local address."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import threading
from playwright.sync_api import sync_playwright
from build_explorer import build, ROOT


def run(shots):
    data = build()
    html = (ROOT / "lesson_lab.html").read_bytes()
    requests = []

    class Local(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)

        def log_message(self, *args):
            pass

    problems = []
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), Local) as srv, sync_playwright() as api:
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        browser = api.chromium.launch(
            executable_path=shutil.which("chromium"),
            headless=True,
            args=["--no-sandbox"],
        )
        try:
            for name, width, height in [
                ("desktop", 1366, 1030),
                ("tablet", 800, 900),
                ("mobile", 390, 844),
                ("small", 320, 700),
            ]:
                page = browser.new_page(viewport={"width": width, "height": height})
                page.set_default_timeout(4000)
                page.on("pageerror", lambda e: problems.append(str(e)))
                page.on("request", lambda req: requests.append(req.url))
                page.goto(f"http://127.0.0.1:{srv.server_port}/")
                assert not problems, problems

                def screenshot(view):
                    if shots:
                        page.screenshot(path=str(shots / (name + "-" + view + ".png")))

                def fit():
                    assert page.evaluate(
                        "document.documentElement.scrollWidth<=innerWidth+1"
                    ), name

                fit()
                screenshot("history")
                assert page.locator("#chronology tbody tr").count() == 2
                assert (
                    page.locator(".tile").count()
                    == len(data["cases"]) * len(data["revisions"])
                    == 250
                )
                assert "3ad0746" in page.locator("#detail").inner_text()
                assert page.locator(".tile.selected").evaluate(
                    "el=>{const b=el.getBoundingClientRect();return b.x>0&&b.right<=innerWidth}"
                )
                if name == "desktop":
                    count = 0
                    for version in ["0.10.1", "0.11.3", "0.19.0"]:
                        page.select_option("#host", version)
                        for key, case in data["cases"].items():
                            if key != "host" and version != "0.19.0":
                                continue
                            expected = case["states"][
                                version if key == "host" else "fixed"
                            ]
                            # The matrix is rebuilt after each selection, so use a fresh element on each click.
                            actual = page.evaluate(
                                """key=>Array.from({length:25},(_,i)=>{
                            const el=document.querySelector('.tile[data-key="'+key+'"][data-index="'+i+'"]');if(el.disabled)return null;
                            el.click();return document.querySelector('#detail').innerText
                            })""",
                                key,
                            )
                            for i, (obs, view) in enumerate(
                                zip(expected, actual, strict=True)
                            ):
                                if not obs:
                                    assert view is None
                                else:
                                    assert data["revisions"][i]["sha"][:7] in view, (
                                        i,
                                        view,
                                    )
                                    assert (
                                        case["after" if obs["ok"] else "before"] in view
                                    )
                                    count += 1
                    print("Checked populated matrix cells", count)
                    seen = 0
                    for k, series in data["episodes"].items():
                        page.locator('button.rowname[data-key="' + k + '"]').click()
                        for i, record in enumerate(series):
                            page.select_option("#attempt", str(i))
                            detail = data["descriptions"][record["id"]]
                            assert (
                                detail["observed"]
                                in page.locator("#trialtext").inner_text()
                            )
                            assert (
                                detail["receipt"]
                                in page.locator("#trialtext").text_content()
                            )
                            seen += 1
                    assert seen == 64
                    print("Checked saved attempts", seen)
                page.locator("#host").select_option("0.11.3")
                page.locator('button[data-pick="host:17"]').click()
                assert "before the provider" in page.locator("#detail").inner_text()
                page.select_option("#host", "0.10.1")
                assert "one call" in page.locator("#detail").inner_text()
                page.locator(".tile.selected").focus()
                page.keyboard.press("ArrowRight")
                assert "d2e18b5" in page.locator("#detail").inner_text()
                page.locator("#host").select_option("0.19.0")
                page.locator('[data-key=continuity][data-index="22"]').click()
                page.locator("[data-next]").click()
                assert "3ad0746" in page.locator("#detail").inner_text()
                page.locator("[data-prev]").click()
                assert "2c34f6e" in page.locator("#detail").inner_text()
                page.locator("[data-view=exercise]").click()
                fit()
                screenshot("exercise")
                for label, item in data["selection"]["items"].items():
                    page.select_option("#editselect", label)
                    assert page.locator("#chosenresult").text_content() == ""
                    assert (
                        data["cases"][item["case"]]["why"]
                        in page.locator("#comparewhy").inner_text()
                    )
                    for test in data["selection"]["options"][item["case"]]:
                        page.locator('[data-option="' + test + '"]').click()
                        assert (
                            "Caught the regression"
                            if test in item["detectors"]
                            else "Missed the regression"
                        ).lower() in page.locator("#chosenresult").inner_text().lower()
                        for n, arm in enumerate(("none", "prior", "revised")):
                            assert (
                                str(item["by_arm"][arm]["catches"]) + " / 3"
                                in page.locator("#chosenresult tbody tr")
                                .nth(n)
                                .inner_text()
                            )
                        fit()
                page.locator("#exercise details summary").click()
                assert page.locator("#exercise details tbody tr").count() == 24
                assert data["rehearsal"]["selected"]["status"] == "no_selection"
                for k in ("procedure", "earlier", "current", "reason"):
                    page.locator(f"[data-handover={k}]").click()
                    assert (
                        page.locator("#handed p").text_content()
                        == data["rehearsal"][k]["quote"]
                    )
                    assert (
                        data["rehearsal"][k]["id"][:12]
                        in page.locator("#handed").inner_text()
                    )
                fit()
                page.locator("[data-view=recovery]").click()
                fit()
                screenshot("recovery")
                for n in range(8):
                    page.locator(f'[data-phase="{n}"]').click()
                    for i, record in enumerate(data["cutoff"]):
                        step = record["report"]["steps"][n if n < 7 else -1]
                        assert (
                            step["status"].replace("_", " ")
                            in page.locator("#phasebody .side").nth(i).inner_text()
                        )
                    fit()
                assert (
                    "Older result served again"
                    in page.locator("#phasebody").inner_text()
                )
                page.locator("[data-view=change]").click()
                fit()
                screenshot("change")
                for n in range(4):
                    page.locator(f'[data-step="{n}"]').click()
                    assert (
                        data["stress"]["steps"][n]["name"]
                        in page.locator("#stepbody").inner_text()
                    )
                    fit()
                page.locator("[data-view=reader]").click()
                fit()
                screenshot("reader")
                assert "0 / 3 correct" in page.locator("#answers").inner_text()
                page.locator("[data-condition=quote]").click()
                assert "3 / 3 correct" in page.locator("#answers").inner_text()
                if name == "desktop":
                    matched = 0
                    for key, record in data["cards"].items():
                        page.select_option("#qselect", key)
                        for mode in [
                            "quote",
                            "no_record",
                            "compact_pair",
                            "current_only",
                        ]:
                            b = page.locator(f"[data-condition={mode}]")
                            if mode not in record["conditions"]:
                                assert b.is_disabled()
                                continue
                            b.click()
                            summary = record["conditions"][mode]
                            assert (
                                page.locator("#answers .quoted p").text_content()
                                == summary["evidence"]
                            )
                            assert (
                                str(sum(r["correct"] for r in summary["rotations"]))
                                + " / 3 correct"
                                in page.locator("#answers").inner_text()
                            )
                            matched += 1
                    print("Verified reader conditions", matched)
                assert (
                    data["fresh"]["free"]["model_answer"]
                    in page.locator("#verbatim").inner_text()
                )
                assert (
                    data["fresh"]["direct"]["quotes"][0]["quote"]
                    in page.locator("#verbatim").inner_text()
                )
                assert page.locator("#fieldselect option").count() == 40
                if name == "desktop":
                    for i, row in enumerate(data["questions"]):
                        page.locator("#fieldselect").select_option(str(i))
                        assert (
                            page.locator("#fieldquestion").text_content()
                            == row["question"]
                        )
                        assert page.locator("#fieldref p").text_content() == (
                            row["reference"] or "Outside the record."
                        )
                        assert page.locator("#fieldanswer p").text_content() == (
                            row["response"] or "No quote returned."
                        )
                        assert page.locator("#fieldanswer.warm").count() == int(
                            row["chosen"] != row["wanted"]
                        )
                    print("Verified 40 field selections")
                page.locator("#verbatim").scroll_into_view_if_needed()
                page.locator("#verbatim").evaluate("(el) => el.scrollIntoView()")
                screenshot("quotation")
                assert "23 / 32" in page.locator("#reader").inner_text()
                assert "21 / 32" in page.locator("#reader").inner_text()
                assert "190.2" in page.locator("#reader").inner_text()
                page.locator("#reader summary").click()
                assert page.locator("#reader details tbody tr").count() == 10
                fit()
                page.locator("[data-view=cadence]").click()
                fit()
                screenshot("timing")
                assert page.locator("#rechecks button").count() == 20
                assert "5" in page.locator("#policyavg table").inner_text()
                for setting in ("age", "first"):
                    page.locator("#ranking").select_option(setting)
                    for mode in ("immediate", "periodic", "triggered"):
                        page.locator(f"[data-schedule={mode}]").click()
                        trial = (
                            data["cadence"]["seed_zero"][mode]
                            if setting == "age"
                            else data["ranking"][mode]["first_example"]
                        )
                        assert page.locator(
                            "#rechecks button em"
                        ).all_text_contents() == [str(len(s)) for s in trial["steps"]]
                        if name == "desktop":
                            for i, checks in enumerate(trial["steps"], 1):
                                page.locator(f"[data-arrival='{i}']").click()
                                names = [
                                    "a0lite " + k.split("@")[1]
                                    if "@" in k
                                    else data["cases"][k]["short"]
                                    for k in checks
                                ]
                                assert page.locator(
                                    "#ran"
                                ).text_content() == "Checked · " + (
                                    " · ".join(names) or "None"
                                )
                        fit()
                if name == "desktop":
                    print("Verified 120 schedule cells")
                page.locator("[data-view=operate]").click()
                fit()
                screenshot("local")
                assert "limit of 203" in page.locator("#operate").inner_text()
                assert (
                    page.locator("#operate table").first.locator("tbody tr").count()
                    == 14
                )
                assert (
                    page.locator("#operate table").nth(1).locator("tbody tr").count()
                    == 7
                )
                assert (
                    "changed after delivery"
                    in page.locator("#operate table").nth(1).inner_text()
                )
                assert (
                    page.locator("#operate table").last.locator("tbody tr").count() == 4
                )
                page.close()
                print("Verified", name, width, height)
            # Use the exact HTML in an offline context without relying on a browser's file URL policy.
            page = browser.new_page(viewport={"width": 1180, "height": 880})
            page.on("pageerror", lambda e: problems.append(str(e)))
            local = []
            page.on("request", lambda req: local.append(req.url))
            page.context.set_offline(True)
            page.set_content(html.decode())
            for tab in [
                "history",
                "exercise",
                "recovery",
                "change",
                "reader",
                "cadence",
                "operate",
            ]:
                page.locator("[data-view=" + tab + "]").click()
                assert page.locator("#" + tab).is_visible()
            assert local == [], local
            page.close()
            print("Verified standalone HTML with networking disabled")
            assert not problems, problems
            assert all(u == f"http://127.0.0.1:{srv.server_port}/" for u in requests), (
                requests
            )
        finally:
            browser.close()
            srv.shutdown()
            thread.join()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--shots", type=Path)
    run(p.parse_args().shots)
