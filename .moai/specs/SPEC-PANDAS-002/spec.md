# SPEC: Jupyter Notebook 기반 인구 데이터 분석 및 시각화

## TAG BLOCK

```yaml
id: PANDAS-002
title: "Jupyter Notebook 기반 인구 데이터 분석 및 시각화"
type: feature
status: approved
priority: high
created: 2025-11-28
author: manager-spec
tags: [pandas, jupyter, data-analysis, visualization, mysql, education]
dependencies: []
related_specs: [SPEC-SQL-001]
```

## Environment (환경 및 전제 조건)

**Ubiquitous (보편 요구사항)**

- 시스템은 MySQL 데이터베이스에 접속하여 TB_POPLTN 테이블 데이터를 조회할 수 있어야 함
- Python 3.10 이상 환경에서 Jupyter Notebook이 실행 가능해야 함
- 분석 결과는 Jupyter Notebook 셀 출력 및 시각화 차트로 표현되어야 함
- 모든 코드는 초보자가 이해할 수 있도록 친절한 주석이 포함되어야 함

**기술 환경**

- Python: 3.10 이상
- 데이터베이스: MySQL (Docker 기반)
- 주요 라이브러리:
  - pandas >= 2.2.0 (데이터 분석)
  - matplotlib >= 3.8.0 (시각화)
  - seaborn >= 0.13.0 (통계 시각화)
  - pymysql >= 1.1.0 (DB 연결 드라이버)
  - sqlalchemy >= 2.0.0 (ORM 기반 DB 연결)
  - jupyter >= 1.0.0 (노트북 환경)

## Assumptions (가정 사항)

- Docker 환경에서 MySQL 컨테이너가 실행 중이며 TB_POPLTN 테이블이 존재함
- 사용자는 Python 기본 문법과 Jupyter Notebook 사용법을 숙지하고 있음
- notebooks/ 디렉토리에 Jupyter Notebook 파일을 생성할 수 있음
- notebooks/sql/population_analysis.sql의 분석 패턴을 참고하되, 반드시 동일한 쿼리를 사용할 필요는 없음

## Requirements (요구사항)

### FR-1: 데이터베이스 연결 (Ubiquitous)

**WHEN** 시스템이 시작되면,
**THE SYSTEM SHALL** MySQL 데이터베이스에 연결하고 TB_POPLTN 테이블 데이터를 pandas DataFrame으로 로드해야 함

**세부사항:**
- 환경 변수를 통해 DB 접속 정보(host, port, user, password, database)를 관리
- 연결 실패 시 명확한 에러 메시지 출력
- 데이터 로드 후 기본 정보(shape, columns, dtypes) 출력

### FR-2: 연령대별 인구 분석 (Event-Driven)

**WHEN** 사용자가 연령대별 인구 분석 셀을 실행하면,
**THE SYSTEM SHALL** 다음 분석을 수행하고 시각화해야 함:

1. 2023년 4월 전국 시/도 기준 연령대별 인구 합계
2. 연령대별 인구 비율 계산
3. 연령대별 인구 분포 막대 그래프 생성
4. 연령대별 인구 비율 파이 차트 생성

**데이터 필터링:**
- STD_MT = '202304'
- ADMINIST_ZONE_NO LIKE '__00000000' (시/도 단위)
- POPLTN_SE_CD = 'T' (전체 인구)

### FR-3: 성별 인구 분석 (Event-Driven)

**WHEN** 사용자가 성별 인구 분석 셀을 실행하면,
**THE SYSTEM SHALL** 다음 분석을 수행하고 시각화해야 함:

1. 전국 시/도 기준 성별(M, F) 인구 합계
2. 남성/여성 인구 비율 계산
3. 성별 인구 비교 막대 그래프
4. 성별 비율 파이 차트

### FR-4: 지역별 연령대 최다 인구 분석 (Event-Driven)

**WHEN** 사용자가 지역별 분석 셀을 실행하면,
**THE SYSTEM SHALL** 다음 분석을 수행해야 함:

1. 읍/면/동 단위에서 연령대별 인구가 가장 많은 지역 Top 10
2. 각 연령대별로 인구 비율이 가장 높은 지역 식별
3. 지역별 연령대 분포 시각화 (히트맵 또는 그룹 막대 차트)

**데이터 필터링:**
- ADMINIST_ZONE_NO NOT LIKE '_____00000' (읍/면/동 단위)
- POPLTN_CNT > 0

### FR-5: 청년층/노년층 비율 분석 (Event-Driven)

**WHEN** 사용자가 세대별 비율 분석 셀을 실행하면,
**THE SYSTEM SHALL** 다음 분석을 수행해야 함:

1. 시/도별 청년층(010, 020, 030) 인구 비율
2. 시/도별 노년층(060, 070, 080, 090, 100) 인구 비율
3. 청년층 비율 / 노년층 비율이 1.0 이상인 지역 식별
4. 청년층/노년층 비율 비교 막대 그래프

### FR-6: 초보자 친화적 주석 (Ubiquitous)

**THE SYSTEM SHALL** 모든 코드 셀에 다음 주석을 포함해야 함:

1. 각 셀의 목적과 실행 결과 설명
2. pandas 메서드 사용 시 간단한 설명
3. 시각화 코드의 각 파라미터 의미
4. 데이터 필터링 조건의 의미

**주석 예시:**
```python
# 연령대별 인구 합계를 계산합니다
# groupby('AGRDE_SE_CD'): 연령대 코드별로 그룹화
# sum(): 각 그룹의 인구수를 합산
age_summary = df.groupby('AGRDE_SE_CD')['POPLTN_CNT'].sum()
```

## Specifications (구체적 구현 사양)

### SP-1: Notebook 구조

**파일 경로:** `notebooks/pandas/population_analysis.ipynb`

**셀 구성:**
1. 환경 설정 및 라이브러리 import
2. 데이터베이스 연결 및 데이터 로드
3. 데이터 기본 정보 출력
4. 연령대별 인구 분석 및 시각화
5. 성별 인구 분석 및 시각화
6. 지역별 연령대 최다 인구 분석
7. 청년층/노년층 비율 분석
8. 결론 및 인사이트 정리

### SP-2: 데이터베이스 연결 코드

```python
import os
import pandas as pd
from sqlalchemy import create_engine

# 환경 변수에서 DB 접속 정보 가져오기
MYSQL_HOST = os.getenv('MYSQL_HOST', 'mysql')
MYSQL_PORT = os.getenv('MYSQL_PORT', '3306')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'analysis_db')
MYSQL_USER = os.getenv('MYSQL_USER', 'user')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '1111')

# SQLAlchemy 엔진 생성 (pymysql 드라이버 사용)
engine = create_engine(
    f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}'
)

def load_population_data():
    """MySQL에서 인구 데이터를 로드하여 pandas DataFrame으로 반환"""
    try:
        query = "SELECT * FROM TB_POPLTN WHERE STD_MT = '202304'"
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        print(f"데이터베이스 연결 오류: {e}")
        return None
```

### SP-3: 시각화 스타일

- 한글 폰트 설정 (matplotlib 한글 깨짐 방지)
- 색상 팔레트: seaborn 기본 팔레트 사용
- 차트 크기: figsize=(12, 6) 또는 (10, 8)
- 축 레이블 및 제목 명확히 표기
- 범례 위치: 자동 또는 best

### SP-4: 데이터 전처리

- 결측치 확인 및 처리
- 데이터 타입 변환 (필요 시)
- 연령대 코드 매핑 (000 -> "0-9세", 010 -> "10-19세" 등)
- 성별 코드 매핑 (M -> "남성", F -> "여성", T -> "전체")

## Constraints (제약 사항)

### CO-1: 보안 제약

**THE SYSTEM SHALL NOT** 데이터베이스 접속 정보를 코드에 하드코딩하지 않아야 함
- 환경 변수 또는 .env 파일 사용
- .env 파일은 .gitignore에 추가

### CO-2: 성능 제약

**THE SYSTEM SHALL** 전체 데이터 로드 시 5초 이내에 완료되어야 함
- 필요 시 데이터 캐싱 고려

### CO-3: 호환성 제약

**THE SYSTEM SHALL** Python 3.10 이상 환경에서 실행 가능해야 함
- 라이브러리 버전 호환성 확인

## Traceability (추적성)

### 관련 문서

- **SQL 분석 참고:** `notebooks/sql/population_analysis.sql`
- **프로젝트 문서:** `.moai/project/product.md`, `structure.md`, `tech.md`

### 태그 연관성

- `#pandas` - 데이터 분석 라이브러리
- `#jupyter` - Notebook 환경
- `#data-analysis` - 데이터 분석 기능
- `#visualization` - 시각화 기능
- `#mysql` - 데이터베이스 연동
- `#education` - 교육용 초보자 친화적 주석

---

**승인 상태:** Approved
**검토자:** manager-docs (동기화 검증)
**승인일:** 2025-11-28
**동기화 대상:** pymysql+SQLAlchemy DB 연결 방식 반영
**마지막 커밋:** e03887d (refactor: population_analysis.ipynb DB 연결 방식을 pymysql+sqlalchemy로 변경)
