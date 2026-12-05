# Diccionario de datos — Football Scout AI

Generado por `limpiar_datos.py`.
Los valores nulos se conservan: dato no registrado o no aplicable, no cero.

## Columnas finales

| Columna | Tipo | Origen | Significado |
|---|---|---|---|
| `record_id` | `object` | calculada | identificador SHA-1 estable de Player + Squad + Comp |
| `Rk` | `int64` | original | índice del registro en el CSV original |
| `Player` | `object` | original | nombre del jugador |
| `Nation` | `object` | original | nacionalidad/código de país |
| `Pos` | `object` | original | posición o posiciones originales |
| `Squad` | `object` | original | equipo |
| `Comp` | `object` | original | competición |
| `Age` | `float64` | original | edad |
| `Born` | `float64` | original | año de nacimiento |
| `MP` | `int64` | original | partidos jugados |
| `Starts` | `int64` | original | partidos como titular |
| `Min` | `int64` | original | minutos jugados |
| `90s` | `float64` | original | equivalente de partidos de 90 minutos |
| `Gls` | `int64` | original | goles |
| `Ast` | `int64` | original | asistencias |
| `G+A` | `int64` | original | goles más asistencias |
| `G-PK` | `int64` | original | goles sin penaltis |
| `PK` | `int64` | original | penaltis convertidos |
| `PKatt` | `int64` | original | penaltis lanzados |
| `G+A-PK` | `float64` | original | goles más asistencias sin penaltis, expresados por 90 en este origen |
| `Sh` | `int64` | original | tiros totales |
| `SoT` | `int64` | original | tiros a puerta |
| `SoT%` | `float64` | original | porcentaje de tiros a puerta sobre tiros |
| `Sh/90` | `float64` | original | tiros por 90 minutos |
| `SoT/90` | `float64` | original | tiros a puerta por 90 minutos |
| `G/Sh` | `float64` | original | goles por tiro |
| `G/SoT` | `float64` | original | goles por tiro a puerta |
| `Crs` | `int64` | original | centros |
| `TklW` | `int64` | original | entradas ganadas |
| `Int` | `int64` | original | intercepciones |
| `Fls` | `int64` | original | faltas cometidas |
| `Fld` | `int64` | original | faltas recibidas |
| `Off` | `int64` | original | fueras de juego |
| `OG` | `int64` | original | autogoles |
| `Positions` | `object` | calculada | posiciones individuales extraídas de Pos |
| `is_FW` | `bool` | calculada | Pos contiene FW |
| `is_MF` | `bool` | calculada | Pos contiene MF |
| `is_DF` | `bool` | calculada | Pos contiene DF |
| `is_GK` | `bool` | calculada | Pos contiene GK |
| `Gls_90` | `float64` | calculada | Gls * 90 / Min; solo con Min > 0 |
| `Ast_90` | `float64` | calculada | Ast * 90 / Min; solo con Min > 0 |
| `Sh_90` | `float64` | original armonizada | alias de Sh/90 verificado contra la fórmula por 90 |
| `SoT_90` | `float64` | original armonizada | alias de SoT/90 verificado contra la fórmula por 90 |

## Posiciones y registros

`Pos` conserva el valor original. `Positions` separa los códigos y las banderas `is_FW`, `is_MF`, `is_DF` e `is_GK` permiten que un registro mixto pertenezca a varios perfiles sin duplicarlo. `is_GK` se conserva únicamente como bandera de posición; no se incluyen estadísticas de porteros.
`record_id` se basa determinísticamente en `Player + Squad + Comp`; no se agregan estadísticas ni se combinan equipos.

## Inventario del CSV original

El original contiene 102 columnas. Los grupos con sufijos `_stats_keeper`, `_stats_shooting`, `_stats_playing_time` y `_stats_misc` repiten identificadores de bloque. Las columnas estadísticas de porteros están 100% vacías y se descartan de la salida.

| Columna original | Tipo | Nulos | Tratamiento |
|---|---|---:|---|
| `Rk` | `int64` | 0.00% | conservada |
| `Player` | `object` | 0.00% | conservada |
| `Nation` | `object` | 0.11% | conservada |
| `Pos` | `object` | 0.00% | conservada |
| `Squad` | `object` | 0.00% | conservada |
| `Comp` | `object` | 0.00% | conservada |
| `Age` | `float64` | 0.08% | conservada |
| `Born` | `float64` | 0.08% | conservada |
| `MP` | `int64` | 0.00% | conservada |
| `Starts` | `int64` | 0.00% | conservada |
| `Min` | `int64` | 0.00% | conservada |
| `90s` | `float64` | 0.00% | conservada |
| `Gls` | `int64` | 0.00% | conservada |
| `Ast` | `int64` | 0.00% | conservada |
| `G+A` | `int64` | 0.00% | conservada |
| `G-PK` | `int64` | 0.00% | conservada |
| `PK` | `int64` | 0.00% | conservada |
| `PKatt` | `int64` | 0.00% | conservada |
| `CrdY` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `CrdR` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `G+A-PK` | `float64` | 0.00% | conservada |
| `Rk_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Nation_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Pos_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Comp_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Age_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Born_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `MP_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Starts_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Min_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `90s_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `GA` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `GA90` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `SoTA` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Saves` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Save%` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `W` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `D` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `L` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `CS` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `CS%` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `PKatt_stats_keeper` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `PKA` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `PKsv` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `PKm` | `float64` | 100.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Rk_stats_shooting` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Nation_stats_shooting` | `object` | 0.11% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Pos_stats_shooting` | `object` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Comp_stats_shooting` | `object` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Age_stats_shooting` | `float64` | 0.08% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Born_stats_shooting` | `float64` | 0.08% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `90s_stats_shooting` | `float64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Gls_stats_shooting` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Sh` | `int64` | 0.00% | conservada |
| `SoT` | `int64` | 0.00% | conservada |
| `SoT%` | `float64` | 11.46% | conservada |
| `Sh/90` | `float64` | 0.00% | conservada |
| `SoT/90` | `float64` | 0.00% | conservada |
| `G/Sh` | `float64` | 11.46% | conservada |
| `G/SoT` | `float64` | 23.93% | conservada |
| `PK_stats_shooting` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `PKatt_stats_shooting` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Rk_stats_playing_time` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Nation_stats_playing_time` | `object` | 0.11% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Pos_stats_playing_time` | `object` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Comp_stats_playing_time` | `object` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Age_stats_playing_time` | `float64` | 0.08% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Born_stats_playing_time` | `float64` | 0.08% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `MP_stats_playing_time` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Min_stats_playing_time` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Mn/MP` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Min%` | `float64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `90s_stats_playing_time` | `float64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Starts_stats_playing_time` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Mn/Start` | `float64` | 13.46% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Compl` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Subs` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Mn/Sub` | `float64` | 8.20% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `unSub` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `PPM` | `float64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `onG` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `onGA` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `+/-` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `+/-90` | `float64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `On-Off` | `float64` | 0.19% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Rk_stats_misc` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Nation_stats_misc` | `object` | 0.11% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Pos_stats_misc` | `object` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Comp_stats_misc` | `object` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Age_stats_misc` | `float64` | 0.08% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Born_stats_misc` | `float64` | 0.08% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `90s_stats_misc` | `float64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `CrdY_stats_misc` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `CrdR_stats_misc` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `2CrdY` | `int64` | 0.00% | descartada: repetida, vacía o fuera del alcance de Fase 1 |
| `Fls` | `int64` | 0.00% | conservada |
| `Fld` | `int64` | 0.00% | conservada |
| `Off` | `int64` | 0.00% | conservada |
| `Crs` | `int64` | 0.00% | conservada |
| `Int` | `int64` | 0.00% | conservada |
| `TklW` | `int64` | 0.00% | conservada |
| `OG` | `int64` | 0.00% | conservada |
