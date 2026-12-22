"""Check interaction, replay fidelity and navigation. Only the HTML is served on loopback."""

import json
import shutil
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def validate(doc, shots):
    data = doc.read_bytes()
    demo = json.loads((ROOT / "results/demo.json").read_bytes())
    if shots:
        shots.mkdir(parents=True, exist_ok=True)

    class HTML(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=UTF-8")
            self.end_headers()
            self.wfile.write(data)

    with ThreadingHTTPServer(("127.0.0.1", 0), HTML) as server, sync_playwright() as pw:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}/"
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page(viewport={"width": 1280, "height": 910}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on(
            "request",
            lambda r: errors.append("Unexpected request") if not r.url.startswith(url) else None,
        )
        page.goto(url)
        assert not errors, errors
        page.wait_for_selector('[data-ready="yes"]', timeout=5000)
        assert page.locator("#verdict").text_content() == "Withhold"
        page.locator("#known").focus()
        page.keyboard.press("ArrowDown")
        page.wait_for_function(
            'document.getElementById("verdict").textContent==="Tuesday"', timeout=3500
        )
        assert page.url.endswith("#case=2-2-0-0")
        page.reload()
        assert page.locator("#verdict").text_content() == "Tuesday"
        page.goto(url + "#case=1-999-0-0")
        page.wait_for_function('current().join()==="2,1,0,0,0"')
        for i, label in enumerate(
            [
                "Withhold",
                "Tuesday",
                "Two answers",
                "Withhold",
                "Too little space",
                "Tuesday → Wednesday",
            ]
        ):
            page.locator(f'button[data-preset="{i}"]').click()
            assert page.locator("#verdict").text_content() == label
            assert page.locator("button[aria-pressed=true]").count() == 1
        page.evaluate('document.querySelectorAll("details").forEach(d=>d.open=true)')
        for width in (1440, 1280, 1024, 768, 732, 480, 390, 360, 320):
            page.set_viewport_size({"width": width, "height": 940})
            page.evaluate("apply(presets[1])")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
            assert page.evaluate(
                'Array.from(document.querySelectorAll("button,select")).every(x=>x.getBoundingClientRect().height>=44)'
            )
            if shots and width in (1280, 768, 390, 320):
                page.evaluate("window.scrollTo(0,0)")
                page.screenshot(path=shots / f"top-{width}.png")
                if width == 1280:
                    for section in ("retention", "search", "reader", "team", "forget"):
                        page.locator(f"#{section}").screenshot(path=shots / f"{section}.png")
        page.set_viewport_size({"width": 1280, "height": 910})
        observed = page.evaluate("""()=>{
          let r=[];
          for(let c=0;c<6;c++)for(let a=0;a<7;a++)for(let b=0;b<7;b++)for(let d=0;d<2;d++){
            apply([a,b,c,d]);
            const raw=JSON.parse($('raw').textContent);
            const content=raw.context?JSON.parse(raw.context):null;
            if(content&&!content.summary.includes($('verdict').textContent))throw Error('summary mismatch');
            if(!content&&!$('source').textContent.startsWith('No text sent'))throw Error('withheld');
            if(!$('timeline').getAttribute('aria-label'))throw Error('timeline label');
            r.push(raw);
          }
          return r;
        }""")
        assert observed == [demo["packets"][i] for i in demo["cases"]]
        for n in range(0, len(demo["comparisons"]), 200):
            keys = list(demo["comparisons"])[n : n + 200]
            readings = page.evaluate(
                """codes=>codes.map(code=>{
                apply(code.split('-').map(Number));
                const r=JSON.parse($('raw').textContent);
                if(r.status==='ready'){
                    const pair=JSON.parse(r.context);
                    if(pair.points.map(p=>pair.sources[p.source_index].summary.split(' ').at(-1).replace('.','')).join(' → ')!==$('verdict').textContent)throw Error('comparison');
                }
                if(current().join('-')!==code)throw Error('case changed');
                return r;
            })""",
                keys,
            )
            assert readings == [demo["packets"][demo["comparisons"][k]] for k in keys]
        page.locator('button[data-preset="5"]').click()
        assert page.url.endswith("#case=2-3-0-0-4")
        page.reload()
        assert page.locator("#verdict").text_content() == "Tuesday → Wednesday"
        if shots:
            page.evaluate("window.scrollTo(0,0)")
            page.screenshot(path=shots / "paired.png")
        page.select_option("#at", "5")
        assert page.locator("#later").input_value() == "0"
        assert page.locator("#later option:disabled").count() == 5

        def record(k):
            return json.loads((ROOT / "results" / (k + ".json")).read_text())

        storage = record("storage")
        for cap, group in storage["sizes"].items():
            page.select_option("#capacity", cap)
            for topic in ["all", *group["newest"]["by_type"]]:
                page.select_option("#cacheGroup", topic)
                actual = page.locator("#cacheTable td").all_text_contents()
                for j, item in enumerate(group.values()):
                    m = item if topic == "all" else item["by_type"][topic]
                    assert actual[j * 3 + 1 : j * 3 + 3] == [
                        str(m[k]) + " / " + str(m["n"]) for k in ["surviving", "read"]
                    ]
        for size, result in record("exceptions").items():
            page.select_option("#modelSize", size)
            for m in ["pairs", "default", "exception"]:
                page.select_option("#pairMetric", m)
                assert page.locator("#pairChart .val").all_text_contents() == [
                    str(v[m]) + " / 16" for v in result["arms"].values()
                ]
        lessons = record("lessons")
        for key, row in lessons["arms"].items():
            page.select_option("#lessonArm", key)
            assert page.locator("#lessonCard").text_content() == (
                lessons["prefixes"].get(key) or "No lesson added."
            )
            assert f"{row['input']:,}" in page.locator("#lessonCost").text_content()
            for met in ("pairs", "default", "exception", "gap"):
                page.select_option("#lessonMetric", met)
                base = 8 if met == "gap" else 16
                assert page.locator("#lessonChart .val").all_text_contents() == [
                    f"{v[met]} / {base}" for v in lessons["arms"].values()
                ]
        for key, answers in record("copy")["responses"].items():
            page.select_option("#copyVariant", key)
            for state in ("ready", "empty"):
                page.select_option("#copySource", state)
                suffix = "" if state == "ready" else "-gap"
                cells = page.locator("#copyReplies td").all_text_contents()
                assert cells[2::3] == [answers[k + suffix] for k in ("default", "exception")]
                assert cells[1::3] == (
                    ["paper", "foam"] if state == "ready" else ["UNKNOWN", "UNKNOWN"]
                )
        if shots:
            page.select_option("#copyVariant", "last-pink")
            page.locator("#copying").screenshot(path=shots / "copy.png")
        assert page.locator("#withdrawals tr").count() == 6
        assert page.locator("#withdrawals td").all_text_contents().count("Present") == 3
        page.select_option("#ageGroup", "knowledge-update")
        assert page.locator("#keepNum").text_content() == "0 of 72"
        page.select_option("#horizon", "5")
        assert page.locator("#keepNum").text_content() == "72 of 72"
        page.select_option("#ageGroup", "all")
        page.select_option("#horizon", "1")
        assert page.locator("#keepNum").text_content() == "219 of 470"
        for g in page.locator("#queryGroup option").evaluate_all("(ns)=>ns.map(n=>n.value)"):
            page.select_option("#queryGroup", g)
            for metric in ["all_turns", "all_sessions"]:
                page.select_option("#metric", metric)
                for budget in ["512", "2048", "8192"]:
                    page.select_option("#limit", budget)
                    bars = page.locator("#searchChart .val").all_text_contents()
                    assert len(bars) == 7 and "/" in bars[0]
                    if (ROOT / "results/retrieval.json").exists():
                        summary = json.loads((ROOT / "results/retrieval.json").read_text())[
                            "budgets"
                        ][budget]
                        for score, arm in zip(bars, summary.values(), strict=True):
                            s = arm if g == "all" else arm["by_type"][g]
                            assert score == f"{s[metric]} / {s['n']}"
        assert page.locator("#lessons td").all_text_contents()[3:6] == [
            "Six peer examples",
            "11",
            "8",
        ]
        assert not errors, errors
        print(
            "2,352 packets, 42 search, 21 cache, 6 reader, 24 lesson and 14 copying views, 9 layouts, keyboard, case links, controls and zero nonlocal requests passed."
        )
        browser.close()
        server.shutdown()
        thread.join()


if __name__ == "__main__":
    validate(
        Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "memory_lab.html",
        Path(sys.argv[2]) if len(sys.argv) > 2 else None,
    )
