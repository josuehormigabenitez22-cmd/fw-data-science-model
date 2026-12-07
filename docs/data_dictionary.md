# Diccionario de datos — FibraNova churn

Qué contiene cada tabla de `data/`, columna a columna, tal como llega (sin limpiar).
Todo lo medido sale de `src/01_explore.py`.

**Fecha de corte (versión 2): 31-mar-2024.** La columna «¿Cuándo se rellena?» responde
a la pregunta clave del caso: ¿existía este dato el 31 de marzo, o se escribe **después**
de que pase algo? Si es después, usarlo para predecir es una **fuga de datos**.

Leyenda de «¿Feature?»: **sí** (se puede usar para predecir) · **no** (clave o fuga) ·
**target** (lo que se predice) · **solo target** (sirve para construir `se_fue`, no para
predecir).

## Mapa de tablas

| Tabla | Filas | Grano (una fila es…) | Clave | Papel |
|---|---|---|---|---|
| `clientes` | 12.000 | un cliente | `cliente_id` (primaria, única) | sujeto: datos del contrato |
| `consumo` | 72.000 | un cliente en un mes (6 meses × 12.000) | `cliente_id` + `mes` | comportamiento en el tiempo |
| `tickets` | 18.253 | un contacto con soporte | `ticket_id` (primaria); `cliente_id` (foránea) | comportamiento: la voz del descontento |
| `bajas` | 600 | un cliente que se dio de baja | `cliente_id` (única) | resultado: define el target `se_fue` |
| `clientes_hoy` | 11.400 | un cliente activo hoy | `cliente_id` (única) | los que hay que puntuar |

Relaciones comprobadas:
- `clientes` → `consumo`, `tickets`, `bajas`: **uno a muchos** (consumo, tickets) y
  **uno a uno o ninguno** (bajas). Hay que resumir `consumo` y `tickets` a una fila por
  cliente **antes** de cruzar.
- `bajas`: 0 huérfanas (todas están en `clientes`).
- `clientes_hoy`: todos están en `clientes` y ninguno en `bajas`
  (12.000 − 600 = 11.400).
- `tickets`: **146 tickets huérfanos** (`cliente_id` hasta 94.972, que no existe en
  `clientes`). 4.577 clientes no tienen ningún ticket.

## clientes

Una fila por cliente (12.000). Clave: `cliente_id`.

| Columna | Qué es | Tipo leído → correcto | Valores / unidad | Rarezas | ¿Cuándo se rellena? | ¿Feature? |
|---|---|---|---|---|---|---|
| `cliente_id` | identificador del cliente | int64 → int | 1…12.000, único | ninguna | al darse de alta | no (clave) |
| `antiguedad_meses` | meses que lleva como cliente | float64 → int | 1…100 meses | **480 huecos (4 %)**, por eso es float; es **idéntica** en `clientes_hoy` → parece medida a «hoy» (~jul-2024), no al 31-mar | se recalcula cada mes; aquí, a fecha de hoy | sí, pero recalculada a la fecha de corte (o desde `fecha_alta`) |
| `tipo_contrato` | duración del contrato | str → categoría | 3 reales: mensual, anual, dos años | 9 variantes: mayúsculas (`ANUAL`, `Anual`), `2 años` / `dos años` / `dos_anios` | al firmar; puede cambiar al renovar | sí |
| `cuota_mensual` | lo que paga al mes | str → float | euros | texto con `€` y coma decimal (`29,90 €`); es el valor **actual**, igual en `clientes_hoy` | se actualiza con cada cambio de tarifa; aquí, valor de hoy | sí (limitación: valor actual, no el del corte) |
| `forma_pago` | cómo paga | str → categoría | 3 reales: domiciliado, tarjeta, transferencia | 7 variantes por mayúsculas | al darse de alta; puede cambiar | sí |
| `producto` | qué tiene contratado | str → categoría | fibra, movil, paquete | limpia | al darse de alta | sí |
| `provincia` | dónde vive | str → categoría | 12 provincias reales | 41 variantes: mayúsculas y tildes (`Málaga` / `Malaga` / `MÁLAGA`) | al darse de alta | sí |
| `fecha_alta` | cuándo se hizo cliente | str → fecha | 2019…2024 | 3 formatos: `2021-06-13` (6.024), `30/03/2024` (4.245), `17 sep 2022` (1.731, meses en español); hay altas en 2024: comprobar si alguna es **posterior** al corte | al darse de alta | sí (sirve para recalcular la antigüedad al corte) |
| `gestion_retencion` | 1 si retención gestionó al cliente | int64 → int | 0 / 1 (693 unos) | no aparece en ninguna descripción; **no existe en `clientes_hoy`**; 564 de sus 693 unos son clientes que se fueron | **después**: retención actúa cuando el cliente ya está de salida | **no: fuga de datos** |

## consumo

Una fila por cliente y mes (72.000 = 12.000 × 6). Clave: `cliente_id` + `mes`.

| Columna | Qué es | Tipo leído → correcto | Valores / unidad | Rarezas | ¿Cuándo se rellena? | ¿Feature? |
|---|---|---|---|---|---|---|
| `cliente_id` | cliente | int64 → int | 1…12.000 | 6 filas por cliente | — | no (clave) |
| `mes` | mes del consumo | str → fecha (mes) | ene–jun 2024 | **12 valores para 6 meses**: `2024-01` y `ene 2024` son el mismo mes; filtrar solo `2024-0X` pierde ~40 % de filas | al cerrar cada mes | no (sirve para separar ventanas: ene–mar / abr–jun) |
| `consumo_gb` | datos móviles del mes | float64 | GB, 1,1…96,5 | **1.080 huecos** | al cerrar el mes | sí, resumido por cliente y solo con ene–mar |
| `minutos_llamadas` | minutos de voz del mes | int64 | minutos, 0…183 | ninguna vista | al cerrar el mes | sí, resumido y solo con ene–mar |
| `coste_mes` | factura del mes | str → float | euros | 2 formatos: `32,38 €` (32.294 filas) y `42.32` (39.706) | al facturar el mes | sí, resumido y solo con ene–mar |

## tickets

Una fila por contacto con soporte (18.253). Clave: `ticket_id`.

| Columna | Qué es | Tipo leído → correcto | Valores / unidad | Rarezas | ¿Cuándo se rellena? | ¿Feature? |
|---|---|---|---|---|---|---|
| `ticket_id` | identificador del ticket | int64 → int | 100.001…118.253, único | ninguna | al abrir el ticket | no (clave) |
| `cliente_id` | quién llamó | int64 → int | 7.566 clientes distintos | **146 huérfanos** (ids que no existen en `clientes`) | al abrir el ticket | no (clave para cruzar) |
| `fecha` | cuándo llamó | str → fecha | 2024 | 3 formatos: guion (9.108), barra (6.407), `4 abr 2024` (2.738) | al abrir el ticket | no directamente: sirve para quedarse solo con tickets **anteriores al corte** |
| `motivo_contacto` | por qué llamó | str → categoría | ~4 reales: consulta, facturación, avería, baja | 10 variantes: mayúsculas, tildes, `FACTURA` / `facturacion`; `baja` y `quiero darme de baja` son el mismo motivo | al abrir el ticket | sí, contado por cliente y solo antes del corte (un ticket de «baja» **después** del corte sería fuga) |

## bajas

Una fila por cliente que se dio de baja (600). Clave: `cliente_id`.

| Columna | Qué es | Tipo leído → correcto | Valores / unidad | Rarezas | ¿Cuándo se rellena? | ¿Feature? |
|---|---|---|---|---|---|---|
| `cliente_id` | quién se fue | int64 → int | 600 distintos, 0 huérfanos | ninguna | al darse de baja | solo target |
| `fecha_baja` | cuándo se fue | str → fecha | 2024 (rango real: medir tras `to_datetime`, tarea 3) | 3 formatos: guion (304), barra (202), `9 abr 2024` (94); `min`/`max` como texto engañan; la muestra trae bajas **antes del 31-mar** (p. ej. `25/02/2024`) | al darse de baja | solo target: `se_fue = 1` si cae en abr–jun; las anteriores al corte salen del entrenamiento |
| `motivo_baja` | por qué se fue | str → categoría | 4 reales: competencia, precio, mala atención, mudanza | 10 variantes (`PRECIO`, `mala_atencion`…) | al darse de baja | **no**: solo existe para quien ya se fue (fuga) |

## clientes_hoy

Los clientes activos a día de hoy (11.400), sobre los que se construye la lista final.
Clave: `cliente_id`. Mismas columnas que `clientes` **menos `gestion_retencion`**.

Diferencias con `clientes`:
- Son exactamente los clientes de `clientes` que no están en `bajas`.
- `antiguedad_meses` es **int64 y sin huecos** (en `clientes` tiene 480). Su valor es
  idéntico al de `clientes` para el mismo cliente.
- `cuota_mensual` es idéntica a la de `clientes`.
- `tipo_contrato`, `forma_pago`, `provincia` y `fecha_alta` tienen las **mismas rarezas**
  (otras variantes de escritura): la limpieza debe aplicarse igual a las dos tablas.
- Para puntuar en la versión 2, las features de comportamiento se recalculan con **abr–jun**.

## Pendiente de medir (tarea 3, tras convertir a fecha)
- Rango real de `fecha_baja`, `fecha` (tickets) y `fecha_alta`.
- Cuántas bajas caen antes del 31-mar y cuántas en abr–jun.
- Si hay altas posteriores al corte.
