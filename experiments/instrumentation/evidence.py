"""Content-minimizing JSON input and explicit measurement provenance."""
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import re
import stat

MAX_BYTES = 16 * 1024 * 1024


def require(condition, code="invalid_record"):
    if not condition:
        raise ValueError(code)


def natural(value):
    return type(value) is int and value >= 0


def identifier(value):
    require(type(value) is str and 0 < len(value) <= 256, "invalid_identifier")
    return value


def digest(value, size=64):
    require(type(value) is str and re.fullmatch("[0-9a-f]{" + str(size) + "}", value), "invalid_digest")
    return value


def read(path):
    """Only explicit bounded regular files. No directory traversal or discovery."""
    path = Path(path)
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_size <= MAX_BYTES, "unsupported_file")
    with path.open("rb") as stream:
        require(os.path.samestat(info, os.fstat(stream.fileno())), "file_changed")
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "unsupported_file")
    return raw


def parse(raw):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate_field")
        return obj

    def reject(_):
        raise ValueError("nonfinite_number")

    def finite(text):
        number = float(text)
        require(math.isfinite(number), "nonfinite_number")
        return number

    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject, parse_float=finite)
    require(isinstance(obj, dict))
    return obj


def lines(raw):
    return [parse(line) for line in raw.splitlines() if line.strip()]


def missing(reason):
    return {"status": "unavailable", "reason": reason, "value": None}


def observed(value, source):
    if value is None:
        return missing("field_absent")
    return {"status": "observed", "source": source, "value": value}


def derived(value, basis):
    if value is None:
        return missing("incomplete_evidence")
    return {"status": "derived", "basis": basis, "value": value}


def encode(value):
    def exact(x):
        if isinstance(x, Fraction):
            return {"numerator": x.numerator, "denominator": x.denominator}
        raise TypeError("unsupported_type")
    return json.dumps(value, default=exact, sort_keys=True, indent=2, allow_nan=False)
