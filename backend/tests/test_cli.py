"""The command line: exporting the OpenAPI description without a server."""

import json
from pathlib import Path

import pytest

from shotokai_connect import cli

REPOSITORY = Path(__file__).resolve().parents[2]


def test_the_description_is_written_without_server_or_database(tmp_path: Path) -> None:
    target = tmp_path / "openapi.json"

    cli.main(["export-openapi", "--output", str(target)])

    document = json.loads(target.read_text(encoding="utf-8"))
    assert document["info"]["title"] == "Shotokai Connect"
    assert "/api/training/sessions" in document["paths"]


def test_without_a_file_it_goes_to_standard_output(capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["export-openapi"])

    assert json.loads(capsys.readouterr().out)["openapi"].startswith("3.")


def test_operation_ids_are_the_function_names() -> None:
    cli.main(["export-openapi", "--output", "/dev/null"])
    from shotokai_connect.app import create_app
    from shotokai_connect.settings import Settings

    paths = create_app(Settings()).openapi()["paths"]

    assert paths["/api/training/sessions"]["get"]["operationId"] == "list_sessions"
    assert paths["/api/training/sessions/{session_id}/leaders/me"]["put"]["operationId"] == (
        "take_over_session"
    )


def test_the_committed_description_is_current(tmp_path: Path) -> None:
    """Fails when the API changed and `make openapi` was not run."""
    fresh = tmp_path / "openapi.json"

    cli.main(["export-openapi", "--output", str(fresh)])

    committed = REPOSITORY / "api" / "openapi.json"
    assert committed.read_text(encoding="utf-8") == fresh.read_text(encoding="utf-8")
