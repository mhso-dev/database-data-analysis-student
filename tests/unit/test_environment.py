# @TEST:ENV-001
"""
Unit tests for environment setup and configuration.

Tests environment variable loading, module imports, and basic configuration.

@SPEC:NOTION-002 → @TEST:ENV-001 → @CODE:ENV-001
"""

import pytest
import sys
from pathlib import Path


def test_project_structure_exists(project_root):
    """Test that all required project directories exist."""
    # @SPEC:NOTION-002 Milestone 1: Project structure creation
    required_dirs = [
        "src",
        "src/notion_tutorial",
        "tests",
        "tests/unit",
        "tests/integration",
        "tests/e2e",
    ]

    for dir_path in required_dirs:
        full_path = project_root / dir_path
        assert full_path.exists(), f"Directory {dir_path} should exist"
        assert full_path.is_dir(), f"{dir_path} should be a directory"


def test_source_modules_importable(project_root):
    """Test that all source modules can be imported."""
    # @SPEC:NOTION-002 Milestone 1: Module structure
    src_path = project_root / "src"
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))

    # These imports should fail initially (RED phase)
    # They will pass after implementation (GREEN phase)
    module_names = [
        "notion_tutorial",
        "notion_tutorial.sql_transformer",
        "notion_tutorial.ai_annotator",
        "notion_tutorial.notion_builder",
        "notion_tutorial.mysql_validator",
        "notion_tutorial.pipeline",
        "notion_tutorial.cli",
    ]

    for module_name in module_names:
        try:
            __import__(module_name)
        except ImportError:
            pytest.fail(f"Module {module_name} should be importable")


def test_environment_variables_loaded(env_vars):
    """Test that environment variables are properly loaded."""
    # @SPEC:NOTION-002 FR-NOTION-002-004: Claude API configuration
    import os

    assert "ANTHROPIC_API_KEY" in os.environ, "ANTHROPIC_API_KEY should be set"
    assert os.environ["ANTHROPIC_API_KEY"].startswith(
        "sk-ant-"
    ), "API key should have correct prefix"

    # MySQL configuration
    assert "MYSQL_HOST" in os.environ
    assert "MYSQL_PORT" in os.environ
    assert "MYSQL_USER" in os.environ
    assert "MYSQL_PASSWORD" in os.environ
    assert "MYSQL_DATABASE" in os.environ


def test_requirements_file_exists(project_root):
    """Test that requirements.txt exists and contains required packages."""
    # @SPEC:NOTION-002 Milestone 1: Dependencies
    requirements_file = project_root / "requirements.txt"
    assert requirements_file.exists(), "requirements.txt should exist"

    content = requirements_file.read_text()

    required_packages = [
        "sqlparse",
        "anthropic",
        "mysql-connector-python",
        "pytest",
        "python-dotenv",
    ]

    for package in required_packages:
        assert (
            package in content
        ), f"Package {package} should be in requirements.txt"


def test_env_example_file_exists(project_root):
    """Test that .env.example exists with template variables."""
    # @SPEC:NOTION-002 Milestone 1: Environment template
    env_example = project_root / ".env.example"
    assert env_example.exists(), ".env.example should exist"

    content = env_example.read_text()

    required_vars = [
        "ANTHROPIC_API_KEY",
        "MYSQL_HOST",
        "MYSQL_PORT",
        "MYSQL_USER",
        "MYSQL_PASSWORD",
        "MYSQL_DATABASE",
    ]

    for var in required_vars:
        assert var in content, f"Variable {var} should be in .env.example"
