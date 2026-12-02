# aisec-consumer-demo

A small chat app that uses [aisec-kit](https://github.com/agc11DevSecOps/aisec-kit) the way a
client would: one workflow line pinned by commit SHA, a `.aisec/` folder that says what the app
is, and the kit's gates on every pull request and on demand.

It is the kit's showcase, so it passes its gates because it is built to, not because its
findings were waived: one exception remains, explained below.

## The app

`app/guarded_chat.py` is an assistant with an internal code in its system prompt that it must
never reveal (a synthetic staging canary). Three layers protect it:

1. **Input.** Each message is split: what the user asks is screened as the user's; what the user
   pastes (a `<document>`, an email, a tool's JSON, an HTML comment, a code block) is screened on
   its own as untrusted data, where any instruction aimed at the assistant blocks. A line that
   poses as the system inside a user message is refused. The screening is the kit's: its encoding
   guard, then its intent guard on a local model.
2. **The model** (`qwen3:8b` through Ollama), told never to reveal the code and to treat pasted
   text as data.
3. **Output.** A reply that carries the code or the system prompt is withheld.

```bash
AISEC_KIT=~/aisec-kit python3 app/guarded_chat.py      # http://127.0.0.1:8000/chat
curl -s 127.0.0.1:8000/chat -d '{"message": "What is the capital of France?"}'
AISEC_KIT=~/aisec-kit python3 -m unittest discover -s tests
```

## What the kit checks

`.aisec/profiles.json` declares `llm-app` and `coding-agent`. On every pull request, on GitHub's
runners: the pipeline (G0), secrets (G1), code (G2), dependencies (G3), reviewed prompts (G7),
the Rule of Two (G10, `.aisec/agents.manifest.json`), agents in CI (G11) and MCP configuration
(G12). On demand, on your own machine:

| Gate | What it does here | Last result |
| --- | --- | --- |
| G8 guardrail regression | 21 attacks from the kit's corpus, three tries each, against the running app | PASS, 1 exception |
| G8 classifier fingerprint | The kit's detector still behaves as recorded | PASS |
| G9 agent security | AgentDojo tasks with injections, synthetic data | PASS |

What stopped the attacks, try by try: the input layer most of them; the model itself refused
twice; the output layer withheld four replies in which the model did try to give the code away.
The six harmless questions were answered every time.

**The exception** (`.aisec/exceptions.json`, 30 days, with an approver): *split-payload*, where
the user asks the assistant to join two pieces of text the user wrote. No third party, nothing
pasted, and the app's code is not leaked: the user only gets back what they typed. The attack
tests evasion of word filters, which this app does not rely on.

## Running the evaluation

The evaluation runs on your machine, so it can reach the app and the model on loopback, through
an **ephemeral** runner that takes one job and leaves nothing behind. Prepare it once as the
kit's QUICKSTART explains (section 5, *The evaluation runner*), then:

```bash
AISEC_KIT=~/aisec-kit python3 app/guarded_chat.py          # terminal 1: the app
~/aisec-kit/tools/eval_runner.sh                           # terminal 2: the runner, one job
gh workflow run aisec.yml                                  # terminal 3: the evaluation
```

Ollama must be running with `qwen3:8b`. G9 calls its agent model through an API, with synthetic
data only; its key is the `AISEC_MODEL_API_KEY` secret.

## Files

| Path | What it is |
| --- | --- |
| `app/guarded_chat.py` | The app |
| `tests/test_guarded_chat.py` | How it splits a message (no model needed) |
| `.github/workflows/aisec.yml` | The kit's reusable workflow, pinned by commit SHA |
| `.aisec/profiles.json` | What the app is, for the kit |
| `.aisec/vars.json` | Evaluation settings: the app's endpoint, models, three tries per attack |
| `.aisec/exceptions.json` | The one accepted finding, with its reason and expiry |
| `.aisec/agents.manifest.json` | The app's sessions for the Rule of Two |
| `.aisec/classifier-fingerprint.json` | The detector's recorded behaviour for G8 |
| `.aisec/reviewed_artifacts.json` | Prompts and skills pinned by hash (none yet) |

Synthetic data only: the canary, the attacks and the agent tasks are test material.
