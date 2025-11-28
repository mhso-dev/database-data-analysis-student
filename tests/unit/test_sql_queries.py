"""
Unit tests for SQL query execution module.

Tests for running SQL queries and converting results to DataFrames.

@SPEC:SQL-002 → @TEST:SQL-001
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock


class TestSQLQueries:
    """Test SQL query execution and DataFrame creation."""

    def test_age_distribution_query(self):
        """RED: Test executing age distribution query."""
        from src.sql_analysis.queries import get_age_distribution
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        df = get_age_distribution(engine)

        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert "AGRDE_SE_CD" in df.columns
        assert "AGRDE_POPLTN_CNT" in df.columns

    def test_gender_distribution_query(self):
        """RED: Test executing gender distribution query."""
        from src.sql_analysis.queries import get_gender_distribution
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        df = get_gender_distribution(engine)

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2  # Male and Female
        assert "POPLTN_SE_CD" in df.columns
        assert "SE_POPLTN_CNT" in df.columns

    def test_population_pyramid_query(self):
        """RED: Test executing population pyramid query."""
        from src.sql_analysis.queries import get_population_pyramid
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        df = get_population_pyramid(engine)

        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert "AGRDE_SE_CD" in df.columns
        assert "POPLTN_SE_CD" in df.columns
        assert "POPLTN_CNT" in df.columns

    def test_regional_age_rank_query(self):
        """RED: Test executing regional age rank query."""
        from src.sql_analysis.queries import get_regional_age_rank
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        df = get_regional_age_rank(engine)

        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert "AGRDE_SE_CD" in df.columns
        assert "ADMINIST_ZONE_NM" in df.columns
        assert "POPLTN_CNT" in df.columns

    def test_youth_elderly_ratio_query(self):
        """RED: Test executing youth/elderly ratio query."""
        from src.sql_analysis.queries import get_youth_elderly_ratio
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        df = get_youth_elderly_ratio(engine)

        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert "ADMINIST_ZONE_NM" in df.columns
        assert "YOUTH_RATE" in df.columns
        assert "ELDERLY_RATE" in df.columns

    def test_young_population_top10_query(self):
        """RED: Test executing young population (20-30s) top 10 query."""
        from src.sql_analysis.queries import get_young_population_top10
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        df = get_young_population_top10(engine)

        assert isinstance(df, pd.DataFrame)
        assert len(df) <= 10
        assert "ADMINIST_ZONE_NM" in df.columns
        assert "YOUNG_RATE" in df.columns

    def test_elderly_population_top10_query(self):
        """RED: Test executing elderly population (60+) top 10 query."""
        from src.sql_analysis.queries import get_elderly_population_top10
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        df = get_elderly_population_top10(engine)

        assert isinstance(df, pd.DataFrame)
        assert len(df) <= 10
        assert "ADMINIST_ZONE_NM" in df.columns
        assert "POP_60PLUS_RATE" in df.columns

    def test_query_returns_non_empty_dataframe(self):
        """RED: Test that queries return non-empty DataFrames."""
        from src.sql_analysis.queries import get_age_distribution
        from src.sql_analysis.db_connection import create_db_engine

        engine = create_db_engine()
        df = get_age_distribution(engine)

        assert not df.empty
        assert df.shape[0] > 0
        assert df.shape[1] > 0
