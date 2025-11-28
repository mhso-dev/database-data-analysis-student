"""
Database connection module for MySQL population data analysis.

This module provides utilities to create SQLAlchemy engine connections
to the analyze_db MySQL database and test connectivity.

@SPEC:SQL-002 → @CODE:DB-001
"""

import os
from typing import Dict, Optional
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import Engine


def create_db_engine(config: Optional[Dict] = None) -> Engine:
    """
    Create a SQLAlchemy database engine for MySQL connection.

    Args:
        config: Optional dictionary with keys: host, port, database, user, password
                If None, uses environment variables or defaults.

    Returns:
        SQLAlchemy Engine object

    Raises:
        Exception: If connection parameters are invalid
    """
    if config is None:
        # Use environment variables or defaults
        host = os.getenv("MYSQL_HOST", "localhost")
        port = os.getenv("MYSQL_PORT", "3306")
        database = os.getenv("MYSQL_DATABASE", "analyze_db")
        user = os.getenv("MYSQL_USER", "user")
        password = os.getenv("MYSQL_PASSWORD", "1111")
    else:
        # Use provided config
        host = config.get("host", "localhost")
        port = config.get("port", 3306)
        database = config.get("database", "analyze_db")
        user = config.get("user", "user")
        password = config.get("password", "1111")

    # Create connection string
    connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"

    # Create engine with connection pooling
    engine = create_engine(
        connection_string,
        pool_pre_ping=True,  # Test connection before using
        echo=False,
        pool_recycle=3600  # Recycle connections every hour
    )

    return engine


def test_connection(engine: Engine) -> bool:
    """
    Test if database connection is working.

    Args:
        engine: SQLAlchemy Engine object

    Returns:
        True if connection is successful

    Raises:
        Exception: If connection test fails
    """
    try:
        with engine.connect() as connection:
            # Execute simple test query
            result = connection.execute(text("SELECT 1"))
            return result.fetchone() is not None
    except Exception as e:
        raise Exception(f"Database connection test failed: {str(e)}")


def get_table_info(engine: Engine, table_name: str) -> Dict:
    """
    Get information about a database table.

    Args:
        engine: SQLAlchemy Engine object
        table_name: Name of the table to inspect

    Returns:
        Dictionary with table information (columns, types, etc.)

    Raises:
        Exception: If table does not exist or inspection fails
    """
    try:
        inspector = inspect(engine)
        columns = inspector.get_columns(table_name)

        if not columns:
            raise Exception(f"Table '{table_name}' not found or has no columns")

        return {
            "table_name": table_name,
            "columns": [
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col["nullable"]
                }
                for col in columns
            ]
        }
    except Exception as e:
        raise Exception(f"Failed to inspect table '{table_name}': {str(e)}")
