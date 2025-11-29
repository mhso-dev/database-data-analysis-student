"""
Streamlit 기반 2023년 4월 전국 인구 분석 대시보드 (SPEC-REFACTOR-001)

이 애플리케이션은 MySQL의 TB_POPLTN 테이블 데이터를 이용하여
인구 통계를 시각화하는 대시보드를 제공합니다.

리팩토링 사항:
- SQL CTE 패턴 기반 데이터 조회
- pandas groupby 대신 SQL 집계 활용
- 쿼리별 최적화된 데이터 로드

실행 명령어:
    streamlit run app/streamlit/population_dashboard_refactored.py

브라우저에서 접속:
    http://localhost:8501
"""

import os
import sys
import pandas as pd
import plotly.express as px
import streamlit as st
from typing import Optional, Tuple, Dict, List
from dotenv import load_dotenv

try:
    import mysql.connector
except ImportError:
    st.error("mysql-connector-python이 설치되지 않았습니다.")
    st.stop()

# .env 파일에서 환경 변수 로드
load_dotenv()


# ============================================================================
# 1. 페이지 설정
# ============================================================================

st.set_page_config(
    page_title="인구 분석 대시보드 (리팩토링)",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS
st.markdown("""
<style>
    .metric-container {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .section-title {
        font-size: 24px;
        font-weight: bold;
        margin-top: 20px;
        margin-bottom: 10px;
        color: #1f77b4;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# 2. SQL 쿼리 헬퍼 함수 (IMPL-1)
# ============================================================================

@st.cache_data
def execute_sql_query(
    query: str,
    params: tuple = ()
) -> pd.DataFrame:
    """
    MySQL에서 SQL 쿼리를 실행하고 DataFrame으로 반환합니다.

    이 함수는 CTE 패턴을 포함한 모든 SQL 쿼리를 지원하며,
    파라미터화된 쿼리를 사용하여 SQL 인젝션을 방지합니다.

    Args:
        query: 실행할 SQL 쿼리 (CTE 패턴 포함 가능)
        params: 쿼리 파라미터 (SQL 인젝션 방지, 기본값: ())

    Returns:
        pd.DataFrame: 쿼리 결과. 오류 발생 시 빈 DataFrame 반환

    Examples:
        >>> df = execute_sql_query("SELECT * FROM TB_POPLTN WHERE STD_MT = %s", ('202304',))
        >>> df = execute_sql_query(cte_query, params=('020', 10))
    """
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', 'password'),
        'database': os.getenv('DB_NAME', 'analyze_db')
    }

    try:
        connection = mysql.connector.connect(**db_config)
        df = pd.read_sql(query, connection, params=params)
        connection.close()
        return df

    except mysql.connector.Error as err:
        st.error(f"데이터베이스 연결 오류: {err}")
        st.error("다음을 확인하세요:")
        st.error("1. Docker에서 MySQL이 실행 중인지 확인")
        st.error("2. .env 파일에 올바른 DB 접속 정보가 있는지 확인")
        st.error("3. TB_POPLTN 테이블이 존재하는지 확인")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"오류 발생: {e}")
        return pd.DataFrame()


# ============================================================================
# 3. 데이터 전처리 함수
# ============================================================================

def get_age_code_mapping() -> Dict[str, str]:
    """
    연령대 코드를 한글 텍스트로 매핑합니다.

    Returns:
        dict: 연령대 코드와 한글 설명의 매핑
            예: {'000': '0-9세', '010': '10-19세', ...}
    """
    return {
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


def get_gender_code_mapping() -> Dict[str, str]:
    """
    성별 코드를 한글 텍스트로 매핑합니다.

    Returns:
        dict: 성별 코드와 한글 설명의 매핑
    """
    return {
        'M': '남성',
        'F': '여성',
        'T': '전체'
    }


# ============================================================================
# 4. 연령대별 분석 함수 (FR-1, IMPL-2)
# ============================================================================

def analyze_age_group() -> pd.DataFrame:
    """
    연령대별 인구를 분석합니다.

    2023년 4월 전국 시/도 기준으로 연령대별 인구 합계와 비율을
    SQL CTE 패턴으로 계산합니다.

    SQL 쿼리 패턴: notebooks/sql/population_analysis.sql 1번 쿼리

    Returns:
        pd.DataFrame: 연령대별 통계 (AGRDE_SE_CD, POPLTN_CNT, ratio, age_group)
    """
    query = """
    WITH TEMP_AGRDE_POPLTN_CNT AS (
        SELECT
            AGRDE_SE_CD,
            SUM(POPLTN_CNT) AS AGRDE_POPLTN_CNT
        FROM TB_POPLTN
        WHERE STD_MT = '202304'
          AND ADMINIST_ZONE_NO LIKE '__00000000'
          AND POPLTN_SE_CD = 'T'
        GROUP BY AGRDE_SE_CD
    )
    SELECT
        AGRDE_SE_CD,
        AGRDE_POPLTN_CNT AS POPLTN_CNT,
        ROUND(
            AGRDE_POPLTN_CNT /
            SUM(AGRDE_POPLTN_CNT) OVER() * 100,
            2
        ) AS ratio
    FROM TEMP_AGRDE_POPLTN_CNT
    ORDER BY AGRDE_POPLTN_CNT DESC
    """

    df = execute_sql_query(query)

    if df.empty:
        return df

    # 연령대 코드를 한글로 매핑
    age_mapping = get_age_code_mapping()
    df['age_group'] = df['AGRDE_SE_CD'].map(age_mapping)

    return df


def plot_age_distribution(age_stats: pd.DataFrame) -> None:
    """
    연령대별 인구 분포 막대 그래프를 생성합니다.

    Args:
        age_stats: 연령대별 통계 DataFrame
    """
    if age_stats.empty:
        st.warning("데이터가 없습니다.")
        return

    fig = px.bar(
        age_stats,
        x='age_group',
        y='POPLTN_CNT',
        title='2023년 4월 연령대별 인구 분포',
        labels={
            'age_group': '연령대',
            'POPLTN_CNT': '인구수'
        },
        color='POPLTN_CNT',
        color_continuous_scale='Blues',
        text='POPLTN_CNT'
    )

    fig.update_traces(
        texttemplate='%{text:,.0f}',
        textposition='auto'
    )

    fig.update_layout(
        height=500,
        hovermode='x unified',
        template='plotly_white'
    )

    st.plotly_chart(fig, use_container_width=True)


def plot_age_ratio_pie(age_stats: pd.DataFrame) -> None:
    """
    연령대별 인구 비율 파이 차트를 생성합니다.

    Args:
        age_stats: 연령대별 통계 DataFrame
    """
    if age_stats.empty:
        st.warning("데이터가 없습니다.")
        return

    fig = px.pie(
        age_stats,
        values='POPLTN_CNT',
        names='age_group',
        title='2023년 4월 연령대별 인구 비율',
        labels={'POPLTN_CNT': '인구수'},
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_traces(
        hovertemplate='<b>%{label}</b><br>인구수: %{value:,.0f}<br>비율: %{percent:.1%}<extra></extra>'
    )

    fig.update_layout(height=500)

    st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# 5. 성별 분석 함수 (FR-2, IMPL-3)
# ============================================================================

def analyze_gender() -> pd.DataFrame:
    """
    성별 인구를 분석합니다.

    SQL UNPIVOT 패턴으로 남성/여성 인구를 계산합니다.

    SQL 쿼리 패턴: notebooks/sql/population_analysis.sql 4번 쿼리

    Returns:
        pd.DataFrame: 성별 통계
    """
    query = """
    WITH TEMP_SE_POPLTN_CNT AS (
        SELECT
            POPLTN_SE_CD,
            CASE WHEN POPLTN_SE_CD = 'M' THEN SUM(POPLTN_CNT)
                 ELSE 0 END AS MALE_POPLTN_CNT,
            CASE WHEN POPLTN_SE_CD = 'F' THEN SUM(POPLTN_CNT)
                 ELSE 0 END AS FEMALE_POPLTN_CNT
        FROM TB_POPLTN
        WHERE STD_MT='202304'
          AND ADMINIST_ZONE_NO LIKE '__00000000'
          AND POPLTN_SE_CD IN ('M', 'F')
        GROUP BY POPLTN_SE_CD
    ), TEMP_UNPIVOT_POPLTN_CNT AS (
        SELECT
            MAX(MALE_POPLTN_CNT) AS MALE_POPLTN_CNT,
            MAX(FEMALE_POPLTN_CNT) AS FEMALE_POPLTN_CNT
        FROM TEMP_SE_POPLTN_CNT
    )
    SELECT
        MALE_POPLTN_CNT,
        FEMALE_POPLTN_CNT,
        ROUND(
            MALE_POPLTN_CNT /
            (MALE_POPLTN_CNT + FEMALE_POPLTN_CNT) * 100,
            2
        ) AS male_ratio,
        ROUND(
            FEMALE_POPLTN_CNT /
            (MALE_POPLTN_CNT + FEMALE_POPLTN_CNT) * 100,
            2
        ) AS female_ratio
    FROM TEMP_UNPIVOT_POPLTN_CNT
    """

    df = execute_sql_query(query)

    if df.empty:
        return df

    # 결과 재구성 (기존 UI 호환)
    gender_stats = pd.DataFrame({
        'SEXDSTN_SE_CD': ['M', 'F'],
        'POPLTN_CNT': [
            df['MALE_POPLTN_CNT'].iloc[0],
            df['FEMALE_POPLTN_CNT'].iloc[0]
        ],
        'ratio': [
            df['male_ratio'].iloc[0],
            df['female_ratio'].iloc[0]
        ]
    })

    gender_mapping = get_gender_code_mapping()
    gender_stats['gender_label'] = gender_stats['SEXDSTN_SE_CD'].map(
        gender_mapping
    )

    return gender_stats


def plot_gender_distribution(gender_stats: pd.DataFrame) -> None:
    """
    성별 인구 분포 막대 그래프를 생성합니다.

    Args:
        gender_stats: 성별 통계 DataFrame
    """
    if gender_stats.empty:
        st.warning("데이터가 없습니다.")
        return

    fig = px.bar(
        gender_stats,
        x='gender_label',
        y='POPLTN_CNT',
        title='2023년 4월 성별 인구 분포',
        labels={
            'gender_label': '성별',
            'POPLTN_CNT': '인구수'
        },
        color='gender_label',
        color_discrete_map={'남성': '#636EFA', '여성': '#EF553B'},
        text='POPLTN_CNT'
    )

    fig.update_traces(
        texttemplate='%{text:,.0f}',
        textposition='auto'
    )

    fig.update_layout(
        height=500,
        hovermode='x unified',
        template='plotly_white',
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)


def plot_gender_ratio_pie(gender_stats: pd.DataFrame) -> None:
    """
    성별 인구 비율 파이 차트를 생성합니다.

    Args:
        gender_stats: 성별 통계 DataFrame
    """
    if gender_stats.empty:
        st.warning("데이터가 없습니다.")
        return

    fig = px.pie(
        gender_stats,
        values='POPLTN_CNT',
        names='gender_label',
        title='2023년 4월 성별 인구 비율',
        color_discrete_map={'남성': '#636EFA', '여성': '#EF553B'}
    )

    fig.update_traces(
        hovertemplate='<b>%{label}</b><br>인구수: %{value:,.0f}<br>비율: %{percent:.1%}<extra></extra>'
    )

    fig.update_layout(height=500)

    st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# 6. 지역별 연령대 분석 함수 (FR-3, IMPL-4)
# ============================================================================

def analyze_region_by_age(
    age_code: str = '020',
    top_n: int = 10
) -> pd.DataFrame:
    """
    읍/면/동 단위에서 연령대별 인구가 많은 지역을 분석합니다.

    SQL 윈도우 함수 RANK를 이용한 Top N 조회.
    파라미터화된 쿼리로 SQL 인젝션을 방지합니다.

    SQL 쿼리 패턴: notebooks/sql/population_analysis.sql 6번 쿼리

    Args:
        age_code: 분석할 연령대 코드 (기본값: '020' - 20-29세)
        top_n: 상위 N개 지역 (기본값: 10, 범위: 5-20)

    Returns:
        pd.DataFrame: 지역별 인구 데이터 (상위 top_n개)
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
          AND AGRDE_SE_CD = %s
        ORDER BY POPLTN_CNT DESC
    )
    SELECT
        AGRDE_SE_CD,
        ADMINIST_ZONE_NO,
        ADMINIST_ZONE_NM,
        POPLTN_CNT
    FROM TEMP_EMD_POPLTN_CNT
    ORDER BY POPLTN_CNT DESC
    LIMIT %s
    """

    return execute_sql_query(query, params=(age_code, top_n))


def plot_region_by_age(
    region_stats: pd.DataFrame,
    age_label: str = '20-29세'
) -> None:
    """
    지역별 인구 분포 막대 그래프를 생성합니다.

    Args:
        region_stats: 지역별 통계 DataFrame
        age_label: 연령대 레이블
    """
    if region_stats.empty:
        st.warning("데이터가 없습니다.")
        return

    fig = px.bar(
        region_stats,
        x='POPLTN_CNT',
        y='ADMINIST_ZONE_NM',
        orientation='h',
        title=f'2023년 4월 {age_label} 인구가 많은 지역 Top {len(region_stats)}',
        labels={
            'ADMINIST_ZONE_NM': '지역',
            'POPLTN_CNT': '인구수'
        },
        color='POPLTN_CNT',
        color_continuous_scale='Viridis',
        text='POPLTN_CNT'
    )

    fig.update_traces(
        texttemplate='%{text:,.0f}',
        textposition='auto'
    )

    fig.update_layout(
        height=500,
        hovermode='y unified',
        template='plotly_white',
        yaxis=dict(autorange='reversed')
    )

    st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# 7. 청년층/노년층 비율 분석 함수 (FR-4, IMPL-5)
# ============================================================================

def analyze_generation_ratio() -> pd.DataFrame:
    """
    시/도별 청년층/노년층 비율을 분석합니다.

    청년층: 010, 020, 030 (10-39세)
    노년층: 060, 070, 080, 090, 100 (60세 이상)

    SQL CASE 기반 집계로 비율을 계산합니다.

    SQL 쿼리 패턴: notebooks/sql/population_analysis.sql 청년층/노년층 비율 쿼리

    Returns:
        pd.DataFrame: 시/도별 청년층/노년층 비율 정보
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
          AND POPLTN_SE_CD ='T'
        GROUP BY ADMINIST_ZONE_NO, ADMINIST_ZONE_NM, AGRDE_SE_CD
    ), TEMP_AGE_GROUP_CNT AS (
        SELECT
            ADMINIST_ZONE_NO,
            ADMINIST_ZONE_NM,
            SUM(POPLTN_CNT) AS TOTAL_POPLTN,
            SUM(CASE WHEN AGRDE_SE_CD IN('010', '020', '030')
                     THEN POPLTN_CNT ELSE 0 END) AS youth_pop,
            SUM(CASE WHEN AGRDE_SE_CD IN('060', '070', '080', '090', '100')
                     THEN POPLTN_CNT ELSE 0 END) AS elderly_pop
        FROM TEMP_SIDO_AGRDE_CNT
        GROUP BY ADMINIST_ZONE_NO, ADMINIST_ZONE_NM
    )
    SELECT
        ADMINIST_ZONE_NO,
        ADMINIST_ZONE_NM,
        youth_pop,
        elderly_pop,
        CASE
            WHEN elderly_pop = 0 THEN 0
            ELSE ROUND(youth_pop / elderly_pop, 2)
        END AS ratio
    FROM TEMP_AGE_GROUP_CNT
    ORDER BY ratio DESC
    """

    df = execute_sql_query(query)

    if df.empty:
        return df

    # 청년층 > 노년층 플래그 추가
    df['high_youth'] = df['ratio'] >= 1.0

    return df


def plot_generation_ratio(generation_stats: pd.DataFrame) -> None:
    """
    청년층/노년층 비율 막대 그래프를 생성합니다.

    Args:
        generation_stats: 청년층/노년층 비율 DataFrame
    """
    if generation_stats.empty:
        st.warning("데이터가 없습니다.")
        return

    # 표시용 데이터 정렬
    display_data = generation_stats.head(10).copy()

    fig = px.bar(
        display_data,
        x='ratio',
        y='ADMINIST_ZONE_NM',
        orientation='h',
        title='2023년 4월 시/도별 청년층(10-39세) / 노년층(60세 이상) 비율',
        labels={
            'ADMINIST_ZONE_NM': '시/도',
            'ratio': '청년층/노년층 비율'
        },
        color='ratio',
        color_continuous_scale='RdYlGn',
        text='ratio'
    )

    fig.update_traces(
        texttemplate='%{text:.2f}',
        textposition='auto'
    )

    fig.update_layout(
        height=500,
        hovermode='y unified',
        template='plotly_white',
        yaxis=dict(autorange='reversed')
    )

    # 비율 = 1.0 라인 추가 (청년층과 노년층의 균형 지점)
    fig.add_vline(x=1.0, line_dash='dash', line_color='red', annotation_text='균형점(1.0)')

    st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# 8. 메인 앱 로직
# ============================================================================

def main():
    """
    Streamlit 애플리케이션의 메인 함수입니다.

    사이드바에서 분석 카테고리를 선택하면, 해당 분석 결과를 메인 영역에 표시합니다.
    """

    # 페이지 제목
    st.title("📊 2023년 4월 전국 인구 분석 대시보드 (SPEC-REFACTOR-001)")

    # 페이지 설명
    st.markdown("""
    이 대시보드는 2023년 4월 기준 **전국 인구 데이터**를 시각화합니다.

    **리팩토링 사항**:
    - SQL CTE 패턴 기반 데이터 조회로 코드 일관성 개선
    - pandas groupby 대신 SQL 집계 활용으로 성능 향상
    - 쿼리별 최적화된 데이터 로드

    **사이드바에서 분석 카테고리를 선택**하여 다양한 관점에서
    인구 통계를 분석할 수 있습니다.
    - 📈 연령대별 분석: 연령층 구성 파악
    - 👥 성별 분석: 남성/여성 비교
    - 📍 지역별 분석: 지역별 인구 분포
    - 👨‍👩‍👧 세대 비율 분석: 청년층과 노년층의 비율
    """)

    # 사이드바
    st.sidebar.title("🎯 분석 카테고리")

    # 분석 카테고리 선택
    category = st.sidebar.radio(
        "다음 중 분석할 카테고리를 선택하세요:",
        [
            "연령대별 분석",
            "성별 분석",
            "지역별 분석",
            "세대 비율 분석"
        ],
        help="각 카테고리별 인구 통계를 시각화합니다"
    )

    # 데이터 새로고침 버튼
    if st.sidebar.button("🔄 데이터 새로고침"):
        st.cache_data.clear()
        st.rerun()

    # ====================================================================
    # 선택된 카테고리별 분석
    # ====================================================================

    if category == "연령대별 분석":
        st.markdown("### 📈 2023년 4월 연령대별 인구 분석")
        st.markdown("전국 시/도 기준 연령대별 인구 현황입니다.")

        with st.spinner('데이터를 조회하는 중...'):
            age_stats = analyze_age_group()

        if age_stats.empty:
            st.error("데이터를 조회할 수 없습니다.")
            return

        # 메트릭 표시
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("총 인구수", f"{age_stats['POPLTN_CNT'].sum():,.0f}")
        with col2:
            st.metric("연령대 수", f"{len(age_stats)}")
        with col3:
            top_age = age_stats.loc[age_stats['POPLTN_CNT'].idxmax()]
            st.metric("최다 연령대", f"{top_age['age_group']} ({top_age['POPLTN_CNT']:,.0f}명)")

        # 차트
        st.subheader("인구 분포 및 비율")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("막대 그래프")
            plot_age_distribution(age_stats)

        with col2:
            st.subheader("파이 차트")
            plot_age_ratio_pie(age_stats)

        # 데이터 테이블
        st.subheader("📋 상세 데이터")
        display_cols = ['age_group', 'POPLTN_CNT', 'ratio']
        st.dataframe(
            age_stats[display_cols].rename(columns={
                'age_group': '연령대',
                'POPLTN_CNT': '인구수',
                'ratio': '비율(%)'
            }),
            use_container_width=True,
            hide_index=True
        )

    elif category == "성별 분석":
        st.markdown("### 👥 2023년 4월 성별 인구 분석")
        st.markdown("전국 시/도 기준 남성/여성 인구 현황입니다.")

        with st.spinner('데이터를 조회하는 중...'):
            gender_stats = analyze_gender()

        if gender_stats.empty:
            st.error("데이터를 조회할 수 없습니다.")
            return

        # 메트릭 표시
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("총 인구수", f"{gender_stats['POPLTN_CNT'].sum():,.0f}")
        with col2:
            male_pop = gender_stats[
                gender_stats['SEXDSTN_SE_CD'] == 'M'
            ]['POPLTN_CNT'].values
            male_pop = male_pop[0] if len(male_pop) > 0 else 0
            st.metric("남성 인구", f"{male_pop:,.0f}")
        with col3:
            female_pop = gender_stats[
                gender_stats['SEXDSTN_SE_CD'] == 'F'
            ]['POPLTN_CNT'].values
            female_pop = female_pop[0] if len(female_pop) > 0 else 0
            st.metric("여성 인구", f"{female_pop:,.0f}")

        # 차트
        st.subheader("인구 분포 및 비율")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("막대 그래프")
            plot_gender_distribution(gender_stats)

        with col2:
            st.subheader("파이 차트")
            plot_gender_ratio_pie(gender_stats)

        # 데이터 테이블
        st.subheader("📋 상세 데이터")
        display_cols = ['gender_label', 'POPLTN_CNT', 'ratio']
        st.dataframe(
            gender_stats[display_cols].rename(columns={
                'gender_label': '성별',
                'POPLTN_CNT': '인구수',
                'ratio': '비율(%)'
            }),
            use_container_width=True,
            hide_index=True
        )

    elif category == "지역별 분석":
        st.markdown("### 📍 2023년 4월 읍/면/동별 인구 분석")
        st.markdown("읍/면/동 단위에서 연령대별 인구가 가장 많은 지역을 분석합니다.")

        # 인터랙티브 필터
        col1, col2 = st.columns(2)

        with col1:
            # 연령대 선택
            age_mapping = get_age_code_mapping()
            age_code = st.selectbox(
                "분석할 연령대를 선택하세요:",
                options=list(age_mapping.keys()),
                format_func=lambda x: age_mapping[x],
                index=2  # 기본값: 020 (20-29세)
            )
            age_label = age_mapping[age_code]

        with col2:
            # Top N 슬라이더
            top_n = st.slider(
                "표시할 지역 개수:",
                min_value=5,
                max_value=20,
                value=10,
                step=1
            )

        with st.spinner('데이터를 조회하는 중...'):
            region_stats = analyze_region_by_age(age_code, top_n)

        if region_stats.empty:
            st.warning("해당 연령대의 데이터가 없습니다.")
        else:
            # 메트릭
            st.metric("총 지역 수", len(region_stats))

            # 차트
            st.subheader(f"{age_label} 인구가 많은 지역")
            plot_region_by_age(region_stats, age_label)

            # 데이터 테이블
            st.subheader("📋 상세 데이터")
            display_stats = region_stats.copy()
            display_stats['순위'] = range(1, len(display_stats) + 1)
            st.dataframe(
                display_stats[['순위', 'ADMINIST_ZONE_NM', 'POPLTN_CNT']].rename(columns={
                    'ADMINIST_ZONE_NM': '지역명',
                    'POPLTN_CNT': '인구수'
                }),
                use_container_width=True,
                hide_index=True
            )

    elif category == "세대 비율 분석":
        st.markdown("### 👨‍👩‍👧 2023년 4월 시/도별 청년층/노년층 비율 분석")
        st.markdown("""
        **청년층**: 10-39세 (010, 020, 030)

        **노년층**: 60세 이상 (060, 070, 080, 090, 100)

        **청년층/노년층 비율 > 1.0** = 청년층이 많은 지역
        """)

        with st.spinner('데이터를 조회하는 중...'):
            generation_stats = analyze_generation_ratio()

        if generation_stats.empty:
            st.error("데이터를 조회할 수 없습니다.")
            return

        # 메트릭
        high_youth_count = generation_stats[generation_stats['high_youth']].shape[0]

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("시/도 개수", len(generation_stats))
        with col2:
            st.metric("청년층 > 노년층 지역", high_youth_count)
        with col3:
            avg_ratio = generation_stats['ratio'].mean()
            st.metric("평균 비율", f"{avg_ratio:.2f}")

        # 차트
        st.subheader("청년층/노년층 비율")
        plot_generation_ratio(generation_stats)

        # 데이터 테이블
        st.subheader("📋 전체 데이터")
        display_stats = generation_stats.copy()
        display_stats['청년층 > 노년층'] = display_stats['high_youth'].apply(
            lambda x: '✓' if x else ''
        )
        st.dataframe(
            display_stats[[
                'ADMINIST_ZONE_NM',
                'youth_pop',
                'elderly_pop',
                'ratio',
                '청년층 > 노년층'
            ]].rename(columns={
                'ADMINIST_ZONE_NM': '시/도',
                'youth_pop': '청년층(10-39세)',
                'elderly_pop': '노년층(60세+)',
                'ratio': '비율'
            }),
            use_container_width=True,
            hide_index=True
        )

    # 푸터
    st.markdown("---")
    st.markdown("""
    **📝 주의사항**
    - 이 대시보드는 2023년 4월 기준 데이터를 사용합니다.
    - 데이터 출처: TB_POPLTN 테이블 (MySQL)
    - 모든 인구수는 정수로 표시됩니다.
    - 리팩토링: SPEC-REFACTOR-001에 따라 SQL CTE 패턴으로 구현되었습니다.
    """)


if __name__ == "__main__":
    main()
