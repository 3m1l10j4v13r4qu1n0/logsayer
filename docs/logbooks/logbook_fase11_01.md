# Logbook — fase11 (01)

- 2026-12-18 12:50 — HU-BENCH: metodo v1 y baseline generados. Harness externo (stdlib, sin imports de logsayer), 9 casos con gold set propuesto y reportes baseline_0.9.0_1f94556.{json,md}; recall medio 0.778, dos casos sin recall como evidencia para D42. Queda pendiente la revision humana del gold set.
- 2026-12-21 07:34 — HU-BENCH pasa a metodo v2: indice regenerado con 'logsayer memory index' y 'process check' sin aviso indice_al_dia antes del baseline. Retirados estado-proyecto y stack-tecnologico (ya estan en el contexto base); 9 casos, tres de tarea real con gold de 2-3 documentos. Reporte JSON/MD suma N y primera posicion correcta; README aclara el techo 1/N de precision con gold de un documento. Gold set sigue pendiente de revision humana.
