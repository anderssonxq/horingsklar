# Original initial-run console capture

[20261127-initial-console.txt](20261127-initial-console.txt) is an **unchanged byte
copy** of the existing `tmp/product-live-initial-log.txt`, 2,620 bytes, UTF-16LE
with BOM. SHA-256:

`8e0d5ed92acf8717924ceeb2f8fcb688aba4a616efc354cfd7edb56540e90a12`

The capture's planned case order/manifest hash, all 17 case IDs, classifications
and elapsed times, and its final `Results:` path were compared directly with
`runs/current-product-evaluation/20261127-initial/evaluation.json`. All match.
The capture includes the final completion line; no truncation or sensitive runtime
material was found. No content was reconstructed, redacted or regenerated.
It is the evaluator's saved console capture, not a claim to contain the runtime's
separately retained native logs or every raw token. Byte-preserving Git attributes
prevent newline conversion of the original.

[The UTF-8 reading copy](20261127-initial-console-reading-copy.txt) is explicitly
**derived by decoding the original UTF-16LE bytes and encoding the same text as
UTF-8**. It is provided for GitHub/paper-session readability; it is not the original
byte capture, a reconstructed transcript or a summary. Read the original locally
with `Get-Content -Encoding Unicode evaluation/results/20261127-initial-console.txt`.
The UTF-8 reading copy's SHA-256 is
`01adf66fdea87c4d55b421d7aa5b92a6efa2d7c4e92346afbe467905c05067e2`.

[The already committed full JSON](20261127-full.json) preserves the original
initial observations and a **separate** `phases.audience_repair` object. A standalone
repair console file was not found among the retained live-console captures; none
has been invented. Its actual saved JSON output remains unchanged. The later
normal-use acceptance observations are recorded separately, never substituted for
these original runs or their frozen classifications.
