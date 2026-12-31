"""Tests for making the database."""

from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from alembic import command
from tools.data_access.sql_client import SQLClient
from tools.orm.schema import LATEST_MIGRATION, Base

MIGRATIONS = Path(__file__).parents[3] / "alembic"


@pytest.fixture
def new_db_path(tmp_path: Path) -> Path:
    """Path of a database that does not exist, nor its folder."""
    return tmp_path / "home" / "db" / "yarkie.db"


@pytest.fixture
def migrations(new_db_path: Path) -> Config:
    """Alembic's settings, for the migrations of this repository on that database."""
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS))
    config.set_main_option("sqlalchemy.url", f"sqlite:///{new_db_path}")
    return config


@pytest.fixture
def connect(new_db_path: Path) -> Iterator[Callable[[], SQLClient]]:
    """Function that makes a client of that database, which is closed after the test."""
    clients: list[SQLClient] = []

    def make() -> SQLClient:
        clients.append(SQLClient(db_url=new_db_path))
        return clients[-1]

    yield make
    for client in clients:
        client.engine.dispose()


def table_names(client: SQLClient) -> set[str]:
    return set(inspect(client.engine).get_table_names())


def test_create_tables_if_empty_without_a_file_makes_every_table(
    connect: Callable[[], SQLClient],
) -> None:
    assert connect().create_tables_if_empty() is True

    assert table_names(connect()) == {*Base.metadata.tables, "alembic_version"}


def test_create_tables_if_empty_with_an_empty_file_makes_every_table(
    connect: Callable[[], SQLClient], new_db_path: Path
) -> None:
    new_db_path.parent.mkdir(parents=True)
    new_db_path.touch()

    assert connect().create_tables_if_empty() is True

    assert table_names(connect()) == {*Base.metadata.tables, "alembic_version"}


def test_create_tables_if_empty_with_some_tables_changes_nothing(
    connect: Callable[[], SQLClient], new_db_path: Path
) -> None:
    new_db_path.parent.mkdir(parents=True)
    client = connect()
    Base.metadata.tables["playlists"].create(client.engine)
    before = new_db_path.read_bytes()

    assert client.create_tables_if_empty() is False

    assert new_db_path.read_bytes() == before


def test_create_tables_if_empty_from_several_connections_makes_them_once(
    connect: Callable[[], SQLClient],
) -> None:
    clients = [connect() for _ in range(8)]

    with ThreadPoolExecutor(max_workers=len(clients)) as pool:
        made = list(pool.map(SQLClient.create_tables_if_empty, clients))

    assert made.count(True) == 1


def test_create_tables_if_empty_after_an_error_starts_again(
    connect: Callable[[], SQLClient], monkeypatch: pytest.MonkeyPatch
) -> None:
    client = connect()
    with monkeypatch.context() as patch:
        # The id is written after the tables, and cannot be null
        patch.setattr("tools.data_access.sql_client.LATEST_MIGRATION", None)
        with pytest.raises(IntegrityError):
            client.create_tables_if_empty()
    assert table_names(connect()) == set()

    assert client.create_tables_if_empty() is True


def test_latest_migration_is_the_last_one_in_the_repository(migrations: Config) -> None:
    assert ScriptDirectory.from_config(migrations).get_heads() == [LATEST_MIGRATION]


def test_migrations_on_a_new_database_have_nothing_left_to_do(
    connect: Callable[[], SQLClient], migrations: Config
) -> None:
    connect().create_tables_if_empty()

    command.upgrade(migrations, "head")

    command.check(migrations)
