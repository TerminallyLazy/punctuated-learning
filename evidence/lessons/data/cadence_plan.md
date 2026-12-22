# When is a burst of rechecks worth the wait?

**Exploratory replay, 21 December 2026.** The original question concerns team learning. The Goldfish reviewers also asked about invalidating too much useful context. We already know the counts and where the historical outcomes changed. This is a retrospective design exercise on those public measurements. It is neither a prospective test nor a preregistration. I wrote these rules before computing the schedule scores.

## Question

Can batching the work of rechecking paused lessons surface changed results sooner, given the same number of funded checks? An approved finding is tied to the tested revision. Every new revision still withholds the old advice in every condition. A schedule decides which check to **repeat**, never whether an untested result can be reused. Every safety stop takes effect immediately, independently of this comparison.

## Inputs and units

Use the 21 ordered source states in `results/replay.json`. Each lesson and applicable host revision is a separate stream. An initial measurement is supplied to every condition when a stream first becomes available. Restrict to 112 adjacent source transitions. Leave out eight changes between different hosts on the same source since these form a grid, with no actual host upgrade order. Do not include any later tests built in response to the known weaknesses. Use the second run as a repeatability check.

The caller learns the available stream IDs and which of their watched files differ from the immediately preceding revision. The schedule may remember which streams have accumulated an alert since their last measurement and the date of that measurement. Results, PR titles, prose, test scores, future file changes and the next revision are hidden from the planner. A file alert flags a reason to check. It cannot prove a reversal.

## Comparison

An arrival contributes one check slot in the primary comparison. Charge each check once, even if another variant runs in the same process. Allow unused slots to roll forward in every policy. Never spend a future slot or run one stream twice on one revision. Use the final arrival as the common end of the observation window and settle available slots then. Report unused credit. Each check is assumed to include immediate review. Actual runtime and independent reviewer capacity may differ sharply.

1. **Every arrival** spends available slots at each arrival.
2. **Every fourth** spends them on the fourth, eighth and subsequent fourth arrivals.
3. **Triggered** spends them when at least two streams have a newly changed input on this arrival. It also runs by the fourth arrival since the previous batch.

Within a batch, prioritize untested alerts, then the stream with the oldest measurement. Use a reproducible hash of a seed and stream identity to resolve ties. Keep each tie order fixed across the entire replay and all schedules. Show the first 256 orders, including seed zero. These are sensitivity checks on the same data. They are not independent samples of work.

## Outcomes and challenges

Report same-revision detections, eventual detections, and total unverified stream-revisions after a change. A detection must occur before the measured result changes again. An undetected change is charged through the last applicable revision. Report the two host outcomes together as one change as well, credited only when every affected host was checked on time. Count batches separately from slots. No stale advice can escape by construction. An unavailable result still costs the user a delay.

Repeat with age alone as the ordering within a batch, all four fixed schedule phases, trigger thresholds of one and three, and two funded slots per arrival. Test sensitivity to one missing dependency by removing the alert for each changed outcome in turn. Never change the actual result to simulate an alert loss. Also check that replaying an altered outcome cannot change a plan. Count a no-budget and unlimited baseline as sanity checks.

A finding applies only to scheduling these checks. It cannot establish improved code quality, model learning, real dollar savings, a desirable policy promotion interval or an advantage on future changes. A cadence or threshold chosen here needs validation on later work. Do not change live scheduling, permissions, evidence or deployment.
