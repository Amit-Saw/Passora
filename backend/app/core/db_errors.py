from sqlalchemy.exc import IntegrityError


def is_unique_constraint(error: IntegrityError, constraint_name: str) -> bool:
    """Identify PostgreSQL uniqueness conflicts by structured driver metadata."""
    return (
        getattr(error.orig, "sqlstate", None) == "23505"
        and getattr(getattr(error.orig, "diag", None), "constraint_name", None) == constraint_name
    )
