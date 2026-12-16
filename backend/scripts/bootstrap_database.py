"""Safely initialize a brand-new database at the current metadata baseline.

The historical 001 migration calls ``Base.metadata.create_all``. Since that
metadata evolves, a pristine database would create later columns and then
the following historical migrations would try to add them again. Existing,
versioned databases continue through Alembic upgrades unchanged.
"""

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.pool import NullPool

from app import models  # noqa: F401  ensure model metadata is complete
from app.config import get_settings
from app.db.session import Base


def main() -> None:
    database_url = get_settings().database_url.replace("+asyncpg", "")
    config = Config("alembic.ini")
    # ConfigParser treats percent signs as interpolation markers; database
    # passwords may legitimately contain encoded percent characters.
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))

    with create_engine(database_url, poolclass=NullPool).begin() as connection:
        inspector = inspect(connection)
        tables = set(inspector.get_table_names(schema="public"))
        if "alembic_version" in tables:
            return
        if tables:
            raise RuntimeError(
                "Database contains tables but has no Alembic version. "
                "Refusing to stamp or alter an untracked database."
            )

        connection.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"'))
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        Base.metadata.create_all(bind=connection)
        connection.execute(
            text(
                "CREATE INDEX IF NOT EXISTS idx_messages_fts ON messages "
                "USING GIN (to_tsvector('english', coalesce(content, '')))"
            )
        )

    # Stamp only after the complete current schema was committed. If stamping
    # fails, the next run sees unversioned tables and exits without data loss.
    command.stamp(config, "head")


if __name__ == "__main__":
    main()
