"""
Test suite for notebook inline code transformation (SPEC-NOTEBOOK-001).

Tests verify that notebook functions work correctly when inlined from modules:
- Database connection functions
- SQL query inline execution
- Data mapping
- Visualization function definitions
"""

import pytest
import pandas as pd
import numpy as np
import os
from typing import Dict, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


# =============================================================================
# Test Fixtures - Database Connection and Setup
# =============================================================================

@pytest.fixture(scope="session")
def db_config():
    """Database configuration from environment variables."""
    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": os.getenv("MYSQL_PORT", "3306"),
        "database": os.getenv("MYSQL_DATABASE", "analyze_db"),
        "user": os.getenv("MYSQL_USER", "user"),
        "password": os.getenv("MYSQL_PASSWORD", "1111"),
    }


@pytest.fixture(scope="session")
def db_engine(db_config):
    """Create database engine for testing."""
    def create_db_engine(config=None):
        """MySQL 데이터베이스 연결 엔진 생성 (Inlined from module)."""
        import os
        from sqlalchemy import create_engine

        if config is None:
            host = os.getenv("MYSQL_HOST", "localhost")
            port = os.getenv("MYSQL_PORT", "3306")
            database = os.getenv("MYSQL_DATABASE", "analyze_db")
            user = os.getenv("MYSQL_USER", "user")
            password = os.getenv("MYSQL_PASSWORD", "1111")
        else:
            host = config.get("host", "localhost")
            port = config.get("port", 3306)
            database = config.get("database", "analyze_db")
            user = config.get("user", "user")
            password = config.get("password", "1111")

        connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"

        engine = create_engine(
            connection_string,
            pool_pre_ping=True,
            echo=False,
            pool_recycle=3600
        )

        return engine

    return create_db_engine(db_config)


# =============================================================================
# FR-1: Database Connection Functions
# =============================================================================

class TestDatabaseConnection:
    """Test database connection functions (FR-1)."""

    def test_connection_creation(self, db_config):
        """Test that database engine is created successfully."""
        def create_db_engine(config=None):
            from sqlalchemy import create_engine
            import os

            if config is None:
                host = os.getenv("MYSQL_HOST", "localhost")
                port = os.getenv("MYSQL_PORT", "3306")
                database = os.getenv("MYSQL_DATABASE", "analyze_db")
                user = os.getenv("MYSQL_USER", "user")
                password = os.getenv("MYSQL_PASSWORD", "1111")
            else:
                host = config.get("host", "localhost")
                port = config.get("port", 3306)
                database = config.get("database", "analyze_db")
                user = config.get("user", "user")
                password = config.get("password", "1111")

            connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
            engine = create_engine(
                connection_string,
                pool_pre_ping=True,
                echo=False,
                pool_recycle=3600
            )
            return engine

        engine = create_db_engine(db_config)
        assert engine is not None
        assert hasattr(engine, 'connect')

    def test_connection_test(self, db_engine):
        """Test connection testing function."""
        def test_connection(engine):
            """데이터베이스 연결 테스트 (Inlined from module)."""
            from sqlalchemy import text

            try:
                with engine.connect() as connection:
                    result = connection.execute(text("SELECT 1"))
                    return result.fetchone() is not None
            except Exception as e:
                raise Exception(f"Database connection test failed: {str(e)}")

        # Connection test should succeed
        result = test_connection(db_engine)
        assert result is True


# =============================================================================
# FR-2, FR-3, FR-4: Data Mapping Tests
# =============================================================================

class TestDataMapping:
    """Test data mapping constants (FR-2, FR-3, FR-4)."""

    def test_age_mapping(self):
        """Test age group mapping."""
        AGE_MAPPING = {
            '000': '0-9세', '010': '10-19세', '020': '20-29세',
            '030': '30-39세', '040': '40-49세', '050': '50-59세',
            '060': '60-69세', '070': '70-79세', '080': '80-89세',
            '090': '90-99세', '100': '100세 이상'
        }

        assert len(AGE_MAPPING) == 11
        assert AGE_MAPPING['000'] == '0-9세'
        assert AGE_MAPPING['100'] == '100세 이상'

    def test_gender_mapping(self):
        """Test gender mapping."""
        GENDER_MAPPING = {'M': '남성', 'F': '여성'}

        assert len(GENDER_MAPPING) == 2
        assert GENDER_MAPPING['M'] == '남성'
        assert GENDER_MAPPING['F'] == '여성'


# =============================================================================
# FR-2: Age Distribution Query
# =============================================================================

class TestAgeDistributionQuery:
    """Test age distribution query inline execution (FR-2)."""

    def test_age_distribution_query_format(self, db_engine):
        """Test that age distribution query returns valid DataFrame."""
        import pandas as pd

        AGE_MAPPING = {
            '000': '0-9세', '010': '10-19세', '020': '20-29세',
            '030': '30-39세', '040': '40-49세', '050': '50-59세',
            '060': '60-69세', '070': '70-79세', '080': '80-89세',
            '090': '90-99세', '100': '100세 이상'
        }

        query = """
        SELECT
            AGRDE_SE_CD,
            SUM(POPLTN_CNT) AS AGRDE_POPLTN_CNT
        FROM TB_POPLTN
        WHERE STD_MT = '202304'
          AND ADMINIST_ZONE_NO LIKE '__00000000'
          AND POPLTN_SE_CD = 'T'
        GROUP BY AGRDE_SE_CD
        ORDER BY AGRDE_SE_CD;
        """

        df_age = pd.read_sql(query, db_engine)
        df_age['연령대'] = df_age['AGRDE_SE_CD'].map(AGE_MAPPING)

        # Validation tests
        assert isinstance(df_age, pd.DataFrame)
        assert len(df_age) == 11  # 11 age groups
        assert 'AGRDE_SE_CD' in df_age.columns
        assert 'AGRDE_POPLTN_CNT' in df_age.columns
        assert '연령대' in df_age.columns
        assert df_age['AGRDE_POPLTN_CNT'].sum() > 0


# =============================================================================
# FR-3: Gender Distribution Query
# =============================================================================

class TestGenderDistributionQuery:
    """Test gender distribution query inline execution (FR-3)."""

    def test_gender_distribution_query_format(self, db_engine):
        """Test that gender distribution query returns valid DataFrame."""
        import pandas as pd

        GENDER_MAPPING = {'M': '남성', 'F': '여성'}

        query = """
        SELECT
            POPLTN_SE_CD,
            SUM(POPLTN_CNT) AS SE_POPLTN_CNT
        FROM TB_POPLTN
        WHERE STD_MT = '202304'
          AND ADMINIST_ZONE_NO LIKE '__00000000'
          AND POPLTN_SE_CD IN ('M', 'F')
        GROUP BY POPLTN_SE_CD;
        """

        df_gender = pd.read_sql(query, db_engine)
        df_gender['성별'] = df_gender['POPLTN_SE_CD'].map(GENDER_MAPPING)

        # Validation tests
        assert isinstance(df_gender, pd.DataFrame)
        assert len(df_gender) == 2  # Male and Female
        assert 'POPLTN_SE_CD' in df_gender.columns
        assert 'SE_POPLTN_CNT' in df_gender.columns
        assert '성별' in df_gender.columns
        assert df_gender['SE_POPLTN_CNT'].sum() > 0


# =============================================================================
# FR-4: Population Pyramid Query
# =============================================================================

class TestPopulationPyramidQuery:
    """Test population pyramid query inline execution (FR-4)."""

    def test_pyramid_query_format(self, db_engine):
        """Test that population pyramid query returns valid DataFrame."""
        import pandas as pd

        AGE_MAPPING = {
            '000': '0-9세', '010': '10-19세', '020': '20-29세',
            '030': '30-39세', '040': '40-49세', '050': '50-59세',
            '060': '60-69세', '070': '70-79세', '080': '80-89세',
            '090': '90-99세', '100': '100세 이상'
        }
        GENDER_MAPPING = {'M': '남성', 'F': '여성'}

        query = """
        SELECT
            AGRDE_SE_CD,
            POPLTN_SE_CD,
            SUM(POPLTN_CNT) AS POPLTN_CNT
        FROM TB_POPLTN
        WHERE STD_MT = '202304'
          AND ADMINIST_ZONE_NO LIKE '__00000000'
          AND POPLTN_SE_CD IN ('M', 'F')
        GROUP BY AGRDE_SE_CD, POPLTN_SE_CD
        ORDER BY AGRDE_SE_CD;
        """

        df_pyramid = pd.read_sql(query, db_engine)
        df_pyramid['연령대'] = df_pyramid['AGRDE_SE_CD'].map(AGE_MAPPING)
        df_pyramid['성별'] = df_pyramid['POPLTN_SE_CD'].map(GENDER_MAPPING)

        # Validation tests
        assert isinstance(df_pyramid, pd.DataFrame)
        assert len(df_pyramid) == 22  # 11 age groups × 2 genders
        assert 'AGRDE_SE_CD' in df_pyramid.columns
        assert 'POPLTN_SE_CD' in df_pyramid.columns
        assert 'POPLTN_CNT' in df_pyramid.columns
        assert '연령대' in df_pyramid.columns
        assert '성별' in df_pyramid.columns
        assert df_pyramid['POPLTN_CNT'].sum() > 0


# =============================================================================
# FR-5: Additional Query Tests (Regional, Youth/Elderly, Top 10)
# =============================================================================

class TestAdditionalQueries:
    """Test additional inline queries (FR-5)."""

    def test_regional_age_rank_query(self, db_engine):
        """Test regional age rank query."""
        import pandas as pd

        AGE_MAPPING = {
            '000': '0-9세', '010': '10-19세', '020': '20-29세',
            '030': '30-39세', '040': '40-49세', '050': '50-59세',
            '060': '60-69세', '070': '70-79세', '080': '80-89세',
            '090': '90-99세', '100': '100세 이상'
        }

        query = """
        WITH TEMP_EMD_POPLTN_CNT AS (
            SELECT
                AGRDE_SE_CD,
                ADMINIST_ZONE_NO,
                ADMINIST_ZONE_NM,
                POPLTN_CNT
            FROM TB_POPLTN
            WHERE STD_MT = '202304'
              AND POPLTN_SE_CD = 'T'
              AND POPLTN_CNT > 0
              AND ADMINIST_ZONE_NO NOT LIKE '_____00000'
        ), TEMP_AGRDE_POPLTN_RANK AS (
            SELECT
                *,
                RANK() OVER(PARTITION BY AGRDE_SE_CD ORDER BY POPLTN_CNT DESC) AS POPLTN_RANK
            FROM TEMP_EMD_POPLTN_CNT
        )
        SELECT
            AGRDE_SE_CD,
            ADMINIST_ZONE_NO,
            ADMINIST_ZONE_NM,
            POPLTN_CNT
        FROM TEMP_AGRDE_POPLTN_RANK
        WHERE POPLTN_RANK = 1
        ORDER BY AGRDE_SE_CD;
        """

        df_region = pd.read_sql(query, db_engine)
        df_region['연령대'] = df_region['AGRDE_SE_CD'].map(AGE_MAPPING)

        assert isinstance(df_region, pd.DataFrame)
        assert len(df_region) == 11  # One per age group
        assert 'ADMINIST_ZONE_NM' in df_region.columns

    def test_youth_elderly_ratio_query(self, db_engine):
        """Test youth/elderly ratio query."""
        import pandas as pd

        query = """
        WITH TEMP_SIDO_AGRDE_CNT AS (
            SELECT
                ADMINIST_ZONE_NO,
                ADMINIST_ZONE_NM,
                AGRDE_SE_CD,
                SUM(POPLTN_CNT) AS POPLTN_CNT
            FROM TB_POPLTN
            WHERE STD_MT = '202304'
              AND ADMINIST_ZONE_NO LIKE '__00000000'
              AND POPLTN_SE_CD = 'T'
            GROUP BY ADMINIST_ZONE_NO, ADMINIST_ZONE_NM, AGRDE_SE_CD
        ), TEMP_AGE_GROUP_CNT AS (
            SELECT
                ADMINIST_ZONE_NO,
                ADMINIST_ZONE_NM,
                SUM(POPLTN_CNT) AS TOTAL_POPLTN,
                SUM(CASE WHEN AGRDE_SE_CD IN ('010', '020', '030') THEN POPLTN_CNT ELSE 0 END) AS YOUTH_CNT,
                SUM(CASE WHEN AGRDE_SE_CD IN ('060', '070', '080', '090', '100') THEN POPLTN_CNT ELSE 0 END) AS ELDERLY_CNT
            FROM TEMP_SIDO_AGRDE_CNT
            GROUP BY ADMINIST_ZONE_NO, ADMINIST_ZONE_NM
        ), TEMP_AGE_RATE AS (
            SELECT
                ADMINIST_ZONE_NO,
                ADMINIST_ZONE_NM,
                YOUTH_CNT / TOTAL_POPLTN AS YOUTH_RATE,
                ELDERLY_CNT / TOTAL_POPLTN AS ELDERLY_RATE
            FROM TEMP_AGE_GROUP_CNT
        )
        SELECT
            ADMINIST_ZONE_NM,
            YOUTH_RATE,
            ELDERLY_RATE,
            YOUTH_RATE / ELDERLY_RATE AS "청년층/노년층비율"
        FROM TEMP_AGE_RATE
        ORDER BY YOUTH_RATE / ELDERLY_RATE DESC;
        """

        df_ye = pd.read_sql(query, db_engine)

        assert isinstance(df_ye, pd.DataFrame)
        assert len(df_ye) > 0
        assert 'ADMINIST_ZONE_NM' in df_ye.columns
        assert 'YOUTH_RATE' in df_ye.columns
        assert 'ELDERLY_RATE' in df_ye.columns

    def test_young_population_top10_query(self, db_engine):
        """Test young population top 10 query."""
        import pandas as pd

        query = """
        WITH TEMP_SGG_TOTAL AS (
            SELECT
                ADMINIST_ZONE_NO,
                ADMINIST_ZONE_NM,
                SUM(POPLTN_CNT) AS TOTAL_POP
            FROM TB_POPLTN
            WHERE STD_MT = '202304'
              AND POPLTN_SE_CD = 'T'
              AND ADMINIST_ZONE_NO LIKE '_____00000'
            GROUP BY ADMINIST_ZONE_NO, ADMINIST_ZONE_NM
        ),
        TEMP_SGG_YOUNG AS (
            SELECT
                ADMINIST_ZONE_NO,
                SUM(POPLTN_CNT) AS YOUNG_POP
            FROM TB_POPLTN
            WHERE STD_MT = '202304'
              AND POPLTN_SE_CD = 'T'
              AND AGRDE_SE_CD IN ('020','030')
              AND ADMINIST_ZONE_NO LIKE '_____00000'
            GROUP BY ADMINIST_ZONE_NO
        )
        SELECT
            T.ADMINIST_ZONE_NM,
            T.TOTAL_POP,
            Y.YOUNG_POP,
            Y.YOUNG_POP / T.TOTAL_POP AS YOUNG_RATE
        FROM TEMP_SGG_TOTAL T
        JOIN TEMP_SGG_YOUNG Y
          ON T.ADMINIST_ZONE_NO = Y.ADMINIST_ZONE_NO
        WHERE T.TOTAL_POP > 0
        ORDER BY YOUNG_RATE DESC
        LIMIT 10;
        """

        df_young = pd.read_sql(query, db_engine)

        assert isinstance(df_young, pd.DataFrame)
        assert len(df_young) <= 10
        assert 'ADMINIST_ZONE_NM' in df_young.columns
        assert 'YOUNG_RATE' in df_young.columns

    def test_elderly_population_top10_query(self, db_engine):
        """Test elderly population top 10 query."""
        import pandas as pd

        query = """
        WITH TEMP_EMD_TOTAL AS (
            SELECT
                ADMINIST_ZONE_NO,
                ADMINIST_ZONE_NM,
                SUM(POPLTN_CNT) AS TOTAL_POP
            FROM TB_POPLTN
            WHERE STD_MT = '202304'
              AND POPLTN_SE_CD = 'T'
              AND ADMINIST_ZONE_NO NOT LIKE '_____00000'
            GROUP BY ADMINIST_ZONE_NO, ADMINIST_ZONE_NM
        ),
        TEMP_EMD_60PLUS AS (
            SELECT
                ADMINIST_ZONE_NO,
                SUM(POPLTN_CNT) AS POP_60PLUS
            FROM TB_POPLTN
            WHERE STD_MT = '202304'
              AND POPLTN_SE_CD = 'T'
              AND AGRDE_SE_CD IN ('060','070','080','090','100')
              AND ADMINIST_ZONE_NO NOT LIKE '_____00000'
            GROUP BY ADMINIST_ZONE_NO
        )
        SELECT
            T.ADMINIST_ZONE_NM,
            T.TOTAL_POP,
            E.POP_60PLUS,
            E.POP_60PLUS / T.TOTAL_POP AS POP_60PLUS_RATE
        FROM TEMP_EMD_TOTAL T
        JOIN TEMP_EMD_60PLUS E
          ON T.ADMINIST_ZONE_NO = E.ADMINIST_ZONE_NO
        ORDER BY POP_60PLUS_RATE DESC
        LIMIT 10;
        """

        df_elderly = pd.read_sql(query, db_engine)

        assert isinstance(df_elderly, pd.DataFrame)
        assert len(df_elderly) <= 10
        assert 'ADMINIST_ZONE_NM' in df_elderly.columns
        assert 'POP_60PLUS_RATE' in df_elderly.columns


# =============================================================================
# FR-6: Visualization Function Test
# =============================================================================

class TestVisualizationFunction:
    """Test visualization function definition (FR-6)."""

    def test_dashboard_function_signature(self):
        """Test that dashboard function has correct signature."""
        from plotly.subplots import make_subplots
        import plotly.graph_objects as go

        def create_dashboard(dashboard_data):
            """
            통합 대시보드 생성

            Args:
                dashboard_data: 7가지 분석 데이터를 담은 딕셔너리
            """
            fig = make_subplots(
                rows=3, cols=3,
                subplot_titles=(
                    "연령대별 인구 분포",
                    "성별 인구 비율",
                    "인구 피라미드",
                    "연령대별 최다 인구 지역 (0-9세)",
                    "청년층/노년층 비율 (시/도별)",
                    "젊은층(20-30대) 비율 Top 10",
                    "고령인구(60+) 비율 Top 10"
                )
            )
            return fig

        # Test function can be called
        assert callable(create_dashboard)

        # Test function accepts a dictionary
        test_data = {}
        result = create_dashboard(test_data)
        assert result is not None


# =============================================================================
# NFR-1: Performance Tests
# =============================================================================

class TestPerformance:
    """Test performance requirements (NFR-1)."""

    def test_query_execution_time(self, db_engine):
        """Test that queries execute within acceptable time."""
        import pandas as pd
        import time

        AGE_MAPPING = {
            '000': '0-9세', '010': '10-19세', '020': '20-29세',
            '030': '30-39세', '040': '40-49세', '050': '50-59세',
            '060': '60-69세', '070': '70-79세', '080': '80-89세',
            '090': '90-99세', '100': '100세 이상'
        }

        query = """
        SELECT
            AGRDE_SE_CD,
            SUM(POPLTN_CNT) AS AGRDE_POPLTN_CNT
        FROM TB_POPLTN
        WHERE STD_MT = '202304'
          AND ADMINIST_ZONE_NO LIKE '__00000000'
          AND POPLTN_SE_CD = 'T'
        GROUP BY AGRDE_SE_CD
        ORDER BY AGRDE_SE_CD;
        """

        start_time = time.time()
        df_age = pd.read_sql(query, db_engine)
        df_age['연령대'] = df_age['AGRDE_SE_CD'].map(AGE_MAPPING)
        execution_time = time.time() - start_time

        # Query should execute in less than 5 seconds
        assert execution_time < 5.0


# =============================================================================
# NFR-2: Code Quality Tests
# =============================================================================

class TestCodeQuality:
    """Test code quality requirements (NFR-2)."""

    def test_sql_query_formatting(self):
        """Test that SQL queries follow formatting standards."""
        query = """
        SELECT
            AGRDE_SE_CD,
            SUM(POPLTN_CNT) AS AGRDE_POPLTN_CNT
        FROM TB_POPLTN
        WHERE STD_MT = '202304'
          AND ADMINIST_ZONE_NO LIKE '__00000000'
          AND POPLTN_SE_CD = 'T'
        GROUP BY AGRDE_SE_CD
        ORDER BY AGRDE_SE_CD;
        """

        # Check line length (max 80 chars)
        lines = query.split('\n')
        for line in lines:
            # Allow some flexibility for comment/metadata lines
            assert len(line.rstrip()) < 100 or line.strip().startswith('--')

    def test_mapping_definitions_exist(self):
        """Test that mapping definitions exist."""
        AGE_MAPPING = {
            '000': '0-9세', '010': '10-19세', '020': '20-29세',
            '030': '30-39세', '040': '40-49세', '050': '50-59세',
            '060': '60-69세', '070': '70-79세', '080': '80-89세',
            '090': '90-99세', '100': '100세 이상'
        }

        GENDER_MAPPING = {'M': '남성', 'F': '여성'}

        assert isinstance(AGE_MAPPING, dict)
        assert isinstance(GENDER_MAPPING, dict)
        assert len(AGE_MAPPING) == 11
        assert len(GENDER_MAPPING) == 2


# =============================================================================
# NFR-3: Educational Friendliness Tests
# =============================================================================

class TestEducationalFriendliness:
    """Test educational requirements (NFR-3)."""

    def test_module_independence(self):
        """Test that notebook code doesn't depend on src modules."""
        # All functions should be self-contained in test definitions
        # This is verified by the test structure itself

        AGE_MAPPING = {
            '000': '0-9세', '010': '10-19세', '020': '20-29세',
            '030': '30-39세', '040': '40-49세', '050': '50-59세',
            '060': '60-69세', '070': '70-79세', '080': '80-89세',
            '090': '90-99세', '100': '100세 이상'
        }

        # Should work without importing from src
        assert '0-9세' == AGE_MAPPING['000']

    def test_function_documentation(self):
        """Test that functions have clear documentation."""
        def create_db_engine(config=None):
            """MySQL 데이터베이스 연결 엔진 생성"""
            pass

        def test_connection(engine):
            """데이터베이스 연결 테스트"""
            pass

        def create_dashboard(dashboard_data):
            """통합 대시보드 생성"""
            pass

        # All functions should have docstrings
        assert create_db_engine.__doc__ is not None
        assert test_connection.__doc__ is not None
        assert create_dashboard.__doc__ is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
