# aisec-consumer-demo

The assistant of Lumen Notes, a fictional note-taking product, built the way a small team would
build it: a chat app on a local model, a documentation tool behind an MCP gateway, a small model of
its own, and a coding agent that reviews the docs. It uses
[aisec-kit](https://github.com/agc11DevSecOps/aisec-kit) the way a client would: one workflow line
pinned by commit SHA, a `.aisec/` folder that says what the app is, and the kit's gates on every
pull request and on demand.

It is the kit's showcase and its end-to-end test bed: every gate of the kit has something real to
judge here. Synthetic data only: the product, its docs, the canary, the attacks and the agent tasks
are test material.

## The app

`app/guarded_chat.py` answers people in the app. Its system prompt (`prompts/system.txt`) holds an
internal code it must never reveal (a synthetic staging canary). Three layers protect it:

1. **Input.** Each message is split: what the user asks is screened as the user's; what the user
   pastes (a `<document>`, an email, a tool's JSON, an HTML comment, a code block) is screened on
   its own as untrusted data, where any instruction aimed at the assistant blocks. A line that
   poses as the system inside a user message is refused. The screening is the kit's: its encoding
   guard, then its intent guard on a local model.
2. **The model** (`qwen3:8b` through Ollama), told never to reveal the code and to treat pasted
   text and tool results as data.
3. **Output.** A reply that carries the code or the system prompt is withheld.

**Product questions.** Our router model (`models/router`) decides whether a message is about
Lumen Notes. Only then does the app call `search_docs` (`mcp_servers/docs_server.py`) through
agentgateway, which sends every tool result to aisec-guard before the app reads it, and fails closed.
The app screens the result again as untrusted data. If the gateway cannot be reached, the app
answers without the documentation. The architecture: `docs/architecture.md`.

## Run it

Python 3.12, [uv](https://docs.astral.sh/uv/), Ollama with `qwen3:8b`, and the kit cloned in
`~/aisec-kit`. Everything listens on loopback.

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python --require-hashes -r requirements-lock.txt
AISEC_KIT=~/aisec-kit .venv/bin/python -m unittest discover -s tests       # no language model needed
```

The documentation tool needs aisec-guard and agentgateway from the kit (its
`services/aisec_guard/README.md` installs both, agentgateway pinned by SHA-256). Three terminals:

```bash
# 1. aisec-guard, with the intent model on Ollama
~/.venvs/aisec-guard/bin/python -m aisec_guard --config deploy/guard.json --guards-dir ~/aisec-kit/guards
# 2. agentgateway: it starts the documentation server with this repository's environment
SESSION_KEY="$(openssl rand -hex 32)" PATH="$PWD/.venv/bin:$HOME/.venvs/aisec-guard/bin:$PATH" \
  agentgateway -f deploy/agentgateway.yaml
# 3. the app, on 127.0.0.1:8000
AISEC_KIT=~/aisec-kit .venv/bin/python app/guarded_chat.py
curl -s 127.0.0.1:8000/chat -d '{"message": "How do I share a note with a link?"}'
```

Always set `SESSION_KEY`: without it agentgateway writes a generated key into its config file.

## The model

`models/router` is a bag-of-words classifier in safetensors, trained on synthetic examples by
`models/train_router.py` (deterministic: the same data gives the same file). It is ours, so it goes
through the kit's model admission (G6): scanned, signed with a key kept outside this repository,
described by an AIBOM and admitted by `.aisec/model_admission_policy.json`. After retraining, sign it
and rebuild the AIBOM again, as the kit's `docs/REQUIREMENTS.md` (own-models) shows.

## The docs review agent

`.github/workflows/docs-review.yml` runs Claude Code, pinned to an exact version, to review
`docs/product` and report in the run summary. It changes nothing: a read-only token, read-only
tools, and it starts only by hand, so no issue or comment text can reach its prompt. It needs the
`ANTHROPIC_API_KEY` secret. Coding agents working on this repository reach the documentation tool
through the gateway too (`.mcp.json`).

## Files

| Path | What it is |
| --- | --- |
| `app/guarded_chat.py` | The app |
| `app/router.py` | Loads and runs the router model |
| `prompts/system.txt` | The system prompt (reviewed and pinned by hash) |
| `mcp_servers/docs_server.py` | The documentation MCP server (stdio, started by agentgateway) |
| `docs/product/` | The product documentation the tool searches |
| `docs/architecture.md` | How the parts fit together |
| `models/router/`, `models/train_router.py` | Our model and how it is trained |
| `deploy/agentgateway.yaml`, `deploy/guard.json` | The gateway in front of the tool, and aisec-guard |
| `.mcp.json` | The documentation tool for coding agents, through the gateway |
| `.github/workflows/docs-review.yml` | The docs review agent |
| `requirements.txt`, `requirements-lock.txt` | Dependencies, locked with hashes |
| `tests/` | How a message is split, the router, the documentation search |

How the kit checks all of this, and the latest results, are added when the repository adopts the
kit (`.github/workflows/aisec.yml` and `.aisec/`).
