"""Calculate profile-specific metrics, percentiles and composite scores."""

from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .metrics_config import METRICS, PROFILE_CONFIGS, MetricDefinition, ProfileConfig


DEFAULT_MINIMUM_MINUTES = 900


def _validate_input(players: pd.DataFrame, selected_profiles: list[str]) -> None:
    required = {
        "record_id", "Player", "Nation", "Squad", "Comp", "Pos", "Min",
        "Gls", "G-PK", "Ast", "Sh", "SoT",
    }
    required.update(PROFILE_CONFIGS[profile].position_column for profile in selected_profiles)
    metric_names = {
        metric
        for profile in selected_profiles
        for metric in (
            *PROFILE_CONFIGS[profile].metrics,
            *PROFILE_CONFIGS[profile].descriptive_metrics,
        )
    }
    for metric in metric_names:
        definition = METRICS[metric]
        if definition.name == "Shot_accuracy":
            required.update({"Sh", "SoT"})
        elif definition.source_column:
            required.add(definition.source_column)
    missing = sorted(required.difference(players.columns))
    if missing:
        raise ValueError(f"Faltan columnas requeridas para las métricas: {missing}")


def _per90(players: pd.DataFrame, column: str) -> pd.Series:
    """Return count per 90, preserving missing values and zero-minute rows."""

    minutes = players["Min"]
    valid = minutes.gt(0) & players[column].notna()
    return players[column].where(valid).mul(90).div(minutes.where(minutes.gt(0)))


def _metric_values(players: pd.DataFrame, definition: MetricDefinition) -> pd.Series:
    if definition.name == "Shot_accuracy":
        valid = players["Sh"].gt(0) & players["Sh"].notna() & players["SoT"].notna()
        return players["SoT"].where(valid).mul(100).div(players["Sh"].where(valid))
    if not definition.source_column:
        raise ValueError(f"La métrica {definition.name} no tiene origen definido")
    if not definition.derived:
        return players[definition.source_column].where(players["Min"].gt(0))
    return _per90(players, definition.source_column)


def _percentile(values: pd.Series, direction: str) -> pd.Series:
    """Calculate a 0-100 percentile with average ranks for ties."""

    result = pd.Series(pd.NA, index=values.index, dtype="Float64")
    observed = values.dropna()
    if observed.empty:
        return result

    ranks = observed.rank(method="average", ascending=True)
    if direction == "higher":
        scores = ranks / len(observed) * 100
    elif direction == "lower":
        scores = (len(observed) - ranks + 1) / len(observed) * 100
    else:
        raise ValueError(f"Dirección de métrica no soportada: {direction}")
    result.loc[observed.index] = scores
    return result


def _score_profile(
    frame: pd.DataFrame,
    config: ProfileConfig,
) -> pd.DataFrame:
    metric_names = list(config.metrics)
    percentile_columns = [f"{metric}_percentile" for metric in metric_names]
    available = frame[percentile_columns].notna()
    available_count = available.sum(axis=1)
    coverage = available_count / len(metric_names) if metric_names else 0.0
    eligible = frame["eligible_for_comparison"]
    enough_coverage = coverage >= config.minimum_coverage

    weighted_sum = pd.Series(0.0, index=frame.index)
    weight_sum = pd.Series(0.0, index=frame.index)
    for metric in metric_names:
        percentile = frame[f"{metric}_percentile"].astype(float)
        present = percentile.notna()
        weighted_sum += percentile.fillna(0) * config.weights[metric] * present
        weight_sum += config.weights[metric] * present

    frame["metric_coverage_pct"] = (coverage * 100).where(eligible)
    frame["metrics_used"] = frame.apply(
        lambda row: ",".join(
            metric for metric in metric_names if pd.notna(row[f"{metric}_percentile"])
        ),
        axis=1,
    )
    frame["composite_score"] = (weighted_sum / weight_sum).where(
        eligible & enough_coverage & weight_sum.gt(0)
    )
    frame["score_status"] = "below_minimum_minutes"
    frame.loc[eligible & ~enough_coverage, "score_status"] = "insufficient_coverage"
    frame.loc[eligible & enough_coverage & weight_sum.gt(0), "score_status"] = "scored"
    return frame


def _prepare_profile(players: pd.DataFrame, config: ProfileConfig, minimum_minutes: int) -> pd.DataFrame:
    profile_mask = players[config.position_column].fillna(False)
    frame = players.loc[profile_mask, [
        "record_id", "Player", "Nation", "Pos", "Squad", "Comp", "Min",
        "Gls", "G-PK", "Ast", "Sh", "SoT",
    ]].copy()
    frame["profile"] = config.profile
    frame["eligible_for_comparison"] = frame["Min"].ge(minimum_minutes)
    frame["profile_sample_size"] = int(frame["eligible_for_comparison"].sum())

    all_metric_names = list(dict.fromkeys((*config.metrics, *config.descriptive_metrics)))
    for metric in all_metric_names:
        definition = METRICS[metric]
        frame[metric] = _metric_values(players.loc[frame.index], definition)

    eligible_frame = frame[frame["eligible_for_comparison"]]
    for metric in config.metrics:
        definition = METRICS[metric]
        comparison_values = eligible_frame[metric]
        frame[f"{metric}_percentile"] = _percentile(
            comparison_values,
            definition.direction,
        ).reindex(frame.index)
        frame[f"sample_size_{metric}"] = int(comparison_values.notna().sum())

    if config.metrics:
        frame = _score_profile(frame, config)
    else:
        frame["metric_coverage_pct"] = pd.NA
        frame["metrics_used"] = ""
        frame["composite_score"] = pd.NA
        frame["score_status"] = "no_metrics_available"
    return frame


def build_profile_metrics(
    players: pd.DataFrame,
    minimum_minutes: int = DEFAULT_MINIMUM_MINUTES,
    profiles: Iterable[str] | None = None,
) -> pd.DataFrame:
    """Build one analytical row per ``record_id`` and applicable profile.

    The input table is never duplicated or mutated.  Players below the minutes
    threshold remain in the output with a non-scored status, while reference
    percentiles use only eligible rows from the same profile.
    """

    if minimum_minutes < 0:
        raise ValueError("El mínimo de minutos no puede ser negativo")
    selected_profiles = list(profiles) if profiles is not None else list(PROFILE_CONFIGS)
    unknown_profiles = sorted(set(selected_profiles).difference(PROFILE_CONFIGS))
    if unknown_profiles:
        raise ValueError(f"Perfiles no configurados: {unknown_profiles}")
    _validate_input(players, selected_profiles)

    frames = [
        _prepare_profile(players, PROFILE_CONFIGS[profile], minimum_minutes)
        for profile in selected_profiles
    ]
    frames = [frame for frame in frames if not frame.empty]
    if not frames:
        columns = [
            "record_id", "Player", "Nation", "Pos", "Squad", "Comp", "Min",
            "Gls", "G-PK", "Ast", "Sh", "SoT",
            "profile", "eligible_for_comparison", "profile_sample_size",
            "metric_coverage_pct", "metrics_used", "composite_score", "score_status",
        ]
        for profile in selected_profiles:
            config = PROFILE_CONFIGS[profile]
            for metric in (*config.metrics, *config.descriptive_metrics):
                columns.append(metric)
            for metric in config.metrics:
                columns.extend([f"{metric}_percentile", f"sample_size_{metric}"])
        return pd.DataFrame(columns=dict.fromkeys(columns))
    return pd.concat(frames, ignore_index=True, sort=False)
