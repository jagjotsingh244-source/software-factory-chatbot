# Dark factory chatbot

An open-source kit that runs inside a coding agent and builds customer-support bots on one shared
fine-tuned Qwen3.5-4B.

**Status:** early. The repository skeleton, the first shared-kernel code, license records and CI
exist; the pipeline itself is not built yet.

## Layout

| Folder | What lives there |
| --- | --- |
| `contract/` | Definitions every unit shares: hashing, validated artifacts, time, schemas, constants |
| `kit/` | The pipeline a coding agent drives |
| `runtime/` | The bot that ships |
| `site/` | The bot website |
| `lab/` | Maintainer-only training and evaluation |
| `agents/` | Instruction files for coding agents |
| `envs/` | The serve and train environments, each with its own lockfile |
| `tools/`, `tests/` | Repository checks and tests |
| `docs/licenses/` | A license record for every third-party library, model and tool |
| `spikes/`, `_bmad-output/` | Experiments and planning documents |

## Set up and check

Needs [uv](https://docs.astral.sh/uv/) 0.12.17. uv fetches Python 3.12 if it is missing.

```sh
uv lock --check --project envs/serve
uv lock --check --project envs/train
uv sync --locked --project envs/serve
uv sync --locked --project envs/train
uv run --locked --project envs/serve pytest
uv run --locked --project envs/train pytest
uv run --locked --project envs/serve python tools/lint_deps.py
uv run --locked --project envs/serve python tools/validate_schemas.py
uv run --locked --project envs/serve python tools/check_licenses.py
```

A default sync installs no GPU libraries. They sit in each environment's optional `gpu` extra, which
includes NVIDIA proprietary libraries under NVIDIA's own terms. Linux GPU wheels need glibc 2.28 or
later.

## License

Apache License 2.0. See [LICENSE](LICENSE). Third-party components keep their own licenses, recorded
in [docs/licenses/](docs/licenses/).
