"""External acceptance predicates. Never run commands embedded in evidence."""
from hashlib import sha256

from .evidence import derived, digest, identifier, natural, parse, require


def verify(policy, artifact):
    """A maintainer supplies the policy separately from the delivered bytes."""
    identifier(policy["task"])
    if "deadline_ms" in policy:
        require(natural(policy["deadline_ms"]) and policy["deadline_ms"] > 0, "invalid_budget")
    actual = sha256(artifact).hexdigest()
    kind = policy["kind"]
    if kind == "sha256":
        passed = actual == digest(policy["expected_sha256"])
    elif kind == "pooled_research":
        sources = policy["sources"]
        require(isinstance(sources, list) and sources, "invalid_sources")
        included, seen = [], set()
        for row in sources:
            key = identifier(row["id"])
            require(key not in seen and type(row["withdrawn"]) is bool and natural(row["hits"])
                    and natural(row["total"]) and 0 < row["total"] and row["hits"] <= row["total"],
                    "invalid_source")
            seen.add(key)
            if not row["withdrawn"]:
                included.append(row)
        require(included, "no_active_sources")
        try:
            output = parse(artifact)
        except (ValueError, RecursionError):
            output = {}
        passed = (set(output) == {"hits", "total", "citations"}
                  and all(natural(output[k]) and output[k] == sum(r[k] for r in included)
                          for k in ("hits", "total"))
                  and output["citations"] == [r["id"] for r in included])
    else:
        raise ValueError("unsupported_predicate")
    return {"artifact_sha256": derived(actual, "sha256(delivered bytes)"),
            "passed": derived(passed, kind)}
