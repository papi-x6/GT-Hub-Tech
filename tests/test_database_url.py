import pytest

from app.db.url import normalize_database_url


@pytest.mark.parametrize(
    ("database_url", "expected"),
    [
        (
            "postgres://user:pass@host:5432/tasks",
            "postgresql+psycopg://user:pass@host:5432/tasks",
        ),
        (
            "postgresql://user:pass@host:5432/tasks",
            "postgresql+psycopg://user:pass@host:5432/tasks",
        ),
        ("sqlite:///./todo.db", "sqlite:///./todo.db"),
    ],
)
def test_normalize_database_url(database_url: str, expected: str) -> None:
    assert normalize_database_url(database_url) == expected
