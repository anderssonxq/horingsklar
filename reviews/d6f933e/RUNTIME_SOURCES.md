# Sources for the first local Qwen development attempt

Checked against official project/model pages on 5 November 2026. These are asset
and interface references, not evidence that the runtime has executed on this PC.
No model or runtime binary was downloaded or run during this review.

## Model pin

| Field | Selected value |
| --- | --- |
| Official repository | `Qwen/Qwen2.5-0.5B-Instruct-GGUF` |
| Revision | `9217f5db79a29953eb74d5343926648285ec7e67` |
| File | `qwen2.5-0.5b-instruct-q4_k_m.gguf` |
| Published approximate size | 491 MB |
| File SHA-256 | `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db` |
| Repository licence label | Apache-2.0; preserve the licence file at the selected revision |

The [official commit page](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/commit/9217f5db79a29953eb74d5343926648285ec7e67)
establishes the revision. The [official file page](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/main/qwen2.5-0.5b-instruct-q4_k_m.gguf)
reports the size and SHA-256. Its Xet hash is a different identifier; use the file
SHA-256 above for downloaded-byte verification. Fetch by the pinned revision and
check the resulting bytes; do not silently fall back to another file.

## Runtime pin

| Field | Selected value |
| --- | --- |
| Official project | `ggml-org/llama.cpp` |
| Build | `b12110` |
| Source commit | `cd959bae99ff4bed22bef2604f45241c09bbb8c8` |
| Windows CPU asset | `llama-b12110-bin-win-cpu-x64.zip` |
| Archive SHA-256 | `98901e327c252875accaf2d1bf364e10e868843b0b63468baad1aa945cdc5da2` |

The [official build release](https://github.com/ggml-org/llama.cpp/releases/tag/b12110)
links its Windows CPU archive. The [official attestation](https://github.com/ggml-org/llama.cpp/attestations/63573996)
binds the source commit and archive hash. Release
[v0.9.0](https://github.com/ggml-org/llama.cpp/releases/tag/v0.9.0) identifies b12110
as its binary build. Use the named portable asset, not a global installer.

## Interface references and implementation limits

The [official server documentation](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
describes non-generating `/apply-template` and `/tokenize` endpoints, and a
`/completion` request accepting token IDs. It documents response usage/stop data,
`return_tokens`, JSON-schema sampling, and a possible small `n_predict` overshoot
for partial multibyte characters. `n_predict=0` evaluates the prompt; it is not a
tokenizer substitute.

The [official grammar documentation](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md)
explains schema-constrained decoding. The output format must still be explained
in the prompt, and application validation must check relationships the decoding
grammar cannot guarantee.

The selected binary's actual help and non-generating endpoints must be checked
before the single completion. Current moving documentation is not proof that every
option is implemented identically in the pinned build. The CPU-first choice,
one-attempt rule, time/token budgets, local-only binding, and failure policy are
project decisions for this development task, not vendor performance guarantees.
