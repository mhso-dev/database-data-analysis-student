"""
Streamlit 기반 2023년 4월 전국 인구 분석 대시보드 (SPEC-STLIT-002)

이 애플리케이션은 MySQL의 TB_POPLTN 테이블 데이터를 이용하여
인구 통계를 시각화하는 대시보드를 제공합니다.

실행 명령어:
    streamlit run app/streamlit/population_dashboard.py

또는 포트를 지정하여 실행:
    streamlit run app/streamlit/population_dashboard.py --server.port 8501

브라우저에서 접속:
    http://localhost:8501
"""

import os
import sys
import pandas as pd
import plotly.express as px
import mysql.connector
import streamlit as st
from typing import Optional, Tuple, Dict, List
from dotenv import load_dotenv

# .env 파일에서 환경 변수 로드
load_dotenv()


# ============================================================================
# 1. 페이지 설정
# ============================================================================

st.set_page_config(
    page_title="인구 분석 대시보드",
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
# 2. 데이터 로드 함수 (캐싱 적용)
# ============================================================================

@st.cache_data
def load_population_data() -> Optional[pd.DataFrame]:
    """
    MySQL 데이터베이스에서 2023년 4월 인구 데이터를 로드합니다.

    데이터는 @st.cache_data 데코레이터를 사용하여 캐시되므로,
    앱 재실행 시 자동으로 로드됩니다.

    환경 변수:
        DB_HOST: 데이터베이스 호스트 (기본값: localhost)
        DB_PORT: 데이터베이스 포트 (기본값: 3306)
        DB_USER: 데이터베이스 사용자 (기본값: root)
        DB_PASSWORD: 데이터베이스 비밀번호 (기본값: password)
        DB_NAME: 데이터베이스 이름 (기본값: analyze_db)

    Returns:
        pd.DataFrame: TB_POPLTN 테이블의 모든 데이터
            - STD_MT: 기준 월 (202304)
            - ADMINIST_ZONE_NO: 행정 구역 코드
            - ADMINIST_ZONE_NM: 행정 구역 명
            - AGRDE_SE_CD: 연령대 코드 (000, 010, 020, ...)
            - POPLTN_SE_CD: 인구 구분 (T: 전체, M: 남성, F: 여성)
            - SEXDSTN_SE_CD: 성별 코드
            - POPLTN_CNT: 인구수
    """
    # 환경 변수에서 데이터베이스 접속 정보를 읽습니다
    # (하드코딩하지 않고 .env 파일 사용)
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', 'password'),
        'database': os.getenv('DB_NAME', 'analyze_db')
    }

    try:
        # MySQL에 연결합니다
        connection = mysql.connector.connect(**db_config)

        # SQL 쿼리: 2023년 4월 인구 데이터 조회
        query = "SELECT * FROM TB_POPLTN WHERE STD_MT = '202304'"

        # pandas의 read_sql을 사용하여 데이터를 DataFrame으로 로드합니다
        df = pd.read_sql(query, connection)
        connection.close()

        return df

    except mysql.connector.Error as err:
        # 데이터베이스 연결 오류가 발생한 경우 에러 메시지를 표시합니다
        st.error(f"데이터베이스 연결 오류: {err}")
        st.error("다음을 확인하세요:")
        st.error("1. Docker에서 MySQL이 실행 중인지 확인")
        st.error("2. .env 파일에 올바른 DB 접속 정보가 있는지 확인")
        st.error("3. TB_POPLTN 테이블이 존재하는지 확인")
        return None
    except Exception as e:
        st.error(f"오류 발생: {e}")
        return None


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


def filter_by_administrative_zone(df: pd.DataFrame, zone_type: str = 'sido') -> pd.DataFrame:
    """
    행정 구역별로 데이터를 필터링합니다.

    Args:
        df: 입력 DataFrame
        zone_type: 행정 구역 타입
            - 'sido': 시/도 단위 (8자리 코드의 마지막 6자리가 000000)
            - 'emd': 읍/면/동 단위 (그 외)

    Returns:
        pd.DataFrame: 필터링된 데이터
    """
    if zone_type == 'sido':
        # 시/도 단위: ADMINIST_ZONE_NO가 뒤에 000000으로 끝남
        # 예: 11000000 (서울), 26000000 (부산)
        return df[df['ADMINIST_ZONE_NO'].astype(str).str[-6:] == '000000']
    else:
        # 읍/면/동 단위: 시/도 단위가 아닌 모든 지역
        return df[~df['ADMINIST_ZONE_NO'].astype(str).str[-6:].eq('000000')]


def filter_by_population_type(df: pd.DataFrame, popltn_se_cd: str = 'T') -> pd.DataFrame:
    """
    인구 구분별로 데이터를 필터링합니다.

    Args:
        df: 입력 DataFrame
        popltn_se_cd: 인구 구분 코드
            - 'T': 전체 인구 (기본값)
            - 'M': 남성
            - 'F': 여성

    Returns:
        pd.DataFrame: 필터링된 데이터
    """
    return df[df['POPLTN_SE_CD'] == popltn_se_cd]


# ============================================================================
# 4. 연령대별 분석 함수 (FR-3)
# ============================================================================

def analyze_age_group(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    연령대별 인구를 분석합니다.

    2023년 4월 전국 시/도 기준으로 연령대별 인구 합계와 비율을 계산합니다.

    Args:
        df: 입력 DataFrame

    Returns:
        tuple: (연령대별 통계 DataFrame, 비율 DataFrame)
    """
    # 시/도 단위로 필터링
    df_sido = filter_by_administrative_zone(df, 'sido')

    # 전체 인구만 추출
    df_total = filter_by_population_type(df_sido, 'T')

    # 연령대별 인구 합계
    age_stats = df_total.groupby('AGRDE_SE_CD').agg({
        'POPLTN_CNT': 'sum'
    }).reset_index()

    age_stats = age_stats.sort_values('POPLTN_CNT', ascending=False)

    # 연령대 코드를 한글로 매핑
    age_mapping = get_age_code_mapping()
    age_stats['age_group'] = age_stats['AGRDE_SE_CD'].map(age_mapping)

    # 인구 비율 계산
    total_population = age_stats['POPLTN_CNT'].sum()
    age_stats['ratio'] = (age_stats['POPLTN_CNT'] / total_population * 100).round(2)

    return age_stats, df_total


def plot_age_distribution(age_stats: pd.DataFrame) -> None:
    """
    연령대별 인구 분포 막대 그래프를 생성합니다.

    Args:
        age_stats: 연령대별 통계 DataFrame
    """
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
# 5. 성별 분석 함수 (FR-4)
# ============================================================================

def analyze_gender(df: pd.DataFrame) -> pd.DataFrame:
    """
    성별 인구를 분석합니다.

    Args:
        df: 입력 DataFrame

    Returns:
        pd.DataFrame: 성별 통계 (남성, 여성의 인구수와 비율)
    """
    # 시/도 단위로 필터링
    df_sido = filter_by_administrative_zone(df, 'sido')

    # 성별 인구 합계 (남성, 여성)
    gender_stats = df_sido[df_sido['SEXDSTN_SE_CD'].isin(['M', 'F'])].groupby('SEXDSTN_SE_CD').agg({
        'POPLTN_CNT': 'sum'
    }).reset_index()

    # 성별 코드를 한글로 매핑
    gender_mapping = get_gender_code_mapping()
    gender_stats['gender_label'] = gender_stats['SEXDSTN_SE_CD'].map(gender_mapping)

    # 인구 비율 계산
    total_population = gender_stats['POPLTN_CNT'].sum()
    gender_stats['ratio'] = (gender_stats['POPLTN_CNT'] / total_population * 100).round(2)

    return gender_stats


def plot_gender_distribution(gender_stats: pd.DataFrame) -> None:
    """
    성별 인구 분포 막대 그래프를 생성합니다.

    Args:
        gender_stats: 성별 통계 DataFrame
    """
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
# 6. 지역별 연령대 분석 함수 (FR-5)
# ============================================================================

def analyze_region_by_age(df: pd.DataFrame, age_code: str = '020', top_n: int = 10) -> pd.DataFrame:
    """
    읍/면/동 단위에서 연령대별 인구가 많은 지역을 분석합니다.

    Args:
        df: 입력 DataFrame
        age_code: 분석할 연령대 코드 (기본값: '020' - 20-29세)
        top_n: 상위 N개 지역 (기본값: 10)

    Returns:
        pd.DataFrame: 지역별 인구 데이터 (상위 top_n개)
    """
    # 읍/면/동 단위로 필터링
    df_emd = filter_by_administrative_zone(df, 'emd')

    # 해당 연령대와 전체 인구로 필터링
    df_filtered = df_emd[
        (df_emd['AGRDE_SE_CD'] == age_code) &
        (df_emd['POPLTN_SE_CD'] == 'T')
    ]

    # 지역별 인구 합계
    region_stats = df_filtered.groupby('ADMINIST_ZONE_NM').agg({
        'POPLTN_CNT': 'sum'
    }).reset_index()

    # 상위 top_n개 지역
    region_stats = region_stats.nlargest(top_n, 'POPLTN_CNT').reset_index(drop=True)

    return region_stats


def plot_region_by_age(region_stats: pd.DataFrame, age_label: str = '20-29세') -> None:
    """
    지역별 인구 분포 막대 그래프를 생성합니다.

    Args:
        region_stats: 지역별 통계 DataFrame
        age_label: 연령대 레이블
    """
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
# 7. 청년층/노년층 비율 분석 함수 (FR-6)
# ============================================================================

def analyze_generation_ratio(df: pd.DataFrame) -> pd.DataFrame:
    """
    시/도별 청년층/노년층 비율을 분석합니다.

    청년층: 010, 020, 030 (10-39세)
    노년층: 060, 070, 080, 090, 100 (60세 이상)

    Args:
        df: 입력 DataFrame

    Returns:
        pd.DataFrame: 시/도별 청년층/노년층 비율 정보
    """
    # 시/도 단위로 필터링
    df_sido = filter_by_administrative_zone(df, 'sido')

    # 전체 인구만 추출
    df_total = filter_by_population_type(df_sido, 'T')

    # 청년층 (010, 020, 030)
    youth_ages = ['010', '020', '030']
    df_youth = df_total[df_total['AGRDE_SE_CD'].isin(youth_ages)]
    youth_stats = df_youth.groupby('ADMINIST_ZONE_NM')['POPLTN_CNT'].sum().reset_index()
    youth_stats.columns = ['ADMINIST_ZONE_NM', 'youth_pop']

    # 노년층 (060, 070, 080, 090, 100)
    elderly_ages = ['060', '070', '080', '090', '100']
    df_elderly = df_total[df_total['AGRDE_SE_CD'].isin(elderly_ages)]
    elderly_stats = df_elderly.groupby('ADMINIST_ZONE_NM')['POPLTN_CNT'].sum().reset_index()
    elderly_stats.columns = ['ADMINIST_ZONE_NM', 'elderly_pop']

    # 병합
    generation_stats = pd.merge(youth_stats, elderly_stats, on='ADMINIST_ZONE_NM', how='outer')

    # 결측치 처리
    generation_stats = generation_stats.fillna(0)
    generation_stats['youth_pop'] = generation_stats['youth_pop'].astype(int)
    generation_stats['elderly_pop'] = generation_stats['elderly_pop'].astype(int)

    # 청년층/노년층 비율 계산
    generation_stats['ratio'] = (
        generation_stats['youth_pop'] / generation_stats['elderly_pop'].replace(0, 1)
    ).round(2)

    # 비율이 1.0 이상인 경우 표시
    generation_stats['high_youth'] = generation_stats['ratio'] >= 1.0

    # 정렬
    generation_stats = generation_stats.sort_values('ratio', ascending=False)

    return generation_stats


def plot_generation_ratio(generation_stats: pd.DataFrame) -> None:
    """
    청년층/노년층 비율 막대 그래프를 생성합니다.

    Args:
        generation_stats: 청년층/노년층 비율 DataFrame
    """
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
    st.title("📊 2023년 4월 전국 인구 분석 대시보드")

    # 페이지 설명
    st.markdown("""
    이 대시보드는 2023년 4월 기준 **전국 인구 데이터**를 시각화합니다.

    **사이드바에서 분석 카테고리를 선택**하여 다양한 관점에서 인구 통계를 분석할 수 있습니다.
    - 📈 연령대별 분석: 연령층 구성 파악
    - 👥 성별 분석: 남성/여성 비교
    - 📍 지역별 분석: 지역별 인구 분포
    - 👨‍👩‍👧 세대 비율 분석: 청년층과 노년층의 비율
    """)

    # 데이터 로드
    with st.spinner('데이터를 로드하는 중...'):
        df = load_population_data()

    if df is None or df.empty:
        st.error("데이터를 로드할 수 없습니다. 위의 오류 메시지를 확인하세요.")
        return

    # 데이터 로드 성공 메시지
    st.success(f"✓ 데이터 로드 완료: {len(df):,}개 행")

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

    # 사이드바에 데이터 정보 표시
    st.sidebar.markdown("---")
    st.sidebar.markdown("**📊 데이터 정보**")
    st.sidebar.info(f"""
    - 기준월: 2023년 4월
    - 전체 행 수: {len(df):,}
    - 시/도 개수: {df[df['ADMINIST_ZONE_NO'].astype(str).str[-6:] == '000000'].shape[0]}
    - 연령대: 11개 (0-9세 ~ 100세 이상)
    """)

    # ====================================================================
    # 선택된 카테고리별 분석
    # ====================================================================

    if category == "연령대별 분석":
        st.markdown("### 📈 2023년 4월 연령대별 인구 분석")
        st.markdown("전국 시/도 기준 연령대별 인구 현황입니다.")

        age_stats, _ = analyze_age_group(df)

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

        gender_stats = analyze_gender(df)

        # 메트릭 표시
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("총 인구수", f"{gender_stats['POPLTN_CNT'].sum():,.0f}")
        with col2:
            male_pop = gender_stats[gender_stats['SEXDSTN_SE_CD'] == 'M']['POPLTN_CNT'].values[0] if len(gender_stats[gender_stats['SEXDSTN_SE_CD'] == 'M']) > 0 else 0
            st.metric("남성 인구", f"{male_pop:,.0f}")
        with col3:
            female_pop = gender_stats[gender_stats['SEXDSTN_SE_CD'] == 'F']['POPLTN_CNT'].values[0] if len(gender_stats[gender_stats['SEXDSTN_SE_CD'] == 'F']) > 0 else 0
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

        region_stats = analyze_region_by_age(df, age_code, top_n)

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

        generation_stats = analyze_generation_ratio(df)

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
        display_stats['청년층 > 노년층'] = display_stats['high_youth'].apply(lambda x: '✓' if x else '')
        st.dataframe(
            display_stats[['ADMINIST_ZONE_NM', 'youth_pop', 'elderly_pop', 'ratio', '청년층 > 노년층']].rename(columns={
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
    """)


if __name__ == "__main__":
    main()
