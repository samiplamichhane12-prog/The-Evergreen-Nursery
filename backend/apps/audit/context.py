import threading

_local = threading.local()


def set_actor(user):
    _local.actor = user if getattr(user, "is_authenticated", False) else None


def get_actor():
    return getattr(_local, "actor", None)


def clear_actor():
    if hasattr(_local, "actor"):
        del _local.actor
