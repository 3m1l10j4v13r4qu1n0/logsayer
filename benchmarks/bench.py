"""Benchmark externo de logsayer: mide el CLI, nunca importa el framework.

Uso: python benchmarks/bench.py [--project RAIZ] [--cli RUTA] [--date YYYY-MM-DD]

El contrato del método está en benchmarks/README.md. Este archivo es una
herramienta de medición, no parte de `src/logsayer`: no importa módulos del
paquete, invoca el CLI por subprocess y lee archivos del proyecto bajo prueba.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import tomllib
from datetime import date
from pathlib import Path
from typing import Any

SCHEMA = "logsayer-benchmark/1"
METODO = "benchmarks/README.md#metodo-v2"
BASE_FILES = ("AGENTS.md", "docs/project_state.md")
INDEX_FILE = "docs/00_memory_index.md"
DOCS_DIR = "docs"

CHECK_MARKS = {"✔": "ok", "!": "warn", "✘": "fail"}
CHECK_LINE = re.compile(r"^([✔!✘])\s+([^:]+):\s*(.*)$")
HIT_LINE = re.compile(r"^\s*\d+\.\s+(.+?)\s+·")
VERSION_LINE = re.compile(r'^__version__\s*=\s*"([^"]+)"', re.MULTILINE)


def run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Subprocess determinista: sin shell, sin entorno especial, sin mutar."""
    return subprocess.run(
        args, cwd=cwd, capture_output=True, text=True, check=False
    )


def resolve_cli(cli: str | None, repo: Path) -> list[str]:
    if cli:
        return [str(Path(cli).expanduser().resolve())]
    found = shutil.which("logsayer")
    if found:
        return [found]
    local = repo / ".venv" / "bin" / "logsayer"
    if local.is_file():
        return [str(local)]
    raise SystemExit("No encuentro `logsayer`: pasá --cli con la ruta al ejecutable.")


def git_commit(root: Path) -> str | None:
    result = run(["git", "-C", str(root), "rev-parse", "HEAD"], root)
    return result.stdout.strip() if result.returncode == 0 else None


def read_versions(repo: Path) -> dict[str, Any]:
    pyproject = tomllib_load(repo / "pyproject.toml")
    declared = pyproject.get("project", {}).get("version")
    init = repo / "src" / "logsayer" / "__init__.py"
    match = VERSION_LINE.search(init.read_text(encoding="utf-8"))
    in_code = match.group(1) if match else None
    return {
        "pyproject": declared,
        "__version__": in_code,
        "sincronizadas": declared is not None and declared == in_code,
    }


def tomllib_load(path: Path) -> dict[str, Any]:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def estimate_tokens(chars: int) -> int:
    """Estimación declarada: ceil(caracteres/4). No es un tokenizer real."""
    return math.ceil(chars / 4) if chars else 0


def file_metric(project: Path, relative: str) -> dict[str, Any]:
    path = project / relative
    if not path.is_file():
        return {
            "archivo": relative,
            "existe": False,
            "caracteres": 0,
            "lineas": 0,
            "tokens_estimados": 0,
        }
    text = path.read_text(encoding="utf-8")
    return {
        "archivo": relative,
        "existe": True,
        "caracteres": len(text),
        "lineas": len(text.splitlines()),
        "tokens_estimados": estimate_tokens(len(text)),
    }


def context_variants(project: Path) -> dict[str, Any]:
    base = [file_metric(project, name) for name in BASE_FILES]
    index = file_metric(project, INDEX_FILE)
    variants = {
        "base": base,
        "base+index": [*base, index],
    }
    return {
        name: {
            "archivos": files,
            "tokens_estimados": sum(item["tokens_estimados"] for item in files),
        }
        for name, files in variants.items()
    }


def cli_call(cli: list[str], cwd: Path, *args: str) -> dict[str, Any]:
    result = run([*cli, *args], cwd)
    return {
        "args": list(args),
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def parse_checks(stdout: str) -> dict[str, Any]:
    items = []
    for line in stdout.splitlines():
        match = CHECK_LINE.match(line)
        if match is None:
            continue
        items.append(
            {
                "nombre": match.group(2).strip(),
                "estado": CHECK_MARKS[match.group(1)],
                "detalle": match.group(3).strip(),
            }
        )
    counts = {
        status: sum(1 for item in items if item["estado"] == status)
        for status in ("ok", "warn", "fail")
    }
    return {
        "chequeos": items,
        "cantidades": counts,
        # Heurística declarada: warn/fail traen una acción; ok no.
        "accionables": counts["warn"] + counts["fail"],
        "no_accionables": counts["ok"],
    }


def parse_hits(stdout: str) -> list[str]:
    paths = []
    for line in stdout.splitlines():
        match = HIT_LINE.match(line)
        if match is not None:
            paths.append(match.group(1).strip())
    return paths


def load_cases(cases_dir: Path) -> list[dict[str, Any]]:
    files = sorted(cases_dir.glob("*.json"))
    if not files:
        raise SystemExit(f"No hay casos en {cases_dir}.")
    cases = []
    seen = set()
    for path in files:
        case = json.loads(path.read_text(encoding="utf-8"))
        for key in ("id", "question", "query", "gold"):
            if key not in case:
                raise SystemExit(f"{path.name}: falta la clave {key!r}.")
        if case["id"] in seen:
            raise SystemExit(f"id repetido: {case['id']!r}.")
        seen.add(case["id"])
        if not isinstance(case["gold"], list) or not case["gold"]:
            raise SystemExit(f"{path.name}: `gold` debe ser una lista no vacía.")
        case["limite"] = int(case.get("limit", 5))
        case["archivo"] = path.name
        cases.append(case)
    return cases


def case_result(case: dict[str, Any], cli: list[str], project: Path) -> dict[str, Any]:
    search = cli_call(
        cli,
        project,
        "memory",
        "search",
        case["query"],
        "--limit",
        str(case["limite"]),
    )
    hits = parse_hits(search["stdout"])
    gold = list(case["gold"])
    matched = [path for path in hits if path in gold]
    docs = project / DOCS_DIR
    retrieved = [docs / path for path in hits if (docs / path).is_file()]
    retrieved_tokens = sum(
        estimate_tokens(len(path.read_text(encoding="utf-8"))) for path in retrieved
    )
    precision = round(len(matched) / len(hits), 3) if hits else 0.0
    recall = round(len(matched) / len(gold), 3) if gold else 0.0
    first_correct = next(
        (position for position, path in enumerate(hits, 1) if path in gold), None
    )
    return {
        "id": case["id"],
        "archivo": case["archivo"],
        "question": case["question"],
        "query": case["query"],
        "limit": case["limite"],
        "gold": gold,
        "gold_revisado": bool(case.get("gold_reviewed_at")),
        "revision": {
            "por": case.get("gold_reviewed_by"),
            "fecha": case.get("gold_reviewed_at"),
        },
        "busqueda": search,
        "resultados": {
            "n_solicitados": case["limite"],
            "n_devueltos": len(hits),
            "hits": hits,
            "gold_recuperados": matched,
            "primera_posicion_correcta": first_correct,
            "falsos_positivos": len(hits) - len(matched),
            "precision": precision,
            "recall": recall,
            "tokens_recuperados": retrieved_tokens,
        },
    }


def update_metric(project: Path) -> dict[str, Any]:
    """Cambio del último commit en contexto canónico: líneas y tokens estimados."""
    result = run(
        [
            "git",
            "-C",
            str(project),
            "diff",
            "--unified=0",
            "HEAD~1",
            "HEAD",
            "--",
            "AGENTS.md",
            "docs",
        ],
        project,
    )
    if result.returncode != 0:
        return {"disponible": False, "motivo": "sin historial para comparar HEAD~1"}
    changed = [
        line
        for line in result.stdout.splitlines()
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))
    ]
    chars = sum(len(line[1:]) for line in changed)
    return {
        "disponible": True,
        "comparacion": "HEAD~1..HEAD",
        "lineas_cambiadas": len(changed),
        "caracteres_cambiados": chars,
        "tokens_estimados": estimate_tokens(chars),
    }


def build_report(
    repo: Path, project: Path, cli: list[str], cases_dir: Path, run_date: str
) -> dict[str, Any]:
    versions = read_versions(repo)
    version = versions["pyproject"] or "desconocida"
    commit = git_commit(repo)
    cases = [case_result(case, cli, project) for case in load_cases(cases_dir)]
    for case in cases:
        for gold in case["gold"]:
            if not (project / DOCS_DIR / gold).is_file():
                raise SystemExit(f"{case['id']}: el gold {gold!r} no existe en docs/.")
    checks = cli_call(cli, project, "check")
    process = cli_call(cli, project, "process", "check")
    process_parsed = parse_checks(process["stdout"])
    index_status = next(
        (
            item["estado"]
            for item in process_parsed["chequeos"]
            if item["nombre"] == "indice_al_dia"
        ),
        None,
    )
    recalls = [case["resultados"]["recall"] for case in cases]
    return {
        "schema": SCHEMA,
        "metodo": METODO,
        "fecha": run_date,
        "metadata": {
            "version_logsayer": version,
            "version_declarada": versions,
            "commit_framework": commit,
            "commit_proyecto": git_commit(project),
            "cli": cli[0],
            "proyecto": str(project.resolve()),
            "contexto_base": list(BASE_FILES),
            "variante_indice": INDEX_FILE,
            "estimacion_tokens": "ceil(caracteres/4)",
            "indice_al_dia": index_status,
            "estado_gold": (
                "revisado"
                if all(case["gold_revisado"] for case in cases)
                else "propuesto: pendiente de revisión humana"
            ),
        },
        "contexto": context_variants(project),
        "casos": cases,
        "resumen": {
            "casos": len(cases),
            "gold_revisados": sum(1 for case in cases if case["gold_revisado"]),
            "recall_medio": round(sum(recalls) / len(recalls), 3),
            "precision_media": round(
                sum(case["resultados"]["precision"] for case in cases) / len(cases), 3
            ),
            "tokens_base": sum(
                item["tokens_estimados"]
                for item in context_variants(project)["base"]["archivos"]
            ),
        },
        "ruido": {
            "check": {**checks, "parse": parse_checks(checks["stdout"])},
            "process_check": {**process, "parse": process_parsed},
        },
        "actualizacion": update_metric(project),
    }


def render_markdown(report: dict[str, Any]) -> str:
    meta = report["metadata"]
    ctx = report["contexto"]
    lines = [
        "# Baseline de benchmark — logsayer",
        "",
        f"- Fecha: {report['fecha']}",
        f"- Versión: {meta['version_logsayer']}",
        f"- Commit del framework: {meta['commit_framework']}",
        f"- Commit del proyecto: {meta['commit_proyecto']}",
        f"- Método: `{report['metodo']}`",
        f"- Tokens: {meta['estimacion_tokens']} (estimación, no tokenizer real)",
        f"- Índice al día: {meta['indice_al_dia']}",
        f"- Gold set: {meta['estado_gold']}",
        "",
        "## Contexto inicial",
        "",
        "| Variante | Tokens estimados |",
        "| --- | ---: |",
    ]
    for name, variant in ctx.items():
        lines.append(f"| {name} | {variant['tokens_estimados']} |")
    lines += [
        "",
        f"Archivos base: {', '.join(f'`{name}`' for name in meta['contexto_base'])}.",
        f"Variante con índice: `{meta['variante_indice']}`.",
        "",
        "## Casos de recuperación",
        "",
        "| ID | Query | N | 1.º correcto | Recall | Precision | Hits | Tokens |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for case in report["casos"]:
        result = case["resultados"]
        position = result["primera_posicion_correcta"]
        lines.append(
            f"| {case['id']} | `{case['query']}` | {result['n_solicitados']} | "
            f"{position if position is not None else '—'} | {result['recall']} | "
            f"{result['precision']} | {result['n_devueltos']} | "
            f"{result['tokens_recuperados']} |"
        )
    lines += [
        "",
        f"Promedios: recall {report['resumen']['recall_medio']}, "
        f"precision {report['resumen']['precision_media']}.",
        "",
        "La precision se divide por los resultados **devueltos**, no por N: con",
        "gold de un solo documento el techo es `1 / n_devueltos`, que solo vale",
        "`1/N` cuando el buscador devuelve N resultados; con menos resultados el",
        "techo sube (p. ej. `1/1 = 1.0`). Compare primero `recall` y",
        "`primera_posicion_correcta`: la precision no es comparable entre casos",
        "con distinto N, distinto `n_devueltos` o distinto tamaño del gold.",
        "",
        "## Ruido de chequeos",
        "",
        "| Comando | ok | warn | fail | Accionables |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for name in ("check", "process_check"):
        counts = report["ruido"][name]["parse"]["cantidades"]
        parsed = report["ruido"][name]["parse"]
        lines.append(
            f"| `logsayer {name.replace('_', ' ')}` | {counts['ok']} | "
            f"{counts['warn']} | {counts['fail']} | {parsed['accionables']} |"
        )
    update = report["actualizacion"]
    update_detail = (
        f"{update['lineas_cambiadas']} líneas, "
        f"{update['tokens_estimados']} tokens estimados"
        if update["disponible"]
        else update["motivo"]
    )
    lines += [
        "",
        "## Actualización del último commit",
        "",
        f"Contexto modificado en {update.get('comparacion', 'N/A')}: {update_detail}.",
        "",
        "## Límites",
        "",
        "- Los tokens son `ceil(caracteres/4)` sobre el contenido leído: comparables",
        "  entre corridas con el mismo método, no consumo real de un agente.",
        "- La precisión mide qué parte de lo devuelto estaba en el gold; el recall,",
        "  qué parte del gold apareció en los primeros N resultados.",
        "- `warn` y `fail` se cuentan como accionables por la acción que describe",
        "  su detalle; el benchmark no juzga si el aviso es correcto.",
        "- El benchmark no regenera el índice: si está viejo, mide el artefacto real.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    repo_default = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=repo_default)
    parser.add_argument("--project", type=Path, default=None)
    parser.add_argument("--cli", default=None)
    parser.add_argument("--cli-version", default=None)
    parser.add_argument("--cases-dir", type=Path, default=None)
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--name", default=None)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    repo = args.repo.resolve()
    project = (args.project or repo).resolve()
    cases_dir = (args.cases_dir or repo / "benchmarks" / "cases").resolve()
    out_dir = (args.out_dir or repo / "benchmarks" / "reports").resolve()
    cli = resolve_cli(args.cli, repo)
    report = build_report(repo, project, cli, cases_dir, args.date)
    cli_path = Path(cli[0])
    report["metadata"]["cli"] = (
        str(cli_path.relative_to(repo))
        if cli_path.is_relative_to(repo)
        else str(cli_path)
    )
    report["metadata"]["version_cli"] = args.cli_version

    version = report["metadata"]["version_logsayer"]
    commit = (report["metadata"]["commit_framework"] or "sin-commit")[:7]
    stem = args.name or f"baseline_{version}_{commit}"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{stem}.json"
    md_path = out_dir / f"{stem}.md"
    if (json_path.exists() or md_path.exists()) and not args.force:
        raise SystemExit(
            f"Ya existe el reporte {stem}. Usá --force para sobrescribirlo."
        )
    json_path.write_text(
        json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    md_path.write_text(render_markdown(report), encoding="utf-8")
    print(f"Reporte: {json_path}")
    print(f"Resumen: {md_path}")


if __name__ == "__main__":
    main()
