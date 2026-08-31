from logging.config import fileConfig
import os  # 🔄 AJOUTÉ : Pour lire l'URL de Neon via l'environnement
from sqlalchemy import create_engine, pool  # 🔄 AJOUTÉ : create_engine pour injecter l'URL dynamique
import models

from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
target_metadata = models.Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    # 🔄 MODIFIÉ : Récupère d'abord DATABASE_URL, sinon prend la valeur par défaut du fichier .ini
    url = os.getenv("DATABASE_URL", config.get_main_option("sqlalchemy.url"))
    
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    # 🔄 MODIFIÉ : Lecture dynamique de l'URL pour court-circuiter le fichier .ini en production
    database_url = os.getenv("DATABASE_URL")
    
    if database_url:
        # Si DATABASE_URL est fournie (Neon), on crée directement le moteur avec
        connectable = create_engine(database_url, poolclass=pool.NullPool)
    else:
        # Sinon (en local), on garde le comportement par défaut d'Alembic depuis alembic.ini
        connectable = engine_from_config(
            config.get_section(config.config_ini_section, {}),
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
        )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
