"""Recovery reachability against independent finite references, no real workloads."""
from itertools import combinations
from unittest import TestCase

from etps_v02.scorer import InvalidRecord, _share_path, validate
from tools.bench_recovery_graph import workload


class RecoveryGraphTests(TestCase):
    def test_all_forward_graphs_through_five_nodes(self):
        for n in range(2, 6):
            pairs = list(combinations(range(n), 2))
            for mask in range(1 << len(pairs)):
                edges = {i: [] for i in range(n)}
                for bit, (i, j) in enumerate(pairs):
                    if mask & (1 << bit):
                        edges[i].append(j)
                # Reverse topological closure is a separate small-graph oracle.
                closure = [set(row) for row in edges.values()]
                for i in reversed(range(n)):
                    for j in edges[i]:
                        closure[i].update(closure[j])
                for size in range(2, n+1):
                    for selected in combinations(range(n), size):
                        expected = any(j in closure[i] for i, j in combinations(selected, 2))
                        self.assertEqual(_share_path(edges, selected), expected, (edges, selected))

    def test_many_siblings_visit_the_shared_suffix_only_once(self):
        class Counter(dict):
            def __getitem__(self, key):
                visits.append(key)
                return super().__getitem__(key)

        visits = []
        edges = Counter({i: [500] for i in range(500)})
        edges.update({i: [i+1] for i in range(500, 999)})
        edges[999] = []
        self.assertFalse(_share_path(edges, list(range(500))))
        self.assertCountEqual(visits, range(1000))

    def test_legacy_pairs_in_declaration_order(self):
        graph = workload("repeated", 5)
        graph["nodes"] = dict(reversed(list(graph["nodes"].items())))
        with self.assertRaisesRegex(InvalidRecord, "duplicate recovery authorization on a common path"):
            validate(graph)
        self.assertEqual(validate(graph, authoring=False),
                         [dict(code="duplicate_recovery_authorization", failure="p0", obligation="db",
                               nodes=[a, b]) for a, b in combinations(["u4", "u3", "u2", "u1", "u0"], 2)])

    def test_disconnected_start_bypass_and_reconvergence(self):
        graph = workload("separate", 4)
        self.assertEqual(validate(graph), [])
        graph["nodes"]["p0"]["next"]["correct"] = "u1"
        self.assertEqual(validate(graph), [dict(code="recovery_failure_not_dominating",
                                                node="u1", failure="p1")])
        graph["start"] = "u3"
        self.assertEqual(validate(graph), [dict(code="recovery_failure_not_dominating",
                                                node="u3", failure="p3")])
        siblings = workload("variants", 100)
        self.assertEqual(validate(siblings), [])
        siblings["nodes"]["p0"]["next"]["correct"] = "end"
        with self.assertRaisesRegex(InvalidRecord, "probe is not a path-ancestor"):
            validate(siblings)
        legacy = validate(siblings, authoring=False)
        self.assertEqual([f["node"] for f in legacy if f["code"] == "recovery_failure_not_ancestor"],
                         [f"u{i}" for i in range(1, 100)])
