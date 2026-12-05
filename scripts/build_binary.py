#!/usr/bin/env python3
"""Script multiplataforma para compilar y verificar el binario standalone con PyInstaller."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_FILES_REL = Path("sdd_scaffolder") / "template_files"


def build_pyinstaller_command(
    binary_name: str,
    python_executable: str = sys.executable,
    path_sep: str = os.pathsep,
) -> list[str]:
    """Construye el comando de PyInstaller con separador `--add-data` nativo del SO."""
    src_data = str(TEMPLATE_FILES_REL)
    dst_data = "sdd_scaffolder/template_files"
    add_data_arg = f"{src_data}{path_sep}{dst_data}"

    return [
        python_executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--name",
        binary_name,
        "--add-data",
        add_data_arg,
        "create_sdd.py",
    ]


def expected_binary_path(binary_name: str, dist_dir: Path | None = None) -> Path:
    """Calcula la ruta esperada del binario resultante según el sistema operativo."""
    base_dist = dist_dir if dist_dir is not None else REPO_ROOT / "dist"
    suffix = ".exe" if os.name == "nt" and not binary_name.lower().endswith(".exe") else ""
    return base_dist / f"{binary_name}{suffix}"


def verify_binary(binary_path: Path) -> None:
    """Ejecuta un smoke test real (init multi-IDE + add-spec) contra el binario compilado."""
    if not binary_path.is_file():
        raise FileNotFoundError(f"No se encontró el binario compilado: {binary_path}")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        project_dir = tmp_dir / "smoke-sdd"

        subprocess.run([str(binary_path), "--version"], check=True)

        subprocess.run(
            [
                str(binary_path),
                "smoke-sdd",
                "--output",
                str(tmp_dir),
                "--ide",
                "opencode,antigravity,grok",
                "--mcp",
                "filesystem,context7",
                "--preset",
                "python",
            ],
            check=True,
        )

        expected_files = (
            project_dir / "opencode.json",
            project_dir / "GEMINI.md",
            project_dir / "GROK.md",
            project_dir / ".opencode" / "commands" / "spec.md",
            project_dir / ".agents" / "skills" / "sdd-workflow" / "SKILL.md",
            project_dir / "specs" / "001" / "spec.md",
        )
        for path in expected_files:
            if not path.is_file():
                raise RuntimeError(f"Smoke test fallido: falta {path}")

        subprocess.run(
            [
                str(binary_path),
                "add-spec",
                str(project_dir),
                "--title",
                "Verificacion CI",
            ],
            check=True,
        )

        if not (project_dir / "specs" / "002" / "spec.md").is_file():
            raise RuntimeError("Smoke test fallido: add-spec no creó specs/002/spec.md")

        subprocess.run(
            [str(binary_path), "add-ide", str(project_dir), "--ide", "cursor"],
            check=True,
        )
        subprocess.run(
            [str(binary_path), "add-mcp", str(project_dir), "--mcp", "github"],
            check=True,
        )
        if not (project_dir / ".cursor" / "mcp.json").is_file():
            raise RuntimeError("Smoke test fallido: add-ide/add-mcp no generó .cursor/mcp.json")

        subprocess.run(
            [str(binary_path), "doctor", str(project_dir)],
            check=True,
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compila el binario standalone de sdd-init y ejecuta su smoke test."
    )
    parser.add_argument(
        "--name",
        default="sdd-init",
        help="Nombre base del binario de salida (sin extensión .exe).",
    )
    parser.add_argument(
        "--skip-smoke",
        action="store_true",
        help="Omite la verificación posterior del binario compilado.",
    )
    args = parser.parse_args(argv)

    cmd = build_pyinstaller_command(args.name)
    print(f"Ejecutando: {' '.join(cmd)}")
    subprocess.run(cmd, cwd=REPO_ROOT, check=True)

    binary_path = expected_binary_path(args.name)
    if not args.skip_smoke:
        print(f"Verificando binario: {binary_path}")
        verify_binary(binary_path)
        print("Smoke test superado correctamente.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
