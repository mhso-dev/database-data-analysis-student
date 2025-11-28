"""
SQL query functions for population data analysis.

This module provides functions to execute SQL queries on population data
and return results as pandas DataFrames.

Features:
- Age distribution analysis across regions
- Gender distribution analysis
- Population pyramid visualization data
- Regional and temporal analysis
- Top 10 region rankings for specific demographics

@SPEC:SQL-002 → @CODE:SQL-001
"""

import pandas as pd
from sqlalchemy.engine import Engine
import logging

logger = logging.getLogger(__name__)


# Age group mapping for display
AGE_MAPPING = {
    '000': '0-9세',
    '010': '10-19세',
    '020': '20-29세',
    '030': '30-39세',
    '040': '40-49세',
    '050': '50-59세',
    '060': '60-69세',
    '070': '70-79세',
    '080': '80-89세',
    '090': '90-99세',
    '100': '100세 이상'
}

# Gender mapping
GENDER_MAPPING = {
    'M': '남성',
    'F': '여성'
}


def get_age_distribution(engine: Engine) -> pd.DataFrame:
    """
    Get population distribution by age group across all regions.

    Query: Age group summary (시/도 기준 연령대별 인구)

    Args:
        engine: SQLAlchemy Engine object

    Returns:
        DataFrame with columns: AGRDE_SE_CD, AGRDE_POPLTN_CNT, 연령대
    """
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

    df = pd.read_sql(query, engine)

    # Add age group names
    df['연령대'] = df['AGRDE_SE_CD'].map(AGE_MAPPING)

    return df


def get_gender_distribution(engine: Engine) -> pd.DataFrame:
    """
    Get population distribution by gender (male/female).

    Query: Gender summary (시/도 기준 성별 인구)

    Args:
        engine: SQLAlchemy Engine object

    Returns:
        DataFrame with columns: POPLTN_SE_CD, SE_POPLTN_CNT, 성별
    """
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

    df = pd.read_sql(query, engine)

    # Add gender names
    df['성별'] = df['POPLTN_SE_CD'].map(GENDER_MAPPING)

    return df


def get_population_pyramid(engine: Engine) -> pd.DataFrame:
    """
    Get population by age group and gender (for pyramid chart).

    Query: Age × Gender breakdown (연령대별 성별 인구)

    Args:
        engine: SQLAlchemy Engine object

    Returns:
        DataFrame with columns: AGRDE_SE_CD, POPLTN_SE_CD, POPLTN_CNT, 연령대, 성별
    """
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

    df = pd.read_sql(query, engine)

    # Add human-readable labels
    df['연령대'] = df['AGRDE_SE_CD'].map(AGE_MAPPING)
    df['성별'] = df['POPLTN_SE_CD'].map(GENDER_MAPPING)

    return df


def get_regional_age_rank(engine: Engine) -> pd.DataFrame:
    """
    Get top region by population for each age group using window functions.

    Query: Regional ranking by age group (연령대별 인구 최다 지역)
    Uses: CTE, RANK() OVER (PARTITION BY ... ORDER BY ...)

    Args:
        engine: SQLAlchemy Engine object

    Returns:
        DataFrame with top region per age group
    """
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

    df = pd.read_sql(query, engine)

    # Add age group names
    df['연령대'] = df['AGRDE_SE_CD'].map(AGE_MAPPING)

    return df


def get_youth_elderly_ratio(engine: Engine) -> pd.DataFrame:
    """
    Get youth (10-30s) vs elderly (60+) ratio by region.

    Query: Youth/Elderly ratio by region (시/도별 청년층/노년층 비율)
    Uses: CTE, CASE WHEN, aggregate functions

    Args:
        engine: SQLAlchemy Engine object

    Returns:
        DataFrame with region names and youth/elderly rates
    """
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

    df = pd.read_sql(query, engine)

    return df


def get_young_population_top10(engine: Engine) -> pd.DataFrame:
    """
    Get Top 10 regions with highest youth (20-30s) population ratio.

    Query: Young population ratio top 10 by region (지역별 젊은층 비율 Top 10)
    Uses: CTE, JOIN

    Args:
        engine: SQLAlchemy Engine object

    Returns:
        DataFrame with top 10 regions and their youth rates
    """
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

    df = pd.read_sql(query, engine)

    return df


def get_elderly_population_top10(engine: Engine) -> pd.DataFrame:
    """
    Get Top 10 regions with highest elderly (60+) population ratio.

    Query: Elderly population ratio top 10 by region (지역별 고령인구 비율 Top 10)
    Uses: CTE, JOIN

    Args:
        engine: SQLAlchemy Engine object

    Returns:
        DataFrame with top 10 regions and their elderly rates
    """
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

    df = pd.read_sql(query, engine)

    return df
