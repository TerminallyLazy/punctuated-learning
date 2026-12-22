"""Rebuild the measurements from the included outputs. Narrative is fixed to this run."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "results"


def load(k):
    return json.loads((OUT / f"{k}.json").read_text())


SEARCH = dict(
    recent="Recent first",
    bm25="BM25",
    dense="MiniLM",
    hybrid="Hybrid",
    short="MiniLM, short key",
    short_hybrid="Hybrid, short key",
    diverse="Diverse sessions",
)
CACHE = dict(
    newest="Newest",
    sessions="Rotate sessions",
    bands="Rotate ages",
    speaker="User first",
    both="Rotate ages, user first within age",
)
READ = dict(
    history="Available history",
    latest="Newest row",
    resolved="Resolved JSON",
    enforced="Host skips unsupported calls",
    compact="Compact follow-up",
)


def pct(f):
    return f"{f * 100:.1f}%"


def figure(x):
    return f"{x:,}"


def comparison(x):
    lo, hi = x["interval_pp"]
    return f"{x['gains']} gained, {x['losses']} lost and {x['ties']} tied. The change was {x['difference_pp']:+.2f} percentage points (95% descriptive interval {lo:+.2f} to {hi:+.2f})"


def make():
    parts = []

    def paragraph(x):
        parts.append(x.strip() + "\n")

    def table(cols, rows):
        def line(r):
            assert len(r) == len(cols)
            return "| " + " | ".join(map(str, r)) + " |"

        paragraph(
            "\n".join(
                [line(cols), line(["---"] + ["---:"] * (len(cols) - 1)), *[line(r) for r in rows]]
            )
        )

    age, search, cache = map(load, ["retention", "retrieval", "storage"])
    reader, warm, exc = map(load, ["reader", "reader_warm", "exceptions"])
    a = search["budgets"]["2048"]
    paragraph("""# What survived, what was found and what the reader used

**Local experiments · 21 December 2026**  
[Lab](memory_lab.html) · [Design](working_design.md) · [Evidence](evidence.md) · [Reproduce](REPRODUCE.md)

**Use rings to locate and review records. Give every decision its own validity and permission checks.** On this benchmark a fixed seven-day cutoff destroyed much of the marked history. Equal-turn rotation through age bands did little at the same storage limit. Semantic search helped in combination with keyword search, but even the strongest planned search at the main budget missed part of the evidence for 112 questions. A more concise display helped a small reader on simple schedules. Performance fell sharply when two conditions shared the same source.

The comparison units below are distinct. The public study measures message coverage, the local reader trials score answers, the scripted host probes check delivery, and the teaching tests score topic suggestions or new answers in isolation. Adding those scores together would be misleading.

## 1. Retention ceilings

[Input audit](results/retention.json) · [Plan](experiments/plan.md) · [Pinned files](experiments/inputs.py)

I processed all 500 cleaned LongMemEval-S questions, comprising 23,867 session occurrences and 246,750 message occurrences. No external model received these texts. This public, constructed collection is different from one user's everyday history. Counts include repeated distractors. A total of 190,015 unique strings, including questions, were encoded locally. No user repository text was used to fit an embedding model.

Thirty IDs ending in `_abs` are unanswerable and kept outside coverage denominators. On 470 answerable questions the file labels 886 turns with `has_answer=true`. A complete hit requires **every** marked message to survive intact, including when some appear redundant. A hit in every listed session is a second metric, satisfied even if the system chose the wrong turn. Thirteen histories have duplicate session IDs. We count sessions by label and messages by position.

The clock time on 1,475 sessions falls after its query, including marked evidence for 40 answerable questions. None falls on a later date. The exercise uses calendar days and breaks ties by position. A window of seven days includes the query day and the previous six days. It is a hypothetical blanket cutoff over source histories. Tree Ring does not assign that lifetime to all records.""")
    table(
        [
            "Window",
            "Characters kept",
            "Marked messages / 886",
            "Complete / 470",
            "Aligned / 438",
            "Updates / 72",
        ],
        [
            [
                "All" if r["days"] is None else str(r["days"]) + " d",
                pct(r["fraction_characters"]),
                r["marked_kept"],
                r["all_marked"],
                age["aligned"][i]["all_marked"],
                age["by_type"]["knowledge-update"][i]["all_marked"],
            ]
            for i, r in enumerate(age["all"])
        ],
    )
    paragraph("""The seven-day rule kept just over half the source characters but zero complete knowledge-update histories. At 30 days it kept 28 of 72 update histories. The oldest required evidence by these labels was 286 days old. **This does not establish a 286-day retention requirement.** A correct current answer may require only the newer statement. The stricter measure is useful for change questions, attribution and audits. A retention limit mandated by the owner still applies.

## 2. Search under a common prompt budget

[All 10,500 selections](results/retrieval.csv) · [Aggregates](results/retrieval.json) · [Piece counts](results/corpus.json)

The ranker sees the question text and its own history only. It receives no category, target, source labels or answer flags. The MiniLM model is a pinned quantized ONNX release, with one string per invocation, mean pooling and normalized output. Indexing uses up to 254 WordPieces per message, or 46 for short keys. The same question vector is used throughout. BM25 uses complete message text. Hybrid adds their reciprocal ranks with offset 60. Positive lexical matches alone get lexical rank. Each budget charges a date and role plus all untruncated text. Skip a message that cannot fit and keep searching. This is a common tokenizer unit, separate from actual Qwen token counts and Tree Ring bytes.

**Complete marked messages by budget**. Each cell in the first three columns is out of 470. Other columns describe the 2,048-piece condition. Mean recall averages the fraction of marked turns per question. The last two columns give actual input use and the median number of whole messages.""")
    table(
        [
            "Policy",
            "512",
            "2,048",
            "8,192",
            "All sessions",
            "Mean recall",
            "Mean pieces",
            "Median turns",
        ],
        [
            [
                label,
                *[search["budgets"][b][k]["all_turns"] for b in ("512", "2048", "8192")],
                a[k]["all_sessions"],
                pct(a[k]["mean_turn_recall"]),
                f"{a[k]['mean_used']:,.1f}",
                a[k]["median_turns"],
            ]
            for k, label in SEARCH.items()
        ],
    )
    paragraph("""The best possible selector could fit every marked message for 457 questions at 512 pieces and all 470 at the other two limits. Hybrid was one behind BM25 at 512. At 2,048 the gain over BM25 was 21 questions, while MiniLM alone was 16 below BM25. A semantic-only replacement is poorly supported here.

Shortening the semantic input cut the sum of per-occurrence message-key lengths from 33,343,546 to 9,909,324 pieces, before boundary tokens. It kept the 384-dimensional vectors and original messages the same size. The full lexical index was also retained. This figure is neither disk savings nor measured runtime savings. A prefix can discard evidence that matters to search, even when the document remains intact.

All seven methods returned text for all 30 unanswerable questions at every budget. Text may be useful to rule out a claim, so this cannot be scored as a hallucination rate. A search result alone is weak evidence for answering.

### The three planned contrasts

The unit is a paired question at 2,048 pieces. Each gain counts a complete source set found only by the first policy, each loss only by the second. Intervals resample the 470 differences 10,000 times using seed 20261221. Repeated histories, synthetic dates and shared construction patterns limit interpretation. These intervals describe sensitivity to this question mix. They provide no confidence about a private deployment.""")
    for key, label in [
        ("hybrid minus bm25", "Hybrid versus BM25"),
        ("short_hybrid minus hybrid", "Short hybrid versus hybrid"),
        ("diverse minus hybrid", "Diverse sessions versus hybrid"),
    ]:
        paragraph(f"* **{label}.** {comparison(search['primary_paired'][key])}.")
    paragraph("""### Breakdown at 2,048 pieces

The last row restricts analysis to the 438 histories where turn labels and answer session IDs agree. The 32 discrepancies have a listed session without a marked turn. The main conclusion about keyword plus semantic search survives this check. Subgroup comparisons are exploratory.""")
    fields = ["bm25", "dense", "hybrid", "short_hybrid", "diverse"]
    types = list(a["hybrid"]["by_type"])
    table(
        ["Question group", "N", "BM25", "MiniLM", "Hybrid", "Short hybrid", "Diverse"],
        [
            [
                kind,
                a["hybrid"]["by_type"][kind]["n"],
                *[a[k]["by_type"][kind]["all_turns"] for k in fields],
            ]
            for kind in types
        ]
        + [["Aligned only", 438, *[a[k]["aligned"]["all_turns"] for k in fields]]],
    )
    paragraph("""### When finding the right session misleads

[Follow-up plan](experiments/neighbor_plan.md) · [Per question](results/neighbors.csv) · [Miss audit](results/adjacency.json)

Diverse retrieval takes a first hybrid match from each session before offering any session a second turn. It found every listed session on 445 questions. On 281 of those, at least one marked message was still missing. Of 422 missed messages in this group, 404 were user messages. Just 55 of the 281 had **all** missing turns immediately adjacent to a selected message in the same session.

I reused these cases for a follow-up. After each anchor I proposed one neighbor before continuing. An exchange chooses the adjacent assistant reply to a user message or the preceding user prompt for an assistant message. No crossing between sessions, repeated positions or budget increase. Each turn still has to fit individually. Gains and losses below are relative to the unexpanded version of the same order.""")
    table(
        ["Order and expansion", "Complete / 470", "All sessions", "Gains", "Losses", "Mean pieces"],
        [
            [
                f"{control.title()}, {name}",
                x["all_turns"],
                x["all_sessions"],
                x["gains"],
                x["losses"],
                f"{x['mean_used']:,.1f}",
            ]
            for control, rows in load("neighbors").items()
            for name, x in rows.items()
        ],
    )
    paragraph(
        """Adding an exchange recovered some of the diverse policy's loss. It reduced the stronger hybrid result from 358 to 334. Blindly expanding the neighborhood displaces other evidence. A specific reason to reopen an episode, such as an unresolved reference or a required exception, would merit its own trial."""
    )
    paragraph("""## 3. Which messages get fast storage?

[Cache plan](experiments/storage_plan.md) · [7,050 observations](results/storage.csv) · [Speaker audit](results/speakers.json)

A second study isolated space from blanket expiration. The cache chose whole messages from a snapshot **before seeing the question**, with slower authorized sources still available for rebuilding. It could see date, position, speaker, session boundary and size. Within each cache we recomputed lexical statistics and hybrid ranks and allowed 2,048 pieces for reading. As a consistency check, uncapped results matched the original hybrid run for each question.

Age rotation takes turns from groups aged 0 to 6, 7 to 34 and 35+ calendar days. It gives each group one turn at a time, regardless of message size. Session rotation starts with the newest message from each session and circles back. The cutoffs approximate time groups. This is a test of cache order, separate from upstream maintenance.

Each result is the number out of 470 for which all marked messages survived. The **stored** column counts complete sets in fast storage. The **sent** column counts complete sets that also reached the reader. The last column is the share of available source pieces stored, including headers.""")
    table(
        ["Capacity", "Priority", "Stored", "Sent", "Mean stored", "Source kept"],
        [
            [
                figure(int(cap)),
                label,
                rows[k]["surviving"],
                rows[k]["read"],
                f"{rows[k]['mean_used']:,.1f}",
                pct(rows[k]["proportion"]),
            ]
            for cap, rows in cache["sizes"].items()
            for k, label in CACHE.items()
        ],
    )
    for key, label in [
        ("bands minus newest", "Age rotation versus newest"),
        ("both minus speaker", "Age rotation with user priority versus user priority alone"),
    ]:
        block = cache["primary_paired"][key]
        paragraph(
            f"**{label}, 32,768 pieces.** In storage, {comparison(block['surviving'])}. After search, {comparison(block['read'])}."
        )
    b = cache["sizes"]["32768"]
    paragraph(
        """**Who loses at the main capacity?** The benchmark strongly rewards saving what users say. Out of 886 marked turns, 832 came from the user, although only 114,902 of 231,606 answerable-history messages were from users. For 416 questions the marked sources were entirely on the user side, for 51 entirely on the assistant side, and for three on both. Counts below are complete hits **after** search."""
    )
    table(
        [
            "Type",
            "N",
            "Newest",
            "Sessions",
            "Age groups",
            "User first",
            "Age + user",
            "No cache cap",
        ],
        [
            [
                kind,
                a["hybrid"]["by_type"][kind]["n"],
                *[b[k]["by_type"][kind]["read"] for k in CACHE],
                a["hybrid"]["by_type"][kind]["all_turns"],
            ]
            for kind in types
        ],
    )
    paragraph("""On aggregate the user-first cache delivered 362 complete sets, four more than hybrid search over all sources. Filtering the corpus changes ranking and removes distractors. But the assistant-focused slice fell from 55 to 17 of 56. A policy that deletes assistant decisions on this evidence would be a serious mistake. Evaluate different contributors and costly exceptions separately, and reserve storage for verified outcomes regardless of speaker. These are snapshots. No claim is made about streaming maintenance, irreversible deletion, encryption overhead or backup costs.

## 4. Can the model use the correct evidence?

[Reader plan and amendment](experiments/reader_plan.md) · [Initial run](results/reader_warm.json) · [Rerun](results/reader.json)

Five rotations of weekdays, two phrasings and six situations yielded 60 paired items. Thirty should have a weekday. Ten each should have no known report, conflicting reports or a gap. The authorized project, topic and both query times were supplied. The Rust packet was checked against the fixture before inference. Private decoys never appeared. A0 Lite 0.19.0 ran a new isolated pipe process per case with a fixed system message and no tools. It received a controlled user message through a local Qwen2.5-0.5B-Instruct Q4_K_M reader. This tests delivery and reading with model inference. The normal memory plugin and its activation receipts were exercised separately.

**Procedural correction.** In the first 180 calls two of ten identical current-date prompts gave different responses. The first process reused the inference server’s prefix cache. I reran the three original views with identical inputs, resetting the state, key/value cache and seed for every completion. I also added a compact view after looking at errors. The rerun had 166 distinct prompt hashes across 240 calls, with zero disagreements among repeated inputs. This does not establish cache reuse as the sole cause of the original discrepancy.

The scoring rule accepts a single weekday or UNKNOWN with case, surrounding whitespace and one trailing period ignored. Invalid responses count as errors. A reader that always returns UNKNOWN scores 30/60. The host row is calculated from the resolved responses. When the host has no admissible evidence it skips inference and supplies UNKNOWN, so that row adds no model calls.""")

    def reader_rows(summary):
        return [
            [
                READ[k],
                x["answered_correct"],
                x["abstained_correct"],
                x["correct"],
                x["calls"],
                figure(x["input"]),
                figure(x["output"]),
            ]
            for k, x in summary["arms"].items()
        ]

    heading = [
        "Rerun",
        "Weekday / 30",
        "Abstain / 30",
        "Total / 60",
        "Calls",
        "Input tokens",
        "Output",
    ]
    table(heading, reader_rows(reader))
    paragraph("""Reading resolved JSON gained 23 cases and lost six versus the available history, largely because it stopped guessing when the source was missing. Positive accuracy fell to **1/30**. Gating saved 30 calls without changing the total because the model already handled all empty resolved inputs. The compact view gained 28 and lost zero versus resolved JSON, using 29.2% fewer total input tokens. It kept the original statement and source ID, reference, arrival date and endpoints. It changed formatting, order and the metadata presented. The host retained the validated envelope. The comparison cannot attribute the gain to shortening alone.

**By situation**, each cell is out of ten. A recent answer cannot stand in for an older one.""")
    kinds = ["earlier", "boundary", "current", "lag", "conflict", "gap"]
    table(
        ["View", *kinds],
        [
            [READ[k], *[x["by_case"][name]["correct"] for name in kinds]]
            for k, x in reader["arms"].items()
        ],
    )
    paragraph("**Original run retained for comparison.** Do not pool this with the rerun.")
    table(["Initial run", *heading[1:]], reader_rows(warm))
    paragraph("""### Reading an exception

[New task plan](experiments/exception_plan.md) · [Scores](results/exceptions.json) · [Case definitions](experiments/exceptions.py)

A single weekday can be copied. To test conditional use I created 16 new records about pickup stations, meeting rooms, label colors and report formats. Each names an ordinary value and a different exception. For example, the usual pickup station is Elm, while a parade moves pickup to Pine. Ask two questions on the same date and source, one per condition. A pair scores only when **both** are right. The earlier report and a private decoy must remain out of the record. Eight more questions have no admissible input.

For each size of Qwen2.5-Instruct Q4_K_M there were 120 new local calls, 104 distinct inputs and zero repeated-input disagreements. All three displays had identical empty-input controls. Both compact versions retained the full source wording. The order of the statement and provenance was swapped. The order of the clauses within the statement varied across records, confounded with the selected values. All tests are authored, related cases from one researcher.""")
    display = {"full": "Full JSON", "compact": "Statement last", "first": "Statement first"}
    table(
        [
            "Reader and display",
            "Both / 16",
            "Default / 16",
            "Exception / 16",
            "Gap / 8",
            "Input tokens",
            "Output",
        ],
        [
            [
                m + " · " + display[k],
                v["pairs"],
                v["default"],
                v["exception"],
                v["gap"],
                figure(v["input"]),
                v["output"],
            ]
            for m, x in exc.items()
            for k, v in x["arms"].items()
        ],
    )
    paragraph(
        """The statement-last view saved 36.1% of total input tokens. The smaller model gained four pairs and lost two versus full JSON. The larger gained four and lost one. Reversing the compact order improved the smaller model by one pair and cost the larger four. The two serializations differ by one token per nonempty input as well as order. The small model's 29/30 weekday result cannot be generalized to conditions. The larger model still got two empty cases wrong in each view and misapplied two defaults in the statement-last view. No automated consequential action should depend on these readers alone."""
    )
    paragraph("""## 5. Did the team lesson transfer?

[Teaching plan](experiments/route_plan.md) · [First wave](results/routing.json) · [Second wave](results/transfer.json)

These are simulated contributions with real embedding scores. The same author wrote all prompts and lesson candidates. No independent peer or external design reviewer took part. The eight-topic router suggests a subject using a proposed cosine threshold of 0.50 and a required lead of 0.06. It cannot grant access. The lexical baseline uses the same thresholds on a different scale and is a weak sanity check.

**Wave 1.** A fixed script offered eight aliases, one for each topic. After practice misses triggered one review, only a billing-day alias met the local improvement rule. Correct in-scope suggestions increased from 9/16 to 10/16 on practice with the same false suggestions. On 24 new in-scope queries, both original and revised dense policies got 14 right and missed ten. Both wrongly suggested a topic on 6/12 queries requiring clarification. A simulated digest-day endpoint issued four exact reads, two appropriate and two inappropriate. It knew the authorized topic but did not verify that the question asked for that property. The candidate was rejected.

**Wave 2.** I retired the first checks and reused six false suggestions as development examples. A proposed rule vetoes any otherwise eligible match closely resembling a negative example. I tested 24 new in-scope and 24 new negative prompts, 12 deliberately related to the previous mistakes. The random-six policy below averages all 38,760 equal-size choices from the 20 prior negative examples. The other two alternative policies are fixed.""")
    t = load("transfer")

    def transfer_line(k, label):
        def get(n):
            return t[k][n] if k != "random_six" else round(t[k][n]["mean"], 2)

        return [
            label,
            *[get(n) for n in ("hit", "wrong_topic", "near_false", "other_false", "false_match")],
        ]

    table(
        [
            "Veto examples",
            "Right / 24",
            "Wrong topic / 24",
            "Related false / 12",
            "Other false / 12",
            "All false / 24",
        ],
        [
            transfer_line(k, v)
            for k, v in [
                ("no_veto", "None"),
                ("targeted", "Six targeted"),
                ("random_six", "Random six, mean"),
                ("all_examples", "All twenty"),
            ]
        ],
    )
    paragraph("""The targeted examples prevented six negative false matches but removed six good suggestions. One wrong in-scope topic remained. This fails the predeclared illustration’s release rule. Had the cost of a false match been much higher than a missed suggestion, the trade could be valuable for *suggestions*. It is still inadequate for autonomous disclosure. The examples are tests worth retaining. There is no evidence here of an advantage for independent teams or any particular release frequency.

### Teaching from previous model outputs

[Local plan](experiments/lesson_plan.md) · [Cases and examples](experiments/lessons.py) · [Transport amendment](experiments/lesson_amendment.md) · [Raw 0.5B](results/lesson_0.5B.jsonl) · [Raw 1.5B](results/lesson_1.5B.jsonl) · [Results](results/lessons.json)

The 16 exception sources above became development data. The 0.5B reader repeated one color on both questions for two shipment labels that the 1.5B reader handled correctly. Both models succeeded on two other shipment labels. I derived a peer example card from the larger model’s two exclusive wins and an own card from two successes of the smaller one. Each card retained two statements and their four verified answers. Replacing the colors with a single placeholder makes the cards identical. The two teaching sources differ only in value words. The larger reader had no role at test time except in the separate reference condition.

I asked the reader about four new properties in fresh, tool-free a0lite sessions. The host resolved the exact dated record or returned an empty list. The 16 pairs cover entry gates, packaging materials, reception desks and typefaces. Eight more queries test refusal when the source is missing. Each row covers those 40 identical questions in shuffled order. The first five use Qwen2.5 0.5B. The final row uses its 1.5B counterpart. The warning points out the repeated-answer error. The written rule explicitly distinguishes a default, an exception and missing evidence.""")
    lessons = load("lessons")
    labels = {
        "bare": "No lesson",
        "own": "Own examples",
        "peer": "Peer examples",
        "rule": "Written rule",
        "diagnosis": "Peer + warning",
        "larger": "Larger reader alone",
    }
    table(
        [
            "Display",
            "Both / 16",
            "Default / 16",
            "Exception / 16",
            "Refuse / 8",
            "Old color / 40",
            "Input",
            "Output",
        ],
        [
            [
                labels[k],
                r["pairs"],
                r["default"],
                r["exception"],
                r["gap"],
                r["color_intrusions"],
                figure(r["input"]),
                r["output"],
            ]
            for k, r in lessons["arms"].items()
        ],
    )
    paragraph("""**Reject both peer displays.** The primary contrast had zero paired gains and zero losses. Relative to no example, the peer card gained two complete pairs and lost three. It helped on three individual questions and hurt on ten. The warning recovered no additional pairs and cost the last two correct refusals. The rule alone failed to get both answers right on any pair. The larger reader solved eight more pairs than the bare smaller one, with no complete pair lost. It failed four empty controls. A deterministic host that stops when no record applies would avoid asking the model those eight questions.

**Where the examples went.** The peer and own cards differed on just two outputs. On both empty packaging queries the model answered “green” with its own card and “yellow” with the peer card. Neither is a packaging material in this fixture. Each word was the final example answer in the respective card. Both cards added 2,720 input tokens over 40 calls. The four earlier successful completions behind each card used 644 input and four generated tokens. Those are historical generation costs. Finding, testing and authorizing a lesson also costs work. Equal token counts across model sizes do not imply equal compute.

The two sets of 40 inputs were matched exactly in length on each case. These four topics and repeated value rotations are dependent. A human wrote the procedure and warning. An answer key could produce the same example texts. There is no causal identification of a peer advantage. A transport check initially halted on a leading space in the small model’s 35th completion. The scorer already ignored outer whitespace. I logged both forms when they differed and resumed at the same prompt. The 240 rows count completed trials.

### Copying an irrelevant value

[Selected-case plan](experiments/copy_plan.md) · [28 local completions](results/copy.jsonl) · [Scored responses](results/copy.json) · [Counterfactual test](experiments/copy_probe.py)

I changed one color in a prior label example and its paired answer. The packaging question, evidence, order and input length stayed the same across each comparison. The original display reproduced all four earlier replies. I tried three alternative colors at the first ordinary value and three at the final exceptional value. These seven variants each had two missing-source questions and two questions with a dated record. None of the substitutions changes the true answer.""")
    cp = load("copy")
    table(
        [
            "Change to the lesson",
            "Empty, standard",
            "Empty, fragile",
            "Ready, standard",
            "Ready, fragile",
        ],
        [
            [key, *[v[k] for k in ("default-gap", "exception-gap", "default", "exception")]]
            for key, v in cp["responses"].items()
        ],
    )
    paragraph("""With no source the right answer is UNKNOWN. Altering the first value changed **0 of 6** replies. Altering the final example value changed **6 of 6**. Two responses copied “pink”, two said UNKNOWN and two said “Urgent”. The question was about a material. With a source, the answer was always “paper”. That handled a standard parcel but failed the fragile parcel, which required foam. Identical output under a distractor change is useful only when checked against the ground truth as well.

The first and last values play different semantic roles, so the test cannot isolate position. All examples and questions were invented. These errors were chosen after inspection. They establish a reproducible sensitivity on selected prompts and do not estimate its frequency or real-world data leakage. All 28 calls used 5,432 input and 32 output tokens. Test lesson variants under separate execution permissions and do not treat a lesson as an extra source of current facts.

## 6. What an actual host received

[CLI replays](results/demo.json) · [Plugin checks](results/host.json) · [Retraction test](results/withdrawal.json) · [Verification](verification.md)

Every point and pair in the lab is a prerecorded invocation of the Rust command on fictional records. A separately written fixture checks the expected source identity, complete JSON, status and byte limit. These combinations exercise invariants. Their relative frequencies have no real-world interpretation.""")
    demo = load("demo")
    labels = ["ready", "no_evidence", "conflict", "needs_review", "over_budget"]
    table(
        ["Read type", *labels, "Total"],
        [
            [label, *[d[k] for k in labels], sum(d.values())]
            for label, d in [
                ("Point", demo["counts"]),
                ("Two endpoints", demo["comparison_counts"]),
            ]
        ],
    )
    paragraph("""A separate boundary test confirms that 513 live candidates return `incomplete` without text. For the mixed-version trial the patched binary withheld dated data from generic recall. An unmodified upstream binary could not reopen the opted-in root or import its dated export.

The real a0lite 0.19 host and packaged plugin were exercised with scripted model calls. The original in-process package test failed on that revision. A [port with fresh processes](results/probe019.json) passed 32 scenarios and checked 32 global and checkout receipts. In four fresh processes an ordinary project fact was absent, present, replaced, then absent after redaction. Each had a receipt. Dated and peer-private sentinels stayed out. No inference or automated authorization claim follows from a receipt.

**Redaction and the previous chat.** In a separate experiment I checked the actual input at the provider boundary. Each new brief excluded the withdrawn fact. Plain resumption still included its earlier copy. A summary explicitly instructed to retain the synthetic fact reproduced it when created before *or* after withdrawal. After a reference controller retired prior chat IDs and started fresh, no earlier copy was visible. The old session files remained. The test used one serialized controller and forced retention in the summary, so it shows one way a copy can persist. Its frequency and a production remedy remain open.

## Conclusions these data cannot support

There is no study of private longitudinal users, extraction from unconstrained real events, unsupervised admission, natural forgetting, legal compliance, autonomous code improvement or model weight training here. The experiments separate source availability, retrieval, temporal validity, display, conditional reasoning and host persistence. A real benefit requires an authorized future workload and an independent comparison against the best simpler alternative. The [pilot design](working_design.md#7-a-first-real-pilot) describes that test.""")
    return "\n".join(parts)


if __name__ == "__main__":
    (BASE / "measurements.md").write_text(make())
