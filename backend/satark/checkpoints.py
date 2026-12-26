"""Where paused checks are kept: the same database as everything else."""

import sqlite3
from contextlib import contextmanager

from .config import settings


@contextmanager
def open_checkpointer():
    url = settings.database_url
    if url.startswith("sqlite"):
        from langgraph.checkpoint.sqlite import SqliteSaver

        connection = sqlite3.connect(url.removeprefix("sqlite:///"), check_same_thread=False)
        try:
            yield SqliteSaver(connection)
        finally:
            connection.close()
        return

    from langgraph.checkpoint.postgres import PostgresSaver
    from psycopg.rows import dict_row
    from psycopg_pool import ConnectionPool

    options = {"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row}
    with ConnectionPool(url.replace("+psycopg", ""), max_size=8, kwargs=options) as pool:
        saver = PostgresSaver(pool)
        saver.setup()
        yield saver
