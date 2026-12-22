# Examples

Run these commands from the repository root. Each rehearsal uses a temporary pilot. Your own JSON inputs and data from other tools work without a target Git repository.

| Exercise | Command or guide | What it checks |
| --- | --- | --- |
| [Live team](../punctuated/live.py) | `python3 -m punctuated live` | A challenger suggests a parser. The worker learns when to use it and withholds its choice after a contract change. |
| [Feedback only](without_git.py) | `python3 examples/without_git.py` | The same data and actions with a manual review and no teacher |
| [Coding assistant](coding/demo.py) | [Run 144 pytest checks](../docs/coding-agents.md#watch-a-rule-fail) | Which check should an agent run first? One Unicode bug escapes its first choice. |
| [Tree Ring writer](tree_ring/measure.py) | `python3 -m punctuated demo tree_ring` | Replay two learning rounds based on actual source changes and test results. |
| [AnTT](antt/measure.py) | `python3 -m punctuated demo antt` | Replay proof choices. Use `--cold` to regenerate the separate release proofs. |
| [a0lite team](a0lite_team.py) | [Local model setup](../docs/reproduce.md#run-real-a0lite-turns-on-a-local-cpu) | Run [the classroom](run_lab.py) again with fresh builder, challenger, solo and retry turns. |

The [operator guide](../docs/team-learning.md) covers persistent work. The [experiment guide](../docs/reproduce.md) distinguishes replaying saved results, repeating measurements and running new model turns.
