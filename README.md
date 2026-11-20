# deim-agent — AI merge-request reviewer for GitLab

Code gets written faster than it gets reviewed. Every extra hour a merge request waits for a human is an hour of context lost, branches drifting from `master`, and teammates blocked. **deim-agent keeps review speed in step with development speed**: the moment an MR is opened, an AI reviewer reads the diff and comments on it, so the human reviewer starts from a prepared, prioritised list instead of a blank page.

It is a self-hosted setup of [PR-Agent](https://github.com/qodo-ai/pr-agent) (MIT) wired to GitLab, with Spanish (rioplatense) output tuned for the DEIM team. This repository holds the Docker Compose stack, the bootstrap scripts, a synthetic demo project and the documentation.

## What it does for the team

- **Instant first pass.** Opening an MR triggers the review automatically. A 👀 reaction appears within seconds to show it started; the review and suggestions follow within about a minute in our demo runs.
- **Findings where they matter.** Key issues (SQL injection, resource leaks, off-by-one pagination, hard-coded secrets, …) are posted as **inline threads on the exact lines**, plus a summary with review effort, security concerns and test coverage.
- **One-click fixes.** `/improve` posts **committable suggestions** that you apply with GitLab's "Apply suggestion" button.
- **Stays in sync with the code.** Every push re-runs the review. Fixed findings are listed as resolved, and bot threads whose flagged line was changed by the fix are closed automatically (resolution is line-based).
- **Humans stay in charge.** The bot is a Developer-level user: it comments, it never approves or merges.
- **No ceremony.** Nothing to type for the normal flow. A manual re-run is a `/review` comment on the MR.
- **Your language, your tone.** Output is in Spanish with voseo; fixed labels are translated by `i18n/sitecustomize.py`.
- **Model-agnostic.** The LLM is a configuration setting (any OpenAI-compatible endpoint). The demo compares two models on the same MR (`/review --config.model=...`).
- **Cheap to run.** Cost is only LLM usage; see [`docs/costs.md`](docs/costs.md) for the model.

## How it works

```
Dev opens MR ─► GitLab webhook ─► PR-Agent ─► LLM (OpenAI-compatible)
                                      │
                                      └─► comments back as "DEIM AI Reviewer"
```

1. A per-project webhook notifies PR-Agent on MR and comment events (shared secret).
2. PR-Agent reads the diff with the bot's token, asks the model, and publishes the result.
3. It keeps no data of its own.

Details: [`docs/architecture.md`](docs/architecture.md).

## Quick start (local demo)

Requirements: Docker with Compose and ≥ 7 GiB RAM for the VM, `git`, `curl`, `python3`, `openssl`, and an OpenAI-compatible API key.

```bash
cp .env.example .env && chmod 600 .env   # fill in the API key and a strong GitLab root password
./scripts/bootstrap.sh                   # starts GitLab (5–10 min the first time), creates the bot, project and webhook
./scripts/seed-repo.sh                   # pushes the synthetic demo repo (no MRs yet)
./scripts/seed-repo.sh --no-push --open-mrs feature/payment-search
```

Open `http://localhost:8929`, sign in as `root`, and watch the MR. The full walkthrough, troubleshooting and demo-day checklist are in [`RUNBOOK.md`](RUNBOOK.md) and [`docs/demo-script.md`](docs/demo-script.md).

To demo from another machine, set `GITLAB_BIND` and `GITLAB_EXTERNAL_URL` in `.env` (see the runbook section "Demo from another machine").

## What is in this repo

| Path | Purpose |
|---|---|
| `docker-compose.yml` | GitLab CE and PR-Agent, both pinned by digest |
| `scripts/` | `bootstrap.sh` (idempotent setup), `seed-repo.sh` (demo MRs), `teardown.sh` |
| `i18n/` | Spanish label translation and the 👀 start reaction, loaded into PR-Agent at startup |
| `demo-repo/` | Synthetic payments project with planted bugs and a live-fix overlay |
| `docs/` | Architecture, costs, results of the model comparison, demo script, proposal |

## Things to know before adopting it

- **Data leaves the network** when a hosted model is used: the diff is sent to the LLM provider. A self-hosted model removes that at the cost of GPU capacity. See the proposal in [`docs/proposal.md`](docs/proposal.md).
- AI review complements human review; it does not replace it. Expect some false positives and misses; measured results per defect are in [`docs/results.md`](docs/results.md).
- The demo uses synthetic code only.
