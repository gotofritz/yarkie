"""Tests for what the command does before it runs a subcommand."""

import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner
from sqlalchemy import insert, inspect
from sqlalchemy.orm import Session

from tools.cli import cli
from tools.config.app_config import YarkieSettings
from tools.data_access.sql_client import SQLClient
from tools.orm.schema import VideosTable

WITHOUT_DEVELOPMENT_PACKAGES = """
import sys
sys.modules.update({"faker": None, "polyfactory": None})
from tools.cli import cli
cli(["video", "search"])
"""


@pytest.fixture
def new_db_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the settings at a database that does not exist, nor its folder."""
    path = tmp_path / "home" / "db" / "yarkie.db"
    monkeypatch.setenv("DB_PATH", str(path))
    return path


def test_settings_in_a_test_stay_out_of_the_home_folder() -> None:
    assert not YarkieSettings().db_path.is_relative_to(Path.home() / ".yarkie")


def test_cli_without_development_packages_runs(new_db_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-c", WITHOUT_DEVELOPMENT_PACKAGES],
        capture_output=True,
        text=True,
        check=False,
    )

    assert "ModuleNotFoundError" not in result.stderr
    assert result.returncode == 0
    assert "No videos found" in result.stderr


def test_cli_without_a_database_makes_it_and_says_where(
    runner: CliRunner, new_db_path: Path
) -> None:
    result = runner.invoke(cli, ["video", "search"])

    assert result.exit_code == 0
    assert "No videos found" in result.stderr
    assert str(new_db_path) in result.stderr
    assert str(new_db_path) not in result.stdout
    client = SQLClient(db_url=new_db_path)
    assert inspect(client.engine).has_table("videos")
    client.engine.dispose()


def test_cli_with_a_database_keeps_it_and_says_nothing(
    runner: CliRunner, new_db_path: Path
) -> None:
    client = SQLClient(db_url=new_db_path)
    client.create_tables_if_empty()
    with Session(client.engine) as session:
        session.execute(insert(VideosTable).values(id="video1", title="So What"))
        session.commit()
    client.engine.dispose()

    result = runner.invoke(cli, ["video", "search"])

    assert result.exit_code == 0
    assert "So What" in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("blocker", ["a file in place of the folder", "a folder in its place"])
def test_cli_when_the_database_cannot_be_made_fails_with_its_path(
    runner: CliRunner, new_db_path: Path, blocker: str
) -> None:
    if blocker == "a folder in its place":
        new_db_path.mkdir(parents=True)
    else:
        new_db_path.parent.parent.mkdir()
        new_db_path.parent.write_text("")

    result = runner.invoke(cli, ["video", "search"])

    assert result.exit_code == 1
    assert isinstance(result.exception, SystemExit)
    assert str(new_db_path) in result.stderr
