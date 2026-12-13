"""Public mock memory contract. No external endpoint, private input or treatment-specific checks."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from typing import Protocol


@dataclass(frozen=True)
class Fact:
    key: str
    value: str
    revision: int

    def text(self):
        return f"{self.key} {self.value} v{self.revision}"


class Memory(Protocol):
    def put(self, fact: Fact) -> None: ...
    def next_session(self) -> None: ...
    def lookup(self, key: str) -> tuple[Fact, ...]: ...


MODES = ("full-context", "reset-only", "chronological", "exact", "full-text", "external")


class LocalMemory:
    def __init__(self, mode):
        if mode not in MODES[:-1]:
            raise ValueError("unknown_memory_mode")
        self.mode = mode
        self.history = []

    def put(self, fact):
        self.history.append(fact)

    def next_session(self):
        if self.mode == "reset-only":
            self.history.clear()

    def lookup(self, key):
        if self.mode in ("full-context", "reset-only"):
            return tuple(self.history)
        if self.mode == "chronological":
            return tuple(self.history[-2:])
        if self.mode == "exact":
            return tuple(f for f in self.history if f.key == key)
        terms = set(re.findall(r"\w+", key.casefold()))
        return tuple(f for f in self.history if terms <= set(re.findall(r"\w+", f.text().casefold())))


class FileMock:
    """Disposable external-service stand-in. Reopen the record file on every call."""
    def __init__(self, path):
        self.path = Path(path)
        self.path.touch(exist_ok=False)

    def put(self, fact):
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(vars(fact)) + "\n")

    def next_session(self):
        pass  # No process-local record cache.

    def lookup(self, key):
        with self.path.open(encoding="utf-8") as stream:
            records = [Fact(**json.loads(line)) for line in stream]
        return tuple(r for r in records if r.key == key)


@dataclass(frozen=True)
class Recall:
    initial: str | None
    final: str | None
    correction: bool
    first_tokens: int
    context_tokens: int
    recalled: int
    writes: int
    write_bytes: int


def exercise(service: Memory):
    """Same update, distraction, query and one allowed correction for every service."""
    history = (Fact("label", "amber", 1), Fact("label", "blue", 2),
               Fact("note", "label", 1), Fact("locale", "fr", 1))
    writes = list(history)
    for item in history:
        service.put(item)
    service.next_session()

    def read():
        records = service.lookup("label")
        if type(records) is not tuple or any(type(f) is not Fact or type(f.revision) is not int
                                             or f not in writes for f in records):
            raise ValueError("unbound_memory_record")
        relevant = [f for f in records if f.key == "label"]
        value = max(relevant, key=lambda f: f.revision).value if relevant else None
        return value, records, sum(len(f.text().split()) for f in records)

    initial, records, first_tokens = read()
    correction = initial != "blue"
    if correction:
        # A corrective instruction is visible only after the failed first probe.
        update = Fact("label", "blue", 3)
        service.put(update)
        writes.append(update)
    # A fresh session tests durable recovery, even for services that dropped the update.
    service.next_session()
    final, again, second_tokens = read()
    return Recall(initial, final, correction, first_tokens, first_tokens + second_tokens,
                  len(records) + len(again), len(writes), sum(len(f.text().encode()) for f in writes))


def probe(mode):
    if mode != "external":
        return exercise(LocalMemory(mode))
    with TemporaryDirectory() as folder:
        return exercise(FileMock(Path(folder) / "mock.jsonl"))
