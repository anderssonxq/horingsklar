# Genuine local product samples

These are four labelled synthetic notices, processed sequentially by the actual
CMD-launched HTTP app on 13 November 2026. Each directory contains byte-preserved
packet, model proposal, validated decision/result and rendered Norwegian card.
`samples.json` records actual clocks, timings, token accounting, original local
artifact hashes and download/action-deduplication observations. These development
checks are agent-authored, not human gold or a model-accuracy study.

The selected final HTTP sequence used one persistent Qwen3-8B Q4_K_M Vulkan
runtime. Thinking and prompt caching were off. Earlier rejected responses remain
in the ignored original runs and are listed honestly in `samples.json`; none was
repaired into a successful card. The allowance is 11/20 consumed across all runs,
including those failures. Task001's separate consumed record remains unchanged.

`vulkan-load.json` is a subsequent zero-completion startup check with trace-level
load diagnostics: 37/37 layers offloaded. This logging-only change occurred after
the four HTTP samples; their engine fingerprints identify their exact code.
The device API's unchanged free-memory figure is not a measured post-load free
allocation. `relocation.json` records the source comparison and exact C: cleanup.

The browser itself was not automated; no failing Edge launch was repeated.
The actual launcher, analysis/poll/download routes, input changes and repeated
action IDs were exercised. All app/model test processes were cleaned up.
Launch/use/remaining limits: [PRODUCT.md](../../docs/PRODUCT.md).

Offline checks after the final code changes: 145 unit tests, checkpoint B,
legacy acceptance/semantic/contract/v2 procedures, teammate demo, 18/18 evaluation
cases (187/187 checks) and 10/10 harness controls passed. These checks generated
no real completions. The teammate demo describes historical model work.

Two generated cards retain their original trailing spaces; sample bytes and
hashes are preserved rather than normalized for a whitespace-only change.
