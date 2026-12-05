# Metodología de métricas y percentiles

Este documento describe la salida de `scripts/calcular_metricas.py`, que genera
`data/processed/player_profile_metrics.csv` a partir de
`data/processed/players_clean.csv`.

## Métricas disponibles

El dataset de la Fase 1 no contiene pases clave, pases progresivos, conducciones,
despejes, bloqueos, duelos aéreos ni estadísticas observadas de porteros. Esas
métricas no se inventan ni se aproximan con otras columnas.

Las métricas derivadas de conteo usan:

```text
estadística_por_90 = estadística * 90 / Min
```

Solo se calculan con `Min > 0` y con el dato original presente. `Shot_accuracy`
es un porcentaje y se calcula como `SoT / Sh * 100` solo cuando `Sh > 0`; no se
convierte en una tasa por 90.

## Configuración por perfil

| Perfil | Métricas del índice | Pesos |
|---|---|---|
| FW | `Gls_90`, `G-PK_90`, `Ast_90`, `SoT_90`, `Shot_accuracy` | 40 %, 20 %, 15 %, 15 %, 10 % |
| MF | `Ast_90`, `Gls_90`, `Int_90`, `TklW_90` | 30 %, 20 %, 25 %, 25 % |
| DF | `TklW_90`, `Int_90` | 50 %, 50 % |
| GK | Ninguna | No evaluable |

Los pesos son configuración inicial para un índice estadístico, no una valoración
universal del rendimiento futbolístico. Las entradas defensivas representan
actividad observada y dependen del contexto del equipo.

`Sh_90`, `Crs_90`, `Fls_90`, `Fld_90` y `Off_90` se incluyen en la salida cuando
son pertinentes para el perfil como métricas descriptivas, pero no forman parte
del índice actual.

## Percentiles

Los grupos se forman por perfil (`FW`, `MF`, `DF`, `GK`) dentro del dataset de la
temporada disponible. Actualmente la cohorte combina las competiciones presentes
en esa temporada; no se mezclan temporadas. Solo los registros con al menos 900 minutos forman parte del grupo
de referencia. Los registros con menos minutos permanecen en la salida, pero
reciben `score_status = below_minimum_minutes`.

Se utiliza `pandas.Series.rank(method="average", pct=True) * 100`. Por tanto,
los empates reciben el rango medio y un valor 90 significa que el jugador ocupa
una posición igual o superior a aproximadamente el 90 % del grupo según esa
métrica. Un registro con varias posiciones genera una fila analítica por perfil
aplicable (`record_id + profile`); el CSV limpio original no se duplica.

Cada métrica incluye `sample_size_<metric>`, el número de valores observados en
el grupo de referencia de ese perfil. `profile_sample_size` es el tamaño total
del grupo elegible.

## Índice compuesto y valores ausentes

La puntuación está entre 0 y 100 y combina los percentiles disponibles. Los
pesos se renormalizan únicamente entre las métricas presentes para ese jugador.
`metric_coverage_pct` indica qué porcentaje de las métricas configuradas tiene
datos. La cobertura mínima es del 60 %; por debajo se devuelve una puntuación
nula con `score_status = insufficient_coverage`.

Los percentiles ausentes no se sustituyen por cero y no participan en la suma.
`metrics_used` documenta exactamente qué métricas participaron.

## Limitaciones

- No se mezclan temporadas en esta fase. Las competiciones se combinan dentro de
  la temporada actual; la estructura conserva `Comp` para incorporar filtros en
  una fase posterior.
- Las métricas de volumen no son medidas puras de calidad y requieren contexto.
- No hay índice de porteros porque el origen no contiene registros ni estadísticas
  de ese perfil.
