# FibraNova — Modelo de riesgo de baja

**Español** · [English](README.en.md)

FibraNova es una operadora ficticia. Su equipo de retención solo puede llamar a unos pocos
miles de clientes al mes, así que necesita saber a quién llamar primero. Este proyecto
limpia los datos de clientes, entrena un modelo **honesto** (solo usa datos que existen en
el momento de predecir) y entrega la lista de los **2.000 clientes activos con más riesgo
de irse**.

El primer modelo acertaba el 99 %, pero era falso: usaba `gestion_retencion`, una columna
que solo se rellena cuando el cliente ya se está yendo y que no existe para los clientes
de hoy. Sin ella, la lista honesta acierta en unas 14 de cada 100 llamadas, frente a unas
3 o 4 llamando al azar: unas cuatro veces más.

## Requisitos

- [pixi](https://pixi.sh) para crear el entorno (probado con pixi 0.70.2).
- Windows (`win-64`) o Linux (`linux-64`), las plataformas declaradas en `pixi.toml`.

pixi instala todo lo demás desde conda-forge. Versiones de `pixi.lock`:

| Paquete | Versión | Para qué |
|---|---|---|
| Python | 3.12.16 | lenguaje |
| pandas | 3.1.2 | leer, limpiar y unir las tablas |
| numpy | 2.5.5 | cálculo numérico (lo usan pandas y scikit-learn) |
| scikit-learn | 1.9.1 | partición, regresión logística y métricas |
| matplotlib | 3.11.2 | gráfico final |
| python-duckdb | 2.0.1 | consultas SQL de las señales |
| ruff | 0.17.6 | revisar el estilo y formatear |
| pytest | 9.2.0 | tests |

## Estructura del proyecto

```
.
├── data/                     CSV de entrada (solo lectura)
│   ├── clientes.csv          clientes con su contrato
│   ├── clientes_hoy.csv      clientes activos hoy (los que hay que puntuar)
│   ├── consumo.csv           consumo mensual de cada cliente
│   ├── tickets.csv           contactos con soporte
│   ├── bajas.csv             registro de bajas
│   └── tabla_modelo*.csv     tablas de referencia del curso (el código no las usa)
├── src/
│   ├── 01_explore.py         primer vistazo: tamaños, tipos, huecos, claves y fechas
│   ├── 02_clean.py           limpia las tablas, aplica la fecha de corte y crea la tabla de modelado
│   ├── 03_model.py           entrena dos regresiones logísticas: con la fuga y honesta
│   ├── 04_evaluate.py        compara con la línea base, matriz de confusión y caza de la fuga
│   ├── signals.py            ejecuta las consultas de sql/signals.sql con DuckDB
│   ├── 05_list.py            mide la lista en la prueba, puntúa a los clientes de hoy y dibuja el gráfico
│   ├── cleaning.py           funciones de limpieza (dinero, texto, categorías, fechas)
│   └── features.py           construye las features de una ventana de tiempo
├── sql/
│   └── signals.sql           tasa de baja por contrato y media de tickets por grupo
├── tests/
│   └── test_cleaning.py      tests de las funciones de limpieza
├── outputs/                  todo lo que generan los scripts (tablas, modelos, lista, gráfico)
├── docs/
│   ├── data_dictionary.md    qué es cada columna y cuándo se rellena
│   └── one_pager.md          informe de una página para dirección
├── pixi.toml                 entorno, dependencias y tareas
├── pixi.lock                 versiones exactas del entorno
└── pyproject.toml            metadatos y configuración de ruff y pytest
```

Los scripts numerados no se importan entre sí: cada uno lee lo que dejó el anterior en
`outputs/`. Las funciones compartidas viven en `cleaning.py` y `features.py`.

## Instalación y ejecución

1. Clona el repositorio y entra en la carpeta:

   ```bash
   git clone https://github.com/josuehormigabenitez22-cmd/fw-data-science-model.git
   cd fw-data-science-model
   ```

2. Crea el entorno (la primera vez descarga los paquetes):

   ```bash
   pixi install
   ```

3. Ejecuta todo el proceso de una vez (limpiar → modelar → evaluar → señales → lista):

   ```bash
   pixi run pipeline
   ```

O ejecuta cada paso por separado, en este orden:

| Comando | Script | Qué hace |
|---|---|---|
| `pixi run explore` | `src/01_explore.py` | explora los CSV de `data/` (solo imprime, no guarda nada) |
| `pixi run clean` | `src/02_clean.py` | guarda las tablas limpias y `outputs/model_table.csv` |
| `pixi run model` | `src/03_model.py` | guarda predicciones, coeficientes y modelos de los dos modelos |
| `pixi run evaluate` | `src/04_evaluate.py` | imprime línea base, accuracy, matriz, recall, precisión y la fuga |
| `pixi run signals` | `src/signals.py` | imprime las dos señales con SQL |
| `pixi run list` | `src/05_list.py` | guarda `outputs/risk_list.csv` y `outputs/calls_chart.png` |

Cada paso necesita los ficheros que deja el anterior en `outputs/`. `explore` no forma
parte del `pipeline`.

Para revisar y formatear el código:

```bash
pixi run lint
pixi run format
```

## Tests

```bash
pixi run test
```

Ejecuta con pytest los 6 tests de `tests/test_cleaning.py`, que comprueban las funciones
de limpieza de `src/cleaning.py`.

## Diagrama de flujo

```mermaid
flowchart TD
    data["data/: clientes, clientes_hoy, consumo, tickets, bajas"]
    explore["01_explore.py: explorar"]
    clean["02_clean.py: limpiar, fecha de corte 31-mar-2024, features ene-mar y target abr-jun"]
    table["outputs/model_table.csv y tablas limpias"]
    model["03_model.py: entrenar modelo con fuga y modelo honesto"]
    saved["outputs/: predicciones de prueba, coeficientes y modelos .pkl"]
    evaluate["04_evaluate.py: línea base, matriz de confusión y caza de la fuga"]
    signals["signals.py + sql/signals.sql: señales con DuckDB"]
    scoring["05_list.py: precisión en los N primeros y puntuar clientes de hoy con abr-jun"]
    result["outputs/risk_list.csv y outputs/calls_chart.png"]

    data --> explore
    data --> clean
    clean --> table
    table --> model
    model --> saved
    saved --> evaluate
    table --> evaluate
    table --> signals
    saved --> scoring
    table --> scoring
    scoring --> result
```

## Ejemplo de salida

Salida real de `pixi run evaluate` (recortada) para el modelo honesto y la caza de la fuga:

```
========== HONEST MODEL ==========


Baseline accuracy (nobody leaves):
0.965


Model accuracy:
0.965


Confusion matrix (rows = real 0/1, columns = predicted 0/1):
[[2178    0]
 [  79    0]]
...

========== HUNTING THE LEAK ==========


Coefficients of the model with the leak (biggest weight first):
             feature  coeficiente
5  gestion_retencion     6.765307
4   contrato_mensual     1.509080
0   antiguedad_meses    -0.095446
3          n_tickets    -0.055407
1      cuota_mensual     0.029218
2   consumo_gb_medio     0.007863


gestion_retencion in the training table: True
gestion_retencion in clientes_hoy: False
Can it be used to predict for real? False
...
```

Salida real de `pixi run list` (recortada):

```
✨ Pixi task (list): python src/05_list.py


Share of today's clients in the list: 17.5%


Clients who left in the first 396 of the test set:
55
Precision in the first of the list: 0.14
Calling at random they would leave: 0.04
The list hits 4.0 times more
Churners left out of the list: 24
Churners in the test set: 79
...

Today's clients in the list: 2000 of 11400
Risk of the last client in the list: 0.06
...
```

El gráfico que guarda `05_list.py`:

![De cada 100 llamadas, cuántas van a quien se iba a ir](outputs/calls_chart.png)
