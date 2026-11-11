# Opt-in v2 development contract (selected before implementation)

Entry point: `run-v2 PACKET --clock OFFSET_DATETIME [--proposal FILE] --out ROOT`.
No proposal means baseline **deterministic-v2-1**. Supplied files declare
**supplied-synthetic-v2**; neither path invokes a model. Packets and human annotations
remain v1. Catalogue contents/version are fixed; historical comparison requires
the same catalogue, as it already did before this task.

Ledger, proposal (saved as decision.json), result and metadata are version 2.
Binding includes canonical packet hash, source hashes/IDs, reference clock and
catalogue version/hash. Exact half-open Unicode spans and source context survive.
The ledger includes temporal/reference/subject candidates and bounded neutral line
and paragraph passages, plus wrapped audience passages. Maximum 128 candidates;
overflow fails. Neutral passages retain paragraph context; passage selection is a
linguistic judgement and can still omit a necessary qualification. It is not proven
semantically correct merely because the source span is genuine.

The encoded ledger also has a 2,000,000-byte cap matching saved-artifact reads.
Missing-year uncertainty is not an invalidity permitting exclusion. Only explicit
qualification or actual invalid date/time permits the fixed exclusion reason.

Proposals carry IDs and role/category IDs only. Every date candidate appears exactly
once with role deadline, meeting, site_visit, webinar, publication, unresolved or
excluded. Exclusion is allowed only for explicit qualification/invalidity, with a
fixed reason. All other temporal candidates must remain assigned or unresolved.
Multiple deadlines are retained and resolved conservatively: distinct dates prevent
combining their components; equal dates with conflicting times preserve the date.
Role hints do not restrict positive role choices. Explicit qualified dates never
establish a known current deadline component, even under a supplied proposal.

At most one consultation audience and case-reference selection, multiple separate
event audiences and at most one subject selection are permitted. Audience IDs must
be neutral passages; reference IDs must be references; a subject category must be
among the code-discovered categories on its selected subject candidate. Both
interpreters use this same ledger, validator, resolver and renderer.

Date/time components independently use known/unspecified/unclear, with a null value
unless known. Invalid date/year must not erase a valid time and vice versa.
Calendar days use a known date; an instant requires known date/time and a unique
Europe/Oslo mapping. DST gap/fold affects derived instant, not literal components.
Partial wording remains in the ledger. Qualification/role uncertainty blocks current
deadline assertions separately from component validity.

Full v2 verify checks engine identity, re-admission, exact rebuilt ledger, proposal
validation and recomputed result/card. Only deterministic mode also requires parser
proposal equality. Historical scoring reads saved v1 or v2 assertions without
extracting or upgrading old semantics. Structural invalid-attempt retention follows
checkpoint A boundaries. Annotation v1 is unchanged. Outputs remain drafts with
semantic_correctness_proven=false, model_calls=0 and explicit method identity.
