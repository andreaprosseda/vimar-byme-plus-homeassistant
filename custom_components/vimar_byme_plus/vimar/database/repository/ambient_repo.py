from sqlite3 import Connection, Error

from ...model.repository.user_ambient import UserAmbient
from ...utils.logger import log_error
from .base_repo import BaseRepo

INSERT_AMBIENTS = """
    INSERT INTO ambients
        (dictKey, hash, idambient, idparent, name)
    VALUES
        (?, ?, ?, ?, ?);
"""


class AmbientRepo(BaseRepo):
    def __init__(self, connection: Connection):
        super().__init__(connection)
        self.create_table()

    def create_table(self):
        query = """
            CREATE TABLE IF NOT EXISTS ambients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dictKey TEXT NOT NULL,
                hash TEXT NOT NULL,
                idambient INTEGER NOT NULL,
                idparent INTEGER,
                name TEXT NOT NULL
            );
            """
        self.execute(query)

    def get_ids(self) -> list[int]:
        query = "SELECT idambient FROM ambients;"
        cursor = self.cursor().execute(query)
        record = cursor.fetchall()
        return record if record else []

    def replace_all(self, ambients: list[UserAmbient]):
        """Swap the whole set in ONE transaction, as ComponentRepo does.

        Components are read joined with their ambient: an empty ambients
        table hides every component exactly as an empty components table
        would, and the next start creates no entity.
        """
        ambients_data = [ambient.to_tuple() for ambient in ambients]
        try:
            # The context manager commits on success and rolls back on error.
            with self._connection:
                cursor = self._connection.cursor()
                cursor.execute("DELETE FROM ambients;")
                cursor.executemany(INSERT_AMBIENTS, ambients_data)
        except Error as e:
            log_error(__name__, f"Ambients not replaced, previous set kept: {e}")

    def delete_all(self):
        query = "DELETE FROM ambients;"
        self.execute(query)

    def insert_all(self, ambients: list[UserAmbient]):
        ambients_data = [ambient.to_tuple() for ambient in ambients]
        self.execute(INSERT_AMBIENTS, ambients_data)

    def get_name_by_id(self, idambient: int) -> str:
        query = "SELECT name FROM ambients WHERE idambient = ?;"
        cursor = self.cursor().execute(query, (idambient,))
        result = cursor.fetchone()
        return result[0] if result else None
