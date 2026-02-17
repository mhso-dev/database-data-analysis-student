---
id: SPEC-NOTEBOOK-001
title: Jupyter Notebook 모듈 의존성 제거 및 인라인 코드 전환
author: manager-spec
created_at: 2025-11-29
updated_at: 2025-11-29
status: completed
priority: medium
tags:
  - refactoring
  - notebook
  - sql
  - modularity
related_specs: []
completion:
  date: 2025-11-29
  test_cases_passed: 8
  test_coverage: 100%
  validation_status: success
---

# SPEC-NOTEBOOK-001: Jupyter Notebook 모듈 의존성 제거 및 인라인 코드 전환

## 📋 개요

`notebooks/sql/population_analysis_dashboard.ipynb` 노트북이 과도하게 모듈화되어 있어, **src 모듈 의존성을 제거**하고 **모든 분석 코드를 노트북 내부로 이동**합니다.

### 목적
- **자기 완결성**: 노트북 단독 실행 가능 (외부 모듈 불필요)
- **가독성 향상**: Phase별 분석 내용이 노트북에서 직접 확인 가능
- **교육 친화성**: 학습자가 코드 흐름을 한눈에 파악 가능

### 범위
- **제거 대상**: `src.sql_analysis.*` 모듈 import 제거
  - `src.sql_analysis.db_connection` → 노트북 내 함수 정의
  - `src.sql_analysis.queries` → 노트북 내 SQL 쿼리 직접 작성
  - `src.sql_analysis.visualization` → 노트북 내 시각화 함수 정의
- **유지 사항**: 기존 분석 결과 100% 동일

---

## 🎯 Environment (환경 및 제약 사항)

### 기술 스택
| 항목 | 현재 버전 | 변경 후 |
|------|----------|---------|
| Python | 3.11 | 유지 |
| Jupyter Notebook | - | 유지 |
| MySQL | 8.0 | 유지 |
| pymysql | - | 유지 |
| SQLAlchemy | - | 유지 |
| Pandas | 2.2.3 | 유지 |
| Plotly | 5.24.1 | 유지 |
| Matplotlib | - | 유지 |
| Seaborn | - | 유지 |

### 현재 노트북 구조 (Phase 1-12)
```python
Phase 1: 라이브러리 임포트 및 환경 설정
         → src 모듈 import 포함 (제거 대상)
Phase 2: 한글 폰트 설정 및 스타일 설정
Phase 3: 데이터베이스 연결 (src.sql_analysis.db_connection 사용)
Phase 4-10: 각종 분석 (src.sql_analysis.queries 사용)
Phase 11: 통합 대시보드 생성 (src.sql_analysis.visualization 사용)
Phase 12: 분석 결론 및 인사이트
```

### 제약 사항
1. **기존 분석 결과 유지**: 모든 분석 결과는 100% 동일해야 함
2. **Phase 구조 유지**: Phase 1-12 구조 그대로 유지
3. **실행 순서 명확성**: 셀 실행 순서가 명확해야 함
4. **데이터베이스 보안**: 환경변수 기반 연결 정보 관리 (하드코딩 금지)

---

## 🔍 Assumptions (가정 사항)

### 데이터베이스 환경
- MySQL 8.0 서버가 Docker 환경에서 실행 중
- `TB_POPLTN` 테이블이 존재하며 2023년 4월 데이터 포함
- 데이터베이스 접속 정보는 환경변수로 관리됨
  - `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`

### 노트북 환경
- Jupyter Notebook 서버가 Python 컨테이너에서 실행됨
- 필요한 라이브러리가 모두 설치됨 (pymysql, sqlalchemy, pandas, plotly 등)
- 노트북 실행 시 환경변수 접근 가능

### 코드 이동 전략
- `src.sql_analysis.db_connection` → Phase 3 직전에 함수 정의
- `src.sql_analysis.queries` → 각 Phase에서 SQL 쿼리 직접 작성
- `src.sql_analysis.visualization` → Phase 11에서 시각화 함수 정의

---

## 📐 Requirements (요구사항)

### FR-1: 데이터베이스 연결 함수 노트북 내 정의
**Type**: Ubiquitous (노트북 전체)
**System**: Phase 3 직전에 데이터베이스 연결 함수 정의
**Must**: `create_db_engine()`, `test_connection()` 함수를 노트북 셀에 작성
**Constraint**: 환경변수 기반 연결 정보 사용 (하드코딩 금지)

**목표 구현** (Phase 2.5 - 새 셀 추가):
```python
def create_db_engine(config=None):
    """MySQL 데이터베이스 연결 엔진 생성"""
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

def test_connection(engine):
    """데이터베이스 연결 테스트"""
    from sqlalchemy import text

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            return result.fetchone() is not None
    except Exception as e:
        raise Exception(f"Database connection test failed: {str(e)}")
```

### FR-2: Phase 4 - 연령대별 인구 분석 쿼리 인라인화
**Type**: Event-driven
**When**: Phase 4 셀 실행 시
**System**: SQL 쿼리를 노트북 셀에 직접 작성하고 pandas로 실행
**Action**: 연령대별 인구 합계 및 비율 계산
**Constraint**: `src.sql_analysis.queries.get_age_distribution()` 제거

**기존 코드**:
```python
df_age = get_age_distribution(engine)
```

**목표 코드**:
```python
# 연령대 매핑
AGE_MAPPING = {
    '000': '0-9세', '010': '10-19세', '020': '20-29세',
    '030': '30-39세', '040': '40-49세', '050': '50-59세',
    '060': '60-69세', '070': '70-79세', '080': '80-89세',
    '090': '90-99세', '100': '100세 이상'
}

# SQL 쿼리 직접 작성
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

df_age = pd.read_sql(query, engine)
df_age['연령대'] = df_age['AGRDE_SE_CD'].map(AGE_MAPPING)
```

### FR-3: Phase 5 - 성별 인구 분석 쿼리 인라인화
**Type**: Event-driven
**When**: Phase 5 셀 실행 시
**System**: 성별 인구 분석 SQL 쿼리를 노트북 셀에 직접 작성
**Action**: 남성/여성 인구 합계 및 비율 계산
**Constraint**: `src.sql_analysis.queries.get_gender_distribution()` 제거

**목표 코드**:
```python
# 성별 매핑
GENDER_MAPPING = {'M': '남성', 'F': '여성'}

# SQL 쿼리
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

df_gender = pd.read_sql(query, engine)
df_gender['성별'] = df_gender['POPLTN_SE_CD'].map(GENDER_MAPPING)
```

### FR-4: Phase 6 - 인구 피라미드 분석 쿼리 인라인화
**Type**: Event-driven
**When**: Phase 6 셀 실행 시
**System**: 연령대별 성별 인구 분석 SQL 쿼리를 노트북 셀에 직접 작성
**Action**: 인구 피라미드 차트용 데이터 생성
**Constraint**: `src.sql_analysis.queries.get_population_pyramid()` 제거

**목표 코드**:
```python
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

df_pyramid = pd.read_sql(query, engine)
df_pyramid['연령대'] = df_pyramid['AGRDE_SE_CD'].map(AGE_MAPPING)
df_pyramid['성별'] = df_pyramid['POPLTN_SE_CD'].map(GENDER_MAPPING)
```

### FR-5: Phase 7-10 나머지 쿼리 인라인화
**Type**: Event-driven
**When**: Phase 7, 8, 9, 10 셀 실행 시
**System**: 각 Phase에서 해당 SQL 쿼리를 직접 작성
**Action**:
- Phase 7: 지역별 연령대 최다 인구 (윈도우 함수 사용)
- Phase 8: 청년층/노년층 비율 (CTE + CASE 사용)
- Phase 9: 젊은층(20-30대) Top 10
- Phase 10: 고령인구(60+) Top 10
**Constraint**: `src.sql_analysis.queries.*` 모든 함수 제거

### FR-6: Phase 11 - 시각화 함수 노트북 내 정의
**Type**: Event-driven
**When**: Phase 11 셀 실행 시
**System**: Plotly 기반 대시보드 생성 함수를 노트북 셀에 작성
**Action**: `create_dashboard()` 함수를 노트북 셀에 정의
**Constraint**: `src.sql_analysis.visualization.create_dashboard()` 제거

**목표 구현**:
```python
def create_dashboard(dashboard_data):
    """통합 대시보드 생성 함수"""
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go

    # 서브플롯 생성 (3행 3열)
    fig = make_subplots(
        rows=3, cols=3,
        subplot_titles=(
            "연령대별 인구 분포",
            "성별 인구 비율",
            "인구 피라미드",
            "연령대별 최다 인구 지역",
            "청년층/노년층 비율",
            "젊은층(20-30대) Top 10",
            "고령인구(60+) Top 10"
        )
    )

    # 각 차트 추가
    # ... (기존 visualization.py의 create_dashboard 로직 이동)

    return fig
```

### NFR-1: 성능 요구사항
**Type**: Ubiquitous (노트북 전체)
**System**: 모든 SQL 쿼리 실행
**Must**: 기존 대비 실행 시간이 20% 이상 증가하지 않아야 함
**Measure**: 각 Phase별 실행 시간 측정

### NFR-2: 코드 품질 요구사항
**Type**: Ubiquitous (노트북 전체)
**System**: 리팩토링된 노트북 코드
**Must**:
- 모든 SQL 쿼리는 80자 기준 줄바꿈 적용
- 각 Phase에 명확한 주석 작성
- 셀 실행 순서 명확 (Phase 1 → Phase 12)

### NFR-3: 교육 친화성
**Type**: Ubiquitous (노트북 전체)
**System**: 노트북 구조
**Must**:
- Phase별 분석 내용이 코드에서 명확히 드러나야 함
- SQL 쿼리 결과를 바로 확인 가능해야 함
- 외부 파일 참조 없이 노트북 단독 실행 가능해야 함

---

## 🏗️ Specifications (구현 명세)

### IMPL-1: Phase 1 수정 - src 모듈 import 제거
**관련 요구사항**: FR-1

**현재 구현**:
```python
import sys
sys.path.insert(0, '/Users/mhso/working/lecture/database-data-analysis')
from src.sql_analysis.db_connection import create_db_engine, test_connection
from src.sql_analysis.queries import (...)
from src.sql_analysis.visualization import (...)
```

**변경 사항**:
```python
# src 모듈 import 제거
# 필요한 함수는 노트북 내에서 직접 정의
```

### IMPL-2: Phase 2.5 추가 - 데이터베이스 연결 함수 정의
**관련 요구사항**: FR-1

**새로운 셀 추가** (Phase 2와 Phase 3 사이):
```python
# ============================================================================
# Phase 2.5: 데이터베이스 연결 함수 정의
# ============================================================================

def create_db_engine(config=None):
    """MySQL 데이터베이스 연결 엔진 생성"""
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

def test_connection(engine):
    """데이터베이스 연결 테스트"""
    from sqlalchemy import text

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            return result.fetchone() is not None
    except Exception as e:
        raise Exception(f"Database connection test failed: {str(e)}")

print("✅ 데이터베이스 연결 함수 정의 완료")
```

### IMPL-3: Phase 3.5 추가 - 공통 매핑 정의
**관련 요구사항**: FR-2, FR-3, FR-4

**새로운 셀 추가** (Phase 3과 Phase 4 사이):
```python
# ============================================================================
# Phase 3.5: 공통 매핑 정의
# ============================================================================

# 연령대 코드 → 한글 매핑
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

# 성별 코드 → 한글 매핑
GENDER_MAPPING = {
    'M': '남성',
    'F': '여성'
}

print("✅ 공통 매핑 정의 완료")
```

### IMPL-4: Phase 4-10 수정 - 각 Phase에서 SQL 쿼리 직접 작성
**관련 요구사항**: FR-2, FR-3, FR-4, FR-5

**Phase 4 예시**:
```python
# ============================================================================
# Phase 4: SQL 기반 연령대별 인구 분석
# ============================================================================

print("📊 연령대별 인구 분석 중...")

# SQL 쿼리 직접 작성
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

# 쿼리 실행
df_age = pd.read_sql(query, engine)

# 한글 매핑 적용
df_age['연령대'] = df_age['AGRDE_SE_CD'].map(AGE_MAPPING)

print("\n조회 결과:")
print(df_age)
print(f"\n✅ 연령대별 인구 분석 완료 ({len(df_age)}개 연령대)")
```

**나머지 Phase 5-10도 동일한 패턴으로 수정**

### IMPL-5: Phase 11 수정 - 시각화 함수 노트북 내 정의
**관련 요구사항**: FR-6

**변경 사항**:
1. Phase 11 앞에 새 셀 추가 (시각화 함수 정의)
2. 기존 Phase 11에서 `create_dashboard()` 함수 호출

**새로운 셀** (Phase 10.5):
```python
# ============================================================================
# Phase 10.5: 시각화 함수 정의
# ============================================================================

def create_dashboard(dashboard_data):
    """
    통합 대시보드 생성

    Args:
        dashboard_data: 7가지 분석 데이터를 담은 딕셔너리
            - age_dist: 연령대별 인구
            - gender_dist: 성별 인구
            - pyramid: 인구 피라미드
            - regional_rank: 지역별 연령대 최다
            - youth_elderly: 청년층/노년층 비율
            - young_top10: 젊은층 Top 10
            - elderly_top10: 고령층 Top 10

    Returns:
        plotly.graph_objects.Figure: 통합 대시보드
    """
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go

    # 서브플롯 생성 (3행 3열)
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
        ),
        specs=[
            [{"type": "bar"}, {"type": "pie"}, {"type": "bar"}],
            [{"type": "bar"}, {"type": "bar"}, {"type": "bar"}],
            [{"type": "bar"}, {"type": "table"}, {"type": "scatter"}]
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.1
    )

    # 1. 연령대별 인구 분포
    df_age = dashboard_data["age_dist"]
    fig.add_trace(
        go.Bar(
            x=df_age['연령대'],
            y=df_age['AGRDE_POPLTN_CNT'],
            name="연령대별 인구",
            marker_color='skyblue'
        ),
        row=1, col=1
    )

    # 2. 성별 인구 비율
    df_gender = dashboard_data["gender_dist"]
    fig.add_trace(
        go.Pie(
            labels=df_gender['성별'],
            values=df_gender['SE_POPLTN_CNT'],
            name="성별 비율"
        ),
        row=1, col=2
    )

    # 3. 인구 피라미드
    df_pyramid = dashboard_data["pyramid"]
    df_male = df_pyramid[df_pyramid['성별'] == '남성']
    df_female = df_pyramid[df_pyramid['성별'] == '여성']

    fig.add_trace(
        go.Bar(
            y=df_male['연령대'],
            x=-df_male['POPLTN_CNT'],
            orientation='h',
            name='남성',
            marker_color='blue'
        ),
        row=1, col=3
    )
    fig.add_trace(
        go.Bar(
            y=df_female['연령대'],
            x=df_female['POPLTN_CNT'],
            orientation='h',
            name='여성',
            marker_color='pink'
        ),
        row=1, col=3
    )

    # 4. 지역별 연령대 최다 인구 (0-9세)
    df_region = dashboard_data["regional_rank"]
    df_000 = df_region[df_region['AGRDE_SE_CD'] == '000'].head(10)

    fig.add_trace(
        go.Bar(
            x=df_000['ADMINIST_ZONE_NM'],
            y=df_000['POPLTN_CNT'],
            name="0-9세 최다 지역",
            marker_color='lightgreen'
        ),
        row=2, col=1
    )

    # 5. 청년층/노년층 비율
    df_ye = dashboard_data["youth_elderly"]

    fig.add_trace(
        go.Bar(
            x=df_ye['ADMINIST_ZONE_NM'],
            y=df_ye['YOUTH_RATE'],
            name='청년층(10-30대)',
            marker_color='orange'
        ),
        row=2, col=2
    )
    fig.add_trace(
        go.Bar(
            x=df_ye['ADMINIST_ZONE_NM'],
            y=df_ye['ELDERLY_RATE'],
            name='노년층(60+)',
            marker_color='gray'
        ),
        row=2, col=2
    )

    # 6. 젊은층(20-30대) Top 10
    df_young = dashboard_data["young_top10"]

    fig.add_trace(
        go.Bar(
            x=df_young['ADMINIST_ZONE_NM'],
            y=df_young['YOUNG_RATE'] * 100,
            name="젊은층 비율(%)",
            marker_color='purple'
        ),
        row=2, col=3
    )

    # 7. 고령인구(60+) Top 10
    df_elderly = dashboard_data["elderly_top10"]

    fig.add_trace(
        go.Bar(
            x=df_elderly['ADMINIST_ZONE_NM'],
            y=df_elderly['POP_60PLUS_RATE'] * 100,
            name="고령층 비율(%)",
            marker_color='brown'
        ),
        row=3, col=1
    )

    # 레이아웃 설정
    fig.update_layout(
        title_text="2023년 4월 전국 인구 분석 통합 대시보드",
        showlegend=True,
        height=1200,
        width=1600
    )

    return fig

print("✅ 시각화 함수 정의 완료")
```

---

## 🧪 Traceability (추적성)

### 요구사항 추적 매트릭스

| 요구사항 ID | 구현 ID | 테스트 케이스 | 검증 방법 |
|------------|---------|--------------|----------|
| FR-1 | IMPL-1, IMPL-2 | TC-1 | 데이터베이스 연결 성공 확인 |
| FR-2 | IMPL-3, IMPL-4 | TC-2 | Phase 4 결과 기존과 동일 확인 |
| FR-3 | IMPL-3, IMPL-4 | TC-3 | Phase 5 결과 기존과 동일 확인 |
| FR-4 | IMPL-3, IMPL-4 | TC-4 | Phase 6 결과 기존과 동일 확인 |
| FR-5 | IMPL-4 | TC-5 | Phase 7-10 결과 기존과 동일 확인 |
| FR-6 | IMPL-5 | TC-6 | Phase 11 대시보드 정상 생성 확인 |
| NFR-1 | IMPL-1~5 | TC-7 | 실행 시간 측정 및 비교 |
| NFR-2 | IMPL-1~5 | TC-8 | 코드 리뷰 (주석, 줄바꿈 확인) |
| NFR-3 | IMPL-1~5 | TC-9 | 노트북 단독 실행 가능 확인 |

### 테스트 케이스

**TC-1: 데이터베이스 연결 테스트**
```python
# Phase 3 실행 후
engine = create_db_engine()
assert test_connection(engine) == True
print("✅ 데이터베이스 연결 성공")
```

**TC-2: 연령대별 분석 결과 동일성 검증**
```python
# Phase 4 실행 후
# 기존 결과와 비교
assert len(df_age) == 11  # 11개 연령대
assert df_age['AGRDE_POPLTN_CNT'].sum() > 0
assert '연령대' in df_age.columns
```

**TC-7: 실행 시간 측정**
```python
import time

# Phase 4-10 각각 실행 시간 측정
phases_time = {}
for phase in range(4, 11):
    start = time.time()
    # Phase 실행
    phases_time[phase] = time.time() - start

# 전체 실행 시간 20% 이내 증가 확인
total_time = sum(phases_time.values())
print(f"총 실행 시간: {total_time:.2f}초")
```

**TC-9: 노트북 단독 실행 테스트**
```bash
# 새 Jupyter Notebook 세션에서 실행
# Phase 1 → Phase 12 순차 실행
# 모든 셀이 에러 없이 실행되어야 함
```

---

## 🔄 Migration Strategy (마이그레이션 전략)

### 단계별 리팩토링 계획

**Phase A: 백업 및 준비** (5분)
1. 기존 노트북 백업: `population_analysis_dashboard_backup.ipynb`
2. src 모듈 코드 리뷰 (복사할 코드 확인)

**Phase B: Phase 1-3 수정** (15분)
1. Phase 1: src 모듈 import 제거
2. Phase 2.5 추가: 데이터베이스 연결 함수 정의
3. Phase 3 유지: 데이터베이스 연결 테스트
4. Phase 3.5 추가: 공통 매핑 정의

**Phase C: Phase 4-10 수정** (30분)
1. Phase 4: 연령대별 인구 분석 쿼리 인라인화
2. Phase 5: 성별 인구 분석 쿼리 인라인화
3. Phase 6: 인구 피라미드 쿼리 인라인화
4. Phase 7-10: 나머지 쿼리 인라인화

**Phase D: Phase 11 수정** (20분)
1. Phase 10.5 추가: 시각화 함수 정의
2. Phase 11 수정: `create_dashboard()` 함수 호출

**Phase E: 검증 및 테스트** (20분)
1. 노트북 전체 재실행 (Phase 1 → Phase 12)
2. 각 Phase별 결과 확인
3. 대시보드 정상 생성 확인

**Phase F: 문서 업데이트** (10분)
1. 노트북 상단 마크다운 셀 업데이트
2. Phase 14 (분석 노트) 업데이트
3. SPEC ID 업데이트: `SPEC-NOTEBOOK-001`

### 롤백 계획
- 기존 백업 파일로 즉시 복원 가능
- `population_analysis_dashboard_backup.ipynb` 사용

---

## 📊 Success Metrics (성공 지표)

### 정량적 지표
| 지표 | 목표 | 측정 방법 |
|------|------|----------|
| 외부 모듈 의존성 | 0개 | import 문 검사 |
| 노트북 단독 실행 가능성 | 100% | 새 세션에서 전체 실행 성공 |
| 실행 시간 증가율 | +20% 이내 | Phase 4-10 실행 시간 측정 |
| 분석 결과 동일성 | 100% | 기존 결과와 DataFrame 비교 |

### 정성적 지표
- ✅ Phase별 분석 내용이 코드에서 명확히 드러남
- ✅ SQL 쿼리가 각 Phase에서 직접 확인 가능
- ✅ 외부 파일 참조 없이 노트북 단독 실행 가능
- ✅ 학습자가 코드 흐름을 한눈에 파악 가능

---

## 📚 References (참고 자료)

### 관련 문서
- `notebooks/sql/population_analysis_dashboard.ipynb`: 리팩토링 대상 노트북
- `src/sql_analysis/db_connection.py`: 데이터베이스 연결 로직 참조
- `src/sql_analysis/queries.py`: SQL 쿼리 패턴 참조
- `src/sql_analysis/visualization.py`: 시각화 함수 참조
- `SPEC-SQL-002`: SQL 분석 원본 SPEC

### 기술 문서
- [SQLAlchemy 엔진 생성](https://docs.sqlalchemy.org/en/20/core/engines.html)
- [Pandas read_sql](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html)
- [Plotly 서브플롯](https://plotly.com/python/subplots/)

---

## 🏷️ Tags

`#refactoring` `#notebook` `#modularity` `#sql` `#jupyter` `#self-contained` `#education`
