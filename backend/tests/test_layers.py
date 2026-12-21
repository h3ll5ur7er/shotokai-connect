"""The rules of the structure, checked on the imports (docs/Architecture/Services.md)."""

import ast
from collections.abc import Iterator
from pathlib import Path

import pytest

PACKAGE = "shotokai_connect"
SOURCE = Path(__file__).resolve().parents[1] / "src" / PACKAGE

# What each layer may import from this package. Modules at the top of the package
# (app, wiring, cli, demo, schema, settings, migrations) compose the layers and are free.
ALLOWED: dict[str, set[str]] = {
    "domain": {"domain"},
    "engines": {"domain", "engines"},
    "access": {"domain", "access", "schema"},
    "utilities": {"domain", "utilities", "schema"},
    "managers": {"domain", "engines", "access.ports", "utilities"},
    "api": {"domain", "managers", "utilities", "api", "wiring", "settings"},
}


def internal_imports(module: Path) -> Iterator[str]:
    """The modules of this package that a file imports, without the package name."""
    for node in ast.walk(ast.parse(module.read_text(encoding="utf-8"))):
        names: list[str] = []
        if isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module, *(f"{node.module}.{alias.name}" for alias in node.names)]
        elif isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        for name in names:
            if name == PACKAGE or name.startswith(PACKAGE + "."):
                yield name.removeprefix(PACKAGE).removeprefix(".")


def layered_modules() -> list[Path]:
    return sorted(path for layer in ALLOWED for path in (SOURCE / layer).rglob("*.py"))


def is_allowed(imported: str, allowed: set[str]) -> bool:
    return any(
        imported == prefix or imported.startswith(prefix + ".") or prefix.startswith(imported)
        for prefix in allowed
    )


@pytest.mark.parametrize("module", layered_modules(), ids=lambda p: str(p.relative_to(SOURCE)))
def test_a_module_imports_only_what_its_layer_may(module: Path) -> None:
    layer = module.relative_to(SOURCE).parts[0]

    forbidden = sorted(
        imported
        for imported in internal_imports(module)
        if imported and not is_allowed(imported, ALLOWED[layer])
    )

    assert forbidden == [], f"{layer} must not import {forbidden}"


@pytest.mark.parametrize(
    "manager", sorted((SOURCE / "managers").glob("[!_]*.py")), ids=lambda p: p.stem
)
def test_managers_do_not_import_each_other(manager: Path) -> None:
    others = [
        imported
        for imported in internal_imports(manager)
        if imported.startswith("managers.") and imported.split(".")[1] != manager.stem
    ]

    assert others == []


# Standard library modules that compute and neither store nor send.
PURE = {"collections", "dataclasses", "datetime", "itertools", "math", "re", "unicodedata", "zlib"}


@pytest.mark.parametrize(
    "engine", sorted((SOURCE / "engines").glob("[!_]*.py")), ids=lambda p: p.stem
)
def test_engines_are_pure_they_import_nothing_that_stores_or_sends(engine: Path) -> None:
    imported: set[str] = set()
    for node in ast.walk(ast.parse(engine.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
        elif isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)

    assert imported <= PURE | {PACKAGE}
