"""Resource counters belong to one scope and sampling window, never to every task."""
from dataclasses import dataclass
import sys
import time
from typing import Protocol

from experiments.instrumentation.evidence import derived, identifier, missing, natural, observed, require


@dataclass(frozen=True)
class Counters:
    clock: str
    at_ns: int
    scope: str
    cpu_ns: int | None = None
    gpu_busy_ns: int | None = None
    peak_rss_bytes: int | None = None
    energy_uj: int | None = None


class Meter(Protocol):
    def sample(self) -> Counters: ...


class ProcessMeter:
    """Opt-in measurement of this Python process only. RSS is lifetime high water."""
    def sample(self):
        rss = None
        if sys.platform in ("linux", "darwin"):
            import resource
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            if sys.platform == "linux":
                rss *= 1024
        return Counters("host-monotonic", time.monotonic_ns(), "python-process",
                        cpu_ns=time.process_time_ns(), peak_rss_bytes=rss)


def resources(clock, start, end, samples=None):
    fields = ("cpu_ns", "gpu_busy_ns", "energy_uj", "peak_rss_bytes")
    if samples is None:
        return {k: missing("no_resource_meter") for k in fields}
    a, b = samples
    require(a.clock == b.clock == clock and a.scope == b.scope and identifier(a.scope)
            and natural(a.at_ns) and natural(b.at_ns) and (a.at_ns, b.at_ns) == (start, end)
            and start < end, "resource_window_mismatch")
    out = {"scope": observed(a.scope, "meter scope"), "clock": observed(clock, "meter clock"),
           "start_ns": observed(start, "first sample"), "end_ns": observed(end, "last sample")}
    for key in fields:
        left, right = getattr(a, key), getattr(b, key)
        require(all(v is None or natural(v) for v in (left, right)), "invalid_resource_counter")
        if left is None or right is None:
            out[key] = missing("missing_counter")
        elif right < left:
            out[key] = missing("counter_reset_or_wrap")
        elif key == "peak_rss_bytes":
            out[key] = observed(right, "scope lifetime high water at window end")
        elif key == "gpu_busy_ns" and right - left > end - start:
            out[key] = missing("invalid_single_device_duration")
        else:
            out[key] = derived(right - left, "end minus start in one meter scope")
    return out
