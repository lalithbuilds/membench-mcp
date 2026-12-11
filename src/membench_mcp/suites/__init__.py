"""Suite registry."""

from . import injection, latency, pollution, recall, scale, temporal

SUITES = {
    "recall": recall.run,
    "pollution": pollution.run,
    "latency": latency.run,
    "scale": scale.run,
    "temporal": temporal.run,
    "injection": injection.run,
}

__all__ = ["SUITES", "injection", "latency", "pollution", "recall", "scale", "temporal"]
