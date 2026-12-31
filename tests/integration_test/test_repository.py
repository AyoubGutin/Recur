"""
Notes:

- fixture: test functions request dixtures they require by declaring them as arguments.

"""

import backend.repository as repository
import pytest
from pathlib import Path


@pytest.fixture
def temp_connection(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, 'DB', tmp_path / 'temp.db')
    table_creation_sql = Path('schema.sql')

    with repository.handle_connection() as con:
        cur = con.cursor()
        cur.executescript(table_creation_sql.read_text())
