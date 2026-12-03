"""Domain errors."""


class CaseCommitError(Exception):
    """Base error."""


class NotFoundError(CaseCommitError):
    """Requested entity does not exist."""


class InvalidTransitionError(CaseCommitError):
    """Workflow transition is not valid."""


class PolicyDeniedError(CaseCommitError):
    """An action was denied by policy."""


class IntegrityError(CaseCommitError):
    """Stored evidence or audit data failed integrity validation."""
