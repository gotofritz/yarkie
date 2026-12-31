import logging
from pathlib import Path
from typing import Optional

from sqlalchemy import MetaData, create_engine, inspect, text
from sqlalchemy.orm import scoped_session, sessionmaker

from tools.config.app_config import YarkieSettings
from tools.orm.schema import LATEST_MIGRATION
from tools.orm.schema import Base as Base

metadata = MetaData()


class SQLClient:
    def __init__(self, *, db_url: Path, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger(__name__)
        self.db_path = db_url
        self.logger.debug(f"Connecting to database at {db_url}")
        self.engine = create_engine(f"sqlite:///{db_url}")
        self.Session = scoped_session(sessionmaker(bind=self.engine))

    def create_tables_if_empty(self) -> bool:
        """Make every table, and the folder of the database, unless it has any table already.

        Returns
        -------
        bool
            True if the tables were made, False if the database was left as it was.
        """
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        if inspect(self.engine).get_table_names():
            return False

        with self.engine.connect() as connection:
            # Only one process at a time gets past this, so look again: another may have been first
            connection.exec_driver_sql("BEGIN IMMEDIATE")
            if inspect(connection).get_table_names():
                return False
            Base.metadata.create_all(connection)
            # What Alembic would write, so that later migrations start from here
            connection.exec_driver_sql(
                "CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL PRIMARY KEY)"
            )
            connection.exec_driver_sql(
                "INSERT INTO alembic_version VALUES (?)", (LATEST_MIGRATION,)
            )
            connection.commit()
        return True

    def execute_query(self, query: str) -> None:
        """Execute a SQLAlchemy query and return the results as a list of dictionaries."""
        session = self.Session()
        try:
            session.execute(text(query))
        finally:
            session.close()


def create_sql_client(
    *, config: YarkieSettings, logger: Optional[logging.Logger] = None
) -> SQLClient:
    """Create a SQLClient instance with the given configuration.

    Parameters
    ----------
    config : YarkieSettings
        The application configuration containing database path.
    logger : Optional[logging.Logger], optional
        Logger instance, by default None.

    Returns
    -------
    SQLClient
        A configured SQLClient instance.
    """
    return SQLClient(db_url=config.db_path, logger=logger)
