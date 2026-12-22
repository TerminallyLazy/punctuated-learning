# What deserves fast storage?

This is a second, exploratory study, planned after the date audit and before scoring search. The original retrieval plan stays fixed. A seven-day expiration rule combines density, age and cost. Is there any benefit to putting recent and remote evidence in separate queues when the **same amount of fast storage** is available?

Use a snapshot of each of the same 470 answerable histories as of the question day. Assume that the entire source is legally available in slower storage. A cache builder can see dates, session boundaries, speaker, original position and intact text length, never the query, target, annotations or ID. It cannot generate new facts. The cache must choose whole messages before the question arrives. Compare five queues, each limited to **8,192**, **32,768** (primary), or **65,536** WordPieces of text and headers, using exactly the reading cost from the retrieval study. Skip a message that will not fit and keep considering smaller ones. When a queue is empty, skip it. No special knowledge of important events.

1. Newest message first, with the same date/position ordering as recent retrieval.
2. Rotate through sessions in most-recent order, taking the last remaining message from each session in turn.
3. Rotate through three age bands, taking the newest remaining message in each in turn. Use ages 0-6, 7-34 and 35+ calendar days. These approximate a week plus four further weeks. They are distinct from the repository's weekly UTC maintenance rules.
4. Put all user messages first in newest order, then the rest in newest order. Speaker can correlate strongly with the way this benchmark was made. Pay attention to single-session assistant questions.
5. Rotate through age bands as in 3, prioritizing user messages within each band, newest first within the same speaker class.

Only then expose the question to the hybrid ranker. Recompute document frequencies, corpus length and both ranks within each cache. Give the reader 2,048 pieces including headers. Keep original order for score ties within a day. Measure complete marked-turn survival before search and complete retrieval after search. Report occupancy, subgroup results, and paired gains/losses at the primary size for bands versus newest, and bands plus speaker versus speaker only. Use the same descriptive bootstrap as the retrieval plan. Verify that the uncapped calculation agrees exactly with that plan.

This is a cache snapshot with full source available for rebuilding. It does not simulate irreversible deletion or ongoing append costs. Equal caps need not spend identical amounts. Messages have unequal sizes and this round robin grants a turn, not a byte allowance. It does not compare a learned write policy, all ring designs or the upstream implementation. No runtime changes or selection for production follow from this experiment.
