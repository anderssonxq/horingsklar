# Attributed upstream source for Task002 offline audit

llama.cpp by the ggml authors, MIT licence retained as LICENSE. Exact source ref:
`cd959bae99ff4bed22bef2604f45241c09bbb8c8` (b12110).

Three C++ files were read from the official repository through the GitHub connector
on 11 November 2026. Local Git blob hashes match the returned upstream identities.
The server README is the exact previously verified small Task001 metadata file,
reused without a download. SOURCE_FILES.json records URLs, sizes and hashes.
Git attributes preserve bytes; no source was compiled/executed and no model or
tokenizer asset was loaded. These sources are evidence references, not app inputs.

Relevant mappings: server-context.cpp:2403–2461 (final response), 811–817 (slots),
5671–5674 (props context); server-task.cpp:30–152 (parameter serialization),
332–349 (native response); server-common.cpp:141–151 (timing counters).
The README's tokens_cached description at line682 is misleading for this build:
the implementation fills it from slot.prompt.n_tokens(), not actual prompt reuse.
See docs/TASK002.md for the implementation-backed contract and scope limits.
