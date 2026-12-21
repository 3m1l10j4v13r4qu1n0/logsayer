"""Tests del medidor: contrato de parsing y reproducibilidad del reporte.

No importan `logsayer`: el benchmark se prueba como herramienta externa.
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

import bench

FAKE_CLI = textwrap.dedent(
    '''
    import sys

    args = sys.argv[1:]
    if args[:2] == ["memory", "search"]:
        print("1 de 1 documentos · 'memoria'")
        print("  1. 02_technical/memory.md · nivel 1 · memoria")
    elif args == ["check"]:
        print("✔ ejemplo: OK")
    elif args[:2] == ["process", "check"]:
        print("! indice_al_dia: viejo")
    '''
)


def _repo(tmp_path: Path) -> tuple[Path, Path, Path]:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text('[project]\nversion = "9.9.9"\n')
    package = repo / "src" / "logsayer"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text('__version__ = "9.9.9"\n')
    (repo / "AGENTS.md").write_text("# AGENTS\n")
    docs = repo / "docs"
    docs.mkdir()
    (docs / "project_state.md").write_text("# Estado\n")
    (docs / "00_memory_index.md").write_text("# Índice\n")
    technical = docs / "02_technical"
    technical.mkdir()
    (technical / "memory.md").write_text("# Memoria\n")
    cases = repo / "benchmarks" / "cases"
    cases.mkdir(parents=True)
    (cases / "01.json").write_text(
        json.dumps(
            {
                "id": "memoria",
                "question": "¿Dónde está el diseño?",
                "query": "memoria",
                "limit": 5,
                "gold": ["02_technical/memory.md"],
                "gold_reviewed_by": "persona",
                "gold_reviewed_at": "2026-12-18",
            }
        )
    )
    cli = repo / "fake_cli.py"
    cli.write_text(FAKE_CLI)
    return repo, cases, cli


def test_estimate_tokens_is_declared_ceiling() -> None:
    assert bench.estimate_tokens(0) == 0
    assert bench.estimate_tokens(1) == 1
    assert bench.estimate_tokens(4) == 1
    assert bench.estimate_tokens(5) == 2


def test_parse_checks_distinguishes_states() -> None:
    parsed = bench.parse_checks("✔ uno: OK\n! dos: pendiente\n✘ tres: roto\n")
    assert parsed["cantidades"] == {"ok": 1, "warn": 1, "fail": 1}
    assert parsed["accionables"] == 2
    assert parsed["no_accionables"] == 1
    assert parsed["chequeos"][1]["nombre"] == "dos"


def test_parse_hits_reads_only_numbered_rows() -> None:
    stdout = "1 de 2 documentos · 'x'\n  1. docs/a.md · nivel 1 · a\n\nSin más\n"
    assert bench.parse_hits(stdout) == ["docs/a.md"]


def test_report_is_reproducible(tmp_path: Path) -> None:
    repo, cases, cli_path = _repo(tmp_path)
    cli = [sys.executable, str(cli_path)]
    first = bench.build_report(repo, repo, cli, cases, "2026-12-18")
    second = bench.build_report(repo, repo, cli, cases, "2026-12-18")
    assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)
    assert first["resumen"]["recall_medio"] == 1.0
    assert first["metadata"]["estado_gold"] == "revisado"
    assert first["metadata"]["indice_al_dia"] == "warn"
    result = first["casos"][0]["resultados"]
    assert result["n_solicitados"] == 5
    assert result["primera_posicion_correcta"] == 1
