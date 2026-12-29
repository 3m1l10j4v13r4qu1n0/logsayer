---
fase: fase11
---
# Estado del proyecto — logsayer

> Snapshot operativo para el agente al iniciar cada sesión (Capa 2 — Navegante). No es acumulativo: se sobrescribe al cerrar sesión con aprobación previa. Referencia: `logsayer_especificacion_maestra.md` y `docs/`.

## Fase actual del roadmap

**Fases 0 a 9 cerradas con código, sin fases a medio hacer.** La 10 (frontmatter
extendido) sigue desplazada a propósito: solo entra si duele. Versión publicada:
**0.9.0** en PyPI (2026-10-07, Trusted Publishing OIDC sin token, tag `v0.9.0` en
`0e98fd4`, run `37656894490`). Las deudas D-01 a D-13 de la auditoría del
2026-10-02 están cerradas según la documentación versionada.

- **Fase 11 (en curso):** Continuidad y observabilidad. Plan:
  `docs/03_process/plan_fase11_continuidad_observabilidad.md`.
  Cerrados: D-07 (veredictos `cumple` de HU-17/HU-18 emitidos por la Decidora en
  sesión separada), DOC-01, registro D42–D49, HU-BENCH (2026-12-23, gold revisado
  por el responsable humano y baseline en
  `benchmarks/reports/baseline_0.9.0_d270859.json`) y **HU-21 (2026-12-29)**.
- **HU-21 cerrada (2026-12-29, PR #36):** mergeada a `develop` en `476be6a`
  (commit de feature `ca1b6a5`) con CI en verde (`Bateria` en 3.11, 3.12 y 3.13 y
  job `Enlaces internos (repo e init limpio)` en `pass`). El check
  `enlaces_internos` corre en `logsayer check` con severidad `warn` en v1 (D7, 14
  checks en total) y D49 está `activa` (`resolve_one` único en
  `src/logsayer/core/audit.py`). Excepción temporal del check: la constante
  `_PLANNED_LINK_ROUTES` (en `src/logsayer/core/suk.py`) exime la ruta planificada
  del marcador en curso de auditoría: **quitarla al implementar HU-23 (D48)**.
- **Promoción de `enlaces_internos` a `fail` (pendiente):** requiere **N = 3
  corridas consecutivas del job `enlaces` sobre `develop`** (solo `push` a
  `develop`; no cuentan `pull_request` ni otras ramas) sin la anotación
  `::warning::` de enlaces faltantes. **Un `::warning::` de enlaces sobre
  `develop` reinicia la racha a 0.** Los avisos `warning` de plataforma de GitHub
  (Node.js 20, caché `uv.lock`) no son anotaciones de enlaces y no reinician la
  racha. Criterio completo en el plan y en §13.4.1 de la spec.
  - **Progreso verificado: 1 de 3.** Run `52570474947` (`push` a `develop` en
    `476be6a`, job id `162660936852`, `success`): `✔ enlaces_internos: OK` y
    `Estado: sano.` en el repo y en `demo-limpio`, y 0 líneas del log que
    empiecen con `::warning::` tras el timestamp. Faltan 2 corridas consecutivas
    más sobre `develop` (la que dispare el merge del PR de este cierre sería
    candidata a n.º 2). La promoción es siempre por cambio explícito de código y
    docs, nunca automática.
- **Próxima acción según el orden del plan:** HU-19 diseño (rotación de
  `project_state.md` + D44) → HU-19 implementación → HU-20 → DOC-02 → HU-22 →
  HU-23, según `## Orden` del plan. Para HU-21 no se creó carpeta propia en
  `docs/04_user_stories/`, así que no hay un `spec new HU-21` pendiente por
  defecto (crearla ahora cambiaría el alcance de auditoría de `hu_ids()`).
- **Snapshot actualizado:** 2026-12-29 (cierre de sesión tras mergear HU-21, en
  rama `docs/hu-21-cierre`).

- **Auditoría:** última auditoría `docs/06_audits/audit_2026-10-02.md` aprobada
  (pasada el 2026-10-05; `parse_verdicts` lee 18 filas con veredicto: 15 `cumple`,
  1 `sin cambios` —HU-09— y 2 `parcial` —HU-05 y HU-08—, 0 pendientes, por eso
  `auditoria_completa` da OK). Contador reseteado a 0 el 2026-12-18 tras cerrar
  D-07 (HU-17 y HU-18 pasaron a `cumple` en ese reporte).
- **Pendientes menores abiertos (listados en «Pendientes registrados» del plan
  de fase 11):** bug de `preset` no-string reportado como válido en
  `src/logsayer/core/suk.py`, contraste de los alias de herramientas de Copilot
  con la doc oficial de GitHub,
  derivar la evidencia de D-11 a una nota de logbook (tarea documental aparte) y
  actualizar la prosa desactualizada sobre D-07 en la spec (línea ~389). El ítem
  de corregir D39 en este snapshot quedó cerrado en este cierre.
- **Decisión de proceso vigente:** ningún push, PR, merge, rebase, tag, `audit
  reset` ni veredicto de auditoría sin aprobación explícita escrita del humano en
  mensaje propio; los veredictos los emite la Decidora en sesión separada y los
  reportes sellados no se editan.

> El campo `fase` del frontmatter de arriba es el identificador de la fase: es lo
> que `logsayer log add` convierte en el nombre del logbook. Solo se acepta un
> slug corto (letras, dígitos, `-`, `_`, `.`); la frase de la línea de arriba es
> contexto para humanos y no participa de esa decisión.

## Decisiones activas

- D1 — Motor único + adaptadores finos (spec §6): la lógica vive en `core/`, los generados son wrappers al CLI.
- D2 — Alias plano como puerta de entrada (spec §13): `logsayer audit run` ≡ `logsayer truthsayer audit run`.
- D3 — Template mínimo por HU (spec §10): un README con "qué construir" + "cómo se valida".
- D4 — `init --here` en modo adopt (spec §5): scaffoldea sobre proyecto existente sin sobrescribir.
- D5 — Audit semántico honesto (spec §10): el CLI genera estructura + prompt; el veredicto lo produce la Decidora.
- D6 — `inbox/` es staging, no una capa: vive fuera de `docs/` y no se versiona.
- D7 — Aviso ≠ fallo: `CheckResult.status` es `ok | warn | fail` y solo `fail` corta el flujo.
- D8 — El CLI mueve y nombra; el contenido lo deriva el subagente Mentat.
- D9 — Los checks de Capa 1 (`header_capa1`, `estado_al_dia`) se validaron contra este mismo repo: fallaron el primer día.
- D10 — El CLI propone la capa, no la decide: sin default a `02_technical/`; elige Mentat.
- D11 — La publicación en PyPI es un hecho verificado, no una intención: verificada en JSON API y en venv limpio hasta 0.8.0 y con OIDC en 0.9.0. El usuario de GitHub `3m1l10j4v13r4qu1n0` no es una credencial.
- D12 — El grafo de memoria es capa transversal de navegación, no una sexta capa: indexa las cinco, no compite con ellas.
- D13 — Un campo de frontmatter entra solo si un comando lo consume mecánicamente: el contrato queda en `tags`.
- D14 — El retrieval ordena la lectura, nunca recorta el alcance: la auditoría sigue siendo sobre `04_user_stories/` completo.
- D15 — El nivel es distancia a la especificación, no un grado de importancia: las capas que no compiten por ser la fuente de verdad de una HU (`03_process/`, `05_agile_methodology/`, `06_audits/`, `logbooks/`) son todas nivel 3, y el nivel se deriva de la ruta, nunca se escribe en el documento.
- D16 — El frontmatter es preámbulo, no contenido: el header estándar se valida igual, después del bloque. Un `---` sin pareja no rompe la indexación (el documento entra sin tags) pero el Suk sí lo señala como header faltante: perdonar metadata nunca vale esconderla.
- D17 — La fase se declara en el campo `fase` del frontmatter del estado y se valida como identificador, en vez de slugificarse de la prosa. El valor se convierte en nombre de archivo, así que una frase es una declaración inválida; sin fase declarada, `log add` avisa en vez de particionar en silencio.
- D18 — El retriever lee el artefacto, no los documentos: si regenerara, `indice_al_dia` no tendría nada que verificar. El precio (un documento nuevo no es encontrable hasta que se reindexa) lo paga el check.
- D19 — `indice_al_dia` mira solo Capa 1: `log add` y el cierre de sesión tocarían el índice en casi todos los cierres, y un aviso permanente no avisa.
- D20 — El alcance de la auditoría es una tabla que cuenta el CLI: una fila por directorio `HU-*`, escrita por el CLI y releída por `parse_verdicts()`. El hueco se ve en el `git diff` del reporte.
- D21 — `docs/project_state.md` no invalida la herencia de una HU: se reescribe en cada cierre de sesión, y contarlo invalidaría para siempre el veredicto de toda HU que lo menciona.
- D22 — `--hu` repite una pasada y no escribe reporte: el alcance vive en la tabla, y un reporte con una sola fila sería el último y dejaría el resto sin cubierto.
- D23 — La síntesis lee solo la tabla de veredictos, y solo si algún veredicto cambió: abrir HUs para sintetizar sería una segunda pasada entera.
- D24 — La superficie de permisos se declara con la unidad que la herramienta soporta: opencode tiene bloque `permissions:` por acción/recurso/efecto, Claude Code solo el allowlist `tools` (granularidad por herramienta), Copilot solo `tools` con alias canónicos y el alcance por ruta como filtro de contexto. No se escribe un campo que la herramienta pueda ignorar en silencio, y `settings.json` no se genera porque es de sesión.
- D25 — Un aviso que solo vive en el documento generado no avisa a quien lo pidió: `doc new` muestra el aviso de conversión por stdout, además de dejarlo en el bloque `## Fuente`.
- D26 — La fase 3 se cierra con un solo adaptador, Copilot: es el de mayor uso y su convención (`AGENTS.md` más instrucciones por path con `applyTo`) es la más expresiva. No se implementan los cuatro que el registro enumera a la vez: `hermes` no tiene ni un referente verificable, y cuatro adaptadores a medio hacer son cuatro superficies de permisos que la herramienta puede ignorar en silencio (D24). **Ejecutada en HU-17.**
- D27 — El release de 0.8.0 mueve `main`: PR `develop` → `main` y el tag semver sobre ese merge. `main` quedó en 0.6.0 solo porque era ancestro estricto de `develop`; con las fases 8 y 9 ya integradas, el tag y el contenido de `main` volvieron a decir lo mismo.
- D28 — La publicación es manual hasta que exista CI: el repo no tenía `.github/workflows/`, así que `v0.7.0` salió de una shell con `UV_PUBLISH_TOKEN`. La deuda entró como fila propia de la cola y no solo en la bitácora, porque la bitácora no es la cola de trabajo entre sesiones y `bandeja_entrada` mide antigüedad, no existencia. **Cerrada:** la CI existe y el tag `v0.8.0` publicó por el job.
- D29 — El idioma del contenido no es eje del preset: detrás de una clave `lang` hay i18n de los templates —con los de adaptadores, que además difieren entre opencode, Claude Code y Copilot— y no hay ninguna bandera de idioma en el CLI. Queda fuera de la v1 y el idioma es decisión de proyecto.
- D30 — `init` declara y `agent add` ejecuta: el preset escribe `[adapters] enabled` y el único comando que genera archivos de adaptador sigue siendo `agent add`. La razón es dura: `generate_adapters()` pisa lo que encuentra sin preguntar, así que si `init` generara adaptadores, `init --here` rompería su promesa de no sobrescribir (D4) y podría pisar subagentes editados por el usuario. Lo reconcilia el check `adaptadores_declarados`, que avisa y no corrige.
- D31 — Los umbrales se quedan en `[logsayer]` y no se mueven: cambiar la tabla a `[thresholds]` haría que todo proyecto ya scaffoldeado dejara de encontrar sus umbrales y volviera a los defaults **en silencio**, porque `LogsayerConfig.load()` no distingue "falta la tabla" de "no hay configuración".
- D32 — La CI corre sobre la matriz que declara el paquete: 3.11, 3.12 y 3.13. `ruff format --check` queda **fuera** de la puerta: hoy quiere reformatear 34 archivos, y un gate que arranca rojo es deuda nueva.
- D33 — El tag no publica hasta que tag, `pyproject.toml` y `__version__` dicen lo mismo: D11 vuelto mecanismo. **Cerrada también la credencial:** desde 0.9.0 Trusted Publishing (OIDC) reemplaza al token de larga vida (D-11).
- D34 — `examples/hello-logsayer/README.md` es transcript real fijado a la versión que declara en su línea 3: hoy **0.8.0** (regenerado en D-10 el 2026-10-07 contra CLI 0.8.0, con los 13 checks de Suk de esa versión). Se regenera al final del ciclo, no a mano: editarlo a mano sería hacer trabajo que se tira. Es consistente con su versión declarada (0.8.0), aunque `develop` ya tenga 14 checks de Suk con `enlaces_internos`.
- D35 — El contador de HUs del estado se verifica contra el disco, pero el umbral no se mueve: el check `contador_hus_al_dia` deriva el contador —directorios `HU-*` sin veredicto en el reporte que selló— y avisa en `warn` solo cuando lo declarado subestima. Declarar de más es el caso benigno; sin auditoría sellada no se mide, en vez de asumir que todo está pendiente. El check se validó contra este mismo repo y **avisó el primer día** (declaraba 1, derivadas 2), que es la prueba de que no es decorativo (D9).
- D36 — El adaptador de Copilot escribe **dos archivos por rol**: perfil en `.github/agents/<rol>.agent.md` e instrucción en `.github/instructions/logsayer/<rol>.instructions.md`. Con un archivo solo, los cuatro prompts llegarían a todos los contextos del repo y las reglas de la Decidora se aplicarían a los archivos de la Reverenda Madre.
- D37 — No se genera `.github/copilot-instructions.md`: Copilot consume `AGENTS.md` de forma nativa y ese archivo ya es el prompt de proyecto que genera el CLI, así que el extra sería una segunda fuente de verdad para lo mismo — y dos archivos que se contradicen no los separa ningún check.
- D38 — `applyTo` es **filtro de contexto, no permiso**: decide dónde se inyecta la instrucción y no qué puede escribir el rol. Por eso la escritura única por capa queda escrita en la prosa de cada template, como ya hacía el adaptador de Claude Code, y no en un campo. `target` existe y es válido, pero se omite: sin valor sirve para GitHub.com y para el IDE, y fijarlo reduciría el alcance. `argument-hint` y `handoffs` no se emiten porque la documentación los declara ignorados en GitHub.com, e `infer` porque está retirada.
- D39 — Los cuatro archivos `.instructions.md` de Copilot llevan `excludeAgent: "code-review"` (solo los templates de `instructions/`, no los 4 perfiles `.agent.md`): los cuatro roles son de una sesión de trabajo con contexto propio y no existen en una sesión de code review, donde el contexto es el diff. (Texto corregido en este snapshot: antes decía «los ocho archivos».)
- D40 — En el adaptador de Copilot la Decidora declara `edit` y la Reverenda Madre no, porque su única escritura es `logsayer log add`. La falta equivalente del `truthsayer` de Claude Code (D-12) se cerró en su propia fila (PR #25).
- D41 — `adaptadores_declarados` mide el conjunto de archivos de un adaptador, no cada archivo: avisa cuando un nombre de `[adapters] enabled` está en `SUPPORTED` pero **ninguno** de los archivos de su `AdapterSpec` existe. Quien escribió uno a mano ya ejecutó la parte de `agent add`, y un subagente borrado a conciencia no es un pendiente; medirlo archivo por archivo convertiría cada proyecto que depure su `.claude/agents/` en un aviso permanente, que es el ruido que D19 descartó para `indice_al_dia` y D35 para el contador.
- D45 — Convención de decisiones en `docs/02_technical/decisions.md` (`activa`): formato `DNN — Título` con fecha, estado (`propuesta`/`activa`/`reemplazada`), contexto, decisión, consecuencias y referencias; separa decisión de nota de HU o logbook.
- D49 — Un solo resolvedor de citas/rutas internas (`activa`, implementada en HU-21): `resolve_one` en `src/logsayer/core/audit.py` concentra la política de resolución (`resolved`/`dead`/`ambiguous`/`staging`); auditoría y check comparten motor, y el alcance/extracción se parametriza por consumidor.

Las demás decisiones de fase 11 (D42, D43, D44, D46, D47, D48) están en estado
`propuesta` en `docs/02_technical/decisions.md` y pasan a `activa` cuando se
implementen en su HU correspondiente.

## HUs cerradas desde la última auditoría

0

Auditoría del **2026-10-02** (`docs/06_audits/audit_2026-10-02.md`) aprobada;
contador reseteado a 0 el 2026-12-18 tras el cierre de D-07 (veredictos `cumple`
de HU-17 y HU-18 emitidos por la Decidora en sesión separada). Desde ese reset:

- **HU-BENCH** cerró el 2026-12-23 sin mover el contador: es un ítem del plan de
  fase 11 sin carpeta `HU-*` propia en `docs/04_user_stories/`.
- **HU-21** cerró y mergeó a `develop` el 2026-12-29 (PR #36, merge `476be6a`)
  sin mover el contador, por decisión del responsable humano: igual que HU-BENCH,
  es un ítem del plan de fase 11 sin carpeta `HU-*` en `docs/04_user_stories/` y
  **no suma** al contador de auditoría. Declarado y derivado del disco quedan en
  **0** (`contador_hus_al_dia: OK`, `declaradas 0, derivadas 0`, D35) y
  `auditoria_completa` sigue en OK (D20).

Umbral 3 (`audit_threshold_hus` en `logsayer.toml`): restan **3 HUs** para
proponer auditoría (`logsayer audit status`).
