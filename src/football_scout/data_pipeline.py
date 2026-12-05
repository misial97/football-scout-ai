
"""Prepare the player dataset used by Football Scout AI."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_PATH = PROJECT_ROOT / "data" / "raw" / "players_data-2025_2026.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "players_clean.csv"
DICTIONARY_PATH = PROJECT_ROOT / "docs" / "data_dictionary.md"
QUALITY_PATH = PROJECT_ROOT / "docs" / "data_quality_report.md"
POSITION_CODES = ("FW", "MF", "DF", "GK")
IDENTITY_COLUMNS = ("Player", "Squad", "Comp")

SELECTED_COLUMNS = [
    "Rk", "Player", "Nation", "Pos", "Squad", "Comp", "Age", "Born",
    "MP", "Starts", "Min", "90s", "Gls", "Ast", "G+A", "G-PK", "PK",
    "PKatt", "G+A-PK", "Sh", "SoT", "SoT%", "Sh/90", "SoT/90", "G/Sh",
    "G/SoT", "Crs", "TklW", "Int", "Fls", "Fld", "Off", "OG",
]
NUMERIC_COLUMNS = [c for c in SELECTED_COLUMNS if c not in {"Player", "Nation", "Pos", "Squad", "Comp"}]
NON_NEGATIVE_COLUMNS = [c for c in NUMERIC_COLUMNS if c not in {"SoT%", "Sh/90", "SoT/90", "G/Sh", "G/SoT"}]
PERCENTAGE_COLUMNS = ["SoT%"]


def _normalise_text(value: object) -> str:
    text = "" if pd.isna(value) else str(value).strip().lower()
    return re.sub(r"\s+", " ", text)


def _record_ids(frame: pd.DataFrame) -> pd.Series:
    """Create stable IDs from player, team and competition."""
    identity = frame.loc[:, IDENTITY_COLUMNS].map(_normalise_text)
    base = identity.astype(str).agg("|".join, axis=1).map(
        lambda value: hashlib.sha1(value.encode("utf-8")).hexdigest()[:16]
    )
    row_signature = frame.astype(object).where(frame.notna(), "<NA>").astype(str).agg("|".join, axis=1)
    suffix = row_signature.map(lambda value: hashlib.sha1(value.encode("utf-8")).hexdigest()[:8])
    return base.where(~base.duplicated(keep=False), base + "-" + suffix)


def _positions(value: object) -> list[str]:
    if pd.isna(value):
        return []
    return [part.strip().upper() for part in str(value).split(",") if part.strip()]


def _per90(frame: pd.DataFrame, column: str) -> pd.Series:
    """Calculate a rate only for observed statistics and positive minutes."""
    minutes = frame["Min"]
    return frame[column].where(frame[column].notna() & minutes.gt(0)).mul(90).div(minutes.where(minutes.gt(0)))


def _convert_numeric(frame: pd.DataFrame) -> dict[str, int]:
    errors = {}
    for column in NUMERIC_COLUMNS:
        before = frame[column].notna()
        converted = pd.to_numeric(frame[column], errors="coerce")
        errors[column] = int((before & converted.isna()).sum())
        frame[column] = converted
    return {column: count for column, count in errors.items() if count}


def clean_players(source: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    """Clean source rows and return the final table plus quality diagnostics."""
    missing_columns = [column for column in SELECTED_COLUMNS if column not in source]
    if missing_columns:
        raise ValueError(f"El CSV no contiene columnas requeridas: {missing_columns}")

    frame = source.loc[:, SELECTED_COLUMNS].copy()
    conversion_errors = _convert_numeric(frame)
    if conversion_errors:
        raise ValueError(f"Errores de conversión numérica: {conversion_errors}")
    frame["record_id"] = _record_ids(frame)
    position_values = frame["Pos"].map(_positions)
    frame["Positions"] = position_values.map(lambda values: ",".join(values) if values else pd.NA)
    for position in POSITION_CODES:
        frame[f"is_{position}"] = position_values.map(lambda values, p=position: p in values)

    frame["Gls_90"] = _per90(frame, "Gls")
    frame["Ast_90"] = _per90(frame, "Ast")
    # The source already supplies equivalent rates. Keep them as compatibility aliases.
    frame["Sh_90"] = frame["Sh/90"].where(frame["Sh/90"].notna() & frame["Min"].gt(0))
    frame["SoT_90"] = frame["SoT/90"].where(frame["SoT/90"].notna() & frame["Min"].gt(0))

    essential = ["Player", "Pos", "Squad", "Comp", "Min"]
    invalid_essential = frame[essential].isna().any(axis=1)
    invalid_min = frame["Min"].lt(0).fillna(False)
    invalid_non_negative = pd.Series(False, index=frame.index)
    for column in NON_NEGATIVE_COLUMNS:
        invalid_non_negative |= frame[column].lt(0).fillna(False)
    invalid_percentages = pd.Series(False, index=frame.index)
    for column in PERCENTAGE_COLUMNS:
        invalid_percentages |= frame[column].notna() & ~frame[column].between(0, 100)
    invalid_positions = frame["Positions"].isna()
    invalid_rows = invalid_essential | invalid_min | invalid_non_negative | invalid_percentages | invalid_positions
    if invalid_rows.any():
        raise ValueError(f"Se detectaron {int(invalid_rows.sum())} registros inválidos; no se eliminan automáticamente.")

    diagnostics = {
        "original_rows": len(source), "final_rows": len(frame), "dropped_rows": 0,
        "conversion_errors": conversion_errors,
        "duplicate_natural_key_rows": int(
            frame.loc[:, IDENTITY_COLUMNS].map(_normalise_text).duplicated(keep=False).sum()
        ),
        "duplicate_record_id_rows": int(frame["record_id"].duplicated(keep=False).sum()),
        "invalid_essential_rows": int(invalid_essential.sum()),
        "invalid_min_rows": int(invalid_min.sum()),
        "invalid_non_negative_rows": int(invalid_non_negative.sum()),
        "invalid_percentage_rows": int(invalid_percentages.sum()),
        "unknown_position_rows": int(invalid_positions.sum()),
        "rate_checks": {
            "Sh_90_max_abs_diff": float((frame["Sh_90"] - _per90(frame, "Sh")).abs().max()),
            "SoT_90_max_abs_diff": float((frame["SoT_90"] - _per90(frame, "SoT")).abs().max()),
        },
        "semantic_checks": {
            "G+A_vs_Gls_plus_Ast": int((frame["G+A"] != frame["Gls"] + frame["Ast"]).sum()),
            "G-PK_vs_Gls_minus_PK": int((frame["G-PK"] != frame["Gls"] - frame["PK"]).sum()),
            "PK_gt_PKatt": int((frame["PK"] > frame["PKatt"]).sum()),
            "SoT_gt_Sh": int((frame["SoT"] > frame["Sh"]).sum()),
            "Starts_gt_MP": int((frame["Starts"] > frame["MP"]).sum()),
        },
        "nulls": frame.isna().sum().to_dict(),
        "profiles": {
            position: {
                "records": int(frame[f"is_{position}"].sum()),
                "distinct_names": int(frame.loc[frame[f"is_{position}"], "Player"].nunique()),
            }
            for position in POSITION_CODES
        },
    }
    output_columns = ["record_id", *SELECTED_COLUMNS, "Positions", "is_FW", "is_MF", "is_DF", "is_GK", "Gls_90", "Ast_90", "Sh_90", "SoT_90"]
    return frame.loc[:, output_columns], diagnostics


DESCRIPTIONS = {
    "Rk": "índice del registro en el CSV original", "Player": "nombre del jugador", "Nation": "nacionalidad/código de país",
    "Pos": "posición o posiciones originales", "Squad": "equipo", "Comp": "competición", "Age": "edad", "Born": "año de nacimiento",
    "MP": "partidos jugados", "Starts": "partidos como titular", "Min": "minutos jugados", "90s": "equivalente de partidos de 90 minutos",
    "Gls": "goles", "Ast": "asistencias", "G+A": "goles más asistencias", "G-PK": "goles sin penaltis", "PK": "penaltis convertidos",
    "PKatt": "penaltis lanzados", "G+A-PK": "goles más asistencias sin penaltis, expresados por 90 en este origen", "Sh": "tiros totales", "SoT": "tiros a puerta",
    "SoT%": "porcentaje de tiros a puerta sobre tiros", "Sh/90": "tiros por 90 minutos", "SoT/90": "tiros a puerta por 90 minutos",
    "G/Sh": "goles por tiro", "G/SoT": "goles por tiro a puerta", "Crs": "centros", "TklW": "entradas ganadas", "Int": "intercepciones",
    "Fls": "faltas cometidas", "Fld": "faltas recibidas", "Off": "fueras de juego", "OG": "autogoles",
}


def _write_dictionary(source: pd.DataFrame, clean: pd.DataFrame) -> None:
    lines = ["# Diccionario de datos — Football Scout AI", "", "Generado por `data_pipeline.py`.", "Los valores nulos se conservan: dato no registrado o no aplicable, no cero.", "", "## Columnas finales", "", "| Columna | Tipo | Origen | Significado |", "|---|---|---|---|"]
    for column in clean.columns:
        if column == "record_id": origin, meaning = "calculada", "identificador SHA-1 estable de Player + Squad + Comp"
        elif column == "Positions": origin, meaning = "calculada", "posiciones individuales extraídas de Pos"
        elif column.startswith("is_"): origin, meaning = "calculada", f"Pos contiene {column[-2:]}"
        elif column in {"Gls_90", "Ast_90"}: origin, meaning = "calculada", f"{column[:-3]} * 90 / Min; solo con Min > 0"
        elif column in {"Sh_90", "SoT_90"}: origin, meaning = "original armonizada", f"alias de {column.replace('_', '/')} verificado contra la fórmula por 90"
        else: origin, meaning = "original", DESCRIPTIONS.get(column, "estadística original")
        lines.append(f"| `{column}` | `{clean[column].dtype}` | {origin} | {meaning} |")
    lines += ["", "## Posiciones y registros", "", "`Pos` conserva el valor original. `Positions` separa los códigos y las banderas `is_FW`, `is_MF`, `is_DF` e `is_GK` permiten que un registro mixto pertenezca a varios perfiles sin duplicarlo. `is_GK` se conserva únicamente como bandera de posición; no se incluyen estadísticas de porteros.", "`record_id` se basa determinísticamente en `Player + Squad + Comp`; no se agregan estadísticas ni se combinan equipos.", "", "## Inventario del CSV original", "", "El original contiene 102 columnas. Los grupos con sufijos `_stats_keeper`, `_stats_shooting`, `_stats_playing_time` y `_stats_misc` repiten identificadores de bloque. Las columnas estadísticas de porteros están 100% vacías y se descartan de la salida.", "", "| Columna original | Tipo | Nulos | Tratamiento |", "|---|---|---:|---|"]
    for column in source.columns:
        treatment = "conservada" if column in SELECTED_COLUMNS else "descartada: repetida, vacía o fuera del alcance de Fase 1"
        lines.append(f"| `{column}` | `{source[column].dtype}` | {source[column].isna().mean() * 100:.2f}% | {treatment} |")
    DICTIONARY_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_quality_report(diagnostics: dict[str, object], clean: pd.DataFrame) -> None:
    lines = ["# Resumen de calidad de datos", "", "Generado por `data_pipeline.py`.", "", f"- Registros originales: **{diagnostics['original_rows']}**", f"- Registros finales: **{diagnostics['final_rows']}**", f"- Registros descartados: **{diagnostics['dropped_rows']}**", f"- Filas con clave natural repetida: **{diagnostics['duplicate_natural_key_rows']}**", f"- Filas con `record_id` duplicado: **{diagnostics['duplicate_record_id_rows']}**", "", "## Registros por perfil", "", "Una fila cuenta como máximo una vez dentro de cada perfil; una fila mixta puede pertenecer a varios perfiles. También se muestra el número de nombres distintos como referencia, sin usarlo como identificador.", "", "| Perfil | Registros | Nombres distintos |", "|---|---:|---:|"]
    for position in POSITION_CODES: lines.append(f"| {position} | {diagnostics['profiles'][position]['records']} | {diagnostics['profiles'][position]['distinct_names']} |")
    lines += ["", "## Nulos por columna", "", "| Columna | Nulos | Porcentaje |", "|---|---:|---:|"]
    for column, count in diagnostics["nulls"].items(): lines.append(f"| `{column}` | {count} | {count / len(clean) * 100:.2f}% |")
    lines += ["", "## Validaciones", "", f"- Errores de conversión: **{diagnostics['conversion_errors'] or 'ninguno'}**.", f"- Minutos negativos: **{diagnostics['invalid_min_rows']}**; valores negativos no permitidos: **{diagnostics['invalid_non_negative_rows']}**.", f"- Porcentajes fuera de 0–100: **{diagnostics['invalid_percentage_rows']}**.", f"- Filas sin posición interpretable: **{diagnostics['unknown_position_rows']}**.", f"- Diferencia máxima `Sh_90` vs `Sh * 90 / Min`: **{diagnostics['rate_checks']['Sh_90_max_abs_diff']:.6f}**.", f"- Diferencia máxima `SoT_90` vs `SoT * 90 / Min`: **{diagnostics['rate_checks']['SoT_90_max_abs_diff']:.6f}**.", f"- Invariantes `G+A`, `G-PK`, `PK <= PKatt`, `SoT <= Sh`, `Starts <= MP`: **{diagnostics['semantic_checks']}**.", "", "## Estadísticas descartadas o no disponibles", "", "Se descartan los identificadores repetidos de bloques (`Rk_*`, `Nation_*`, `Pos_*`, `Comp_*`, `Age_*`, `Born_*`, `MP_*`, `Starts_*`, `Min_*`, `90s_*`) y las variables de tiempo/resultado (`Mn/MP`, `Min%`, `Mn/Start`, `Compl`, `Subs`, `Mn/Sub`, `unSub`, `PPM`, `onG`, `onGA`, `+/-`, `+/-90`, `On-Off`, `2CrdY`) por no ser necesarias para esta fase.", "No existen en el CSV original columnas identificables de pases clave, pases progresivos, progresión con balón, despejes, bloqueos ni duelos aéreos; no se han inventado ni derivado.", "Las estadísticas de porteros (`GA`, `GA90`, `SoTA`, `Saves`, `Save%`, `W`, `D`, `L`, `CS`, `CS%`, `PKA`, `PKsv`, `PKm`) se descartan porque están completamente vacías en este origen.", "", "No se convierten nulos a cero ni se eliminan registros válidos automáticamente."]
    QUALITY_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    source = pd.read_csv(SOURCE_PATH)
    clean, diagnostics = clean_players(source)
    clean.to_csv(OUTPUT_PATH, index=False)
    _write_dictionary(source, clean)
    _write_quality_report(diagnostics, clean)
    print(f"Registros originales: {diagnostics['original_rows']}")
    print(f"Registros finales: {diagnostics['final_rows']}")
    print(f"Columnas finales: {len(clean.columns)}")
    print("Creado: data/processed/players_clean.csv, docs/data_dictionary.md, docs/data_quality_report.md")


if __name__ == "__main__":
    main()
