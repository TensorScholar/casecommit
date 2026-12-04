<h1 align="center">casecommit</h1>

<p align="center">
  <strong>Crash-safe, approval-gated support actions with durable execution claims and reconciliation.</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/casecommit/"><img alt="PyPI" src="https://img.shields.io/pypi/v/casecommit.svg"></a>
  <a href="https://github.com/TensorScholar/casecommit/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/TensorScholar/casecommit/ci.yml.svg?branch=main&amp;label=CI"></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-64748b"></a>
</p>

When a worker crashes between sending a Stripe refund and reading the response, two naive fixes both break your ledger: retrying under a fresh operation ID pays the customer twice, while marking the attempt failed hides money that already moved.

### Why not just a Stripe `Idempotency-Key`?

An idempotency key only protects you if you persist that *exact* key before crashing, prevent the approved refund amount or target payment from changing after human sign-off, and reconcile ambiguous timeouts instead of failing them out. **CaseCommit** binds ticket content, policy evidence, payment snapshot, and human approval to a write-ahead `in_flight` claim and reconciles the exact same operation after restart.

## Quickstart

Install from PyPI and run the offline refund transaction backed by a local SQLite audit ledger (mock executor, no network or LLM call, no real charge):

```bash
python -m pip install casecommit
casecommit demo --database ./demo.sqlite
casecommit verify-audit ./demo.sqlite
```

```text
{
  "ticket": {
    "message": "I was charged twice. Please refund $49.00.",
    "payment_reference": "pay_demo_duplicate_charge", ...
  },
  "analysis": {
    "intent": "refund",
    "disposition": "review_required",
    "disposition_reasons": ["destructive_action_requires_approval"],
    "proposed_action": { "kind": "refund", "resource_id": "pay_demo_duplicate_charge", "resource_hash": "283279...", "amount": "49.00", "currency": "usd", ... }, ...
  },
  "approval": { "reviewer": "demo.manager@example.com", "state": "approved", ... },
  "execution": {
    "idempotency_key": "ro_...",
    "state": "succeeded",
    "attempt_count": 1,
    "message": "Mock refund of 49.00 USD completed.", ...
  },
  "audit_events": 6
}
audit chain valid
```

Both commands exit `0` (IDs, keys, and timestamps vary per run; workflow states and `audit_events` are deterministic).

## The commit and recovery loop

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/TensorScholar/casecommit/main/docs/assets/architecture-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/TensorScholar/casecommit/main/docs/assets/architecture-light.svg">
    <img alt="CaseCommit pipeline: bind the case, review the action, durably submit, then reconcile the result" src="https://raw.githubusercontent.com/TensorScholar/casecommit/main/docs/assets/architecture-light.svg" width="820">
  </picture>
</p>

Execution moves through explicit states—`pending` → `in_flight` → `submitted` → `succeeded` / `failed` / `unknown`—so non-terminal work stays reconcilable across crashes:

| Stage | What CaseCommit enforces |
| --- | --- |
| Canonical ticket intake | Exact replay returns the existing analysis; altered body under the same ticket ID fails closed. |
| Evidence & payment binding | Approved evidence and policy bind refunds to an explicit payment ID and normalized snapshot (ownership, state, amount, currency, remaining refundable balance). |
| Approval & write-ahead claim | Human approval re-checks policy, evidence, and payment snapshot, then persists approval and execution intent together. Every dispatch writes `in_flight` and increments `attempt_count` before calling the provider. |
| Hash-chained audit | Analyses, approvals, transitions, and provider observations append to a local hash-chained ledger. |

CaseCommit also keeps **provider-current observations** (what a live provider read returns right now—triggered by, never replaced by, a signed Stripe webhook) strictly separate from **support outcomes** (resolution, escalation, CSAT, human minutes, and cost).

## Optional Stripe adapter & CLI

Install `casecommit[web,stripe]` for the **non-Connect USD Charge refund** path (Charge lookup, refund submission, reconciliation, and current-refund verification) plus a separate webhook app that verifies raw-body signatures, timestamps, and test/live mode before triggering a provider read.

| Command | Purpose |
| --- | --- |
| `casecommit demo` | Run the offline refund transaction (in-memory or `--database` SQLite). |
| `casecommit analyze` | Analyze one message against the demo customer and knowledge context. |
| `casecommit evaluate` | Score an offline JSONL corpus on intent, disposition, citations, and unsafe actions. |
| `casecommit verify-audit` | Verify the hash chain in a SQLite ledger. |
| `casecommit export-example` | Write a sample ticket JSON document. |
| `casecommit serve` | Start the optional reference FastAPI service (`web` extra; does not auto-configure Stripe). |

Run `casecommit COMMAND --help` for options. Reconciliation is exposed on the service and reference API rather than a standalone CLI command.

## Documentation

[Architecture](docs/architecture.md) · [Integration contracts](docs/integration-contracts.md) · [Stripe refund contract](docs/stripe-refund-integration.md) · [Product metrics](docs/product-metrics.md) · [Security model](docs/security-model.md) · [Limitations](docs/limitations.md) · [Release validation](docs/release-validation.md)

## Current Scope

Tests verify contract logic with synthetic fixtures, in-process HTTP transports, and signed test events rather than Stripe's live retention or delivery semantics; real Stripe test-mode evidence remains incomplete, and no production-readiness claim is made.

Plan changes and cancellations remain mock-only, and no production help-desk, CRM, identity, or multi-tenant connectors are included. SQLite is a single-node boundary, idempotency keys cannot guarantee exactly-once external financial effects across a final provider race window, and the local audit chain is tamper-evident rather than independently tamper-proof. See [limitations](docs/limitations.md) and [security model](docs/security-model.md).

Part of the [TensorScholar](https://github.com/TensorScholar) stack. Licensed under [Apache-2.0](LICENSE).
