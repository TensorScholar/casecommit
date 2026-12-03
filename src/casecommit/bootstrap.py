"""Composition root."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from casecommit.adapters.actions import MockActionExecutor
from casecommit.adapters.billing import MemoryBillingReader
from casecommit.adapters.generator import DeterministicResponseGenerator
from casecommit.adapters.memory import MemoryStore
from casecommit.adapters.sqlite import SQLiteStore
from casecommit.application.service import CaseCommitService
from casecommit.domain.models import PaymentSnapshot


def build_service(
    database: str | Path | None = None,
    *,
    payments: Iterable[PaymentSnapshot] = (),
) -> CaseCommitService:
    store = SQLiteStore(database) if database else MemoryStore()
    return CaseCommitService(
        store=store,
        generator=DeterministicResponseGenerator(),
        action_executor=MockActionExecutor(),
        billing_reader=MemoryBillingReader(payments),
    )
