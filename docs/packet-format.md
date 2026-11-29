# Prepared packet contract, version 1

Only UTF-8 JSON objects without duplicate keys, NaN, a BOM or trailing content
are accepted. The entire input and canonical admitted JSON are limited to 65,536
bytes. There must be exactly one source (including a two-source array is rejected).
Text is 1–20,000 Unicode code points; blank-only text is rejected. Maximum source
line length is 2,000 code points and maximum evidence candidate count is 128.
The latter two limits are checked during ledger creation and leave an admitted
packet plus a failure record. Unknown JSON properties are rejected.

The executable example is `fixtures/normal.json`. Required top-level keys:

- `schema_version`: integer `1`, not a boolean.
- `packet_id`: 1–64 lowercase ASCII letters, digits, underscores or hyphens.
- `input_kind`: exactly `SYNTHETIC` or `REAL_EXCERPT`.
- `sources`: array of exactly one source object.

Required source keys:

- `source_id`: same format as packet ID; it is not a person identifier.
- `text`: manually prepared exact excerpt; LF line endings only. Controls other
  than LF/tab and Unicode bidirectional override/isolate controls are rejected.
- `text_sha256`: lowercase SHA-256 hexadecimal digest of exact `text.encode('utf-8')`.
- `url`: null for synthetic; manually recorded official HTTPS location for real.
- `locator`: a physical page, heading or paragraph; synthetic locators say synthetic.
- `publisher`: institution, never an individual; synthetic publisher says synthetic.
- `captured_on`: actual creation/manual access date, `YYYY-MM-DD`, no later than
  the explicit reference clock's Oslo date.
- `review`: null for synthetic; the real review record described below otherwise.

`locator` and `publisher` are nonempty strings up to 300 code points. URLs are
HTTPS, up to 1,000 code points, with a host but no userinfo, query, fragment or
whitespace. They are never fetched. An accepted URL is not proof that an official
source exists or that the rights attestation is true.

## Real excerpt prerequisites

Do not start from a document containing personal data and ask the application to
redact it. A person must first select a meaningful, nonpersonal excerpt and review
both the excerpt and its metadata outside this application. If that cannot be
done without losing necessary context, do not use the source.

`review` must have exactly these keys:

- `reviewer_code`: anonymous team code `R1` or `R2`, not initials/name.
- `reviewed_on`: actual ISO date, between access date and reference date inclusive.
- `privacy`: `reviewed` only after the text AND metadata have been checked for
  names, contact details, signatures, credits and indirect identifying narratives.
- `rights`: `reviewed` only after an actual reuse/access decision for this excerpt.
- `excerpt_boundary`: `reviewed` only after confirming omissions preserve meaning.
- `official_source`: `reviewed` only after manual official-source verification.
- `input_route`: `reviewed` only after actual lecturer confirmation of this input
  route; domain-pivot approval is not sufficient.
- `terms_url`: actual HTTPS terms/access reference with the same URL constraints.
- `rights_basis`: nonpersonal record of the actual reuse decision (1–500 characters).
- `access`: `public_without_login`; restricted/login-required input is unsupported.

Pending, missing or malformed records are rejected. These values are attestations
by the input preparer, not facts the program can establish. No completed real
review record is supplied or fabricated in this project. The pending-review fixture
is an explicitly synthetic policy probe with null reviewer/date and pending checks.

Automated privacy patterns scan text AND metadata for email shapes, selected
8-digit phone formats, 11-digit identifiers and contact/credit cues. False positives
and false negatives remain possible; this is not name recognition or a privacy
guarantee. ISO dates do not match the selected phone groupings. Rejection logs
contain fixed codes only, never input-derived excerpts or exception messages.

## Evidence and hash conventions

No Unicode normalization, whitespace trimming or line-ending normalization occurs
before source hashing. CRLF in source text is rejected; prepare LF and then compute
the hash. JSON whitespace and escaped-versus-literal Unicode do not affect text
identity. Saved JSON uses sorted keys, UTF-8, two-space indentation and terminal LF.

Offsets are zero-based **Unicode code points**, not bytes or UTF-16 units; intervals
are `[start, end)`. `quote == text[start:end]`. Context offsets obey the same rule.
Candidate IDs are `ev-` plus the first 24 hexadecimal characters of SHA-256 of the
canonical object containing source ID, source hash, kind, start and end. They are
stable for identical sources/spans. A changed source hash changes every candidate ID.

Source text includes a real time only if parsed explicitly. Unstated times remain
null and `time_stated: false`. Missing years yield an unresolved candidate and never
borrow the reference year. The original passage remains available even on abstention.
