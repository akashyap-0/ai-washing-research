import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sp493" / "validation"))
import score  # noqa: E402


def write(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


class ValidationScoreTests(unittest.TestCase):
    """Fake sample with a known answer: core cell 100 units (all AI), weak cell 200 (half AI),
    none cell 1,000 (10% AI), 10 labeled units each."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        d = Path(self.dir.name)
        key, labels = [], []
        plan = [("core", 100, [1] * 10), ("weak", 200, [1] * 5 + [0] * 5), ("none", 1000, [1] + [0] * 9)]
        for tier, pop, ys in plan:
            for i, y in enumerate(ys):
                uid = f"{tier}_{i}"
                key.append({"unit_id": uid, "period": "post", "source_tier": "fool", "filter_tier": tier,
                            "cell_population": pop, "cell_sample": len(ys), "weight": pop / len(ys)})
                labels.append({"unit_id": uid, "coder1_about_ai": str(y), "coder2_about_ai": str(y)})
        write(d / "key.csv", list(key[0]), key)
        write(d / "labels.csv", list(labels[0]), labels)
        self.key, self.labels = d / "key.csv", d / "labels.csv"

    def tearDown(self):
        self.dir.cleanup()

    def test_estimates_match_hand_calculation(self):
        labels = score.load_labels([self.labels])
        gold, unresolved, unclear = score.gold_labels(labels)
        self.assertEqual((len(gold), unresolved, unclear), (30, 0, 0))
        rows = score.score(list(csv.DictReader(open(self.key))), gold)
        est = {r["measure"]: r["estimate"] for r in rows if r["group"] == "overall"}
        self.assertAlmostEqual(est["precision_any"], 200 / 300)      # (100 + 100) of 300 flagged
        self.assertAlmostEqual(est["recall_any"], 200 / 300)         # 200 of 300 really-AI units
        self.assertAlmostEqual(est["specificity"], 900 / 1000)
        self.assertAlmostEqual(est["precision_core"], 1.0)
        self.assertAlmostEqual(est["precision_weak"], 0.5)
        self.assertAlmostEqual(est["observed_share"], 300 / 1300)
        self.assertAlmostEqual(est["true_share"], 300 / 1300)
        self.assertAlmostEqual(est["corrected_share"], 300 / 1300)   # Rogan-Gladen recovers the true share

    def test_kappa_and_disagreements(self):
        self.assertAlmostEqual(score.cohen_kappa([("1", "1"), ("0", "0"), ("1", "1"), ("0", "0")], ["1", "0"]), 1.0)
        self.assertAlmostEqual(score.cohen_kappa([("1", "0"), ("0", "1")], ["1", "0"]), -1.0)
        labels = {"a": {"coder1_about_ai": "1", "coder2_about_ai": "0"},
                  "b": {"coder1_about_ai": "1", "coder2_about_ai": "0", "adjudicated_about_ai": "1"},
                  "c": {"coder1_about_ai": "unclear", "coder2_about_ai": "unclear"}}
        gold, unresolved, unclear = score.gold_labels(labels)
        self.assertEqual((gold, unresolved, unclear), ({"b": 1}, 1, 1))


if __name__ == "__main__":
    unittest.main()
