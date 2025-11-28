# SPEC 프로젝트 통합 인덱스

전체 프로젝트의 모든 SPEC 문서를 통합한 인덱스입니다. 각 프로젝트의 상태, 의존성, 구현 현황을 한눈에 확인할 수 있습니다.

## 프로젝트 요약

| SPEC ID | 제목 | 상태 | 타입 | 우선순위 |
|---------|------|------|------|---------|
| SPEC-PANDAS-001 | Pandas 기초 실습 | 계획중 | 학습 | 낮음 |
| SPEC-PANDAS-002 | pandas 기반 인구 데이터 분석 | 완료 | 기능 | 중간 |
| SPEC-SQL-001 | MySQL 인구 데이터 기초 분석 | 계획중 | 학습 | 중간 |
| SPEC-SQL-002 | SQL 기반 인구 데이터 대시보드 | 완료 | 기능 | 높음 |
| SPEC-STLIT-001 | Streamlit 기초 실습 | 계획중 | 학습 | 낮음 |
| SPEC-STLIT-002 | Streamlit 기반 인구 분석 대시보드 | **완료** | 기능 | 높음 |
| SPEC-NOTION-001 | Notion 데이터 동기화 | 계획중 | 통합 | 낮음 |
| SPEC-NOTION-002 | 프로젝트 자동 문서화 | 계획중 | 자동화 | 낮음 |

## 완료된 프로젝트

### SPEC-PANDAS-002: pandas 기반 인구 데이터 분석

**파일**: `notebooks/pandas/population_analysis.ipynb`

**상태**: ✅ 완료

**설명**:
pandas DataFrame을 이용하여 2023년 4월 전국 인구 데이터를 분석합니다.

**구현 내용**:
- 데이터 로드 및 탐색
- 연령대별 인구 분석 (막대 그래프, 파이 차트)
- 성별 인구 분석 (Plotly 인터랙티브)
- 지역별 분석 (Top 10 지역 순위)
- 세대 구성 분석 (청년층 vs 노년층)

**기술 스택**:
- Python 3.10+
- Pandas >= 2.2.0
- Matplotlib, Seaborn
- Plotly >= 5.22.0

**의존성**: 없음

**관련 SPEC**: SPEC-SQL-002 (SQL 버전 참고)

---

### SPEC-SQL-002: SQL 기반 인구 데이터 대시보드

**파일**: `notebooks/sql/population_analysis_dashboard.ipynb`

**상태**: ✅ 완료

**설명**:
MySQL의 TB_POPLTN 테이블을 이용하여 SQL 쿼리로 인구 데이터를 분석하고 Plotly로 대시보드화합니다.

**구현 내용**:
- MySQL 데이터베이스 연동
- SQL CTE (Common Table Expression) 활용
- 윈도우 함수 (RANK, PARTITION BY)
- 연령대별 인구 분석
- 성별 인구 분석
- 인구 피라미드 (연령대별 남성/여성)
- 청년층/노년층 비율 분석
- 통합 대시보드 (Plotly make_subplots)

**기술 스택**:
- MySQL 8.0
- Python 3.10+
- Pandas >= 2.2.0
- SQLAlchemy
- Plotly >= 5.22.0
- pymysql 또는 mysql-connector-python

**의존성**: 없음 (단, MySQL 컨테이너 필요)

**관련 SPEC**: SPEC-PANDAS-002 (pandas 버전)

---

### SPEC-STLIT-002: Streamlit 기반 인구 분석 대시보드

**파일**: `app/streamlit/population_dashboard.py`

**문서**: `app/streamlit/README.md`

**상태**: ✅ **완료**

**설명**:
Streamlit을 이용한 웹 기반 인터랙티브 인구 분석 대시보드입니다. MySQL 데이터를 실시간으로 로드하여 4가지 분석 카테고리를 제공합니다.

**구현 내용**:
- MySQL 데이터베이스 연동 (@st.cache_data)
- 4가지 분석 카테고리:
  1. 연령대별 분석 (막대 그래프, 파이 차트)
  2. 성별 분석 (비교 그래프, 파이 차트)
  3. 지역별 분석 (Top N 인터랙티브, 드롭다운, 슬라이더)
  4. 세대 비율 분석 (청년층 vs 노년층)
- Plotly 인터랙티브 시각화
- 사이드바 네비게이션
- 성능 최적화 (데이터 캐싱)

**기술 스택**:
- Streamlit >= 1.36.0
- MySQL 8.0
- Python 3.10+
- Pandas >= 2.2.0
- Plotly >= 5.22.0
- mysql-connector-python >= 8.2.0 또는 pymysql >= 1.1.0
- python-dotenv

**의존성**: 없음 (단, MySQL 컨테이너 필요)

**관련 SPEC**:
- SPEC-PANDAS-002 (pandas 버전)
- SPEC-SQL-002 (SQL 버전)

**실행 방법**:
```bash
# Docker 환경
docker exec -it practice_python bash
streamlit run app/streamlit/population_dashboard.py

# 로컬 환경
streamlit run app/streamlit/population_dashboard.py
```

**브라우저**: http://localhost:8501

---

## 계획 중인 프로젝트

### SPEC-PANDAS-001: Pandas 기초 실습
**파일**: `notebooks/pandas/basics.ipynb`
**상태**: 계획중
**우선순위**: 낮음
**설명**: pandas의 기본 개념과 사용법 학습

### SPEC-SQL-001: MySQL 인구 데이터 기초 분석
**파일**: `notebooks/sql/basics.ipynb`
**상태**: 계획중
**우선순위**: 중간
**설명**: MySQL의 기본 쿼리 (SELECT, WHERE, GROUP BY)

### SPEC-STLIT-001: Streamlit 기초 실습
**파일**: `app/streamlit/basics.py`
**상태**: 계획중
**우선순위**: 낮음
**설명**: Streamlit 기본 위젯 및 레이아웃 학습

### SPEC-NOTION-001: Notion 데이터 동기화
**상태**: 계획중
**우선순위**: 낮음
**설명**: Notion API를 이용한 프로젝트 문서 동기화

### SPEC-NOTION-002: 프로젝트 자동 문서화
**상태**: 계획중
**우선순위**: 낮음
**설명**: 코드와 실행 결과를 자동으로 문서화

---

## 프로젝트 의존성 그래프

```
SPEC-PANDAS-001 (학습)
    └─ SPEC-PANDAS-002 (완료) ──┐
                                 ├─ SPEC-STLIT-002 (완료)
SPEC-SQL-001 (학습)               │
    └─ SPEC-SQL-002 (완료) ──────┘

SPEC-STLIT-001 (학습)
    └─ SPEC-STLIT-002 (완료)

SPEC-NOTION-001 (계획)
    └─ SPEC-NOTION-002 (계획)
```

---

## 학습 경로

### 기초 (1주차)
1. **SPEC-PANDAS-001**: Pandas 기초
   - DataFrame 생성 및 조작
   - 기본 통계

2. **SPEC-SQL-001**: MySQL 기초
   - SELECT, WHERE, JOIN
   - GROUP BY, ORDER BY

3. **SPEC-STLIT-001**: Streamlit 기초
   - 기본 위젯
   - 페이지 레이아웃

### 중급 (2주차)
1. **SPEC-PANDAS-002**: 인구 데이터 분석 (pandas)
   - 실제 데이터셋 분석
   - 시각화 (matplotlib, seaborn)
   - Plotly 인터랙티브 차트

2. **SPEC-SQL-002**: 인구 데이터 분석 (SQL)
   - CTE (Common Table Expression)
   - 윈도우 함수
   - 복합 쿼리

### 고급 (3주차)
1. **SPEC-STLIT-002**: 웹 대시보드 개발
   - 실제 프로젝트 완성
   - 데이터베이스 연동
   - 인터랙티브 시각화
   - 성능 최적화

### 자동화 (4주차)
1. **SPEC-NOTION-001**: 외부 서비스 연동
2. **SPEC-NOTION-002**: 자동 문서화

---

## 기술 스택 매트릭스

| 기술 | PANDAS-001 | PANDAS-002 | SQL-001 | SQL-002 | STLIT-001 | STLIT-002 |
|------|:----------:|:----------:|:-------:|:-------:|:---------:|:---------:|
| Python | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Pandas | ✅ | ✅ | | ✅ | | ✅ |
| MySQL | | | ✅ | ✅ | | ✅ |
| SQLAlchemy | | | | ✅ | | ✅ |
| Matplotlib | | ✅ | | | | |
| Seaborn | | ✅ | | | | |
| Plotly | | ✅ | | ✅ | | ✅ |
| Streamlit | | | | | ✅ | ✅ |
| Jupyter | ✅ | ✅ | ✅ | ✅ | | |

---

## 파일 맵핑

| SPEC ID | 파일 경로 | 타입 | 상태 |
|---------|---------|------|------|
| SPEC-PANDAS-001 | `notebooks/pandas/basics.ipynb` | Notebook | 계획중 |
| SPEC-PANDAS-002 | `notebooks/pandas/population_analysis.ipynb` | Notebook | ✅ 완료 |
| SPEC-SQL-001 | `notebooks/sql/basics.ipynb` | Notebook | 계획중 |
| SPEC-SQL-002 | `notebooks/sql/population_analysis_dashboard.ipynb` | Notebook | ✅ 완료 |
| SPEC-SQL-002 | `notebooks/sql/population_analysis.sql` | SQL Script | ✅ 완료 |
| SPEC-STLIT-001 | `app/streamlit/basics.py` | Python App | 계획중 |
| SPEC-STLIT-002 | `app/streamlit/population_dashboard.py` | Python App | ✅ 완료 |
| SPEC-STLIT-002 | `app/streamlit/README.md` | Documentation | ✅ 완료 |

---

## 상태 범례

- ✅ **완료**: 구현 완료, 테스트 통과
- 🚧 **진행중**: 현재 개발 중
- 📋 **계획중**: 계획 단계, 미구현
- ⚠️ **보류중**: 의존성 대기 또는 리소스 부족

---

## 다음 단계

1. **SPEC-PANDAS-001** 구현: pandas 기초 실습 노트북
2. **SPEC-SQL-001** 구현: SQL 기초 실습 노트북
3. **SPEC-STLIT-001** 구현: Streamlit 기초 실습 앱
4. **SPEC-NOTION-001** 계획: Notion API 통합
5. **문서 자동화**: 자동 README 생성 및 유지보수

---

## 관련 문서

- [프로젝트 README](../../README.md)
- [Streamlit 대시보드 가이드](../../app/streamlit/README.md)
- [SPEC-STLIT-002 상세 사양](../specs/SPEC-STLIT-002/spec.md)
- [프로젝트 구조](../project/structure.md)
- [기술 스택](../project/tech.md)

---

**마지막 업데이트**: 2025-11-29
**관리자**: manager-docs
**버전**: 1.0.0
