import sys
import unittest
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.football_scout.metrics_service import (
    _percentile,
    build_profile_metrics,
)


def _players() -> pd.DataFrame:
    rows = [
        {
            "record_id": "a", "Player": "A", "Nation": "ESP", "Pos": "MF,FW",
            "Squad": "C1", "Comp": "L", "Min": 900, "Gls": 10, "G-PK": 9,
            "Ast": 5, "Sh": 30, "SoT": 15, "Int": 10, "TklW": 8,
            "Gls_90": 1.0, "Ast_90": 0.5, "Sh_90": 3.0, "SoT_90": 1.5,
            "is_FW": True, "is_MF": True, "is_DF": False, "is_GK": False,
        },
        {
            "record_id": "b", "Player": "B", "Nation": "ESP", "Pos": "FW",
            "Squad": "C2", "Comp": "L", "Min": 1800, "Gls": 20, "G-PK": 20,
            "Ast": 2, "Sh": 60, "SoT": 20, "Int": 2, "TklW": 2,
            "Gls_90": 1.0, "Ast_90": 0.1, "Sh_90": 3.0, "SoT_90": 1.0,
            "is_FW": True, "is_MF": False, "is_DF": False, "is_GK": False,
        },
        {
            "record_id": "c", "Player": "C", "Nation": "ESP", "Pos": "MF",
            "Squad": "C3", "Comp": "L", "Min": 1800, "Gls": 4, "G-PK": 4,
            "Ast": 10, "Sh": 20, "SoT": 10, "Int": 20, "TklW": 20,
            "Gls_90": 0.2, "Ast_90": 0.5, "Sh_90": 1.0, "SoT_90": 0.5,
            "is_FW": False, "is_MF": True, "is_DF": False, "is_GK": False,
        },
        {
            "record_id": "d", "Player": "D", "Nation": "ESP", "Pos": "DF",
            "Squad": "C4", "Comp": "L", "Min": 1800, "Gls": 1, "G-PK": 1,
            "Ast": 1, "Sh": 5, "SoT": 2, "Int": 30, "TklW": 25,
            "Gls_90": 0.05, "Ast_90": 0.05, "Sh_90": 0.25, "SoT_90": 0.1,
            "is_FW": False, "is_MF": False, "is_DF": True, "is_GK": False,
        },
        {
            "record_id": "e", "Player": "E", "Nation": "ESP", "Pos": "FW",
            "Squad": "C5", "Comp": "L", "Min": 100, "Gls": 1, "G-PK": 1,
            "Ast": 0, "Sh": 0, "SoT": 0, "Int": 0, "TklW": 0,
            "Gls_90": 0.9, "Ast_90": 0.0, "Sh_90": 0.0, "SoT_90": 0.0,
            "is_FW": True, "is_MF": False, "is_DF": False, "is_GK": False,
        },
    ]
    frame = pd.DataFrame(rows)
    for column in ("Crs", "Fls", "Fld", "Off"):
        frame[column] = 0
    return frame


class MetricsServiceTests(unittest.TestCase):
    def test_mixed_positions_create_profile_rows_without_mutating_input(self):
        players = _players()
        result = build_profile_metrics(players)

        self.assertEqual(len(result), 6)
        self.assertEqual(len(players), 5)
        self.assertEqual(set(result.loc[result["record_id"] == "a", "profile"]), {"FW", "MF"})

    def test_minimum_minutes_excludes_rows_from_reference_group(self):
        result = build_profile_metrics(_players())
        low_minutes = result[result["record_id"] == "e"].iloc[0]

        self.assertFalse(low_minutes["eligible_for_comparison"])
        self.assertEqual(low_minutes["score_status"], "below_minimum_minutes")
        self.assertTrue(pd.isna(low_minutes["composite_score"]))
        self.assertEqual(low_minutes["profile_sample_size"], 2)

    def test_ties_use_average_rank_and_inverse_direction_is_supported(self):
        values = pd.Series([10.0, 10.0, 20.0])
        higher = _percentile(values, "higher")
        lower = _percentile(values, "lower")

        self.assertAlmostEqual(higher.iloc[0], 50.0)
        self.assertAlmostEqual(higher.iloc[2], 100.0)
        self.assertAlmostEqual(lower.iloc[0], 83.333333, places=4)
        self.assertAlmostEqual(lower.iloc[2], 33.333333, places=4)

    def test_missing_metric_renormalizes_weights(self):
        players = _players()
        players.loc[players["record_id"] == "a", "G-PK"] = float("nan")
        result = build_profile_metrics(players, profiles=["FW"])
        player = result[result["record_id"] == "a"].iloc[0]

        self.assertAlmostEqual(player["metric_coverage_pct"], 80.0)
        self.assertNotIn("G-PK_90", player["metrics_used"])
        self.assertTrue(pd.notna(player["composite_score"]))
        self.assertGreaterEqual(player["composite_score"], 0.0)
        self.assertLessEqual(player["composite_score"], 100.0)

    def test_count_rates_and_shot_accuracy_use_the_documented_formulas(self):
        result = build_profile_metrics(_players(), profiles=["FW"])
        player = result[result["record_id"] == "a"].iloc[0]

        self.assertEqual(player["G-PK_90"], 0.9)
        self.assertAlmostEqual(player["Shot_accuracy"], 50.0)
        self.assertAlmostEqual(player["Sh_90"], 3.0)

        defender = build_profile_metrics(_players(), profiles=["DF"]).iloc[0]
        self.assertAlmostEqual(defender["Int_90"], 1.5)
        self.assertAlmostEqual(defender["TklW_90"], 1.25)
        self.assertAlmostEqual(defender["Crs_90"], 0.0)

    def test_insufficient_coverage_does_not_receive_a_score(self):
        players = _players()
        players.loc[players["record_id"] == "a", ["G-PK", "SoT_90", "Sh"]] = float("nan")
        result = build_profile_metrics(players, profiles=["FW"])
        player = result[result["record_id"] == "a"].iloc[0]

        self.assertEqual(player["score_status"], "insufficient_coverage")
        self.assertTrue(pd.isna(player["composite_score"]))

    def test_missing_required_column_has_a_descriptive_error(self):
        players = _players().drop(columns=["Nation"])

        with self.assertRaisesRegex(ValueError, "Nation"):
            build_profile_metrics(players, profiles=["FW"])

    def test_empty_input_returns_a_stable_schema(self):
        result = build_profile_metrics(_players().iloc[0:0])

        self.assertEqual(len(result), 0)
        self.assertIn("composite_score", result.columns)
        self.assertIn("score_status", result.columns)

    def test_empty_reference_group_and_goalkeeper_profile_are_explicit(self):
        result = build_profile_metrics(_players(), minimum_minutes=5000)

        self.assertTrue((result["profile_sample_size"] == 0).all())
        self.assertTrue((result["score_status"] == "below_minimum_minutes").all())
        self.assertNotIn("GK", set(result["profile"]))


if __name__ == "__main__":
    unittest.main()
