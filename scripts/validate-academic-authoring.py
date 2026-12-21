#!/usr/bin/env python3
"""Validate that academic authoring lessons map to the official ASCENSO manifest.

This is a repository-level integrity check. The Django management command
performs the deeper authoring schema and quality-field validation.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "apps" / "roadmaps" / "data"
MANIFEST = DATA / "ascenso_3_1.json"


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc


def main() -> int:
    manifest = load_json(MANIFEST)
    expected: set[tuple[int, str, str]] = set()
    for stage in manifest.get("etapas", []):
        for module in stage.get("modulos", []):
            for title in module.get("lecciones", []):
                key = (int(stage["numero"]), str(module["numero"]), str(title).strip())
                if key in expected:
                    raise ValueError(f"Lección duplicada en el manifiesto: {key}")
                expected.add(key)

    files = sorted(DATA.glob("contenido_academico_*.json"))
    if not files:
        raise ValueError("No se encontraron archivos de authoring académico.")

    seen: dict[tuple[int, str, str], str] = {}
    total = 0
    for path in files:
        payload = load_json(path)
        if payload.get("schema_version") != 1 or not isinstance(payload.get("lecciones"), list):
            raise ValueError(f"{path.name}: contrato de lote no reconocido.")
        if not payload["lecciones"]:
            raise ValueError(f"{path.name}: lote vacío.")
        for item in payload["lecciones"]:
            key = (
                int(item["etapa"]),
                str(item["modulo"]).strip(),
                str(item["leccion"]).strip(),
            )
            if key not in expected:
                raise ValueError(
                    f"{path.name}: lección no existente en ASCENSO 3.1: {key}"
                )
            if key in seen:
                raise ValueError(
                    f"Lección duplicada entre {seen[key]} y {path.name}: {key}"
                )
            seen[key] = path.name
            total += 1

    print(
        f"Authoring ASCENSO válido: {len(files)} archivos, {total} lecciones; "
        "todas existen en el manifiesto y no hay duplicados."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
