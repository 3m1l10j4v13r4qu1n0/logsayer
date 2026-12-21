# Baseline de benchmark — logsayer

- Fecha: 2026-12-21
- Versión: 0.9.0
- Commit del framework: eaab3ca8df969e2aadc5adebcbf5e353ab2198e1
- Commit del proyecto: eaab3ca8df969e2aadc5adebcbf5e353ab2198e1
- Método: `benchmarks/README.md#metodo-v2`
- Tokens: ceil(caracteres/4) (estimación, no tokenizer real)
- Índice al día: ok
- Gold set: propuesto: pendiente de revisión humana

## Contexto inicial

| Variante | Tokens estimados |
| --- | ---: |
| base | 6520 |
| base+index | 7620 |

Archivos base: `AGENTS.md`, `docs/project_state.md`.
Variante con índice: `docs/00_memory_index.md`.

## Casos de recuperación

| ID | Query | N | 1.º correcto | Recall | Precision | Hits | Tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| memoria-arquitectura | `memoria retrieval` | 5 | 1 | 1.0 | 1.0 | 1 | 2684 |
| protocolo-auditoria | `audit protocolo coverage worklist` | 5 | 1 | 1.0 | 0.2 | 5 | 5090 |
| checklist-merge | `merge checklist` | 5 | 1 | 1.0 | 1.0 | 1 | 243 |
| definition-of-ready | `definition of ready` | 5 | 1 | 1.0 | 1.0 | 1 | 208 |
| bitacora-fase7 | `logbook fase7` | 5 | 1 | 1.0 | 0.2 | 5 | 5723 |
| hu18-presets | `HU-18 presets` | 5 | 1 | 1.0 | 0.333 | 3 | 2151 |
| tarea-auditoria | `audit 2026-10-02 prompt` | 5 | 4 | 0.333 | 0.2 | 5 | 4942 |
| tarea-hu20-git-check | `D43 merge checklist git` | 5 | 1 | 0.333 | 1.0 | 1 | 243 |
| tarea-hu19-rotacion | `decisions D44 D47` | 5 | 1 | 0.333 | 1.0 | 1 | 8546 |

Promedios: recall 0.778, precision 0.659.

## Ruido de chequeos

| Comando | ok | warn | fail | Accionables |
| --- | ---: | ---: | ---: | ---: |
| `logsayer check` | 13 | 0 | 0 | 0 |
| `logsayer process check` | 5 | 0 | 0 | 0 |

## Actualización del último commit

Contexto modificado en HEAD~1..HEAD: 96 líneas, 1852 tokens estimados.

## Límites

- Los tokens son `ceil(caracteres/4)` sobre el contenido leído: comparables
  entre corridas con el mismo método, no consumo real de un agente.
- La precisión mide qué parte de lo devuelto estaba en el gold; el recall,
  qué parte del gold apareció en los primeros N resultados.
- `warn` y `fail` se cuentan como accionables por la acción que describe
  su detalle; el benchmark no juzga si el aviso es correcto.
- El benchmark no regenera el índice: si está viejo, mide el artefacto real.
