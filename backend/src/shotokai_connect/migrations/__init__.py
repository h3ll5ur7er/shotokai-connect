"""Database migrations, shipped with the package so that `sks migrate` works anywhere."""

from importlib.resources import files

from alembic import command
from alembic.config import Config


def upgrade(database_url: str) -> None:
    """Brings the database to the newest schema."""
    config = Config()
    config.set_main_option("script_location", str(files(__package__)))
    config.attributes["url"] = database_url
    command.upgrade(config, "head")
