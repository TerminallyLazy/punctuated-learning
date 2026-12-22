# Punctuated Learning in one file

[Project](https://github.com/TerminallyLazy/punctuated-learning) · [Source ZIP](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/downloads/punctuated.zip) · [Build script](https://github.com/TerminallyLazy/punctuated-learning/blob/main/tools/portable.py)

Use Python 3.11 or newer on Linux or macOS. The ZIP contains plain Python, two recorded exercises, a walkthrough and examples. The first command runs a disposable rehearsal. It needs no Git installation, package installer, network, model or API key. You can inspect the files before running any code.

~~~sh
python3 punctuated.zip live
python3 punctuated.zip demo
~~~

The `live` command measures two parsers and uses fixed teaching proposals. It has no access to an existing pilot. The worker tries an existing action, learns from measured mistakes, compares the new rule with the old one, restarts and rolls back. The default demo replays saved classroom answers and proof evidence. It cannot approve changes in your own pilot.

## Start with a problem

You can start before you know what an agent should do. Think of a couple of recent failures, a counterexample and an explanation you could test. Use a fresh, private directory for each project.

~~~sh
STATE="$HOME/.local/state/learning-notes"
python3 punctuated.zip --state "$STATE" init
python3 punctuated.zip --state "$STATE" note "The booking import split a city in two." \
  --source support --tag import --outcome failed --why "The city contained a comma."
printf '%s\n' 'The inventory import lost the end of a quoted name.' | \
  python3 punctuated.zip --state "$STATE" note - --source warehouse --tag import --outcome failed
python3 punctuated.zip --state "$STATE" note "The fixed-width feed still worked." \
  --source accounting --tag import --outcome worked
python3 punctuated.zip --state "$STATE" questions
python3 punctuated.zip --state "$STATE" recall import
~~~

`questions` groups two or more distinct failure texts with the same explicit tag. It returns IDs to inspect and includes successful reports worth preserving. Repeating the same words under another source does not increase the count. A report can be wrong. It never supplies a measured outcome, starts a teaching burst or approves a rule.

Each note holds one short observation, up to 1,000 UTF-8 bytes after normalizing whitespace. Source, tags, reported outcome and explanation are optional. A note expires after seven days unless you choose `--keep-days N`. The maximum is 365 days, capped by any configured retention limit. Re-reading never renews it. Expiration blocks retrieval immediately. Run `prune` to remove expired bodies. Use `withdraw ID --by OPERATOR` for early removal. Keep secrets and personal data out of notes and commands.

## Test an idea

Unzip the package to inspect the sources and try a complete example. From the extracted directory, run the following command.

~~~sh
python3 examples/without_git.py
~~~

Look for the quoted city in the output. The worker learns when to choose a CSV reader. It still uses the literal parser for a feed where quotation marks must be preserved. Open [the offline walkthrough](learning-lab.html) to inspect the separate Tree Ring, AnTT and Python coding exercises. Expand a chart to save its source CSV.

When you have a decision to measure, prepare a [configuration](https://github.com/TerminallyLazy/punctuated-learning/blob/main/docs/bring-your-own-task.md). Use `python3 punctuated.zip --state "$STATE" configure decision.json` from the folder with the ZIP. The measured pilot starts with zero training cases. Your earlier notes keep their original expiration dates and remain searchable through `recall import --notes`. Report fresh outcomes with `predict` and `feedback`. The default release check requires a separate [AnTT installation](https://github.com/TerminallyLazy/punctuated-learning/blob/main/docs/reproduce.md).

## Run real tests

The extracted ZIP includes a [coding exercise](https://github.com/TerminallyLazy/punctuated-learning/blob/main/docs/coding-agents.md#watch-a-rule-fail). In a Python environment with pytest installed, run `python3 examples/coding/demo.py`. It measures eight fixed changes in a temporary directory, teaches the worker when to check chunk boundaries and shows the Unicode bug that rule misses. It does not use your code or a Git checkout.

## Connect an agent

Use `python3 punctuated.zip --state "$STATE" mcp` for the read-only interface. Set absolute paths in the client's configuration. See [coding agents and JUnit](https://github.com/TerminallyLazy/punctuated-learning/blob/main/docs/coding-agents.md) for the operator workflow. Keep state outside the agent's write permissions. A single trusted local operator makes release decisions. Shared deployment needs independent authenticated review and is outside this pilot.

## Check the archive

Download [SHA256SUMS](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/downloads/SHA256SUMS) alongside the ZIP. On Linux use `sha256sum -c SHA256SUMS` in that directory. On macOS use `shasum -a 256 -c SHA256SUMS`. This checks for a mismatch with the published file.

For a persistent team, see [the operator guide](https://github.com/TerminallyLazy/punctuated-learning/blob/main/docs/team-learning.md).

From the full project sources, run `python3 tools/portable.py --check` to compare the entire ZIP with its allowlisted inputs, byte for byte. The ZIP excludes models, credentials, SQLite files, private notes, build tools, Git history and the research archive. Changing the runtime source changes its identity. Keep the version you used for a pilot until you have reviewed any upgrade.
