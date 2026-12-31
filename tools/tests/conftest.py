from pathlib import Path
from unittest.mock import MagicMock

import pytest
from click.testing import CliRunner

from tools.config.app_config import YarkieSettings
from tools.data_access.sql_client import SQLClient


@pytest.fixture(autouse=True)
def db_path(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Fixture to keep every test away from the user's own database."""
    path = tmp_path_factory.mktemp("db") / "yarkie.db"
    monkeypatch.setenv("DB_PATH", str(path))
    return path


@pytest.fixture()
def runner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, db_path: Path) -> CliRunner:
    """Fixture to provide a Click test runner, with a database, in an empty temporary folder."""
    client = SQLClient(db_url=db_path)
    client.create_tables_if_empty()
    client.engine.dispose()
    monkeypatch.chdir(tmp_path)
    return CliRunner()


@pytest.fixture()
def sql_client() -> SQLClient:
    """Fixture to provide an instance of the SQLClient class."""
    return MagicMock(spec=SQLClient)


@pytest.fixture()
def mock_config() -> YarkieSettings:
    """Fixture to provide a mock YarkieSettings instance."""
    config = MagicMock(spec=YarkieSettings)
    config.thumbnail_ext = "webp"
    config.video_ext = "mp4"
    config.DEFAULT_DATA_ROOT = Path(".")
    config.download_path = "/tmp"
    config.db_path = Path(":memory:")
    return config
