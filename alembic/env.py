import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.common.config import settings
from app.common.database import Base
import app.common.EntityRegistry  # noqa: F401

# Import 
from app.modules.user.entity.User import User  # noqa: F401
from app.modules.user.entity.UserFavoriteCuisine import UserFavoriteCuisine  # noqa: F401
from app.modules.user.entity.UserIngredientRestriction import UserIngredientRestriction  # noqa: F401
from app.modules.user.entity.UserProfile import UserProfile  # noqa: F401
config = context.config
config.set_main_option("sqlalchemy.url", settings.migrationDatabaseUrl)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

targetMetadata = Base.metadata


def runMigrationsOffline() -> None:
    context.configure(
        url=settings.migrationDatabaseUrl,
        target_metadata=targetMetadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def doRunMigrations(connection: Connection) -> None:
    context.configure(
        connection=connection, target_metadata=targetMetadata, compare_type=True
    )
    with context.begin_transaction():
        context.run_migrations()


async def runMigrationsOnline() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(doRunMigrations)
    await connectable.dispose()


if context.is_offline_mode():
    runMigrationsOffline()
else:
    if __import__("sys").platform == "win32":
        import selectors

        asyncio.run(
            runMigrationsOnline(),
            loop_factory=lambda: asyncio.SelectorEventLoop(
                selectors.SelectSelector()
            ),
        )
    else:
        asyncio.run(runMigrationsOnline())
