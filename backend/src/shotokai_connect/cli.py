"""Command line of the backend: `uv run sks <command>`."""

import argparse
import json
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from shotokai_connect.settings import Settings, get_settings


def export_openapi(output: Path | None) -> None:
    """Writes the OpenAPI description. Starts no server and needs no database."""
    from shotokai_connect.app import create_app

    document = json.dumps(create_app(Settings()).openapi(), indent=2, ensure_ascii=False) + "\n"
    if output is None:
        sys.stdout.write(document)
    else:
        output.write_text(document, encoding="utf-8")


def migrate() -> None:
    """Brings the database to the newest schema."""
    from shotokai_connect import migrations

    migrations.upgrade(get_settings().database_url)


def seed_demo(data_file: Path) -> None:
    """Fills an empty database with the fictitious demo data."""
    from shotokai_connect import demo
    from shotokai_connect.utilities.database import Database

    with Database(get_settings().database_url).unit_of_work() as db:
        seeded = demo.seed(db, demo.DemoData.load(data_file), date.today())
    print("Demo data stored." if seeded else "The database already holds people; nothing changed.")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="sks", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    openapi = commands.add_parser("export-openapi", help=export_openapi.__doc__)
    openapi.add_argument("--output", type=Path, help="file to write; standard output if left out")
    commands.add_parser("migrate", help=migrate.__doc__)
    seeding = commands.add_parser("seed-demo", help=seed_demo.__doc__)
    seeding.add_argument("data_file", type=Path, help="path to demo-data.json")

    arguments = parser.parse_args(argv)
    if arguments.command == "export-openapi":
        export_openapi(arguments.output)
    elif arguments.command == "migrate":
        migrate()
    else:
        seed_demo(arguments.data_file)
