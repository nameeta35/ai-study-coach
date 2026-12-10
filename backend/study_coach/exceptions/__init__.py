class IdempotencyConflict(Exception):
    """An idempotency key was reused for a different request in the same scope."""
