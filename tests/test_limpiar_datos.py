import sys
import unittest
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.football_scout.data_pipeline import SELECTED_COLUMNS, clean_players


def _source(rows: list[dict]) -> pd.DataFrame:
    frame = pd.DataFrame(rows)
    for column in SELECTED_COLUMNS:
        if column not in frame:
            frame[column] = pd.NA
    return frame[SELECTED_COLUMNS]


class CleanPlayersTests(unittest.TestCase):
    def test_preserves_mixed_positions_without_duplication(self):
        clean, diagnostics = clean_players(
            _source(
                [
                    {
                        "Rk": 1, "Player": "A", "Nation": "ESP", "Pos": "MF,FW",
                        "Squad": "Club", "Comp": "Liga", "Min": 900, "Gls": 9,
                        "Ast": 3, "Sh": 20, "SoT": 10, "Sh/90": 2.0, "SoT/90": 1.0,
                    }
                ]
            )
        )

        self.assertEqual(len(clean), 1)
        self.assertEqual(clean.loc[0, "Pos"], "MF,FW")
        self.assertEqual(clean.loc[0, "Positions"], "MF,FW")
        self.assertTrue(clean.loc[0, "is_MF"] and clean.loc[0, "is_FW"])
        self.assertEqual(
            diagnostics["profiles"],
            {
                "FW": {"records": 1, "distinct_names": 1},
                "MF": {"records": 1, "distinct_names": 1},
                "DF": {"records": 0, "distinct_names": 0},
                "GK": {"records": 0, "distinct_names": 0},
            },
        )


    def test_rates_preserve_missing_values_and_avoid_zero_minutes(self):
        clean, _ = clean_players(
            _source(
                [
                    {
                        "Rk": 1, "Player": "A", "Pos": "FW", "Squad": "C1", "Comp": "L",
                        "Min": 900, "Gls": 9, "Ast": pd.NA, "Sh": 20, "SoT": 10,
                        "Sh/90": 2.0, "SoT/90": 1.0,
                    },
                    {
                        "Rk": 2, "Player": "B", "Pos": "FW", "Squad": "C2", "Comp": "L",
                        "Min": 0, "Gls": 1, "Ast": 1, "Sh": 0, "SoT": 0,
                        "Sh/90": 0.0, "SoT/90": 0.0,
                    },
                ]
            )
        )

        self.assertEqual(clean.loc[0, "Gls_90"], 0.9)
        self.assertTrue(pd.isna(clean.loc[0, "Ast_90"]))
        self.assertTrue(pd.isna(clean.loc[1, "Gls_90"]))
        self.assertTrue(pd.isna(clean.loc[1, "Sh_90"]))


    def test_record_ids_distinguish_same_name_across_teams(self):
        clean, diagnostics = clean_players(
            _source(
                [
                    {"Rk": 1, "Player": "Same", "Pos": "DF", "Squad": "A", "Comp": "L", "Min": 1},
                    {"Rk": 2, "Player": "Same", "Pos": "DF", "Squad": "B", "Comp": "L", "Min": 1},
                ]
            )
        )

        self.assertEqual(clean["record_id"].nunique(), 2)
        self.assertEqual(diagnostics["duplicate_natural_key_rows"], 0)


    def test_invalid_negative_minutes_are_reported_as_error(self):
        with self.assertRaisesRegex(ValueError, "registros inválidos"):
            clean_players(
                _source(
                    [{"Rk": 1, "Player": "A", "Pos": "GK", "Squad": "C", "Comp": "L", "Min": -1}]
                )
            )

    def test_numeric_conversion_errors_are_not_silently_changed_to_null(self):
        with self.assertRaisesRegex(ValueError, "conversión numérica"):
            clean_players(
                _source(
                    [{"Rk": 1, "Player": "A", "Pos": "FW", "Squad": "C", "Comp": "L", "Min": "not-a-number"}]
                )
            )
