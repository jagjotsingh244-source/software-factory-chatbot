- source_spec: `spec-1-1-factory-repo-skeleton-licensing-and-shared-kernel-basics.md`
  summary: A CPU install of the bot's retrieval models cannot be had without the GPU stack: the serve env's single `gpu` extra holds sentence-transformers with vLLM, and PyPI Linux torch pulls NVIDIA libraries (restricted, add-on only).
  evidence: Verified in envs/serve/pyproject.toml and its lockfile; needs a CPU torch source or a separate extra before the retrieval index story and the local Docker bundle. Severity medium.
- source_spec: `spec-1-1-factory-repo-skeleton-licensing-and-shared-kernel-basics.md`
  summary: Neither `gpu` extra has ever been installed; the sdist-only causal-conv1d may fail to build without extra build-dependency settings.
  evidence: maybe-false, medium if true (unverified): settled by the first `uv sync --extra gpu` on a Linux GPU box.
- source_spec: `spec-1-1-factory-repo-skeleton-licensing-and-shared-kernel-basics.md`
  summary: AGENTS.md still says git is not initialised here and its contract/ dependency list omits PyYAML.
  evidence: Confirmed in AGENTS.md; fix edits an agent-context file. A bmad-project-context refresh after Story 1.1 covers it.
