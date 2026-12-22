# Execution repeat of the three evidence conditions

**21 December 2026.** Written after seeing the original and supplementary scores, before the repeat. This is a reproducibility check within one workspace.

Take all 288 public prompts from the 32-question study and its current-only addition. Reconstruct the exact user and system strings and verify the original digests before sending anything. Put all prompts in one fixed shuffled sequence using seed 78239. Run one fresh isolated a0lite pipe per prompt. Set two CPU threads throughout, reset the model cache and sampling state, use the same pinned local weights and host, and request one token. The original two conditions used three threads. Their later current-only comparison used two.

Report the number of exact response changes, matched changes in correctness, per-condition totals, mean input tokens and questions correct across all three orders. Compare the compact pair with the current record by question type. Include every successfully completed response, including malformed letters. A technical interruption must be disclosed. Each enumerated question already appeared in development. No new training, independent trials or generalization claims.

The offline research fixture contains only public measurements from a frozen checkout. It cannot answer live questions, call an agent tool, update a store, reinstate old guidance or approve a result. Never substitute this fixture for checked recall.
