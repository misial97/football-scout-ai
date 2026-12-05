# Resumen de calidad de datos

Generado por `limpiar_datos.py`.

- Registros originales: **2645**
- Registros finales: **2645**
- Registros descartados: **0**
- Filas con clave natural repetida: **0**
- Filas con `record_id` duplicado: **0**

## Registros por perfil

Una fila cuenta como máximo una vez dentro de cada perfil; una fila mixta puede pertenecer a varios perfiles. También se muestra el número de nombres distintos como referencia, sin usarlo como identificador.

| Perfil | Registros | Nombres distintos |
|---|---:|---:|
| FW | 762 | 721 |
| MF | 1539 | 1455 |
| DF | 964 | 934 |
| GK | 0 | 0 |

## Nulos por columna

| Columna | Nulos | Porcentaje |
|---|---:|---:|
| `Rk` | 0 | 0.00% |
| `Player` | 0 | 0.00% |
| `Nation` | 3 | 0.11% |
| `Pos` | 0 | 0.00% |
| `Squad` | 0 | 0.00% |
| `Comp` | 0 | 0.00% |
| `Age` | 2 | 0.08% |
| `Born` | 2 | 0.08% |
| `MP` | 0 | 0.00% |
| `Starts` | 0 | 0.00% |
| `Min` | 0 | 0.00% |
| `90s` | 0 | 0.00% |
| `Gls` | 0 | 0.00% |
| `Ast` | 0 | 0.00% |
| `G+A` | 0 | 0.00% |
| `G-PK` | 0 | 0.00% |
| `PK` | 0 | 0.00% |
| `PKatt` | 0 | 0.00% |
| `G+A-PK` | 0 | 0.00% |
| `Sh` | 0 | 0.00% |
| `SoT` | 0 | 0.00% |
| `SoT%` | 303 | 11.46% |
| `Sh/90` | 0 | 0.00% |
| `SoT/90` | 0 | 0.00% |
| `G/Sh` | 303 | 11.46% |
| `G/SoT` | 633 | 23.93% |
| `Crs` | 0 | 0.00% |
| `TklW` | 0 | 0.00% |
| `Int` | 0 | 0.00% |
| `Fls` | 0 | 0.00% |
| `Fld` | 0 | 0.00% |
| `Off` | 0 | 0.00% |
| `OG` | 0 | 0.00% |
| `record_id` | 0 | 0.00% |
| `Positions` | 0 | 0.00% |
| `is_FW` | 0 | 0.00% |
| `is_MF` | 0 | 0.00% |
| `is_DF` | 0 | 0.00% |
| `is_GK` | 0 | 0.00% |
| `Gls_90` | 0 | 0.00% |
| `Ast_90` | 0 | 0.00% |
| `Sh_90` | 0 | 0.00% |
| `SoT_90` | 0 | 0.00% |

## Validaciones

- Errores de conversión: **ninguno**.
- Minutos negativos: **0**; valores negativos no permitidos: **0**.
- Porcentajes fuera de 0–100: **0**.
- Filas sin posición interpretable: **0**.
- Diferencia máxima `Sh_90` vs `Sh * 90 / Min`: **0.005000**.
- Diferencia máxima `SoT_90` vs `SoT * 90 / Min`: **0.005000**.
- Invariantes `G+A`, `G-PK`, `PK <= PKatt`, `SoT <= Sh`, `Starts <= MP`: **{'G+A_vs_Gls_plus_Ast': 0, 'G-PK_vs_Gls_minus_PK': 0, 'PK_gt_PKatt': 0, 'SoT_gt_Sh': 0, 'Starts_gt_MP': 0}**.

## Estadísticas descartadas o no disponibles

Se descartan los identificadores repetidos de bloques (`Rk_*`, `Nation_*`, `Pos_*`, `Comp_*`, `Age_*`, `Born_*`, `MP_*`, `Starts_*`, `Min_*`, `90s_*`) y las variables de tiempo/resultado (`Mn/MP`, `Min%`, `Mn/Start`, `Compl`, `Subs`, `Mn/Sub`, `unSub`, `PPM`, `onG`, `onGA`, `+/-`, `+/-90`, `On-Off`, `2CrdY`) por no ser necesarias para esta fase.
No existen en el CSV original columnas identificables de pases clave, pases progresivos, progresión con balón, despejes, bloqueos ni duelos aéreos; no se han inventado ni derivado.
Las estadísticas de porteros (`GA`, `GA90`, `SoTA`, `Saves`, `Save%`, `W`, `D`, `L`, `CS`, `CS%`, `PKA`, `PKsv`, `PKm`) se descartan porque están completamente vacías en este origen.

No se convierten nulos a cero ni se eliminan registros válidos automáticamente.
