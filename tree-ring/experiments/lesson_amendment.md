# Transport check amendment

On the small reader’s 35th request the local completion was `" Harbor"`. A0 Lite emitted `"Harbor"`. The earlier byte-for-byte transport check stopped the run before logging that item. The single-word scorer already stripped surrounding whitespace. To keep this check meaningful, require exactly one assistant reply, test exact agreement after stripping only outer whitespace, verify that the pipe emitted done and handled no tool call, and preserve both strings wherever they differ. Use the same scoring function. Retry the interrupted prompt and continue the predetermined order. No cases, labels, displays, model parameters or passing criteria changed.

This is an exploratory study. The trial design and the first results shared one research context. The logs count completed trials. Extra transport attempts cost time and are outside the displayed input-token totals.
