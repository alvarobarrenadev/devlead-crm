"""Database helpers shared across apps."""

from django.db.models import CharField, Func


class CaseFold(Func):
    """Unicode-aware lowercase for case-insensitive search.

    PostgreSQL's LOWER already folds accented letters ("Í" -> "í"), but SQLite's
    built-in LOWER/LIKE only fold ASCII. On SQLite this maps to a Python function
    registered per connection (see ``register_sqlite_functions``).
    """

    function = "LOWER"
    output_field = CharField()

    def as_sqlite(self, compiler, connection, **extra_context):
        return super().as_sql(compiler, connection, function="DEVLEAD_LOWER", **extra_context)


def _python_lower(value):
    return value.lower() if isinstance(value, str) else value


def register_sqlite_functions(sender, connection, **kwargs):
    if connection.vendor == "sqlite":
        connection.connection.create_function("DEVLEAD_LOWER", 1, _python_lower, deterministic=True)
