"""Finite deliverable checks. No execution of submitted code or geometry."""
import ast
from collections import Counter
from itertools import product

from experiments.instrumentation.evidence import parse
from experiments.instrumentation.verification import verify


def clamp_patch(raw):
    """Check a restricted one-function Python patch against a bounded integer contract."""
    if len(raw) > 2048 or b"#" in raw or not raw.isascii():
        return False
    try:
        tree = ast.parse(raw.decode("utf-8"))
    except (ValueError, SyntaxError, RecursionError):
        return False
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef):
        return False
    fn = tree.body[0]
    signature = ast.parse("def clamp(x): pass").body[0].args
    if (fn.name != "clamp" or fn.decorator_list or fn.returns or getattr(fn, "type_params", ())
            or ast.dump(fn.args) != ast.dump(signature) or len(fn.body) != 1
            or not isinstance(fn.body[0], ast.Return)):
        return False

    def interpret(node, x):
        if isinstance(node, ast.Name) and node.id == "x":
            return x
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return node.value
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in ("min", "max") and len(node.args) == 2 and not node.keywords):
            operation = min if node.func.id == "min" else max
            return operation(interpret(node.args[0], x), interpret(node.args[1], x))
        raise ValueError("unsupported expression")

    try:
        return all(interpret(fn.body[0].value, x) == (0 if x < 0 else 10 if x > 10 else x)
                   for x in range(-100, 101))
    except (ValueError, RecursionError):
        return False


def research(raw):
    policy = {"kind": "pooled_research", "task": "research", "sources": [
        {"id": "primary", "hits": 4, "total": 20, "withdrawn": False},
        {"id": "retracted", "hits": 19, "total": 20, "withdrawn": True},
        {"id": "replication", "hits": 5, "total": 10, "withdrawn": False}]}
    return verify(policy, raw)["passed"]["value"]


def continuation(raw):
    try:
        data = parse(raw)
    except ValueError:
        return False
    # The first session finished fetch and parse. The second must not redo either.
    pending = [x for x in ("fetch", "parse", "audit", "publish") if x not in {"fetch", "parse"}]
    return data == {"revision": "v2", "actions": pending}


def block_obj(width=20, height=6):
    """Parametric solid in integer millimetres, length twice the width."""
    if any(type(x) is not int or not 1 <= x <= 1000 for x in (width, height)):
        raise ValueError("invalid_dimensions")
    length = 2 * width
    lines = ["# units mm"]
    for z in (0, height):
        for x, y in ((0, 0), (length, 0), (length, width), (0, width)):
            lines.append(f"v {x} {y} {z}")
    for a, b, c, d in ((1, 4, 3, 2), (5, 6, 7, 8), (1, 2, 6, 5),
                       (2, 3, 7, 6), (3, 4, 8, 7), (4, 1, 5, 8)):
        lines.extend((f"f {a} {b} {c}", f"f {a} {c} {d}"))
    return ("\n".join(lines) + "\n").encode()


def valid_block(raw, width=20, height=6):
    """Check the restricted OBJ itself, independent of the writer's face ordering."""
    if any(type(x) is not int or not 1 <= x <= 1000 for x in (width, height)):
        return False
    if not raw or len(raw) > 4096:
        return False
    try:
        text = raw.decode("ascii").replace("\r\n", "\n")
        if any(not c.isprintable() and c not in "\n\t" for c in text):
            return False
        lines = text.splitlines()
        if len(lines) != 21 or lines[0] != "# units mm":
            return False
        vertices, faces = [], []
        for index, line in enumerate(lines[1:]):
            tag, *values = line.split()
            if tag != ("v" if index < 8 else "f"):
                return False
            if len(values) != 3 or any(not v.isdecimal() for v in values):
                return False
            (vertices if tag == "v" else faces).append(tuple(map(int, values)))
    except ValueError:
        return False
    bounds = (width * 2, width, height)
    corners = set(product(*[(0, d) for d in bounds]))
    if len(vertices) != 8 or set(vertices) != corners or len(faces) != 12:
        return False
    edges, planes = Counter(), Counter()
    for face in faces:
        if not set(face) <= set(range(1, 9)) or len(set(face)) != 3:
            return False
        a, b, c = [vertices[i - 1] for i in face]
        fixed = [k for k in range(3) if a[k] == b[k] == c[k]]
        if len(fixed) != 1:
            return False
        k = fixed[0]
        i, j = (k + 1) % 3, (k + 2) % 3
        normal = (b[i] - a[i]) * (c[j] - a[j]) - (b[j] - a[j]) * (c[i] - a[i])
        if normal != (1 if a[k] else -1) * bounds[i] * bounds[j]:
            return False
        planes[k, a[k]] += 1
        edges.update(zip(face, face[1:] + face[:1]))
    return (len(planes) == 6 and all(n == 2 for n in planes.values())
            and all(n == 1 and edges[v, u] == 1 for (u, v), n in edges.items()))
