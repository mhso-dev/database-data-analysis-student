"""
Unit tests for database connection module.

Tests for SQLAlchemy engine creation, connection validation, and error handling.

@SPEC:SQL-002 → @TEST:DB-001
"""

import pytest
import os
from sqlalchemy import create_engine, text


class TestDatabaseConnection:
    """Test database connection and SQLAlchemy engine setup."""

    def test_db_engine_creation(self):
        """RED: Test creating a database engine with environment variables."""
        # This test will fail until the database utility function is implemented
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        assert engine is not None
        assert str(engine.url.database) == "analyze_db"

    def test_db_connection_with_custom_config(self):
        """RED: Test creating a database engine with custom configuration."""
        from src.sql_analysis.db_connection import create_db_engine

        config = {
            "host": "localhost",
            "port": 3306,
            "database": "analyze_db",
            "user": "user",
            "password": "1111"
        }

        engine = create_db_engine(config)
        assert engine is not None
        assert str(engine.url.host) == "localhost"

    def test_db_connection_test_query(self):
        """RED: Test executing a simple query to verify connection."""
        from src.sql_analysis.db_connection import create_db_engine, test_connection

        engine = create_db_engine()
        result = test_connection(engine)
        assert result is True

    def test_db_connection_failure(self):
        """RED: Test handling connection failure gracefully."""
        from src.sql_analysis.db_connection import create_db_engine

        bad_config = {
            "host": "nonexistent_host",
            "port": 9999,
            "database": "nonexistent_db",
            "user": "baduser",
            "password": "badpass"
        }

        with pytest.raises(Exception):
            engine = create_db_engine(bad_config)
            # Force connection attempt
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
