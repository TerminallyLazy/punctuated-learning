# Retrieval study plan

Recorded before scoring any retrieval arms. The input audit and run design share the same researcher. This is a local analysis plan, with no external preregistration. Use the results for exploration only.

## Questions

* How much evidence would be unrecoverable if all records had the same lifespan?
* Does semantic search add useful evidence to word matching under a fixed reading budget?
* What does shortening search keys cost if the source itself remains intact?
* Does reserving one match per session help with questions spanning visits?

## Data and date audit

Use all 500 records of the [cleaned LongMemEval-S corpus](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/tree/98d7416c24c778c2fee6e6f3006e7a073259d48f). File and model digests are in [inputs.py](inputs.py). Keep all history provided for each question, in isolation. Use the 470 answerable questions for coverage. Keep the 30 IDs ending in `_abs` out of recall denominators. Count the occasions when a retriever still supplies text on those questions. Supplying text can help rule out an answer, so this does not measure refusal performance.

Before scoring, we found 32 answerable records whose session labels include sessions without marked turns. Measure session and turn coverage separately and check sensitivity on the 438 that agree. IDs repeat within some records. Use set membership for session labels and position for turn labels. The file has 1,475 sessions later on the clock than their query, including marked evidence for 40 answerable questions. None are later by calendar day. Use dates only and break same-day ties by original position. Use no artificial time-of-day exclusions. For retention ceilings count a question only if every marked turn lies within the last 1, 7, 30, 90 or 180 calendar days inclusive of the query day (age strictly less than the window). Also show no cutoff. Report fraction of source text retained. This estimates an upper bound on the specific coverage metric under blanket deletion. The dates are synthetic. It does not establish a useful real-world deletion period.

## Locked comparisons

Only the question text, message contents, roles, dates and original positions are available to the reader. No IDs, labels, category, answer, gold turn flag, or future questions in scoring. Isolate document frequency and rank per history. Reuse identical text embeddings across questions only as a compute cache.

* Recent first, sorted by day and position descending.
* BM25 over a whole turn with lowercase Unicode words, unique query words, k1 = 1.2 and b = 0.75, positive log IDF.
* Local MiniLM cosine over the first 254 WordPieces of each turn. Use the same encoder for the question.
* Hybrid by summing reciprocal ranks of BM25 and MiniLM with offset 60. Only positive lexical matches contribute lexical rank. Both lists are eligible for packing. Pure lexical search stops at zero.
* Short keys. Replace MiniLM turn input by its first 46 pieces. Test alone and fused with unchanged BM25. Keep the question unchanged. This ablates the dense input length. It does not reduce vector dimension, shrink the lexical index or discard the source.
* Session diversity. On the standard hybrid list, first consider the top turn from each session, then reconsider remaining turns in rank order. A session here means a position in the history, never a gold ID.

Use intact turns for every arm, including a date and role header. Charge the sum of untruncated tokenizer lengths, without model boundary tokens or the shared question. Use the pinned WordPiece tokenizer as a common unit. Greedily pack in the designated order, skipping an oversize item and continuing to smaller ones. Cap at 512, **2,048** (primary), and 8,192 pieces. This is a memory-only budget. Measure actual spend and report a perfect-selector ceiling from the cost of the marked turns. Smaller budgets are not necessarily nested.

## Outcomes

The main outcome is whether all turns marked `has_answer=true` survive intact per question. Report mean fraction retained per question and the share with a hit in every listed answer session. Hitting an unrelated turn in the right session is possible. Neither metric is end-to-end answer quality, a write decision, or evidence of self-improvement. Report by original question type. Compare primary hybrid to lexical, short hybrid to standard hybrid and diversity to standard hybrid using counts of paired gains and losses and descriptive percentile intervals from 10,000 paired question resamples, seed 20261221. Histories can share distractors and construction patterns, so intervals only describe sensitivity to the observed question mix. No significance screening or claims of an independent confirmation sample.

No tuning on scores. Keep output tables aggregate or indexed by row with numeric measurements. Do not distribute dialogues, embeddings or weights. Record deviations separately.
