"""Windows stub for HA's file-descriptor limit helper."""

RLIMIT_NOFILE = 7
RLIM_INFINITY = -1


def getrlimit(_r):
    return (8192, 8192)


def setrlimit(_r, _l):
    pass
