"""Two modular parts, an OpenSCAD program and a restricted independent STL checker."""
from collections import Counter
from dataclasses import dataclass
from itertools import product
from math import isfinite
import re


@dataclass(frozen=True)
class Design:
    width: int = 24
    thickness: int = 6
    pin: int = 8
    gap: int = 1  # clearance on each side, mm

    def valid(self):
        return (all(type(v) is int for v in vars(self).values())
                and 12 <= self.width <= 80 and 2 <= self.thickness <= 20
                and 2 <= self.pin and 1 <= self.gap <= 4
                and self.pin + 2*self.gap <= self.width - 4)

    def program(self):
        if not self.valid():
            raise ValueError("invalid dimensions")
        return f"""w={self.width}; t={self.thickness}; p={self.pin}; gap={self.gap};
module plug() {{
    cube([w,w,t]);
    translate([(w-p)/2,(w-p)/2,t]) cube([p,p,t]);
}}
module socket(bore) {{
    difference() {{
        cube([w,w,t]);
        translate([(w-bore)/2,(w-bore)/2,-1]) cube([bore,bore,t+2]);
    }}
}}
plug();
translate([w+5,0,0]) socket(p+2*gap);
""".encode()


def cross(a, b):
    return tuple(a[i]*b[j] - a[j]*b[i] for i, j in ((1, 2), (2, 0), (0, 1)))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def vector(line, prefix):
    if not line.startswith(prefix):
        raise ValueError
    fields = line[len(prefix):].split()
    if len(fields) != 3 or any(not re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", x) for x in fields):
        raise ValueError
    result = tuple(map(float, fields))
    if not all(isfinite(x) for x in result):
        raise ValueError
    return result


def expected(d):
    """Allowed corners, oriented surface areas and analytic solid volume."""
    w, t, p, hole = d.width, d.thickness, d.pin, d.pin + 2*d.gap
    areas, vertices = Counter(), set()
    for x, size, sign in ((0, p, 1), (w+5, hole, -1)):
        for length, bottom, top, direction in ((w, 0, t, 1), (size, t, 2*t, sign)
                                                if sign == 1 else (size, 0, t, sign)):
            lo, hi = (w-length)/2, (w+length)/2
            vertices.update(product((x+lo, x+hi), (lo, hi), (bottom, top)))
            for axis, offset in ((0, x), (1, 0)):
                for coordinate, side in ((lo, -direction), (hi, direction)):
                    areas[x, axis, coordinate+offset, side] = length*t
        areas[x, 2, 0, -1] = w*w if x == 0 else w*w-hole*hole
        areas[x, 2, t, 1] = w*w-size*size
    areas[0, 2, 2*t, 1] = p*p
    return vertices, areas, t*(2*w*w + p*p - hole*hole)


def inspect_mesh(raw, d):
    if not d.valid() or not raw or len(raw) > 65536:
        return None
    try:
        text = raw.decode("ascii").replace("\r\n", "\n")
        if any(not c.isprintable() and c not in "\t\n" for c in text):
            return None
        lines = [line.strip() for line in text.splitlines()]
        if (lines[0] != "solid OpenSCAD_Model" or lines[-1] != "endsolid OpenSCAD_Model"
                or len(lines) != 2 + 7*60):
            return None
        corners, planes, volume = expected(d)
        edges, areas, seen = Counter(), Counter(), set()
        six_volume = 0
        for i in range(1, len(lines)-1, 7):
            if lines[i+1] != "outer loop" or lines[i+5:i+7] != ["endloop", "endfacet"]:
                return None
            n = vector(lines[i], "facet normal ")
            a, b, c = [vector(line, "vertex ") for line in lines[i+2:i+5]]
            if not {a, b, c} <= corners:
                return None
            seen.update((a, b, c))
            u, v = [tuple(q[k]-a[k] for k in range(3)) for q in (b, c)]
            normal = cross(u, v)
            axis, = [k for k in range(3) if normal[k]]
            side = 1 if normal[axis] > 0 else -1
            if n != tuple(side if k == axis else 0 for k in range(3)):
                return None
            x, = {0 if q[0] <= d.width else d.width+5 for q in (a, b, c)}
            areas[x, axis, a[axis], side] += abs(normal[axis])/2
            six_volume += dot(a, cross(b, c))
            edges.update(((a, b), (b, c), (c, a)))
        if (seen != corners or areas != planes or six_volume != 6*volume
                or any(count != 1 or edges[b, a] != 1 for (a, b), count in edges.items())):
            return None
        return dict(volume_mm3=six_volume/6, triangles=len(edges)//3, clearance_mm=d.gap,
                    dimensions_mm=[2*d.width+5, d.width, 2*d.thickness])
    except (ValueError, IndexError):
        return None
