"""Suite registry."""

from . import latency, pollution, recall

SUITES = {
    "recall": recall.run,
    "pollution": pollution.run,
    "latency": latency.run,
}

__all__ = ["SUITES", "latency", "pollution", "recall"]
