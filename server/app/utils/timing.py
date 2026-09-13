import time
from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def stopwatch() -> Iterator[float]:
    start = time.perf_counter()
    try:
        yield start
    finally:
        pass


def ms_since(start: float) -> float:
    return (time.perf_counter() - start) * 1000.0



