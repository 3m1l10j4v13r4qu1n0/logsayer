import shutil
from pathlib import Path

from typer.testing import CliRunner

from logsayer import __version__
from logsayer.cli import app
from logsayer.core import audit
from logsayer.core.suk import check_internal_links, run_suk

runner = CliRunner()


def test_suk_doctor_healthy(cwd_project: Path) -> None:
    result = runner.invoke(app, ["suk", "doctor"])
    assert result.exit_code == 0, result.output
    assert "Estado: sano." in result.output


def test_check_flat_alias_healthy(cwd_project: Path) -> None:
    result = runner.invoke(app, ["check"])
    assert result.exit_code == 0, result.output
    assert "Suk Doctor" in result.output


def test_suk_mixed_layers_audit_outside(cwd_project: Path) -> None:
    audit = cwd_project / "docs" / "audit_2026-09-24.md"
    audit.write_text("# Audit\n", encoding="utf-8")
    result = runner.invoke(app, ["check"])
    assert result.exit_code == 1
    assert "capas_mezcladas" in result.output


def test_suk_mixed_layers_logbook_outside(cwd_project: Path) -> None:
    logbook = cwd_project / "docs" / "logbook_general_01.md"
    logbook.write_text("# Logbook\n", encoding="utf-8")
    result = runner.invoke(app, ["check"])
    assert result.exit_code == 1
    assert "bitácora fuera de" in result.output


def test_suk_hu_misplaced(cwd_project: Path) -> None:
    (cwd_project / "docs" / "HU-99").mkdir()
    result = runner.invoke(app, ["check"])
    assert result.exit_code == 1
    assert "hus_ubicacion" in result.output


def test_suk_state_missing_section(cwd_project: Path) -> None:
    state = cwd_project / "docs" / "project_state.md"
    content = "# Estado del proyecto — x\n\n## Fase actual del roadmap\n\nfase\n"
    state.write_text(content, encoding="utf-8")
    result = runner.invoke(app, ["check"])
    assert result.exit_code == 1
    assert "estado_capa2" in result.output


def test_suk_logbook_index_inconsistent(cwd_project: Path) -> None:
    logs = cwd_project / "docs" / "logbooks"
    (logs / "logbook_x_99.md").write_text("# Logbook\n", encoding="utf-8")
    result = runner.invoke(app, ["check"])
    assert result.exit_code == 1
    assert "bitacora_indice" in result.output


def test_suk_requires_project_root(plain_cwd: Path) -> None:
    result = runner.invoke(app, ["check"])
    assert result.exit_code != 0


def test_fremen_verify_healthy(cwd_project: Path) -> None:
    result = runner.invoke(app, ["fremen", "verify"])
    assert result.exit_code == 0, result.output
    assert "Estado: sano." in result.output


def test_process_check_flat_alias_healthy(cwd_project: Path) -> None:
    result = runner.invoke(app, ["process", "check"])
    assert result.exit_code == 0, result.output
    assert "Fremen" in result.output


def test_fremen_missing_process_dir(cwd_project: Path) -> None:
    path = cwd_project / "docs" / "03_process"
    for child in path.iterdir():
        child.unlink()
    path.rmdir()
    result = runner.invoke(app, ["process", "check"])
    assert result.exit_code == 1
    assert "proceso_desplegado" in result.output


def test_fremen_agreement_diverges(cwd_project: Path) -> None:
    agents = cwd_project / "AGENTS.md"
    reescrito = agents.read_text(encoding="utf-8").replace("70%", "80%")
    agents.write_text(reescrito, encoding="utf-8")
    result = runner.invoke(app, ["process", "check"])
    assert result.exit_code == 1
    assert "acuerdo_coordinacion" in result.output


def test_fremen_definition_of_ready(cwd_project: Path) -> None:
    (cwd_project / "docs" / "04_user_stories" / "HU-99").mkdir()
    result = runner.invoke(app, ["process", "check"])
    assert result.exit_code == 1
    assert "definition_of_ready" in result.output


def test_fremen_requires_project_root(plain_cwd: Path) -> None:
    result = runner.invoke(app, ["process", "check"])
    assert result.exit_code != 0


def _index(root: Path) -> Path:
    assert runner.invoke(app, ["memory", "index"]).exit_code == 0
    return root / "docs" / "00_memory_index.md"


def test_fremen_index_absent_is_optional(cwd_project: Path) -> None:
    """Un proyecto scaffoldeado antes de la fase 8 no tiene índice: no es un fallo."""
    result = runner.invoke(app, ["fremen", "verify"])
    assert result.exit_code == 0, result.output
    assert "✔ indice_al_dia" in result.output
    assert "sin índice" in result.output


def test_fremen_index_fresh_after_regenerating(cwd_project: Path) -> None:
    _index(cwd_project)
    result = runner.invoke(app, ["fremen", "verify"])
    assert "✔ indice_al_dia" in result.output


def test_fremen_index_stale_names_the_newest_document(cwd_project: Path) -> None:
    _index(cwd_project)
    nuevo = cwd_project / "docs" / "02_technical" / "contrato.md"
    nuevo.write_text("# Contrato\n", encoding="utf-8")

    result = runner.invoke(app, ["fremen", "verify"])
    assert result.exit_code == 0, result.output
    assert "! indice_al_dia" in result.output
    assert "docs/02_technical/contrato.md" in result.output
    assert "logsayer memory index" in result.output


def test_fremen_index_ignores_the_logbook_and_the_state(cwd_project: Path) -> None:
    """El aviso que aparece en todo cierre de sesión no avisa de nada (D7).

    `log add` anexa al logbook y el cierre reescribe `project_state.md`: si el
    check los mirara, reindexar sería un paso obligatorio de cada sesión.
    """
    _index(cwd_project)
    runner.invoke(app, ["log", "add", "entrada de bitácora", "--fase", "fase2"])
    state = cwd_project / "docs" / "project_state.md"
    state.write_text(
        state.read_text(encoding="utf-8") + "\nUna línea más.\n", encoding="utf-8"
    )

    result = runner.invoke(app, ["fremen", "verify"])
    assert "✔ indice_al_dia" in result.output, result.output


def test_help_lists_check_and_process(cwd_project: Path) -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "check" in result.output
    assert "process" in result.output


def _declare(root: Path, toml: str) -> None:
    (root / "logsayer.toml").write_text(toml, encoding="utf-8")


def test_preset_known_is_ok_when_declared_and_shipped(cwd_project: Path) -> None:
    _declare(cwd_project, '[project]\npreset = "minimal"\n')
    result = runner.invoke(app, ["check"])
    assert "✔ preset_conocido" in result.output, result.output


def test_preset_known_warns_when_the_snapshot_points_to_a_missing_preset(
    cwd_project: Path,
) -> None:
    # El fallo real de un snapshot: el preset dejó de distribuirse y el TOML
    # sigue apuntando a él.
    _declare(cwd_project, '[project]\npreset = "estricto"\n')
    result = runner.invoke(app, ["check"])
    assert "! preset_conocido" in result.output, result.output
    assert "estricto" in result.output
    assert __version__ in result.output


def test_preset_known_is_ok_without_a_declared_preset(cwd_project: Path) -> None:
    # Un proyecto scaffoldeado antes de la fase 7 no declara nada, y eso no es
    # un pendiente: el aviso tiene que ser para el snapshot roto, no por todos.
    result = runner.invoke(app, ["check"])
    assert "✔ preset_conocido" in result.output, result.output


def test_declared_adapters_warns_before_agent_add_runs(cwd_project: Path) -> None:
    _declare(cwd_project, '[adapters]\nenabled = ["claude"]\n')
    result = runner.invoke(app, ["check"])
    assert "! adaptadores_declarados" in result.output, result.output
    assert "agent add claude" in result.output


def test_declared_adapters_is_ok_after_agent_add(cwd_project: Path) -> None:
    _declare(cwd_project, '[adapters]\nenabled = ["claude"]\n')
    runner.invoke(app, ["agent", "add", "claude"])
    result = runner.invoke(app, ["check"])
    assert "✔ adaptadores_declarados" in result.output, result.output


def test_declared_adapters_warns_on_a_name_without_adapter(cwd_project: Path) -> None:
    _declare(cwd_project, '[adapters]\nenabled = ["hermes"]\n')
    result = runner.invoke(app, ["check"])
    assert "! adaptadores_declarados" in result.output, result.output
    assert "hermes" in result.output


def test_declared_adapters_stays_quiet_with_a_partial_set(cwd_project: Path) -> None:
    # Se mide contra el conjunto entero y no archivo por archivo (D41): quien
    # escribió uno a mano ya ejecutó la parte, y un archivo borrado a conciencia
    # no es un pendiente.
    _declare(cwd_project, '[adapters]\nenabled = ["claude"]\n')
    runner.invoke(app, ["agent", "add", "claude"])
    (cwd_project / ".claude" / "agents" / "truthsayer.md").unlink()
    result = runner.invoke(app, ["check"])
    assert "✔ adaptadores_declarados" in result.output, result.output


def test_declared_adapters_is_ok_without_declarations(cwd_project: Path) -> None:
    result = runner.invoke(app, ["check"])
    assert "✔ adaptadores_declarados" in result.output, result.output


def test_declared_adapters_warns_on_a_malformed_list(cwd_project: Path) -> None:
    _declare(cwd_project, '[adapters]\nenabled = "claude"\n')
    result = runner.invoke(app, ["check"])
    assert "! adaptadores_declarados" in result.output, result.output


def test_both_checks_stay_ok_on_a_fresh_project(cwd_project: Path) -> None:
    # La batería entera depende de esto: los dos checks nuevos no pueden avisar
    # en un proyecto scaffoldeado que no pidió preset.
    result = runner.invoke(app, ["check"])
    assert "Estado: sano." in result.output, result.output


def _write_doc(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _audit_file(root: Path, name: str, body: str) -> Path:
    return _write_doc(root, f"docs/06_audits/{name}", f"# {name}\n\n{body}\n")


_VERDICT_TABLE = (
    "| HU | Veredicto | Evidencia |\n"
    "| --- | --- | --- |\n"
    "| HU-01 | cumple | ev |\n"
)
_EMPTY_TABLE = (
    "| HU | Veredicto | Evidencia |\n"
    "| --- | --- | --- |\n"
    "| HU-01 | — | — |\n"
)


def test_enlaces_internos_ok_en_proyecto_limpio_sin_inbox(
    cwd_project: Path,
) -> None:
    # Un clon limpio trae a lo sumo `inbox/.gitignore`, nunca `inbox/_done/`;
    # incluso sin la carpeta `inbox/` el check no inventa hallazgos.
    shutil.rmtree(cwd_project / "inbox", ignore_errors=True)
    result = check_internal_links(cwd_project)
    assert result.status == "ok"
    assert result.detail == "OK"

    cli = runner.invoke(app, ["check"])
    assert cli.exit_code == 0, cli.output
    assert "✔ enlaces_internos: OK" in cli.output
    assert "Estado: sano." in cli.output


def test_enlaces_internos_staging_existe_o_no_es_staging_y_carpeta_no(
    cwd_project: Path,
) -> None:
    done = cwd_project / "inbox" / "_done"
    done.mkdir(parents=True, exist_ok=True)
    (done / "existente.md").write_text("# Ya archivado\n", encoding="utf-8")
    _write_doc(
        cwd_project,
        "docs/03_process/nota.md",
        "# Nota\n\n"
        "- Ausente: `inbox/_done/ausente.md` y link [a](../../inbox/local.md).\n"
        "- Presente en este working tree: `inbox/_done/existente.md`.\n"
        "- Carpeta sin archivo: [b](../../inbox/) y `inbox`.\n",
    )
    # Incluso si `inbox/` no existe en este clon, la carpeta no se marca.
    shutil.rmtree(cwd_project / "inbox")
    result = check_internal_links(cwd_project)
    assert result.status == "warn"
    assert "(ruta muerta)" not in result.detail
    assert "(cita ambigua)" not in result.detail
    for expected in (
        "inbox/_done/ausente.md (cita a staging no versionado)",
        "inbox/local.md (cita a staging no versionado)",
        "inbox/_done/existente.md (cita a staging no versionado)",
    ):
        assert expected in result.detail
    assert "3 referencia(s)" in result.detail
    assert "corregí la ruta" in result.detail or "derivá su" in result.detail


def test_enlaces_internos_exime_todos_los_sellados_no_solo_el_ultimo(
    cwd_project: Path,
) -> None:
    viejo = _audit_file(
        cwd_project,
        "audit_2026-09-29.md",
        _VERDICT_TABLE + "\nMuerta `docs/muerta_sellado_1.md`.\n",
    )
    ultimo = _audit_file(
        cwd_project,
        "audit_2026-10-02.md",
        _VERDICT_TABLE
        + "\nMuerta `docs/muerta_sellado_2.md` y "
        "`inbox/_done/staging_sellado.md` y [l](muerta_link_sellado.md).\n",
    )
    _audit_file(
        cwd_project,
        "audit_2026-10-05.md",
        _EMPTY_TABLE + "\nMuerta `docs/muerta_andamio.md`.\n",
    )
    _audit_file(
        cwd_project,
        "audit_2026-10-06.md",
        "Reporte en prosa sin worklist: `docs/muerta_prosa.md`.\n",
    )

    assert audit.is_sealed(viejo) and audit.is_sealed(ultimo)
    sealed = audit.sealed_audit(cwd_project)
    assert sealed is not None and sealed.name == "audit_2026-10-02.md"

    result = check_internal_links(cwd_project)
    assert result.status == "warn"
    for absent in (
        "muerta_sellado_1",
        "muerta_sellado_2",
        "staging_sellado",
        "muerta_link_sellado",
    ):
        assert absent not in result.detail
    assert "2 referencia(s)" in result.detail
    assert "docs/06_audits/audit_2026-10-05.md" in result.detail
    assert "muerta_andamio.md (ruta muerta)" in result.detail
    assert "docs/06_audits/audit_2026-10-06.md" in result.detail
    assert "muerta_prosa.md (ruta muerta)" in result.detail


def test_enlaces_internos_exime_prompt_legacy_y_ruta_planificada_exacta(
    cwd_project: Path,
) -> None:
    _audit_file(
        cwd_project,
        "audit_2026-10-02.prompt.md",
        "Prompt de pasada: `docs/muerta_prompt.md`.\n",
    )
    # Excluido por nombre (pre-worklist), sin ampliar `is_sealed`.
    legacy = _audit_file(
        cwd_project,
        "audit_2026-09-27.md",
        "Formato viejo sin worklist: `docs/muerta_legacy.md`.\n",
    )
    assert not audit.is_sealed(legacy)
    _write_doc(
        cwd_project,
        "docs/03_process/nota.md",
        "# Nota\n\n"
        "D48: `docs/06_audits/audit_in_progress.md` y "
        "[p](../06_audits/audit_in_progress.md).\n"
        "Control fuera de lista: `docs/06_audits/audit_in_progress_extra.md`.\n",
    )
    result = check_internal_links(cwd_project)
    assert result.status == "warn"
    assert "muerta_prompt" not in result.detail
    assert "muerta_legacy" not in result.detail
    assert "audit_in_progress.md" not in result.detail
    assert "1 referencia(s)" in result.detail
    assert "audit_in_progress_extra.md (ruta muerta)" in result.detail


def test_enlaces_internos_logbooks_excluyen_dead_y_ambiguous_informan_staging(
    cwd_project: Path,
) -> None:
    # `dup.md` existe bajo dos entradas de CITATION_ROOTS ("" y "docs/").
    _write_doc(cwd_project, "dup.md", "# Raíz\n")
    _write_doc(cwd_project, "docs/dup.md", "# Docs\n")
    _write_doc(
        cwd_project,
        "docs/logbooks/logbook_test_01.md",
        "# Logbook\n\n"
        "- Histórica muerta: `docs/no_existe_logbook.md`.\n"
        "- Ambigua: `dup.md`.\n"
        "- Link roto: [r](no_existe_link_logbook.md).\n"
        "- Staging: `inbox/_done/logbook_staging.md`.\n",
    )
    result = check_internal_links(cwd_project)
    assert result.status == "warn"
    assert "no_existe_logbook" not in result.detail
    assert "dup.md" not in result.detail
    assert "no_existe_link_logbook" not in result.detail
    assert "1 referencia(s)" in result.detail
    assert (
        "inbox/_done/logbook_staging.md (cita a staging no versionado)"
        in result.detail
    )


def test_enlaces_internos_links_relativos_anclas_titulos_sin_roots(
    cwd_project: Path,
) -> None:
    _write_doc(cwd_project, "docs/02_technical/alvo.md", "# Alvo\n")
    _write_doc(cwd_project, "docs/guia.md", "# Guía\n")
    _write_doc(cwd_project, "docs/03_process/archivo.txt", "texto\n")
    _write_doc(
        cwd_project,
        "docs/03_process/nota.md",
        "# Nota\n\n"
        "- [ok](../02_technical/alvo.md)\n"
        "- [ancla](../02_technical/alvo.md#alguna-seccion)\n"
        '- [titulo](../02_technical/alvo.md "Título con espacios")\n'
        "- [titulo simple](../02_technical/alvo.md 'Otro título')\n"
        "- [no-md](archivo.txt) y [cfg](../../logsayer.toml)\n"
        "- Backtick `guia.md` resuelve por CITATION_ROOTS.\n"
        "- [link_rel](guia.md) no usa CITATION_ROOTS.\n"
        "- [escapa](../../../fuera_de_root.md) sube fuera de la raíz.\n",
    )
    result = check_internal_links(cwd_project)
    assert result.status == "warn"
    assert result.detail.count("(ruta muerta)") == 2
    assert "-> guia.md (ruta muerta)" in result.detail
    assert "-> ../../../fuera_de_root.md (ruta muerta)" in result.detail
    assert "alvo.md" not in result.detail
    assert "archivo.txt" not in result.detail
    assert "logsayer.toml" not in result.detail


def test_enlaces_internos_externas_fenced_y_numero_de_linea_exacto(
    cwd_project: Path,
) -> None:
    lines = [
        "# Prueba de fences, externas e imágenes",
        "",
        "[web](https://example.com/doc.md) [http](http://example.com/doc.md)",
        "[m](mailto:a@b.md) [f](ftp://host/doc.md) [c](//cdn.example.com/doc.md)",
        "[ancla](#seccion-interna)",
        "```markdown",
        "Cita `docs/muerta_en_fence.md` y [link](muerta_en_fence.md)",
        "```",
        "~~~",
        "Cita `docs/muerta_en_tilde.md` y [t](muerta_en_tilde.md)",
        "~~~",
        "Imagen rota: ![alt](../02_technical/no_existe.png)",
        "Cierre: `docs/muerta_real.md`.",
    ]
    _write_doc(cwd_project, "docs/03_process/nota.md", "\n".join(lines) + "\n")
    result = check_internal_links(cwd_project)
    assert result.status == "warn"
    assert result.detail.count("ruta muerta") == 2
    for absent in (
        "muerta_en_fence",
        "muerta_en_tilde",
        "example.com",
        "mailto",
        "ftp",
        "cdn",
        "#seccion-interna",
    ):
        assert absent not in result.detail
    img_line = lines.index("Imagen rota: ![alt](../02_technical/no_existe.png)") + 1
    real_line = lines.index("Cierre: `docs/muerta_real.md`.") + 1
    assert (
        f"docs/03_process/nota.md:{img_line} -> "
        "../02_technical/no_existe.png (ruta muerta)"
    ) in result.detail
    assert (
        f"docs/03_process/nota.md:{real_line} -> "
        "docs/muerta_real.md (ruta muerta)"
    ) in result.detail


def test_enlaces_internos_cierre_fence_exige_largo_y_caracter_de_apertura(
    cwd_project: Path,
) -> None:
    # Caso típico: un fence de 4 backticks que documenta cómo escribir un
    # fence de 3 backticks. El ``` interno NO cierra el bloque exterior, ni
    # ```con_info, ni ~~~; el cierre válido admite largo >= apertura (5 >= 4).
    lines = [
        "# Cierre de fences por largo y carácter",
        "````markdown",
        "```python",
        "Cita `docs/muerta_en_fence_anidado.md`",
        "```",
        "Todavía adentro: `docs/muerta_tras_cierre_3.md` y [l](muerta_tras_3.md).",
        "```con_info",
        "Más adentro: `docs/muerta_tras_info.md`.",
        "~~~",
        "Tildes no cierran backticks: `docs/muerta_tilde_en_bt.md`.",
        "`````",
        "Después del cierre de 5: `docs/muerta_fuera_1.md`.",
        "~~~~markdown",
        "~~~",
        "Tres tildes no cierran cuatro: `docs/muerta_tilde_anidada.md`.",
        "~~~~",
        "Cierre: `docs/muerta_fuera_2.md`.",
    ]
    _write_doc(cwd_project, "docs/03_process/nota.md", "\n".join(lines) + "\n")
    result = check_internal_links(cwd_project)
    assert result.status == "warn"
    assert result.detail.count("(ruta muerta)") == 2
    for absent in (
        "muerta_en_fence_anidado",
        "muerta_tras_cierre_3",
        "muerta_tras_3",
        "muerta_tras_info",
        "muerta_tilde_en_bt",
        "muerta_tilde_anidada",
    ):
        assert absent not in result.detail
    for present in (
        "Después del cierre de 5: `docs/muerta_fuera_1.md`.",
        "Cierre: `docs/muerta_fuera_2.md`.",
    ):
        line_no = lines.index(present) + 1
        target = present.split("`")[1]
        assert (
            f"docs/03_process/nota.md:{line_no} -> {target} (ruta muerta)"
            in result.detail
        )


def test_enlaces_internos_placeholders_globs_y_nn_xx_delimitados(
    cwd_project: Path,
) -> None:
    _write_doc(
        cwd_project,
        "docs/03_process/nota.md",
        "# Nota\n\n"
        "- Glob: `src/logsayer/templates/adapters/*/mentat.md.j2`\n"
        "- Angulares: [c](docs/<capa>/archivo.md) y `{fase}/logbook.md`\n"
        "- Llaves: [l]({ruta}/archivo.md)\n"
        "- Delimitados: `HU-XX/README.md`, `docs/logbooks/logbook_NN.md`, "
        "[hu](../04_user_stories/HU-XX/README.md)\n"
        "- Sintaxis ejemplo: [dots](...)\n"
        "- Subcadena real: `XXI_plan.md` y [nn](plan_NN2.md)\n",
    )
    result = check_internal_links(cwd_project)
    assert result.status == "warn"
    assert result.detail.count("(ruta muerta)") == 2
    assert "-> XXI_plan.md (ruta muerta)" in result.detail
    assert "-> plan_NN2.md (ruta muerta)" in result.detail
    for ignored in (
        "mentat.md.j2",
        "<capa>",
        "{fase}",
        "{ruta}",
        "HU-XX",
        "logbook_NN.md",
    ):
        assert ignored not in result.detail


def test_enlaces_internos_cubre_project_state_suk_y_cli_warn_no_bloquea(
    cwd_project: Path,
) -> None:
    state = cwd_project / "docs" / "project_state.md"
    state.write_text(
        state.read_text(encoding="utf-8")
        + "\nPuntero roto: `docs/no_existe_en_state.md`.\n",
        encoding="utf-8",
    )
    direct = check_internal_links(cwd_project)
    assert direct.status == "warn"
    assert "docs/project_state.md:" in direct.detail
    assert "docs/no_existe_en_state.md (ruta muerta)" in direct.detail

    results = run_suk(cwd_project)
    matching = [r for r in results if r.name == "enlaces_internos"]
    assert len(matching) == 1
    assert matching[0].status == "warn"

    cli = runner.invoke(app, ["check"])
    assert cli.exit_code == 0, cli.output
    assert "! enlaces_internos:" in cli.output
    assert "docs/no_existe_en_state.md (ruta muerta)" in cli.output