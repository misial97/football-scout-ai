"""Configuration for profile metrics and composite scores."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MetricDefinition:
    """Describe one analytical metric."""

    name: str
    source_column: str | None
    direction: str = "higher"
    derived: bool = True


@dataclass(frozen=True)
class ProfileConfig:
    """Metrics and weights used for one comparison profile."""

    profile: str
    position_column: str
    metrics: tuple[str, ...]
    weights: dict[str, float]
    descriptive_metrics: tuple[str, ...] = ()
    minimum_coverage: float = 0.60


METRICS: dict[str, MetricDefinition] = {
    "Gls_90": MetricDefinition("Gls_90", "Gls_90", derived=False),
    "G-PK_90": MetricDefinition("G-PK_90", "G-PK"),
    "Ast_90": MetricDefinition("Ast_90", "Ast_90", derived=False),
    "SoT_90": MetricDefinition("SoT_90", "SoT_90", derived=False),
    "Shot_accuracy": MetricDefinition("Shot_accuracy", None),
    "Int_90": MetricDefinition("Int_90", "Int"),
    "TklW_90": MetricDefinition("TklW_90", "TklW"),
    "Sh_90": MetricDefinition("Sh_90", "Sh_90", derived=False),
    "Crs_90": MetricDefinition("Crs_90", "Crs"),
    "Fls_90": MetricDefinition("Fls_90", "Fls"),
    "Fld_90": MetricDefinition("Fld_90", "Fld"),
    "Off_90": MetricDefinition("Off_90", "Off"),
}


PROFILE_CONFIGS: dict[str, ProfileConfig] = {
    "FW": ProfileConfig(
        profile="FW",
        position_column="is_FW",
        metrics=("Gls_90", "G-PK_90", "Ast_90", "SoT_90", "Shot_accuracy"),
        weights={
            "Gls_90": 0.40,
            "G-PK_90": 0.20,
            "Ast_90": 0.15,
            "SoT_90": 0.15,
            "Shot_accuracy": 0.10,
        },
        descriptive_metrics=("Sh_90",),
    ),
    "MF": ProfileConfig(
        profile="MF",
        position_column="is_MF",
        metrics=("Ast_90", "Gls_90", "Int_90", "TklW_90"),
        weights={"Ast_90": 0.30, "Gls_90": 0.20, "Int_90": 0.25, "TklW_90": 0.25},
        descriptive_metrics=("Sh_90", "Crs_90", "Fls_90", "Fld_90", "Off_90"),
    ),
    "DF": ProfileConfig(
        profile="DF",
        position_column="is_DF",
        metrics=("TklW_90", "Int_90"),
        weights={"TklW_90": 0.50, "Int_90": 0.50},
        descriptive_metrics=("Crs_90", "Fls_90", "Fld_90", "Off_90"),
    ),
    "GK": ProfileConfig(
        profile="GK",
        position_column="is_GK",
        metrics=(),
        weights={},
    ),
}
