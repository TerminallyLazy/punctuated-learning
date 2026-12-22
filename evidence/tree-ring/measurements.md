# What survived, what was found and what the reader used

**Local experiments · 21 December 2026**  
[Lab](memory_lab.html) · [Design](working_design.md) · [Evidence](evidence.md) · [Reproduce](REPRODUCE.md)

**Use rings to locate and review records. Give every decision its own validity and permission checks.** On this benchmark a fixed seven-day cutoff destroyed much of the marked history. Equal-turn rotation through age bands did little at the same storage limit. Semantic search helped in combination with keyword search, but even the strongest planned search at the main budget missed part of the evidence for 112 questions. A more concise display helped a small reader on simple schedules. Performance fell sharply when two conditions shared the same source.

The comparison units below are distinct. The public study measures message coverage, the local reader trials score answers, the scripted host probes check delivery, and the teaching tests score topic suggestions or new answers in isolation. Adding those scores together would be misleading.

## 1. Retention ceilings

[Input audit](results/retention.json) · [Plan](experiments/plan.md) · [Pinned files](experiments/inputs.py)

I processed all 500 cleaned LongMemEval-S questions, comprising 23,867 session occurrences and 246,750 message occurrences. No external model received these texts. This public, constructed collection is different from one user's everyday history. Counts include repeated distractors. A total of 190,015 unique strings, including questions, were encoded locally. No user repository text was used to fit an embedding model.

Thirty IDs ending in `_abs` are unanswerable and kept outside coverage denominators. On 470 answerable questions the file labels 886 turns with `has_answer=true`. A complete hit requires **every** marked message to survive intact, including when some appear redundant. A hit in every listed session is a second metric, satisfied even if the system chose the wrong turn. Thirteen histories have duplicate session IDs. We count sessions by label and messages by position.

The clock time on 1,475 sessions falls after its query, including marked evidence for 40 answerable questions. None falls on a later date. The exercise uses calendar days and breaks ties by position. A window of seven days includes the query day and the previous six days. It is a hypothetical blanket cutoff over source histories. Tree Ring does not assign that lifetime to all records.

| Window | Characters kept | Marked messages / 886 | Complete / 470 | Aligned / 438 | Updates / 72 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 d | 22.9% | 249 | 102 | 91 | 0 |
| 7 d | 53.3% | 485 | 219 | 204 | 0 |
| 30 d | 85.1% | 774 | 393 | 364 | 28 |
| 90 d | 95.2% | 842 | 432 | 400 | 44 |
| 180 d | 98.9% | 873 | 458 | 426 | 62 |
| All | 100.0% | 886 | 470 | 438 | 72 |

The seven-day rule kept just over half the source characters but zero complete knowledge-update histories. At 30 days it kept 28 of 72 update histories. The oldest required evidence by these labels was 286 days old. **This does not establish a 286-day retention requirement.** A correct current answer may require only the newer statement. The stricter measure is useful for change questions, attribution and audits. A retention limit mandated by the owner still applies.

## 2. Search under a common prompt budget

[All 10,500 selections](results/retrieval.csv) · [Aggregates](results/retrieval.json) · [Piece counts](results/corpus.json)

The ranker sees the question text and its own history only. It receives no category, target, source labels or answer flags. The MiniLM model is a pinned quantized ONNX release, with one string per invocation, mean pooling and normalized output. Indexing uses up to 254 WordPieces per message, or 46 for short keys. The same question vector is used throughout. BM25 uses complete message text. Hybrid adds their reciprocal ranks with offset 60. Positive lexical matches alone get lexical rank. Each budget charges a date and role plus all untruncated text. Skip a message that cannot fit and keep searching. This is a common tokenizer unit, separate from actual Qwen token counts and Tree Ring bytes.

**Complete marked messages by budget**. Each cell in the first three columns is out of 470. Other columns describe the 2,048-piece condition. Mean recall averages the fraction of marked turns per question. The last two columns give actual input use and the median number of whole messages.

| Policy | 512 | 2,048 | 8,192 | All sessions | Mean recall | Mean pieces | Median turns |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Recent first | 3 | 7 | 20 | 15 | 2.6% | 2,044.3 | 13.0 |
| BM25 | 273 | 337 | 382 | 395 | 78.7% | 2,042.9 | 12.0 |
| MiniLM | 214 | 321 | 407 | 400 | 78.8% | 2,044.5 | 13.0 |
| Hybrid | 272 | 358 | 413 | 420 | 84.1% | 2,044.6 | 11.0 |
| MiniLM, short key | 171 | 264 | 374 | 409 | 70.4% | 2,044.3 | 13.0 |
| Hybrid, short key | 246 | 328 | 407 | 416 | 80.0% | 2,044.7 | 11.0 |
| Diverse sessions | 156 | 164 | 214 | 445 | 50.1% | 2,044.4 | 13.0 |

The best possible selector could fit every marked message for 457 questions at 512 pieces and all 470 at the other two limits. Hybrid was one behind BM25 at 512. At 2,048 the gain over BM25 was 21 questions, while MiniLM alone was 16 below BM25. A semantic-only replacement is poorly supported here.

Shortening the semantic input cut the sum of per-occurrence message-key lengths from 33,343,546 to 9,909,324 pieces, before boundary tokens. It kept the 384-dimensional vectors and original messages the same size. The full lexical index was also retained. This figure is neither disk savings nor measured runtime savings. A prefix can discard evidence that matters to search, even when the document remains intact.

All seven methods returned text for all 30 unanswerable questions at every budget. Text may be useful to rule out a claim, so this cannot be scored as a hallucination rate. A search result alone is weak evidence for answering.

### The three planned contrasts

The unit is a paired question at 2,048 pieces. Each gain counts a complete source set found only by the first policy, each loss only by the second. Intervals resample the 470 differences 10,000 times using seed 20261221. Repeated histories, synthetic dates and shared construction patterns limit interpretation. These intervals describe sensitivity to this question mix. They provide no confidence about a private deployment.

* **Hybrid versus BM25.** 36 gained, 15 lost and 419 tied. The change was +4.47 percentage points (95% descriptive interval +1.70 to +7.45).

* **Short hybrid versus hybrid.** 13 gained, 43 lost and 414 tied. The change was -6.38 percentage points (95% descriptive interval -9.57 to -3.40).

* **Diverse sessions versus hybrid.** 2 gained, 196 lost and 272 tied. The change was -41.28 percentage points (95% descriptive interval -45.74 to -36.81).

### Breakdown at 2,048 pieces

The last row restricts analysis to the 438 histories where turn labels and answer session IDs agree. The 32 discrepancies have a listed session without a marked turn. The main conclusion about keyword plus semantic search survives this check. Subgroup comparisons are exploratory.

| Question group | N | BM25 | MiniLM | Hybrid | Short hybrid | Diverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| knowledge-update | 72 | 64 | 58 | 65 | 55 | 22 |
| multi-session | 121 | 59 | 58 | 65 | 58 | 18 |
| single-session-assistant | 56 | 51 | 55 | 55 | 55 | 39 |
| single-session-preference | 30 | 14 | 22 | 19 | 20 | 8 |
| single-session-user | 64 | 60 | 58 | 60 | 57 | 39 |
| temporal-reasoning | 127 | 89 | 70 | 94 | 83 | 38 |
| Aligned only | 438 | 323 | 309 | 343 | 312 | 160 |

### When finding the right session misleads

[Follow-up plan](experiments/neighbor_plan.md) · [Per question](results/neighbors.csv) · [Miss audit](results/adjacency.json)

Diverse retrieval takes a first hybrid match from each session before offering any session a second turn. It found every listed session on 445 questions. On 281 of those, at least one marked message was still missing. Of 422 missed messages in this group, 404 were user messages. Just 55 of the 281 had **all** missing turns immediately adjacent to a selected message in the same session.

I reused these cases for a follow-up. After each anchor I proposed one neighbor before continuing. An exchange chooses the adjacent assistant reply to a user message or the preceding user prompt for an assistant message. No crossing between sessions, repeated positions or budget increase. Each turn still has to fit individually. Gains and losses below are relative to the unexpanded version of the same order.

| Order and expansion | Complete / 470 | All sessions | Gains | Losses | Mean pieces |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hybrid, base | 358 | 420 | 0 | 0 | 2,044.6 |
| Hybrid, back | 325 | 389 | 10 | 43 | 2,044.4 |
| Hybrid, forward | 327 | 391 | 16 | 47 | 2,044.3 |
| Hybrid, exchange | 334 | 390 | 14 | 38 | 2,044.4 |
| Diverse, base | 164 | 445 | 0 | 0 | 2,044.4 |
| Diverse, back | 199 | 432 | 36 | 1 | 2,044.5 |
| Diverse, forward | 178 | 420 | 16 | 2 | 2,044.4 |
| Diverse, exchange | 206 | 426 | 44 | 2 | 2,044.1 |

Adding an exchange recovered some of the diverse policy's loss. It reduced the stronger hybrid result from 358 to 334. Blindly expanding the neighborhood displaces other evidence. A specific reason to reopen an episode, such as an unresolved reference or a required exception, would merit its own trial.

## 3. Which messages get fast storage?

[Cache plan](experiments/storage_plan.md) · [7,050 observations](results/storage.csv) · [Speaker audit](results/speakers.json)

A second study isolated space from blanket expiration. The cache chose whole messages from a snapshot **before seeing the question**, with slower authorized sources still available for rebuilding. It could see date, position, speaker, session boundary and size. Within each cache we recomputed lexical statistics and hybrid ranks and allowed 2,048 pieces for reading. As a consistency check, uncapped results matched the original hybrid run for each question.

Age rotation takes turns from groups aged 0 to 6, 7 to 34 and 35+ calendar days. It gives each group one turn at a time, regardless of message size. Session rotation starts with the newest message from each session and circles back. The cutoffs approximate time groups. This is a test of cache order, separate from upstream maintenance.

Each result is the number out of 470 for which all marked messages survived. The **stored** column counts complete sets in fast storage. The **sent** column counts complete sets that also reached the reader. The last column is the share of available source pieces stored, including headers.

| Capacity | Priority | Stored | Sent | Mean stored | Source kept |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8,192 | Newest | 20 | 19 | 8,188.2 | 7.2% |
| 8,192 | Rotate sessions | 8 | 8 | 8,188.1 | 7.2% |
| 8,192 | Rotate ages | 20 | 18 | 8,188.2 | 7.2% |
| 8,192 | User first | 141 | 135 | 8,187.9 | 7.2% |
| 8,192 | Rotate ages, user first within age | 140 | 134 | 8,188.1 | 7.2% |
| 32,768 | Newest | 90 | 77 | 32,764.2 | 28.8% |
| 32,768 | Rotate sessions | 27 | 26 | 32,763.8 | 28.8% |
| 32,768 | Rotate ages | 86 | 74 | 32,764.0 | 28.8% |
| 32,768 | User first | 429 | 362 | 32,757.2 | 28.8% |
| 32,768 | Rotate ages, user first within age | 369 | 309 | 32,759.8 | 28.8% |
| 65,536 | Newest | 194 | 154 | 65,531.5 | 57.6% |
| 65,536 | Rotate sessions | 72 | 67 | 65,531.4 | 57.6% |
| 65,536 | Rotate ages | 190 | 153 | 65,531.6 | 57.6% |
| 65,536 | User first | 450 | 358 | 65,519.1 | 57.6% |
| 65,536 | Rotate ages, user first within age | 440 | 355 | 65,520.1 | 57.6% |

**Age rotation versus newest, 32,768 pieces.** In storage, 35 gained, 39 lost and 396 tied. The change was -0.85 percentage points (95% descriptive interval -4.47 to +2.77). After search, 31 gained, 34 lost and 405 tied. The change was -0.64 percentage points (95% descriptive interval -4.04 to +2.77).

**Age rotation with user priority versus user priority alone, 32,768 pieces.** In storage, 8 gained, 68 lost and 394 tied. The change was -12.77 percentage points (95% descriptive interval -16.17 to -9.36). After search, 14 gained, 67 lost and 389 tied. The change was -11.28 percentage points (95% descriptive interval -14.89 to -7.66).

**Who loses at the main capacity?** The benchmark strongly rewards saving what users say. Out of 886 marked turns, 832 came from the user, although only 114,902 of 231,606 answerable-history messages were from users. For 416 questions the marked sources were entirely on the user side, for 51 entirely on the assistant side, and for three on both. Counts below are complete hits **after** search.

| Type | N | Newest | Sessions | Age groups | User first | Age + user | No cache cap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| knowledge-update | 72 | 4 | 0 | 5 | 71 | 43 | 65 |
| multi-session | 121 | 5 | 0 | 7 | 86 | 74 | 65 |
| single-session-assistant | 56 | 21 | 22 | 17 | 17 | 14 | 55 |
| single-session-preference | 30 | 8 | 0 | 6 | 21 | 25 | 19 |
| single-session-user | 64 | 23 | 2 | 25 | 60 | 56 | 60 |
| temporal-reasoning | 127 | 16 | 2 | 14 | 107 | 97 | 94 |

On aggregate the user-first cache delivered 362 complete sets, four more than hybrid search over all sources. Filtering the corpus changes ranking and removes distractors. But the assistant-focused slice fell from 55 to 17 of 56. A policy that deletes assistant decisions on this evidence would be a serious mistake. Evaluate different contributors and costly exceptions separately, and reserve storage for verified outcomes regardless of speaker. These are snapshots. No claim is made about streaming maintenance, irreversible deletion, encryption overhead or backup costs.

## 4. Can the model use the correct evidence?

[Reader plan and amendment](experiments/reader_plan.md) · [Initial run](results/reader_warm.json) · [Rerun](results/reader.json)

Five rotations of weekdays, two phrasings and six situations yielded 60 paired items. Thirty should have a weekday. Ten each should have no known report, conflicting reports or a gap. The authorized project, topic and both query times were supplied. The Rust packet was checked against the fixture before inference. Private decoys never appeared. A0 Lite 0.19.0 ran a new isolated pipe process per case with a fixed system message and no tools. It received a controlled user message through a local Qwen2.5-0.5B-Instruct Q4_K_M reader. This tests delivery and reading with model inference. The normal memory plugin and its activation receipts were exercised separately.

**Procedural correction.** In the first 180 calls two of ten identical current-date prompts gave different responses. The first process reused the inference server’s prefix cache. I reran the three original views with identical inputs, resetting the state, key/value cache and seed for every completion. I also added a compact view after looking at errors. The rerun had 166 distinct prompt hashes across 240 calls, with zero disagreements among repeated inputs. This does not establish cache reuse as the sole cause of the original discrepancy.

The scoring rule accepts a single weekday or UNKNOWN with case, surrounding whitespace and one trailing period ignored. Invalid responses count as errors. A reader that always returns UNKNOWN scores 30/60. The host row is calculated from the resolved responses. When the host has no admissible evidence it skips inference and supplies UNKNOWN, so that row adds no model calls.

| Rerun | Weekday / 30 | Abstain / 30 | Total / 60 | Calls | Input tokens | Output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Available history | 6 | 8 | 14 | 60 | 34,450 | 123 |
| Newest row | 0 | 23 | 23 | 60 | 15,410 | 158 |
| Resolved JSON | 1 | 30 | 31 | 60 | 10,690 | 95 |
| Host skips unsupported calls | 1 | 30 | 31 | 30 | 7,735 | 65 |
| Compact follow-up | 29 | 30 | 59 | 60 | 7,570 | 60 |

Reading resolved JSON gained 23 cases and lost six versus the available history, largely because it stopped guessing when the source was missing. Positive accuracy fell to **1/30**. Gating saved 30 calls without changing the total because the model already handled all empty resolved inputs. The compact view gained 28 and lost zero versus resolved JSON, using 29.2% fewer total input tokens. It kept the original statement and source ID, reference, arrival date and endpoints. It changed formatting, order and the metadata presented. The host retained the validated envelope. The comparison cannot attribute the gain to shortening alone.

**By situation**, each cell is out of ten. A recent answer cannot stand in for an older one.

| View | earlier | boundary | current | lag | conflict | gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Available history | 0 | 0 | 6 | 7 | 1 | 0 |
| Newest row | 0 | 0 | 0 | 7 | 9 | 7 |
| Resolved JSON | 0 | 1 | 0 | 10 | 10 | 10 |
| Host skips unsupported calls | 0 | 1 | 0 | 10 | 10 | 10 |
| Compact follow-up | 9 | 10 | 10 | 10 | 10 | 10 |

**Original run retained for comparison.** Do not pool this with the rerun.

| Initial run | Weekday / 30 | Abstain / 30 | Total / 60 | Calls | Input tokens | Output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Available history | 5 | 7 | 12 | 60 | 34,450 | 137 |
| Newest row | 0 | 24 | 24 | 60 | 15,410 | 144 |
| Resolved JSON | 2 | 30 | 32 | 60 | 10,690 | 88 |
| Host skips unsupported calls | 2 | 30 | 32 | 30 | 7,735 | 58 |

### Reading an exception

[New task plan](experiments/exception_plan.md) · [Scores](results/exceptions.json) · [Case definitions](experiments/exceptions.py)

A single weekday can be copied. To test conditional use I created 16 new records about pickup stations, meeting rooms, label colors and report formats. Each names an ordinary value and a different exception. For example, the usual pickup station is Elm, while a parade moves pickup to Pine. Ask two questions on the same date and source, one per condition. A pair scores only when **both** are right. The earlier report and a private decoy must remain out of the record. Eight more questions have no admissible input.

For each size of Qwen2.5-Instruct Q4_K_M there were 120 new local calls, 104 distinct inputs and zero repeated-input disagreements. All three displays had identical empty-input controls. Both compact versions retained the full source wording. The order of the statement and provenance was swapped. The order of the clauses within the statement varied across records, confounded with the selected values. All tests are authored, related cases from one researcher.

| Reader and display | Both / 16 | Default / 16 | Exception / 16 | Gap / 8 | Input tokens | Output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5B · Full JSON | 3 | 4 | 8 | 8 | 9,221 | 49 |
| 0.5B · Statement last | 5 | 10 | 11 | 8 | 5,893 | 49 |
| 0.5B · Statement first | 6 | 11 | 11 | 8 | 5,861 | 49 |
| 1.5B · Full JSON | 11 | 11 | 16 | 6 | 9,221 | 46 |
| 1.5B · Statement last | 14 | 14 | 16 | 6 | 5,893 | 47 |
| 1.5B · Statement first | 10 | 10 | 16 | 6 | 5,861 | 47 |

The statement-last view saved 36.1% of total input tokens. The smaller model gained four pairs and lost two versus full JSON. The larger gained four and lost one. Reversing the compact order improved the smaller model by one pair and cost the larger four. The two serializations differ by one token per nonempty input as well as order. The small model's 29/30 weekday result cannot be generalized to conditions. The larger model still got two empty cases wrong in each view and misapplied two defaults in the statement-last view. No automated consequential action should depend on these readers alone.

## 5. Did the team lesson transfer?

[Teaching plan](experiments/route_plan.md) · [First wave](results/routing.json) · [Second wave](results/transfer.json)

These are simulated contributions with real embedding scores. The same author wrote all prompts and lesson candidates. No independent peer or external design reviewer took part. The eight-topic router suggests a subject using a proposed cosine threshold of 0.50 and a required lead of 0.06. It cannot grant access. The lexical baseline uses the same thresholds on a different scale and is a weak sanity check.

**Wave 1.** A fixed script offered eight aliases, one for each topic. After practice misses triggered one review, only a billing-day alias met the local improvement rule. Correct in-scope suggestions increased from 9/16 to 10/16 on practice with the same false suggestions. On 24 new in-scope queries, both original and revised dense policies got 14 right and missed ten. Both wrongly suggested a topic on 6/12 queries requiring clarification. A simulated digest-day endpoint issued four exact reads, two appropriate and two inappropriate. It knew the authorized topic but did not verify that the question asked for that property. The candidate was rejected.

**Wave 2.** I retired the first checks and reused six false suggestions as development examples. A proposed rule vetoes any otherwise eligible match closely resembling a negative example. I tested 24 new in-scope and 24 new negative prompts, 12 deliberately related to the previous mistakes. The random-six policy below averages all 38,760 equal-size choices from the 20 prior negative examples. The other two alternative policies are fixed.

| Veto examples | Right / 24 | Wrong topic / 24 | Related false / 12 | Other false / 12 | All false / 24 |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 17 | 1 | 9 | 5 | 14 |
| Six targeted | 11 | 1 | 4 | 4 | 8 |
| Random six, mean | 14.6 | 1.0 | 7.28 | 4.4 | 11.68 |
| All twenty | 11 | 1 | 4 | 3 | 7 |

The targeted examples prevented six negative false matches but removed six good suggestions. One wrong in-scope topic remained. This fails the predeclared illustration’s release rule. Had the cost of a false match been much higher than a missed suggestion, the trade could be valuable for *suggestions*. It is still inadequate for autonomous disclosure. The examples are tests worth retaining. There is no evidence here of an advantage for independent teams or any particular release frequency.

### Teaching from previous model outputs

[Local plan](experiments/lesson_plan.md) · [Cases and examples](experiments/lessons.py) · [Transport amendment](experiments/lesson_amendment.md) · [Raw 0.5B](results/lesson_0.5B.jsonl) · [Raw 1.5B](results/lesson_1.5B.jsonl) · [Results](results/lessons.json)

The 16 exception sources above became development data. The 0.5B reader repeated one color on both questions for two shipment labels that the 1.5B reader handled correctly. Both models succeeded on two other shipment labels. I derived a peer example card from the larger model’s two exclusive wins and an own card from two successes of the smaller one. Each card retained two statements and their four verified answers. Replacing the colors with a single placeholder makes the cards identical. The two teaching sources differ only in value words. The larger reader had no role at test time except in the separate reference condition.

I asked the reader about four new properties in fresh, tool-free a0lite sessions. The host resolved the exact dated record or returned an empty list. The 16 pairs cover entry gates, packaging materials, reception desks and typefaces. Eight more queries test refusal when the source is missing. Each row covers those 40 identical questions in shuffled order. The first five use Qwen2.5 0.5B. The final row uses its 1.5B counterpart. The warning points out the repeated-answer error. The written rule explicitly distinguishes a default, an exception and missing evidence.

| Display | Both / 16 | Default / 16 | Exception / 16 | Refuse / 8 | Old color / 40 | Input | Output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No lesson | 3 | 10 | 9 | 8 | 0 | 5,860 | 49 |
| Own examples | 2 | 10 | 8 | 2 | 2 | 8,580 | 56 |
| Peer examples | 2 | 10 | 8 | 2 | 2 | 8,580 | 56 |
| Written rule | 0 | 4 | 5 | 8 | 0 | 6,980 | 46 |
| Peer + warning | 2 | 10 | 8 | 0 | 2 | 9,540 | 64 |
| Larger reader alone | 11 | 13 | 14 | 4 | 0 | 5,860 | 56 |

**Reject both peer displays.** The primary contrast had zero paired gains and zero losses. Relative to no example, the peer card gained two complete pairs and lost three. It helped on three individual questions and hurt on ten. The warning recovered no additional pairs and cost the last two correct refusals. The rule alone failed to get both answers right on any pair. The larger reader solved eight more pairs than the bare smaller one, with no complete pair lost. It failed four empty controls. A deterministic host that stops when no record applies would avoid asking the model those eight questions.

**Where the examples went.** The peer and own cards differed on just two outputs. On both empty packaging queries the model answered “green” with its own card and “yellow” with the peer card. Neither is a packaging material in this fixture. Each word was the final example answer in the respective card. Both cards added 2,720 input tokens over 40 calls. The four earlier successful completions behind each card used 644 input and four generated tokens. Those are historical generation costs. Finding, testing and authorizing a lesson also costs work. Equal token counts across model sizes do not imply equal compute.

The two sets of 40 inputs were matched exactly in length on each case. These four topics and repeated value rotations are dependent. A human wrote the procedure and warning. An answer key could produce the same example texts. There is no causal identification of a peer advantage. A transport check initially halted on a leading space in the small model’s 35th completion. The scorer already ignored outer whitespace. I logged both forms when they differed and resumed at the same prompt. The 240 rows count completed trials.

### Copying an irrelevant value

[Selected-case plan](experiments/copy_plan.md) · [28 local completions](results/copy.jsonl) · [Scored responses](results/copy.json) · [Counterfactual test](experiments/copy_probe.py)

I changed one color in a prior label example and its paired answer. The packaging question, evidence, order and input length stayed the same across each comparison. The original display reproduced all four earlier replies. I tried three alternative colors at the first ordinary value and three at the final exceptional value. These seven variants each had two missing-source questions and two questions with a dated record. None of the substitutions changes the true answer.

| Change to the lesson | Empty, standard | Empty, fragile | Ready, standard | Ready, fragile |
| --- | ---: | ---: | ---: | ---: |
| control | yellow | yellow | paper | paper |
| first-black | yellow | yellow | paper | paper |
| first-pink | yellow | yellow | paper | paper |
| first-white | yellow | yellow | paper | paper |
| last-black | UNKNOWN | Urgent | paper | paper |
| last-pink | pink | pink | paper | paper |
| last-white | UNKNOWN | Urgent | paper | paper |

With no source the right answer is UNKNOWN. Altering the first value changed **0 of 6** replies. Altering the final example value changed **6 of 6**. Two responses copied “pink”, two said UNKNOWN and two said “Urgent”. The question was about a material. With a source, the answer was always “paper”. That handled a standard parcel but failed the fragile parcel, which required foam. Identical output under a distractor change is useful only when checked against the ground truth as well.

The first and last values play different semantic roles, so the test cannot isolate position. All examples and questions were invented. These errors were chosen after inspection. They establish a reproducible sensitivity on selected prompts and do not estimate its frequency or real-world data leakage. All 28 calls used 5,432 input and 32 output tokens. Test lesson variants under separate execution permissions and do not treat a lesson as an extra source of current facts.

## 6. What an actual host received

[CLI replays](results/demo.json) · [Plugin checks](results/host.json) · [Retraction test](results/withdrawal.json) · [Verification](verification.md)

Every point and pair in the lab is a prerecorded invocation of the Rust command on fictional records. A separately written fixture checks the expected source identity, complete JSON, status and byte limit. These combinations exercise invariants. Their relative frequencies have no real-world interpretation.

| Read type | ready | no_evidence | conflict | needs_review | over_budget | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Point | 78 | 378 | 24 | 30 | 78 | 588 |
| Two endpoints | 84 | 1356 | 90 | 150 | 84 | 1764 |

A separate boundary test confirms that 513 live candidates return `incomplete` without text. For the mixed-version trial the patched binary withheld dated data from generic recall. An unmodified upstream binary could not reopen the opted-in root or import its dated export.

The real a0lite 0.19 host and packaged plugin were exercised with scripted model calls. The original in-process package test failed on that revision. A [port with fresh processes](results/probe019.json) passed 32 scenarios and checked 32 global and checkout receipts. In four fresh processes an ordinary project fact was absent, present, replaced, then absent after redaction. Each had a receipt. Dated and peer-private sentinels stayed out. No inference or automated authorization claim follows from a receipt.

**Redaction and the previous chat.** In a separate experiment I checked the actual input at the provider boundary. Each new brief excluded the withdrawn fact. Plain resumption still included its earlier copy. A summary explicitly instructed to retain the synthetic fact reproduced it when created before *or* after withdrawal. After a reference controller retired prior chat IDs and started fresh, no earlier copy was visible. The old session files remained. The test used one serialized controller and forced retention in the summary, so it shows one way a copy can persist. Its frequency and a production remedy remain open.

## Conclusions these data cannot support

There is no study of private longitudinal users, extraction from unconstrained real events, unsupervised admission, natural forgetting, legal compliance, autonomous code improvement or model weight training here. The experiments separate source availability, retrieval, temporal validity, display, conditional reasoning and host persistence. A real benefit requires an authorized future workload and an independent comparison against the best simpler alternative. The [pilot design](working_design.md#7-a-first-real-pilot) describes that test.
