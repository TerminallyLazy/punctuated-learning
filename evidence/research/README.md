# Can a team teach one agent to work alone?

This is a pre-review research packet for a system that keeps its deployed behavior fixed while testing occasional changes. It contains a design, evidence for and against it, an interactive notebook and reproducible experiments. **No production system is connected.**

## Where to start

1. Read the [illustrated field report](field_report.pdf) for the argument and results. The opening page links to the teaching protocol, archive, proof exercise and pilot.
2. Open [the interactive explorer](peer_explorer.html) in a browser. Its controls work offline. Under **Slots**, leave the two failures at the end and enable rollover. The scheduled learner catches up with the triggered learner using the same total allowance.
3. Use the [working hypothesis and pilot protocol](working_hypothesis.md) for a discussion about the first real job, success criterion and release boundary. The [evidence ledger](evidence.md) separates published findings, preprints, analogies and original measurements.
4. Follow the [reproduction guide](reproduction/README.md) to verify the outputs or inspect the [paired outcomes](reproduction/results/peer_pairs.csv) and [shadow decisions](reproduction/results/shadow_trial.json).

The coding archive is public and may be contaminated. Keep it out of any new confirmation set. The proof fixture is deliberately tiny. It tests the mechanics of learning and rejection using real checker verdicts and scripted choices. It establishes no language-model performance gain.

Check the extracted package with `sha256sum -c MANIFEST.sha256` from this directory before a rebuild.

The project remains in EGM clarification. Independent reviewers have not been launched and no release decision has been authorized.

## Method and access

The [EGM Brainstorm workflow](https://github.com/google/elephant-goldfish-model/blob/95a088f4348798a1e0053d026d27d9b4b81ec613/skills/egm-brainstorm/SKILL.md) calls for an agreed problem and explicit readiness before independent review. The working notes are from a single research context and remain open to revision.

For the requested Matt skills I used the publisher’s public [AI Engineering](https://github.com/imMamdouhaboammar/matts-skills-into-chatgpt/blob/main/skills/ai-engineering/SKILL.md) and [ML Best Practices](https://github.com/imMamdouhaboammar/matts-skills-into-chatgpt/blob/main/skills/ml-best-practices/SKILL.md) instructions. The corresponding Git blobs were `1bb62e5d5f1403304a946a2dbe1528b80d179e67` and `e88e8f88a0a0772244b22b6c772b7fd3f2389809`. I applied them to comparison design, leakage controls, cost, uncertainty and release practices. I used the life-science research tools and PubMed to check biological and human-team evidence. The separate tagged browser skill “ai ml skills” could not be accessed. No findings depend on its contents.
