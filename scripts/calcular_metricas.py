"""Generate profile-specific metrics and percentile results."""

from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.football_scout.metrics_service import (
    DEFAULT_MINIMUM_MINUTES,
    build_profile_metrics,
)


INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "players_clean.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "player_profile_metrics.csv"


def main() -> None:
    players = pd.read_csv(INPUT_PATH)
    metrics = build_profile_metrics(players, minimum_minutes=DEFAULT_MINIMUM_MINUTES)
    metrics.to_csv(OUTPUT_PATH, index=False)
    print(f"Registros analíticos: {len(metrics)}")
    print(f"Filas con puntuación: {metrics['composite_score'].notna().sum()}")
    print(f"Creado: {OUTPUT_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
