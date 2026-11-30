"""Isolated database tests; no GUI or network."""
import tempfile
import unittest
from pathlib import Path
from sqlalchemy.orm import Session
from src.weather_app import Database, User


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "sample.db"
        self.db = Database(self.path)
        self.addCleanup(self.db.engine.dispose)
        with Session(self.db.engine) as session:
            session.add(User(name="Utilizador de teste", rfid=1234, city="Aveiro"))
            session.commit()

    def test_database_path(self):
        self.assertTrue(self.path.is_file())
        self.assertEqual(self.db.db_file, self.path)

    def test_existing_user(self):
        self.assertEqual(self.db.authenticate(1234), ("Utilizador de teste", "Aveiro"))

    def test_unknown_user(self):
        self.assertEqual(self.db.authenticate(9876), (None, None))

    def test_string_input(self):
        self.assertEqual(self.db.authenticate("1234"), ("Utilizador de teste", "Aveiro"))


if __name__ == "__main__":
    unittest.main()
