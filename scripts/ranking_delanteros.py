
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
METRICS_PATH = PROJECT_ROOT / "data" / "processed" / "player_profile_metrics.csv"
if not METRICS_PATH.exists():
    raise FileNotFoundError(
        "No existe player_profile_metrics.csv. Ejecuta primero "
        "python scripts/calcular_metricas.py."
    )
df = pd.read_csv(METRICS_PATH)

MINIMUM_MINUTES = 900

# The profile service is the single source of truth for percentiles and scores.
ranking = df[
    (df["profile"] == "FW")
    & (df["Min"] >= MINIMUM_MINUTES)
    & df["composite_score"].notna()
].copy()
ranking["Score"] = ranking["composite_score"]
ranking = ranking.sort_values(by="Score", ascending=False)

output_columns = [
    "Player",
    "record_id",
    "Squad",
    "Pos",
    "Min",
    "Gls",
    "Ast",
    "Gls_90",
    "Ast_90",
    "SoT_90",
    "Shot_accuracy",
    "Score",
    "metric_coverage_pct",
]

print(f"Candidates analyzed: {len(ranking)}")
print("\nTop 15 by combined score:")
print(
    ranking[output_columns]
    .head(15)
    .round(3)
    .to_string(index=False)
)

ranking[output_columns].to_csv(
    PROJECT_ROOT / "data" / "processed" / "ranking_delanteros.csv",
    index=False
)

print("\nUpdated file: data/processed/ranking_delanteros.csv")
