# Why check records before import?

For fixed supplier feeds, a field count is a cheap independent check. A header inferred from the file can share the same defect as the data. An explicit count moves that assumption into the import job. The synthetic truncated.csv demonstrates why this matters.

## Walkthrough

1. Trace main from the CLI. It validates the positive count and opens text with newline translation disabled so csv.reader handles embedded line breaks.
2. RecordLines reads at most the remaining character budget plus one. A quoted newline does not reset the budget. Only a complete logical record resets it.
3. check compares field counts. The previous physical end plus one gives the next record's start. A mismatch keeps scanning so the final count is useful. A later parse error overrides earlier findings.
4. Try changing A,12 to A,"12,50" in a scratch copy. The quoted comma stays inside one field. Add a trailing comma and the row now has three fields, even though the last value is empty.

Time scales with input length. Memory depends on decoded record size and field count, including Python object overhead. No total file size, time or hard process-memory limit is enforced. Strict csv parsing catches some malformed quotes but cannot validate meaning, shifted columns, nullability or dialect selection. A wrong delimiter can look like valid one-column data.

Use csvkit csvclean --length-mismatch for richer row processing or qsv validate for schema checks. This CLI targets simple fixed-format CI tasks where an explicit width, physical line ranges and no row contents in logs are useful. No novelty or performance claim.
