"""Suite registry. Entries resolve `module.run` lazily at call time so tests
(and gates) can patch the suite module without losing the registry binding."""

from . import injection, latency, pollution, recall, scale, temporal

_MODULES = {"recall": recall, "pollution": pollution, "latency": latency,
            "scale": scale, "temporal": temporal, "injection": injection}

SUITES = {name: (lambda mod=mod: mod.run) for name, mod in _MODULES.items()}


def run_suite(name: str, runner, **kwargs) -> dict:
    return SUITES[name]()(runner, **kwargs)


__all__ = ["SUITES", "run_suite", "injection", "latency", "pollution", "recall",
           "scale", "temporal"]
