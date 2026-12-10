"""Windows stub: HA's runner imports fcntl at module level; tests never call it."""

LOCK_EX = LOCK_NB = LOCK_UN = 0


def flock(*_a, **_k):
    pass


def fcntl(*_a, **_k):
    return 0
