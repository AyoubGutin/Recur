from pathlib import Path

import pytest

import backend.repository as repository


@pytest.fixture
def temp_connection(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, 'DB', tmp_path / 'temp.db')
    table_creation_sql = Path('schema.sql')
    seed_sql = Path('seed.sql')

    with repository.handle_connection() as con:
        cur = con.cursor()
        cur.executescript(table_creation_sql.read_text())
        cur.executescript(seed_sql.read_text())
