# Benchmark — método y baseline de logsayer

Medidor externo del CLI. No es código del framework: vive en `benchmarks/`,
usa solo la biblioteca estándar de Python, **no importa** `src/logsayer/*` y no
modifica el proyecto bajo prueba. Invoca `logsayer` por subprocess y lee
archivos con `utf-8`.

Objetivo: dejar una línea de base antes de rotar `docs/project_state.md`
(HU-19) y poder repetir las mismas tareas contra otras versiones del CLI.

## Cómo correrlo

```bash
python benchmarks/bench.py
python benchmarks/bench.py --project /otro/proyecto --cli /otro/venv/bin/logsayer
python benchmarks/bench.py --date 2026-12-18 --force
python benchmarks/bench.py --cli-version 0.9.0
```

`--cli-version` es opcional: declara la versión del ejecutable cuando no se
puede consultar desde el propio CLI (que no expone `--version`).

Por default mide este repo con el `logsayer` del PATH (o `.venv/bin/logsayer`).
Los reportes salen en `benchmarks/reports/baseline_<version>_<commit>.json` y
`.md`. Si el nombre ya existe, el comando se niega a sobrescribirlo: los
reportes son inmutables y se identifican por versión y commit. `--force` es la
salida explícita para repetir una medición.

## Método v2

**Precondición:** antes de correr el baseline se regenera el índice con
`logsayer memory index` y se verifica que `logsayer process check` muestre
`indice_al_dia: OK` (sin el aviso de Capa 1 cambiada). El reporte guarda ese
estado en metadata. Un baseline tomado con el índice viejo no se interpreta:
mide el artefacto desactualizado, no la calidad del retrieval.

1. **Contexto inicial.** La variante `base` son exactamente dos archivos:
   `AGENTS.md` y `docs/project_state.md`. La variante `base+index` agrega
   `docs/00_memory_index.md`. Se reporta caracteres, líneas y tokens por
   archivo y el total por variante.
2. **Tokens estimados.** `ceil(caracteres / 4)` sobre el contenido leído
   (`len()` de Python, es decir puntos de código Unicode, no bytes). Es una
   **estimación declarada**, no un tokenizer: sirve para comparar corridas con
   el mismo método, no para afirmar cuánto consumió un agente.
3. **Casos.** Entre 5 y 10 tareas reales en `benchmarks/cases/*.json`, con al
   menos tres planteadas como tarea de trabajo ("voy a implementar HU-20,
   ¿qué leo?") y gold de 2 o 3 documentos. No se mide la recuperación de un
   archivo que ya está en el contexto base (`AGENTS.md` o
   `docs/project_state.md`). Cada caso declara `id`, `question`, `query` (se
   pasa tal cual a `logsayer memory search`), `limit` (N) y `gold`: la lista de
   documentos de `docs/` que realmente responden la pregunta.
4. **Gold set humano.** La referencia se elige leyendo los documentos, no con
   el mecanismo que se evalúa, y la define la persona antes de ver qué devuelve
   el buscador. En los casos de tarea el `gold` es solo una propuesta del agente:
   se deja intacto y con `gold_reviewed_by: null` / `gold_reviewed_at: null`
   hasta que una persona lo confirme. El reporte declara `estado_gold` y el
   resumen cuenta cuántos casos quedaron revisados.
5. **Recuperación.** Para cada caso se ejecuta
   `logsayer memory search <query> --limit <limit>` y se parsean las rutas de
   las filas numeradas. Se reportan `n_solicitados` (N), `n_devueltos`,
   `primera_posicion_correcta` (puesto 1-based del primer documento del gold
   entre los resultados, o `null` si no aparece), `recall` (gold recuperado /
   gold), `precision` (gold recuperado / resultados devueltos, no sobre N) y
   `tokens_recuperados` (suma de la estimación por documento devuelto que
   exista en disco). Con gold de un solo documento, la precisión se compara
   mejor con `recall` y `primera_posicion_correcta`: ver *Límites*.
6. **Ruido.** Se ejecutan `logsayer check` y `logsayer process check`; se
   cuentan `ok`, `warn` y `fail` según la marca de cada línea. Se llama
   "accionables" a `warn` + `fail` porque su detalle propone una acción. El
   benchmark **no** juzga si el aviso es correcto.
7. **Actualización.** Se mide el diff `HEAD~1..HEAD` sobre `AGENTS.md` y
   `docs/`: líneas y tokens estimados cambiados. Es cambio de archivo, no
   tokens gastados por quien escribió.
8. **Metadata.** Cada reporte guarda versión de `pyproject.toml` y de
   `__version__` (y si están sincronizadas), commit del framework, commit del
   proyecto, fecha de corrida, ruta y versión declarada del CLI, estado de
   `indice_al_dia`, método y estado del gold set.

## Reproducibilidad y comparación

- El JSON se escribe con claves ordenadas, indentación fija y sin escapes
  ASCII: dos corridas con el mismo `--date`, el mismo commit y el mismo CLI
  producen bytes idénticos.
- La fecha se toma del sistema pero se puede fijar con `--date`; es el único
  valor con fecha de corrida y vive en metadata, no mezclado con las métricas.
- Para comparar versiones se mantienen fijos los casos y el commit del
  proyecto bajo prueba, y se cambia solo `--cli`. El índice se regenera con
  `logsayer memory index` **antes** de la corrida y se declara en la bitácora:
  el benchmark no regenera nada por sí mismo.
- Cada versión del método se nombra (`#metodo-v2`); un cambio de método es una
  corrida nueva, no una reinterpretación de los reportes viejos. El baseline
  anterior, tomado con el índice desactualizado y método v1, se retiró.

## Límites

- Los tokens estimados no son consumo real; si algún agente expone su consumo,
  se registra como métrica separada.
- El tamaño de lo recuperado no mide calidad del contexto, y la precisión contra
  un gold set humano no mide utilidad. La precisión se divide por los
  **resultados devueltos** (`n_devueltos`), no por los pedidos (`N`): con gold
  de un solo documento el techo es `1 / n_devueltos`, que solo vale `1/N`
  cuando el buscador devuelve exactamente N resultados. Si devuelve menos, el
  techo sube (por ejemplo `1/1 = 1.0`). Comparar precisiones entre casos con
  distinto N, distinto `n_devueltos` o distinto tamaño del gold es una
  comparación inválida; para eso se priorizan `recall` y
  `primera_posicion_correcta`.
- La cantidad de avisos no dice si son correctos; `warn` no bloquea (D7).
- Este baseline es evidencia para D42: si el índice y `memory search` no
  recuperan lo que una persona marcó como necesario, recién ahí se evalúan
  índices derivados (por ejemplo SQLite) detrás de la misma interfaz.

## Estado

Baseline sobre `0.9.0` regenerado con el índice al día (método v2): ver
`reports/` y la bitácora de fase 11. El gold set de los 9 casos fue revisado
y confirmado por el responsable humano (2026-12-23); baseline regenerado en
`reports/baseline_0.9.0_d270859.{json,md}`.
