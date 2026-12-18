# Baseline de benchmark — logsayer

- Fecha: 2026-12-18
- Versión: 0.9.0
- Commit del framework: 1f94556262f4a5afbb20b4df571ba2d59f2d06b1
- Commit del proyecto: 1f94556262f4a5afbb20b4df571ba2d59f2d06b1
- Método: `benchmarks/README.md#metodo-v1`
- Tokens: ceil(caracteres/4) (estimación, no tokenizer real)
- Gold set: propuesto: pendiente de revisión humana

## Contexto inicial

| Variante | Tokens estimados |
| --- | ---: |
| base | 6401 |
| base+index | 7221 |

Archivos base: `AGENTS.md`, `docs/project_state.md`.
Variante con índice: `docs/00_memory_index.md`.

## Casos de recuperación

| ID | Query | Recall | Precision | Hits | Tokens recuperados |
| --- | --- | ---: | ---: | ---: | ---: |
| estado-proyecto | `estado fase actual próxima-action` | 0.0 | 0.0 | 5 | 1721 |
| memoria-arquitectura | `memoria retrieval` | 1.0 | 1.0 | 1 | 2684 |
| protocolo-auditoria | `audit protocolo coverage worklist` | 1.0 | 0.2 | 5 | 5090 |
| checklist-merge | `merge checklist` | 1.0 | 1.0 | 1 | 243 |
| definition-of-ready | `definition of ready` | 1.0 | 1.0 | 1 | 208 |
| bitacora-fase7 | `logbook fase7` | 1.0 | 0.2 | 5 | 6831 |
| stack-tecnologico | `tech stack` | 1.0 | 1.0 | 1 | 325 |
| hu18-presets | `HU-18 presets` | 1.0 | 1.0 | 1 | 1150 |
| auditoria-2026-10-02 | `audit 2026-10-02` | 0.0 | 0.0 | 5 | 5090 |

Promedios: recall 0.778, precision 0.6.

## Ruido de chequeos

| Comando | ok | warn | fail | Accionables |
| --- | ---: | ---: | ---: | ---: |
| `logsayer check` | 13 | 0 | 0 | 0 |
| `logsayer process check` | 4 | 1 | 0 | 1 |

## Actualización del último commit

Contexto modificado en HEAD~1..HEAD: 281 líneas, 5632 tokens estimados.

## Límites

- Los tokens son `ceil(caracteres/4)` sobre el contenido leído: comparables
  entre corridas con el mismo método, no consumo real de un agente.
- La precisión mide qué parte de lo devuelto estaba en el gold; el recall,
  qué parte del gold apareció en los primeros N resultados.
- `warn` y `fail` se cuentan como accionables por la acción que describe
  su detalle; el benchmark no juzga si el aviso es correcto.
- El benchmark no regenera el índice: si está viejo, mide el artefacto real.
