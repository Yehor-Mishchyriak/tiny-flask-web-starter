# built-in
import logging
import sqlite3
from pathlib import Path

# *----------------------------------------------------*
#                       GLOBALS
# *----------------------------------------------------*

logger = logging.getLogger(__name__)

# *----------------------------------------------------*
#                         DB
# *----------------------------------------------------*


class DataBase:
    """Run a group of SQLite statements in one transaction.

    Use one context block per operation. Catch database exceptions outside the
    block so a failed statement rolls back all changes made inside it.

    Args:
        at: Path to the SQLite database file.
    """

    def __init__(self, at: Path):
        self.db = at
        self.connection: sqlite3.Connection | None = None

    def __enter__(self):
        """Open a connection and start a transaction.

        Returns:
            This database wrapper, ready to execute queries.

        Raises:
            RuntimeError: If the wrapper already has an active transaction.
            sqlite3.Error: If opening or configuring the connection fails.
        """
        if self.connection is not None:
            raise RuntimeError("The database already has an active transaction.")

        connection = None
        try:
            connection = sqlite3.connect(self.db)
            # Enable foreign-key enforcement on each connection before BEGIN.
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("BEGIN")
        except sqlite3.Error as error:
            if connection is not None:
                connection.close()
            logger.error(
                "Could not start a SQLite transaction (%s).", type(error).__name__
            )
            raise

        self.connection = connection
        logger.debug("Started a SQLite transaction.")
        return self

    def __exit__(self, exc_type, exc, tb):
        """Commit or roll back the transaction, then close the connection.

        Args:
            exc_type: Type of the exception leaving the block, if any.
            exc: Exception instance leaving the block, if any.
            tb: Traceback for the exception leaving the block, if any.

        Raises:
            sqlite3.Error: If the transaction cannot be committed or rolled back,
                or the connection cannot be closed.
        """
        connection = self.connection
        try:
            if exc_type is None:
                connection.commit()
                logger.debug("Committed a SQLite transaction.")
            else:
                connection.rollback()
                if isinstance(exc, sqlite3.IntegrityError):
                    logger.warning(
                        "Rolled back a SQLite transaction after a constraint failure."
                    )
                elif isinstance(exc, sqlite3.Error):
                    logger.error(
                        "Rolled back a failed SQLite transaction (%s).",
                        exc_type.__name__,
                    )
                else:
                    logger.debug(
                        "Rolled back a SQLite transaction (%s).", exc_type.__name__
                    )
        except sqlite3.Error as error:
            logger.error(
                "Could not finish a SQLite transaction (%s).", type(error).__name__
            )
            raise
        finally:
            self.connection = None
            connection.close()

    def custom_query(
        self, q: str, params: tuple[str | int | float | bytes | None, ...] = ()
    ) -> sqlite3.Cursor:
        """Execute one SQL statement in the current transaction.

        Args:
            q: SQL statement containing placeholders for supplied values.
            params: Values to bind to the placeholders, in order.

        Returns:
            Cursor for reading query results, row count, or the inserted row ID.
            Use the cursor before leaving the context block.

        Raises:
            RuntimeError: If called outside an active context block.
            sqlite3.Error: If executing the statement fails.
        """
        if self.connection is None:
            raise RuntimeError("Run database queries inside a with block.")
        return self.connection.execute(q, params)

    def delete(self):
        """Delete the database file after closing its connection.

        Raises:
            RuntimeError: If this wrapper still has an open connection.
            OSError: If the database file cannot be removed.
        """
        if self.connection is not None:
            raise RuntimeError("Close the database before deleting its file.")
        Path(self.db).unlink()
        logger.warning("Deleted the SQLite database file.")


# *----------------------------------------------------*

if __name__ == "__main__":
    pass
