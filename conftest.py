"""
Test runs default to SQLite so `pytest` works out of the box without a
running PostgreSQL instance. Set USE_SQLITE=False in the environment
(with real DB_* variables) to run the test suite against Postgres instead.
"""
import os

os.environ.setdefault("USE_SQLITE", "True")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-pytest-only")
os.environ.setdefault("DEBUG", "True")
