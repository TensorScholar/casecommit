<h1 align="center">casecommit</h1>

<p align="center">
  <strong>Approval-gated support actions with durable execution claims and reconciliation.</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/casecommit/"><img alt="PyPI" src="https://img.shields.io/pypi/v/casecommit.svg"></a>
  <a href="https://github.com/TensorScholar/casecommit/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/TensorScholar/casecommit/ci.yml.svg?branch=main&amp;label=CI"></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-64748b"></a>
</p>

A refund can reach the provider just before a process crash or dropped response. Retrying with a new operation identity can duplicate customer impact; recording the attempt as failed can misstate what happened. CaseCommit persists the approved execution claim and stable idempotency key, records `in_flight` before the provider call, preserves transport ambiguity as `unknown`, and reconciles the same operation after restart.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/TensorScholar/casecommit/main/docs/assets/architecture-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/TensorScholar/casecommit/main/docs/assets/architecture-light.svg">
    <img alt="CaseCommit pipeline: bind the case, review the action, durably submit, then reconcile the result" src="https://raw.githubusercontent.com/TensorScholar/casecommit/main/docs/assets/architecture-light.svg" width="820">
  </picture>
</p>

## Run the offline transaction

```bash
python -m pip install casecommit
NO_COLOR=1 TERM=dumb casecommit demo |
  grep -E '"(disposition|state|attempt_count|audit_events)":'
```

```text
    "disposition": "review_required",
    "state": "approved",
    "state": "succeeded",
    "attempt_count": 1,
  "audit_events": 6
```

This is one synthetic in-memory refund workflow using a deterministic response generator and mock action executor. It makes no network or LLM call and issues no real refund. The filtered fields are stable; IDs and timestamps in the full JSON vary by run.

## The transaction boundary

| Capability | Implemented behavior |
| --- | --- |
| Canonical case ingestion | Exact ticket replay returns the existing analysis; changed content under the same ticket ID fails closed. |
| Evidence and policy | Current approved evidence, deterministic intent extraction, lexical retrieval, and business policy produce a reviewable action proposal. |
| Resource binding | Refunds target an explicit payment ID and normalized payment snapshot, with ownership, state, amount, currency, and remaining-refundable checks. |
| Human review | Destructive actions require review; approval rechecks policy, evidence, and the exact payment snapshot before claiming execution. |
| Execution integrity | Approval and execution intent persist together; every provider invocation first records `in_flight` and increments the attempt count. |
| Ambiguity and recovery | Execution states include `pending`, `in_flight`, `submitted`, `succeeded`, `failed`, and `unknown`; non-terminal work can be reconciled. |
| Audit | Analyses, approvals, execution transitions, and outcome observations enter a hash-chained local audit log. |

Internal deduplication and stable idempotency do not prove exactly-once external financial effects. Approval-time payment revalidation also leaves a final provider time-of-check/time-of-use interval.

## Keep the two outcomes separate

A **provider-current observation** records what an exact provider read observes now. A signed Stripe webhook is only an authenticated trigger for that read; `verified` does not mean permanently immutable.

A **support outcome** records resolution, escalation, CSAT, human minutes, and model cost. In the offline demo it is entered after mock execution. It is not inferred from a Stripe webhook or provider-current verification.

## CLI

| Command | Purpose |
| --- | --- |
| `casecommit demo` | Run the synthetic refund workflow; use memory/mock adapters by default or supply a SQLite database. |
| `casecommit analyze` | Analyze one message using the demo customer and general knowledge context. |
| `casecommit evaluate` | Evaluate an offline JSONL corpus for intent, disposition, citation recall, and unsafe-action rate. |
| `casecommit verify-audit` | Verify the hash chain in an existing SQLite ledger. |
| `casecommit export-example` | Write a demo ticket JSON document. |
| `casecommit serve` | Start the optional reference FastAPI app; install the `web` extra. |
| `casecommit --version` | Print the installed version. |

Use `casecommit COMMAND --help` for arguments and defaults. Reconciliation is exposed through the service and reference API, not a dedicated CLI command. `casecommit serve` does not automatically configure Stripe.

## Optional Stripe path

The Stripe adapter handles exact **non-Connect USD Charge refunds**: Charge lookup, refund submission, reconciliation, and current-refund verification. The separate webhook app validates the raw-body signature, timestamp, and test/live mode before triggering a provider-current read. Install `casecommit[web,stripe]` when composing both HTTP adapters.

Plan changes and cancellations remain mock-only. There is no production help-desk, CRM, email, identity, or tenant connector. SQLite is a single-node boundary, and memory storage is single-process reference infrastructure.

## Scope and evidence

Tests use synthetic fixtures, in-process HTTP transports, and signed test events. They verify CaseCommit’s contract logic, not Stripe’s retention, retry, lifecycle, or delivery behavior. Retained real Stripe test-mode evidence remains incomplete, and no customer pilot or production-readiness claim is made.

The audit log is tamper-evident, not independently tamper-proof. Deployment identity, authorization, secret lifecycle, infrastructure request limits, tenant isolation, and multi-node coordination remain outside this package.

See [limitations](docs/limitations.md), the [security model](docs/security-model.md), and the [Stripe integration contract](docs/stripe-refund-integration.md).

## Documentation

[Architecture](docs/architecture.md) · [Integration contracts](docs/integration-contracts.md) · [Product metrics](docs/product-metrics.md) · [Release validation](docs/release-validation.md) · [Roadmap](docs/roadmap.md)

Part of the [TensorScholar](https://github.com/TensorScholar) deterministic governance stack. Licensed under [Apache-2.0](LICENSE).
