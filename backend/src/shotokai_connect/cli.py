"""Command line of the backend: `uv run sks <command>`."""

import argparse
import json
import logging
import sys
import time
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
    from shotokai_connect.access.embedding import NoEmbedder
    from shotokai_connect.utilities.database import Database

    with Database(get_settings().database_url).unit_of_work() as db:
        data = demo.DemoData.load(data_file)
        # Without the language model: `sks embed-missing` lets it catch up afterwards.
        seeded = demo.seed(db, data, date.today(), NoEmbedder())
    print("Demo data stored." if seeded else "The database already holds people; nothing changed.")


def embed_missing(wait: int) -> None:
    """Lets the language model read the passages it has not seen yet.

    Waits up to `wait` seconds for the model, which takes a while on its first start.
    Without a model, or if it does not come up, the search goes on by spelling alone.
    """
    from shotokai_connect.access.search import SqlSearchAccess
    from shotokai_connect.utilities.database import Database
    from shotokai_connect.wiring import embedder_for

    settings = get_settings()
    if not settings.embedding_url:
        print("No language model configured (SKS_EMBEDDING_URL): the search compares spelling.")
        return
    embedder = embedder_for(settings)
    # While waiting, an unreachable model is expected and not worth a line every time.
    logging.getLogger("shotokai_connect.access.embedding").setLevel(logging.ERROR)
    deadline = time.monotonic() + wait
    while embedder.embed(["bereit"]) is None:
        if time.monotonic() >= deadline:
            print("The language model did not answer: the search compares spelling for now.")
            return
        time.sleep(5)

    database, total = Database(settings.database_url), 0
    while True:
        with database.unit_of_work() as db:
            done = SqlSearchAccess(db, embedder).embed_missing()
        if done == 0:
            break
        total += done
    print(f"The language model read {total} new passages.")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="sks", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    openapi = commands.add_parser("export-openapi", help=export_openapi.__doc__)
    openapi.add_argument("--output", type=Path, help="file to write; standard output if left out")
    commands.add_parser("migrate", help=migrate.__doc__)
    seeding = commands.add_parser("seed-demo", help=seed_demo.__doc__)
    seeding.add_argument("data_file", type=Path, help="path to demo-data.json")
    embedding = commands.add_parser("embed-missing", help="Let the language model catch up")
    embedding.add_argument("--wait", type=int, default=0, help="seconds to wait for the model")

    arguments = parser.parse_args(argv)
    if arguments.command == "export-openapi":
        export_openapi(arguments.output)
    elif arguments.command == "migrate":
        migrate()
    elif arguments.command == "seed-demo":
        seed_demo(arguments.data_file)
    else:
        embed_missing(arguments.wait)
