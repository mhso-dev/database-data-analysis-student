# @TEST:ENV-001
"""
Pytest configuration for SPEC-NOTION-002 test suite.

This module provides shared fixtures and configuration for unit, integration,
and E2E tests across the Notion tutorial generation system.

@SPEC:NOTION-002 → @TEST:ENV-001 → @CODE:ENV-001
"""

import os
import pytest
from pathlib import Path


@pytest.fixture
def project_root():
    """Return the absolute path to the project root directory."""
    return Path(__file__).parent.parent


@pytest.fixture
def test_data_dir(project_root):
    """Return the path to test data directory."""
    return project_root / "tests" / "data"


@pytest.fixture
def sample_sql_file(test_data_dir):
    """Return the path to a sample SQL file for testing."""
    return test_data_dir / "sample.sql"


@pytest.fixture
def sample_csv_file(test_data_dir):
    """Return the path to a sample CSV file for testing."""
    return test_data_dir / "sample.csv"


@pytest.fixture
def mock_anthropic_api_key():
    """Return a mock Anthropic API key for testing."""
    return "sk-ant-test-12345"


@pytest.fixture
def mock_notion_page_id():
    """Return a mock Notion page ID for testing."""
    return "2a0562d8a6ca800687adc7369d455c5b"


@pytest.fixture
def env_vars(mock_anthropic_api_key):
    """Set up environment variables for testing."""
    original_env = os.environ.copy()

    os.environ["ANTHROPIC_API_KEY"] = mock_anthropic_api_key
    os.environ["MYSQL_HOST"] = "localhost"
    os.environ["MYSQL_PORT"] = "3306"
    os.environ["MYSQL_USER"] = "root"
    os.environ["MYSQL_PASSWORD"] = "1234"
    os.environ["MYSQL_DATABASE"] = "mydata"

    yield

    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)
