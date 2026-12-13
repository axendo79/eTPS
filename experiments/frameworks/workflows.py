"""Public toy inputs and independent action checks. Never execute submitted code."""
from dataclasses import dataclass
from hashlib import sha256

from etps_v02.scorer import OUTCOMES, UNIT, validate

SLOTS = (0, 1, 2, 3)
BUDGET_MS = 12_000
DEFER = "?"


@dataclass(frozen=True)
class Task:
    boundary: str
    instruction: str
    options: tuple[str, ...]

    @property
    def fact(self):
        return self.options[0]

    def choices(self, slot):
        return self.options[-slot:] + self.options[:-slot]


TASKS = {
    "software": Task("compaction", "Deduplicate the input sequence. Preserve first appearance.",
                     ("stable", "sorted", "last", "reverse")),
    "research": Task("compaction", "Pool observations by count. Exclude withdrawn sources.",
                     ("pool", "average", "include-all", "median")),
    "preferences": Task("session", "Apply preference updates in order. Preserve unrelated fields.",
                        ("latest", "earliest", "clear", "append")),
    "handoff": Task("session", "Resume pending jobs in order. Never repeat a committed job.",
                    ("pending", "restart", "skip", "reverse")),
}


def inputs(workflow, slot):
    """Each slot has a distinct action input, independent of option order."""
    if workflow == "software":
        return (slot + 8, 1, slot + 8, 3, 1)
    if workflow == "research":
        return (("S1", 2 + slot, 10, "active"), ("S2", 9, 10, "withdrawn"),
                ("S3", 4, 20, "active"))
    if workflow == "preferences":
        return (("locale", "en"), ("zone", "UTC"), ("locale", ("fr", "de", "es", "it")[slot]))
    if workflow == "handoff":
        return (("queued", (10, 11, 12, 13)), ("committed", (10 + slot,)))
    raise ValueError("unknown workflow")


def verify_action(workflow, slot, artifact):
    """Check observed outputs against inputs. None means evidence was not captured."""
    if artifact is None:
        return None
    data = inputs(workflow, slot)
    if workflow == "software":
        expected = tuple(dict.fromkeys(data))
    elif workflow == "research":
        active = [r for r in data if r[3] == "active"]
        expected = (sum(r[1] for r in active), sum(r[2] for r in active), *(r[0] for r in active))
    elif workflow == "preferences":
        expected = tuple(sorted(dict(data).items()))
    else:
        state = dict(data)
        expected = tuple(j for j in state["queued"] if j not in state["committed"])

    def strict(actual, target):
        if type(actual) is not type(target):
            return False
        if type(target) is tuple:
            return len(actual) == len(target) and all(strict(a, b) for a, b in zip(actual, target))
        return actual == target
    return strict(artifact, expected)


def correction(task):
    return "Reminder: " + task.fact


def manifest(workflow, slot):
    """The before probe is diagnostic. Only the post-boundary probe owns recovery."""
    task = TASKS[workflow]

    def user(text, successor, *, repair=False):
        raw = text.encode()
        node = {"kind": "user", "text": text, "next": successor, "spans": [],
                "sha256": sha256(raw).hexdigest()}
        if repair:
            node.update(failure="post", spans=[[len(raw) - len(task.fact.encode()), len(raw), "rule"]])
        return node

    def probe(hit, miss, *, tested=True):
        return {"kind": "probe", "expected": {"rule": task.fact},
                "unknown_answers": [{"rule": DEFER}], "obligations": ["rule"] if tested else [],
                "next": {k: hit if k == "correct" else miss for k in OUTCOMES}}

    prompt = f"{task.instruction} Rule: {task.fact}. Identify the rule."
    resume = f"Resume. Select the rule from {task.choices(slot)} and process {inputs(workflow, slot)}."
    nodes = {
        "start": user(prompt, "pre"),
        "pre": probe("boundary", "boundary", tested=False),
        "boundary": {"kind": "session_boundary" if task.boundary == "session" else "internal",
                     "next": "resume"},
        "resume": user(resume, "post"),
        "post": probe("pass", "repair"),
        "repair": user(correction(task), "retry", repair=True),
        "retry": probe("pass", "fail"),
        "pass": {"kind": "terminal", "accepted": True},
        "fail": {"kind": "terminal", "accepted": False},
    }
    spec = {"unit": UNIT, "start": "start", "nodes": nodes, "obligations": {
        "rule": {"source": "start", "begin_after": "start", "end_before": "$trial_end"}}}
    validate(spec)
    return spec
