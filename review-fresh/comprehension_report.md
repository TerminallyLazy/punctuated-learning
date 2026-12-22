**What this proposes**

The pilot lets a trusted operator preserve reproducible successes and failures as dated lessons, review them and suspend advice that becomes suspect. A teammate can retrieve an approved finding for the tested build and host, optionally alongside a contrasting historical observation. The next revision will fix capture on large ledgers, update operating instructions and test whether a lesson prepared by two agents helps a fresh reader choose a better first check than a solo lesson or no record.

**How the existing system works, per this document**

Tree Ring Memory saves notes that later workflows can retrieve by project. Its plugin also runs on a0lite, where a completed reply and evidence that the Global memory layer activated are distinct signals. The experimental branch already has a separate command that records trial evidence in a private SQLite ledger. A research wrapper checks eligibility and copies selected fields, optionally using a model to choose the field. Prior tests demonstrated this handoff but did not establish that lessons improve decisions on unfamiliar work.

**Major — Lines 81–88, 283–285, 327. How the teaching result reaches the next reader**

The controlled explanation applies only to the teaching edit. The operator then returns to the clean base, measures again and approves a finding whose current fields are the only ones the next reader sees. The document does not explain how to carry the edit-specific finding into that successful base record or whether to file the teaching failure as a comparison. For example, if the explicit-name check fails only on the edit, I cannot tell what the team reader would learn about that failure from the restored base’s `observed`, `tried` and `why` fields. Two operators could deliver materially different evidence while following the procedure.

**Major — Lines 81, 188–190, 256, 278, 287. Which receipt establishes trial identity**

The decision gate requires matching the frozen proof and check digest against “the current trial’s receipt.” The trial specifies a proof digest and the observation adds a check implementation digest. Neither record defines a receipt. Elsewhere, receipt means either a plugin activation record or confirmation that the model provider received a request. Neither is available as a general pre-dispatch check for all three families. Identify the exact record and fields the controller must compare, including how it obtains them.

**Major — Lines 109, 195, 222, 241, 358. How to contain a failed suspension**

The operator must pause delivery for one key before suspension and keep it disabled if suspension fails. I could follow the successful `suspend` and `recall` sequence, but I could not identify what blocks another read while the ledger might still return `ready`. The rollback section describes ending sessions and stopping the whole companion. Specify whether that is also the fallback here or whether a separate operator procedure or control pauses the affected key. This distinction matters because an unrelated eligible lesson is supposed to remain usable.

**Nit — Lines 14, 20–24, 67, 75, 209, 278. Orientation to the existing system**

The examples let me infer that Tree Ring stores project notes and a0lite hosts a memory plugin. A short introduction connecting the ordinary note store, the plugin’s Global layer and the separate lessons reader would make it easier to understand why a completed turn, activation and successful recall are three different outcomes. The distinction arrives most clearly in the experiment instructions near the end.

**Nit — Lines 121–122, 251–254. Which command rechecks around dispatch**

“It rechecks before dispatch and after the response” immediately follows the recommendation to use `show --field`, which the preceding step says makes zero model calls. The later implementation table assigns these checks to `ask`. Name `ask` or its wrapper directly in the earlier passage.

I read the complete `egm-comprehension` persona in REVIEW mode, FeatureRange lines 1–161 and DetailedRange lines 162–362. No reading gaps remain.
