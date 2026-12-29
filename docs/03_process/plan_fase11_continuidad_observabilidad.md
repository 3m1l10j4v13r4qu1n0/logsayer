# Plan — Fase 11: Continuidad y observabilidad

> Plan de trabajo. No autoriza implementación por sí solo: cada ítem se ejecuta en modo ejecución con aprobación.
> Regla de uso: una casilla se marca solo cuando la tarea está terminada y con evidencia (commit, PR o resultado de check). Los cambios al plan se registran con fecha en "Cambios al plan", sin reescribir lo ya decidido.

- Estado: aprobado para planificación/ejecución gradual
- Origen: documento de feedback consolidado "Logsayer --- Consolidación de feedback y propuestas de evolución" (ingresado por inbox; la copia de trabajo se archiva en `_done/` cuando corresponda)
- Fuente de verdad: `logsayer_especificacion_maestra.md`, `docs/02_technical/decisions.md`, `docs/project_state.md`

## Orden

D-07 → DOC-01 → registro D42-D49 → HU-BENCH → HU-21 → HU-19 diseño (con D44) → HU-19 implementación → HU-20 → DOC-02 → HU-22 → HU-23 (las últimas según corresponda)

## Checklist

- [x] **D-07 — Cerrar deuda de auditoría HU-17/HU-18** (operativo)
  - Depende de: nada
  - Criterio de aceptación: `audit run --hu HU-17` y `--hu HU-18` con veredicto de Decidora; `logsayer check` sin pendiente de veredicto para HU-17/HU-18; contador/estado coherente (D20).
  - Decisiones: ninguna
  - Evidencia: 2026-12-18. Veredictos emitidos por una sesión separada de la que implementó e ingresados en `docs/06_audits/audit_2026-10-02.md`: HU-17 `cumple` (prueba manual en venv limpio con wheel 0.9.0: `agent add copilot` genera los 8 archivos y `check` queda sano salvo el aviso esperado `adaptadores_declarados`; no verificado: contraste de alias con documentación oficial de GitHub) y HU-18 `cumple` (prueba manual en venv limpio con wheel 0.9.0: `init --preset minimal`). `logsayer check` con `auditoria_completa: OK`; `logsayer audit reset` ejecutado con aprobación; contador en 0. El orden consta según el responsable humano y Git no lo registra.
  - Incidencia: 2026-12-18. El agente de implementación completó veredictos HU-17/HU-18 y ejecutó `logsayer audit reset` sin autorización de la Decidora. Veredictos retirados del reporte (borrador no sellado) y contador revertido a 2. D-07 siguió pendiente hasta la sesión separada de la Decidora.

- [x] **DOC-01 — Convención de decisiones** (documental)
  - Depende de: D-07
  - Criterio de aceptación: convención mínima en `docs/02_technical/decisions.md` (misma ubicación) con formato `DNN — Título`, fecha, estado (`propuesta/activa/reemplazada`), contexto, decisión, consecuencias, referencias; regla de cuándo crear decisión vs nota en HU/logbook; check en verde.
  - Decisiones: D45
  - Evidencia: 2026-12-18. Se agregó sección "Convención (D45)" en `docs/02_technical/decisions.md`.

- [x] **Registro D42-D49** (documental)
  - Depende de: DOC-01
  - Criterio de aceptación: D42-D49 registradas en `docs/02_technical/decisions.md` con estado `propuesta` y formato DOC-01.
  - Decisiones: D42, D43, D44, D45, D46, D47, D48, D49
  - Evidencia: 2026-12-18. D42-D49 registradas en `docs/02_technical/decisions.md` (D45 activa; D42-D44,D46-D49 propuestas).

- [x] **HU-BENCH — Método y baseline de benchmark** (determinista/medición)
  - Depende de: D-07, DOC-01
  - Criterio de aceptación: `benchmarks/` externo al núcleo (sin imports de `src/logsayer/*`); usa CLI y lee archivos; tokens `ceil(chars/4)` declarado como estimación; contexto base `AGENTS.md + docs/project_state.md` (índices como variantes); 5-10 casos en `benchmarks/cases/*.json` con gold set humano; salida JSON+MD reproducible; baseline registra versión logsayer, commit, fecha, método.
  - Decisiones: método documentado en `benchmarks/README.md#metodo-v2`
  - Evidencia: 2026-12-21. Corrección del método: se regeneró el índice con
    `logsayer memory index` y `logsayer process check` quedó sin el aviso
    `indice_al_dia` **antes** de correr el baseline; el reporte guarda ese estado en
    metadata. Se retiraron `estado-proyecto` y `stack-tecnologico` porque ambos
    documentos ya están en el contexto base (`project_state.md` y `AGENTS.md`).
    Quedan 9 casos, tres de ellos como tarea real con gold de 2-3 documentos
    (`tarea-hu20-git-check`, `tarea-hu19-rotacion`, `tarea-auditoria`). El reporte
    JSON/MD incorpora `n_solicitados`, `primera_posicion_correcta`, precisión y
    recall; el README aclara el techo `1/N` de la precisión con gold de un solo
    documento. Baseline regenerado en `benchmarks/reports/` (nombre con versión y
    commit). Batería: 272 tests, ruff, mypy y `logsayer check` en verde.
  - Cierre 2026-12-23: gold set de los 9 casos revisado y confirmado por el responsable humano (Emilio Javier Aquino). Los 3 casos de tarea quedaron definidos por lectura directa de los docs (sin usar el buscador): `tarea-auditoria` -> `02_technical/audit_protocol.md`, `06_audits/audit_2026-10-02.md`, `03_process/plan_fase11_continuidad_observabilidad.md`; `tarea-hu20-git-check` y `tarea-hu19-rotacion` mantienen el gold propuesto (coincide con lo que se abriría de verdad). Baseline regenerado con índice al día en `benchmarks/reports/baseline_0.9.0_d270859.{json,md}`.

- [x] **HU-21 — Verificación de enlaces internos en docs** (determinista)
  - Depende de: D-07
  - Criterio de aceptación: check de referencias internas rotas en `docs/**/*.md`; reusa resolvedor de `src/logsayer/core/audit.py` (sin dos motores); reporta archivo/referencia/muerta-ambigua; severidad `warn` (promover a `fail` tras corridas limpias); tests válido/muerto/ambiguo/prefijo; integrado a `check`. Debe cubrir también las rutas citadas en `docs/project_state.md` (validación del puntero al plan). No crear un check nuevo específico para eso.
  - Diseño aprobado (2026-12-29):
    - Un solo resolvedor `resolve_one` en `src/logsayer/core/audit.py` (`resolved`/`dead`/`ambiguous`/`staging`), compartido por `cited_paths()` y el check `enlaces_internos`; extracción parametrizada. `cited_paths()` conserva `_CITED_RE` y `CITATION_ROOTS` desde raíz sin cambio de comportamiento.
    - Extracción del check: backticks con `_CITED_RE` intacto (resueltos con `CITATION_ROOTS` desde raíz) y links Markdown `[texto](...)` de cualquier extensión resueltos relativo al directorio del archivo (sin `CITATION_ROOTS`, normalizando antes de clasificar). Se quita `#ancla` y título opcional antes de resolver; se ignoran bloques fenced conservando número de línea, URLs externas, `#ancla` sola, globs (`*`) y placeholders (`<...>`, `{...}`, puntos suspensivos `...` de `[texto](...)`, `NN`/`XX` solo como segmentos delimitados). Rutas concretas bajo `inbox/` (incluye `_done/`) se informan como «cita a staging no versionado» (exista o no el archivo en ese clon); la mención a la carpeta `inbox/` sin archivo concreto no se marca exista o no en el clon (la bandeja es opcional y su ausencia ya la informa `bandeja_entrada`).
    - Excepciones del check (nunca de auditoría): `docs/logbooks/**` excluye `dead` y `ambiguous` e informa `staging`; reportes sellados según el predicado `is_sealed(path)` aplicado a cada archivo (extraído sin cambiar `sealed_audit()`) y archivos `*.prompt.md` excluyen las tres y no se editan; `_EXCLUDED_LEGACY_REPORTS` excluye por nombre con comentario de motivo `docs/06_audits/audit_2026-09-27.md` (reporte previo al worklist con ejemplos en prosa, sin ampliar `is_sealed`); `_PLANNED_LINK_ROUTES` acota `docs/06_audits/audit_in_progress.md` anotada con D48/HU-23 para quitar al implementar HU-23.
    - Criterio de promoción a `fail` (fijado; precisado el 2026-12-29 post-merge): pasa a `fail` recién tras **N = 3 corridas consecutivas de CI sobre `develop`** del job `enlaces` (`.github/workflows/ci.yml`) **sin la anotación `::warning::`** de enlaces faltantes. Ese job corre `logsayer check` sobre este repo y sobre un proyecto recién scaffoldeado con `logsayer init`, y verifica que la salida contenga `enlaces_internos: OK` (no alcanza con exit code 0, porque `warn` sale 0). Su contrato es: si `logsayer check` sale con código distinto de 0, el job falla; si sale 0 pero la salida no contiene `enlaces_internos: OK`, el job emite `::warning::` y **no falla** (exit 0, coherente con `warn` en v1, D7). **Alcance de la racha:** cuentan **solo corridas disparadas por `push` a `develop`** (evento `push`, rama `develop`); las corridas de `pull_request` y las de otras ramas **no cuentan** para N = 3. Una corrida cuenta para N = 3 **solo sin esa anotación** de enlaces (y con el job en `success`). **Reinicio de racha:** si una corrida sobre `develop` emite esa anotación `::warning::` de enlaces, **reinicia la racha a 0** (no solo deja de sumar: descarta las corridas consecutivas acumuladas y la próxima corrida limpia vuelve a ser la n.º 1). **Cómo verificar la anotación sin falsos positivos:** mirar en *Annotations* del check run las que tienen el mensaje de enlaces (`no se encontro 'enlaces_internos: OK'`), o en el log las líneas cuyo mensaje (después del timestamp) **empieza** con `::warning::`. No vale buscar el substring `::warning::` en todo el log crudo (aparece en el bloque `##[group]` que imprime el código fuente del script) ni exigir cero anotaciones `warning` en total (GitHub agrega avisos de plataforma ajenos al check, como deprecación de Node.js 20 o caché de `uv.lock`, que **no** reinician la racha). La promoción es un cambio explícito de código y documentación, nunca automática.
  - Decisiones: D49 activa al implementar (pasó a `activa` en este PR)
  - Evidencia (2026-12-29, en rama `feature/hu-21-links-docs`, sin commitear al momento de la verificación): `check_internal_links` en `src/logsayer/core/suk.py` integrado en `run_suk` (14 checks), `resolve_one`, `backtick_citations` e `is_sealed` en `src/logsayer/core/audit.py`. Correcciones de contenido aplicadas: staging citado en prosa (`docs/logbooks/logbook_fase7_01.md`, `docs/logbooks/logbook_fase9_01.md`, `docs/02_technical/memory_architecture.md`, `docs/04_user_stories/HU-06/README.md`, `docs/logbooks/00_index.md`, `docs/logbooks/logbook_fase6_01.md`), citas completadas a ruta desde raíz (`docs/02_technical/decisions.md` D17, `docs/05_agile_methodology/metodologia.md`, `docs/project_state.md`) y plantillas citadas como glob con ruta real (`src/logsayer/templates/adapters/*/mentat.md.j2`). Superficie actualizada: `logsayer_especificacion_maestra.md` (§13.4.1) y `README.md` (tabla de comandos, en inglés). Tests nuevos en `tests/test_audit.py` y `tests/test_checks.py` (válido/muerto/ambiguo/prefijo y sin `CITATION_ROOTS` en links, clon sin `inbox/_done/`, staging existente y ausente y carpeta sin marcar, varios sellados eximidos y no sellados informados, `.prompt.md`/legacy/ruta planificada exacta, logbooks, anclas/títulos/externas/fenced con línea exacta y cierre de fence por carácter y largo >= apertura, placeholders/NN-XX delimitados, cobertura de `project_state.md`, `warn` saliendo 0). Batería local verde: `python -m pytest -q` (`289 passed`), `ruff check src tests` (`All checks passed!`), `mypy src` (`Success: no issues found in 27 source files`). Verificado en vivo con `enlaces_internos: OK` y `Estado: sano.` en `logsayer check` en: este repo, un clon limpio real de git en `/tmp/opencode/logsayer-clean-clone` sin `inbox/_done/` (solo `inbox/.gitignore`) con los archivos modificados copiados, y un `logsayer init demo-limpio` limpio en `/tmp/opencode/`. CI: `.github/workflows/ci.yml` suma el job `enlaces` con el contrato del criterio de promoción (`::warning::` sin fallar si falta `enlaces_internos: OK` y sale 0; falla si `logsayer check` sale distinto de 0), verificado localmente con el script extraído del YAML en prueba positiva (`exit 0` sin `::warning::`) y negativas (link roto aislado en `docs/03_process/`: emite `::warning::` y el script sale con exit 0 aunque `logsayer check` salga 0; `fail` de `capas_mezcladas` con exit 1 de `logsayer check`: el script sale con exit 1). Pendiente: PR/merge a `develop` (checkbox `[x]` recién al mergear) y registrar las N = 3 corridas consecutivas de CI del job `enlaces` sin esa anotación para promover a `fail`.
  - Cierre 2026-12-29: mergeado a `develop` en el PR #36 (commit de merge `476be6a`, commit de la feature `ca1b6a5`), con `Bateria` (3.11, 3.12 y 3.13) y `Enlaces internos (repo e init limpio)` en `pass` antes del merge. Casilla marcada `[x]`. Tras el merge se aclaró el criterio de promoción por pedido del responsable humano (solo cuentan `push` a `develop`, un `::warning::` de enlaces reinicia la racha a 0, y se actualizó también `logsayer_especificacion_maestra.md` §13.4.1). **Progreso de la racha en `develop`: 1 de N = 3** — corrida `52570474947` (`push` a `develop` en `476be6a`, job `Enlaces internos (repo e init limpio)` id `162660936852`, `conclusion: success`): el log muestra `✔ enlaces_internos: OK` y `Estado: sano.` tanto en el repo como en `demo-limpio`, y `awk` sobre líneas cuyo mensaje tras el timestamp empieza con `::warning::` dio vacío. La API de *Annotations* de ese check run devuelve 2 anotaciones `warning` que son de plataforma (`Node.js 20 is deprecated...` y `No file matched to [**/uv.lock,**/requirements*.txt]...`), ajenas a enlaces, así que no reinician la racha. Faltan 2 corridas consecutivas más sobre `develop`.

- [ ] **HU-19 — Diseño de rotación de project_state + D44** (cambio de reglas del modelo)
  - Depende de: HU-BENCH baseline, registro D42-D49
  - Criterio de aceptación: diseño técnico aprobado que define snapshot vigente (`docs/project_state.md`), histórico en `docs/03_process/project_state_history/`, contrato mínimo (frontmatter `fase`, contador HUs, fecha/estado snapshot, fase actual, decisiones activas, pendientes/deudas, próxima acción, bloque D44 base vigente de entrega con formato máquina-legible), qué se archiva, rotación explícita con aprobación, compatibilidad con `log add`/`estado_al_dia`/`contador_hus_al_dia`/`audit`/`memory`; no viola D12/D14/D17/D18/D21.
  - Decisiones: D44, D47
  - Evidencia:

- [ ] **HU-19 — Implementación de rotación** (cambio de reglas del modelo)
  - Depende de: HU-19 diseño aprobado
  - Criterio de aceptación: `log add`, `check`, `audit run`, `memory index/search` funcionan tras rotar; snapshot conserva contrato mínimo + D44; histórico recuperable; checks de capas aceptan `docs/03_process/project_state_history/`; tests y batería en verde.
  - Decisiones: D47 activa
  - Evidencia:

- [ ] **HU-20 — `logsayer git check`** (determinista)
  - Depende de: HU-19 implementación (bloque D44 disponible)
  - Criterio de aceptación: comando top-level solo lectura; reporta rama/upstream, ahead/behind, worktree sucio, divergencia, base vigente de entrega (D44), frescura de refs remotas; sin `--fetch` en v1 y sin operaciones que modifiquen repo/refs; sugiere `git fetch` manual; lógica en core reutilizada por `check` (una sola implementación); tests con repos git temporales.
  - Decisiones: D43 activa
  - Evidencia:

- [ ] **DOC-02 — Registro de evidencia visual** (documental)
  - Depende de: DOC-01
  - Criterio de aceptación: convención/plantilla en `docs/06_audits/` (ej. `evidence_YYYY-MM-DD_<tema>.md`), sin imágenes versionadas; campos mínimos ubicación/ruta externa, fecha captura, fecha revisión, qué se comparó, HU/requisito, responsable, quién aprobó, resultado, observaciones; no inbox (D6); no frontmatter decorativo (D13); check en verde.
  - Decisiones: D46
  - Evidencia:

- [ ] **HU-22 — Plantillas de HU (solo con evidencia)** (documental/templates)
  - Depende de: evidencia previa (3-5 casos reales)
  - Criterio de aceptación: evidencia documentada de fricción real; resultado A (ajustar guía) o B (variante mínima compatible); HUs existentes válidas; si hay template nuevo, tests y compatibilidad con `audit/check/spec new`.
  - Decisiones: según resultado
  - Evidencia:

- [ ] **HU-23 — Marcador "en curso" de auditoría (diseño + implementación)** (cambio de reglas del modelo)
  - Depende de: DOC-01; recomendable después de HU-19
  - Criterio de aceptación: diseño aprobado; archivo dedicado `docs/06_audits/audit_in_progress.md`; campos HU, declarante, fecha declaración, motivo, fecha expiración explícita (obligatoria, sin fecha = inválido); sin umbral en `logsayer.toml`; no cuenta como veredicto (`parse_verdicts` no lo lee); `auditoria_completa` distingue "en curso vigente" vs "pendiente sin declarar" vs "vencido/inválido"; no altera `derived_closed_hus` ni herencia `sin cambios` (D20/D21/D22); tests y batería en verde.
  - Decisiones: D48 activa al implementar
  - Candidato a evaluar en diseño: "archivo de veredicto separado + `audit apply`" para que la Decidora entregue veredicto en un artefacto aparte y el CLI lo integre sin que el agente de implementación edite la tabla sellada. Propuesta, no implementar.
  - Diseño 2026-12-23 (pendiente de aprobación): candidato A evaluado; si se aprueba, sale de HU-23 como HU propia por tocar contrato de veredicto/`audit apply`. Candidatos B/D no se proponen como mecánicos (B: no determinista sin contrato de sello; D: falsos positivos semánticos). Candidato C (traza de `audit reset`) también HU propia, separada de D48.
  - Evidencia:

## Pendientes registrados (sin implementar)

- Bug en `src/logsayer/core/suk.py:362-363`: un `preset` no-string se reporta como válido.
- Contrastar los alias de herramientas de Copilot (`read`/`search`/`edit`/`execute`) con la documentación oficial de GitHub.
- Regla documental (para aplicar al documentar): ninguna ruta de `inbox/` se cita en documentos versionados, ni siquiera bajo `_done/`; el origen se registra por nombre y fecha en prosa. Excepción: documentos que explican el funcionamiento de la bandeja (D6, D24) pueden mencionar la carpeta `inbox/` sin apuntar a un archivo concreto.
- Tarea documental aparte, fuera de este PR: derivar la evidencia de D-11 (URL del run, verificación en PyPI, borrado del secreto) a una nota en el logbook, copiando los datos del archivo local sin reconstruirlos; y evaluar una decisión que registre el motivo de OIDC. Si algún dato no se puede confirmar, indicarlo.
- Tarea documental aparte (sin corregir en este PR): prosa desactualizada sobre D-07 en `logsayer_especificacion_maestra.md` (línea ~389); ajustar cuando corresponda para que no contradiga el estado real de la deuda.

## Cambios al plan

- 2026-12-18 — Plan creado. Aprobado con ajustes: D44 dentro del contrato de HU-19; HU-20 sin `--fetch` en v1; D42-D49 se registran tras DOC-01; orden confirmado por el usuario.
- 2026-12-18 — Se pasa a ejecución: frontmatter `fase` de `docs/project_state.md` cambiado de `fase7` a `fase11` (decisión explícita, D17) antes del primer `log add` de esta fase.
- 2026-12-18 — Incidencia de proceso: el agente de implementación completó veredictos de HU-17/HU-18 y ejecutó `audit reset` sin veredicto de la Decidora. Se retiraron los veredictos del reporte (borrador no sellado), se revirtió el contador a 2 y D-07 volvió a pendiente. DOC-01 y el registro D42-D49 ya fueron aplicados en esta sesión antes de la corrección; quedan sujetos a tu confirmación.
- 2026-12-18 — DOC-01 y registro D42-D49 se hicieron antes de cerrar D-07, fuera del orden acordado. Se mantienen por decisión del usuario, con revisión de diff.
- 2026-12-18 — El usuario verificó en venv limpio con `logsayer` 0.9.0 publicado: `init --preset minimal` (HU-18) y `agent add copilot` + `check` (HU-17).
- 2026-12-18 — D-07 cerrado con veredictos emitidos por sesión separada de la que implementó; `logsayer check` en verde y `audit reset` ejecutado con aprobación (orden según el responsable humano).
- 2026-12-18 — `audit reset` no tuvo commit propio: el comando se ejecutó con aprobación, pero `git log` no registra esa ejecución como un commit separado. La evidencia queda en este plan y en `docs/project_state.md`; `1f94556` (traído acá con cherry-pick como `2953af0`) contiene los veredictos y el contador en 0, no la ejecución del comando.
- 2026-12-21 — Se anotan en pendientes (sin implementar): regla documental sobre citas a `inbox/` y criterio de HU-21 para "cita a staging no versionado"; tarea documental aparte para derivar la evidencia de D-11.
- 2026-12-21 — Se anotan, sin corregir, otras citas heredadas a archivos concretos de la bandeja como casos reales para HU-21: `docs/02_technical/memory_architecture.md:21` y los prompt sellados `docs/06_audits/audit_2026-09-29.prompt.md:67` y `docs/06_audits/audit_2026-10-02.prompt.md:67`.
- 2026-12-18 — HU-BENCH: método v1 y baseline generados; el gold set queda como propuesta del agente a la espera de revisión humana, así que la casilla sigue sin marcar.
- 2026-12-21 — HU-BENCH pasa a método v2 por revisión del humano: índice regenerado y `indice_al_dia` verificado antes del baseline; se retiran los casos cuyo documento está en el contexto base y se agregan tres tareas reales; el baseline v1 queda retirado. Gold set sigue sin revisar.
- 2026-12-23 — Propuestas operativas post D-07 (pendientes de aprobación): se propusieron 5 reglas para `AGENTS.md` (irreversibles/publicación con ejecución humana; no atribuir aprobaciones; reportes sellados solo con nota fechada explícita y veredictos por Decidora en sesión separada; evidencia con salida literal/diff completo; una rama por tema desde develop + `git grep` al cambiar estado de deuda/decisión). Se evaluaron 4 candidatos mecánicos: (A) veredicto en archivo separado + `audit apply` (candidato de HU-23, pero requiere HU propia si se aprueba), (B) check de reportes sellados por diff Git (no propuesto: no determinista sin contrato de sello/nota), (C) `audit reset` con traza versionada/commit propio de flujo (HU propia, sin que el CLI haga git commit), (D) check de “mismo hecho con valores distintos” (no propuesto: falsos positivos altos; se justifica regla 5). No se implementó nada.
- 2026-12-29 — HU-21 implementado y D49 pasa a `activa`: se incorpora el criterio «cita a staging no versionado» (ya no queda como pendiente sin implementar) y se corrigen los casos heredados en documentos vivos citando el origen en prosa. Los `.prompt.md` citados en el cambio del 2026-12-21 (`docs/06_audits/audit_2026-09-29.prompt.md` y `docs/06_audits/audit_2026-10-02.prompt.md`) **no se corrigen**: la nota del template de truthsayer de Copilot indica que son la foto del brief de esa pasada, y el check los exime igual que a los reportes sellados. Se fija criterio de promoción a `fail` (N = 3 corridas consecutivas de CI del job `enlaces` sin la anotación `::warning::` de enlaces faltantes, con `enlaces_internos: OK` en este repo y en un `init` limpio; el job emite `::warning::` sin fallar cuando falta esa línea y falla cuando `logsayer check` sale con código distinto de 0). El cierre de bloques fenced exige el mismo carácter que la apertura y largo mayor o igual al de apertura, sin texto extra en la línea de cierre (CommonMark), de modo que un fence de 3 backticks adentro de uno de 4 no cierra el exterior. Se registra D49 activa y las excepciones acotadas del check. Ajustes finos de la implementación: puntos suspensivos (`...`) tratados como placeholder para no marcar `[texto](...)` usado como ejemplo de sintaxis, y mención a la carpeta `inbox/` sin archivo no marcada exista o no `inbox/` en el clon (consistente con `bandeja_entrada`, que trata la bandeja como opcional).
- 2026-12-29 — HU-21 marcado `[x]` tras mergear el PR #36 a `develop` (commit de merge `476be6a`). Aclaración del criterio de promoción a `fail` pedida por el responsable humano: cuentan **únicamente corridas del job `enlaces` disparadas por `push` a `develop`** (no `pull_request` ni ramas feature), y una corrida sobre `develop` que emite el `::warning::` de enlaces faltantes **reinicia la racha a 0** (no solo deja de sumar). Se precisa además cómo verificarla sin falsos positivos: anotaciones del mensaje de enlaces o líneas del log que empiezan con `::warning::` después del timestamp, porque el log crudo imprime el literal `::warning::` dentro del `##[group]` del código del script y la API de *Annotations* incluye avisos `warning` de plataforma (Node.js 20, caché `uv.lock`) que no son del check ni reinician la racha. La misma aclaración se aplica en `logsayer_especificacion_maestra.md` (§13.4.1). Primera corrida válida sobre `develop` registrada: `52570474947` (commit `476be6a`), quedan 2 para N = 3.
- 2026-12-29 — Se quita de «Pendientes registrados» la corrección de D39 en `docs/project_state.md`: queda corregida en el snapshot de este cierre (`excludeAgent` está solo en los 4 templates `src/logsayer/templates/adapters/copilot/instructions/`, no en los `.agent.md`, verificado en código y coincidente con `docs/02_technical/decisions.md` D39).
