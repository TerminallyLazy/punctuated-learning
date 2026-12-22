"""Literal Bash examples, shared by the operator guide and the disposable replay."""

SETUP = """lesson=("$TRM_LEDGER" --repo "$TRM_REPO" --store "$TRM_STORE")
if [[ -n "${TRM_HOST:-}" ]]; then
  lesson+=(--a0lite "$TRM_HOST")
fi"""
RECORD = '"${lesson[@]}" record --proof "$PROOF" < "$FILING"'
RECALL = '"${lesson[@]}" recall --lesson "$KEY"'
INVESTIGATE = '"${lesson[@]}" investigate --lesson "$KEY"'
APPROVE = r'''"${lesson[@]}" approve --lesson "$KEY" --expected "$ID" \
  --by "$REVIEWER" --proof "$PROOF"'''
SHOW = '"$Q" -I -B "$LIVE" show "$KEY" --time current --field observed'
ASK = r"""printf '%s\n' "$QUESTION" | "$Q" -I -B "$LIVE" ask "$KEY" --time current"""
