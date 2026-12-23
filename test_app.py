import unittest
from app import answer, search, run

DATA = [
    ("north", "approval for exports", "N-12"),
    ("north", "encrypted snapshots", "N-07"),
    ("south", "database exports", "S-12"),
    ("south", "retain snapshots", "S-09"),
    ("north", "privileged access", "N-18"),
    ("north", "who signs off downloads?", "N-12"),
]


def evaluate():
    ranks = [next((i for i, h in enumerate(search(org, q)) if h["id"] == expected), None)
             for org, q, expected in DATA]
    return sum(r == 0 for r in ranks), len(ranks)


class TestSearch(unittest.TestCase):
    def test_top_one_baseline(self):
        self.assertGreaterEqual(evaluate()[0], 5)

    def test_no_cross_tenant(self):
        for tenant, q, _ in DATA:
            for hit in search(tenant, q):
                self.assertEqual(hit["id"][0], tenant[0].upper())

    def test_missing(self):
        self.assertEqual(run("Missing evidence")["status"], "abstain")

    def test_unknown_tenant(self):
        self.assertEqual(search("other", "database"), [])

    def test_blank(self):
        self.assertEqual(search("north", "   "), [])

    def test_generation(self):
        seen = []
        result = answer("north", "exports", lambda p: seen.append(p) or "Data owner")
        self.assertEqual(result["citation"], "N-12")
        self.assertNotIn("regional director", seen[0])

    def test_decline(self):
        self.assertEqual(answer("north", "exports", lambda _: "UNKNOWN")["status"], "abstain")


if __name__ == "__main__":
    print("Top-1 hits / questions", evaluate())
    unittest.main()
