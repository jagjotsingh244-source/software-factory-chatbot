# Review: technology verification of ARCHITECTURE-SPINE.md (2026-11-30)

Method: PyPI JSON API, npm registry, GitHub API / raw source, endoflife.date, `gh --help` (local), web search. Run 2026-11-30. ~15 tool calls, so some items stay unconfirmed (marked).

## Confirmed (version numbers match registries today)
Typer 0.29.3, FastAPI 0.165.0, vLLM 0.34.0, Transformers 5.24.1, TRL 1.19.0, PEFT 0.22.0, sentence-transformers 6.3.0, sqlite-vec 0.1.9, Modal 1.6.4, Vite 8.4.0, React 19.3.1, uv 0.13.10, Python 3.12 (supported to 2028-10). Source: https://pypi.org/pypi/<pkg>/json, https://registry.npmjs.org/<pkg>/latest, https://endoflife.date/api/python.json.
Qwen/Qwen3.5-4B exists; HF config architectures = Qwen3_5ForConditionalGeneration, model_type qwen3_5 (https://huggingface.co/api/models/Qwen/Qwen3.5-4B).
llama.cpp supports it: `conversion/qwen.py` registers "Qwen3_5ForConditionalGeneration", "Qwen3_5ForCausalLM", "Qwen3_5TextModel" (https://github.com/ggml-org/llama.cpp/blob/master/conversion/qwen.py); `src/llama-arch.cpp` has LLM_ARCH_QWEN35 "qwen35".
`gh repo deploy-key add <key-file> --allow-write` exists (gh 2.101.0 local `--help`).

## Findings

### HIGH-1: vLLM 0.34.0 and Transformers 5.24.1 cannot share an environment
vLLM 0.34.0 metadata pins `transformers>=5.16.1,<5.23.0`, `torch==2.14.0`; Stack lists Transformers 5.24.1. If the lab/training image and the vLLM serving image are one env (or one lockfile, as "pinned in lockfile" implies), resolution fails. Evidence: https://pypi.org/pypi/vllm/json (requires_dist). Fix: split into two pinned environments (train: Transformers/TRL/PEFT; serve: vLLM with its own transformers), or pin Transformers <5.23 everywhere and re-verify TRL/PEFT. Add the rule to the Stack section. Note the spike only proved vLLM and PEFT adapters, not the merge-to-bf16 path.

### HIGH-2: "llama.cpp v1.1.0" is not a normal build identifier
llama.cpp ships builds as `bNNNN` tags (latest today b12859, 2026-11-30); the GitHub "latest release" is a `v1.1.0` object published 2026-11-26 (target 074f1f3), which is unusual and not what Docker images, Homebrew, or `convert_hf_to_gguf.py` users reference. Evidence: https://api.github.com/repos/ggml-org/llama.cpp/releases and /releases/latest, https://github.com/ggml-org/llama.cpp/releases/tag/v1.1.0. Unconfirmed: what v1.1.0 is or whether it carries binaries. Fix: pin by `bNNNN` tag or commit SHA (and the matching `gguf` python package / convert script from the same commit); state the pin policy. Qwen3.5 support landed recently and moves fast, so convert script and runtime must come from the same pinned build.

### HIGH-3: Merge -> GGUF Q8_0 path for a LoRA-trained Qwen3.5-4B is untested
Architecture support exists (confirmed above), but nothing in the spike or evidence shows the actual chain: PEFT adapter on Gated DeltaNet + full-attention layers -> merge_and_unload -> save -> convert_hf_to_gguf -> Q8_0 -> output parity with bf16. AD-8 and AD-9 ("top cause of post-export quality loss") depend on it, and the gate then only tests the shipped artifact. Search found reports of tokenizer-not-recognized failures on Qwen3.5-4B fine-tunes, conversion failing on the VLM checkpoint layout, and `model_type` rewrites as a workaround (https://discuss.huggingface.co/t/the-bpe-pre-tokenizer-was-not-recognized/175714, https://github.com/ggml-org/llama.cpp/discussions/20711 and the unsloth GGUF discussions). Also, Qwen3.5-4B is a ConditionalGeneration (vision-tower) checkpoint: the converter wants the vision tensors handled (mmproj vs text-only) and the merge must save a layout the converter accepts. Fix: add a one-day spike (merge, convert, Q8_0, run llama-server, compare 20 prompts vs bf16 vLLM, incl. tool-call/thinking-off template) before committing AD-8; record result in spikes/.

### MEDIUM-1: Qwen3.5 training dependencies not listed
Hybrid linear-attention model needs `flash-linear-attention` (>=0.4.2 per ms-swift guide) and `causal-conv1d` for acceptable speed (torch fallback is slow); one report says FlashAttention-2 errors with Qwen3.5, sdpa stable. Not in Stack table. Evidence: https://swift.readthedocs.io/en/v4.4/BestPractices/Qwen3_5-Best-Practice.html, https://github.com/2U1/Qwen-VL-Series-Finetune. Fix: add fla / causal-conv1d (build-from-source, CUDA toolchain on Modal image) and attention implementation to Stack; note LoRA target modules must include linear-attention projections (in_proj_qkv/a/b/z, out_proj) which the spike used. TRL DPO + PEFT on Qwen3.5 is unconfirmed beyond community cards (e.g. https://huggingface.co/harshavaishnav/DPO uses TRL+PEFT on Qwen3.5-4B, with Unsloth); a short DPO smoke run belongs in the same spike. Avoid QLoRA (reported degradation on hybrid models).

### MEDIUM-2: sqlite-vec is pre-1.0 and quiet
v0.1.9 released 2026-03-31; last commit 2026-05-18 (https://api.github.com/repos/asg017/sqlite-vec/releases/latest). Brute-force KNN only (no ANN), fine for ~hundreds of chunks per bot, and "alpha" per project. Also needs a SQLite build with extension loading enabled (python.org macOS builds / some Docker slim images disable it) and FTS5 compiled in. FTS5+vec0 are separate virtual tables; RRF in kit code is the right call (no native hybrid). Fix: state the chunk-count ceiling, add a `doctor` check for `enable_load_extension` and FTS5, pin wheel per platform (macOS arm64, linux aarch64/x86_64 including Docker), and keep the Retrieval port fallback (numpy cosine) as AD-11 allows.

### MEDIUM-3: Modal Volumes + SQLite (AD-13, live topology)
Modal docs say Volumes are built for fast reads, writes from one container are not visible to others until commit/reload, and the committing container briefly can't read/write; concurrent writers get last-write-wins (https://modal.com/docs/guide/volumes). SQLite on such a filesystem (WAL needs shared memory/locks) is unsupported-by-docs; I did not find official guidance either way. Risks: transcript.sqlite corruption with scale-out >1 container; lost writes on container kill without `volume.commit()`; index.sqlite read-only is fine. Fix: cap runtime containers to 1 (`max_containers=1`) for the bot with `@modal.concurrent`, use journal_mode=DELETE or copy-on-start; call commit after each write batch (or write transcripts via a Modal Dict/Queue or append-only files); put read-only index in the image or a Volume mounted read-only. Spike-test before ship stage depends on it.

### MEDIUM-4: vLLM serving Qwen3.5-4B bf16 on Modal
Spike validated vLLM 0.34.0 on an L4 with LoRA (RESULT.md). Merged bf16 weights untested but low risk. Cold start for a 4B model + CUDA graphs on scale-to-zero is a UX issue already deferred. Fix: record in spike that merged-model serving was also loaded, and pin torch 2.14.0/CUDA of the image.

### LOW-1: uv "latest at bootstrap"
uv is 0.13.10 today (still 0.x; fast-moving). "Pinned in lockfile" does not pin the uv binary. Fix: add `required-version` in pyproject/uv.toml.

### LOW-2: "Verified against PyPI, npm, GitHub and endoflife.date" claim
Versions check out, but the claim hides gaps: llama.cpp tag is non-standard (HIGH-2) and cross-package compatibility (HIGH-1) was not verified. Reword: "versions verified; compatibility verified only for vLLM+PEFT adapters (spike)".

### LOW-3: Unverified in this pass
- Vercel static Vite+React hosting: standard and well-supported; Vite 8.4.0 Node engine requirements and Vercel's Node version were not checked. Add `engines` pin.
- `gh auth login` device flow then `gh auth logout` after deploy-key add: note the gh help warning that keys added by gh are tied to the auth token; de-authorizing the CLI app/token removes them (https://cli.github.com/manual/gh_repo_deploy-key_add). AD-16 as written ("then signs gh out") may delete the deploy key if logout revokes the token. HIGH-leaning for AD-16: verify `gh auth logout` revokes the token and thereby the key; alternative: add the key via REST API with the token, test logout, and if it breaks, use a fine-grained PAT-less flow (user adds key in browser). Rated MEDIUM-5 until tested.
- Hermes-style tool call parsing with Qwen3.5: Qwen3.5 uses a Qwen3-Coder-style XML tool format, vLLM has its own parser; not checked.
- Modal "no card" assumption already flagged in Deferred.
