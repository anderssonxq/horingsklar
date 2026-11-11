# Architecture as built

The CLI runs synchronously and automatically once a manually prepared packet and
explicit reference clock are supplied. Runtime uses Python's standard library and
IANA timezone data; no network, model server, shell execution of source text or
plugin access is used by the application.

1. **Admission** checks exact keys/types, scope, bounds, provenance, hashes,
   privacy patterns and real-input attestations. No raw packet is persisted before
   successful admission.
2. **Ledger** identifies exact date/reference/audience/subject spans. Candidate
   dates include unresolved values and explicit problems, rather than guessed years.
3. **Interpretation** proposes candidate IDs for roles. Decisions cannot carry
   replacement factual values. This phase's role permissions are deterministic.
4. **Resolution** rebuilds the ledger, checks permitted and complete selections,
   resolves values and calculates calendar status. Selecting a publication date as
   a deadline, omitting a conflicting deadline or altering an evidence value fails.
5. **Rendering** creates a Norwegian Markdown draft with evidence anchors and
   structured artifacts. Source text is escaped as text, including Markdown/HTML.
6. **Separate verification command** reopens files, checks byte hashes, re-admits
   the packet, rebuilds the ledger, checks/recomputes the decision and result, and
   compares exact expected rendered bytes. No model is involved.

## Conservative parser

Supported dates: Norwegian full month names, `DD.MM.YYYY`, `YYYY-MM-DD`, and
Norwegian dates with missing year (unresolved). Times require explicit `kl.`, `kl`
or `klokken` plus `HH.MM`/`HH:MM`. A date-only source never receives midnight or an
assumed end-of-day deadline. Explicit foreign timezone markers and unsupported
time forms directly following a date are flagged; timezone expressions are not
generally understood. Multiple distinct deadline candidates yield `unclear`.

Date roles use explicit consultation cues (høringsfrist, svarfrist, frist for
høringsinnspill/høringssvar/innspill/uttalelser, and specified send/receive-before
phrases), publication cues, and folkemøte/informasjonsmøte/høringsmøte/befaring/webinar
cues. The closest preceding cue in a line applies. A standalone heading applies
only to the next nonblank line. Unclassified dates stay in the ledger and cause a
review issue. This rule is not a general Norwegian language understanding system.

Consultation audiences use explicit høringsinstanser/målgruppe headings and
invitation/addressing clauses. Event audiences remain separate. Wrapped audience
text and qualifications are preserved up to a blank line or another explicit field.
Negative or mixed event/consultation wording is unresolved with the exact passage
retained. A bare audience heading is not a known audience. No legal eligibility
or inferred right to participate is produced.

Case references require an explicit case label followed by a year/identifier.
Conflicting references remain unclear. Subject classification is a small literal
vocabulary; multiple category matches are unclear. Negation, remote context,
pronouns, implicit deadlines, amendment precedence and arbitrary prose remain
semantic limitations. Source-linked facts can still be assigned a wrong role.

## Development catalogue

`horingsklar/catalogue.py` is versioned and hashed into the ledger/metadata. It is
project-defined, not official; **human review is pending**. The ten development
categories are transport, land use/housing, environment/climate, education,
culture/library, sport/outdoors, water/waste, general health/care services,
business/tourism, and governance/participation. These are indexing labels, not
legal, medical or safety advice. Literal matching is provisional and cannot
establish the underlying suitability of the catalogue.

## Clock and status

`--clock` must be an ISO datetime with an explicit numeric offset or `Z`. It is
converted to Europe/Oslo and saved; the wall clock is used only for run IDs and
processing timestamps. Source local times are provisionally interpreted in
Europe/Oslo, a disclosed project policy rather than a source assertion. DST gaps
and repeated local times produce explicit uncertainty. Calendar days are plain
date subtraction, not working days. Without a source time only date-level status
is computed; same-day expiry is unknown. No deadline extension is inferred.

- `ready_for_review`: all four core fields (deadline, audience, reference, subject)
  are resolved by supported rules; no event/date issue found. Still a draft with
  pending catalogue review and human checking required.
- `needs_review`: some useful core information, but missing/unclear fields or dates.
- `abstain`: no core field can be resolved. Events/evidence may still be shown.
- `rejected`: input, selection or processing failure, or a stop request. Not a
  successful semantic abstention and not a usable card even if partial files exist.

## Verification guarantees and limits

`manifest.json` hashes all persisted artifacts except itself. Verification checks
the exact artifact set and byte hashes, then recomputes supported semantics.
Changing a card and updating its manifest hash still fails rendering recomputation;
altered selections and ledger values also fail even with updated file hashes.
The source package fingerprint must match the current code, so code changes require
new runs (old artifacts remain available). Missing/changed context is not silently
accepted. Process durations are observations, not reproducible derived values.

This detects accidental edits and inconsistent tampering; it is **not a signature**.
Someone who coherently replaces the source, all derived artifacts and hashes can
construct a different valid run. There is no external trust anchor or independent
proof of source authenticity, privacy reviews, time of capture, or interpretation.
Recomputation with the same parser can reproduce the same semantic mistake. Human
labels and independently authored evaluation remain necessary.

## Safety and phase extension

There is no autonomous publication, notification, upload, legal determination or
external tool execution. Inputs are regular files. Reads and candidate counts are
bounded. Stop requests are checked before processing and between bounded stages.
Cooperative limits are application controls, not an OS-level sandbox. A malicious
local process can still edit files or stop the process; disk permission/full-disk
failures can prevent saving even the failure record. OS isolation is unverified.

The source array, source IDs and per-source evidence identity leave room for two
sources later, but admission explicitly rejects them now. Future model integration
needs a versioned interpretation contract and a separately reviewed change to
allowed semantic selections; the present resolver deliberately enforces parser
permissions. No loose model interface or pretend inference is included.
