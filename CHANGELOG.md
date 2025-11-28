# 변경 로그 (CHANGELOG)

모든 주요 변경사항, 기능 추가, 버그 수정을 기록합니다.

## [2025-11-29] 버전 0.4.0

### 추가 (Added)

#### SPEC-SQL-002: SQL 기반 인구 데이터 대시보드 완료

- **파일 생성**: `notebooks/sql/population_analysis_dashboard.ipynb`
  - MySQL TB_POPLTN 테이터를 SQL로 직접 분석
  - 8가지 분석 항목을 Plotly 서브플롯으로 통합 대시보드화
  - 인터랙티브 대시보드 (호버, 줌, 이동 기능)

**핵심 분석**:
1. ✅ 연령대별 인구 분포 (막대 + 파이)
2. ✅ 성별 인구 비율 (Plotly 서브플롯)
3. ✅ 인구 피라미드 (연령대별 남/여)
4. ✅ 지역별 연령대 최다 인구 Top 10
5. ✅ 청년층(10-39세) vs 노년층(60세 이상) 비율
6. ✅ 젊은층(20-30대) 비율 Top 10 지역
7. ✅ 고령인구(60세 이상) 비율 Top 10 지역
8. ✅ 통합 대시보드 (Plotly make_subplots)

**기술 스택**:
- SQL: CTE (Common Table Expression), 윈도우 함수 (RANK, PARTITION BY)
- Python: pandas, matplotlib, seaborn, plotly
- 데이터베이스: MySQL

- **파일 생성**: `notebooks/sql/README.md`
  - SQL 분석 가이드
  - 데이터베이스 연결 방법
  - 주요 SQL 문법 설명 (CTE, 윈도우 함수, CASE)
  - 데이터 소스 정보 (TB_POPLTN)
  - 활용 팁 및 문제 해결

### 변경 (Changed)

- **README.md 업데이트**
  - 📁 디렉토리 구조 상세화 (notebooks/sql 경로 추가)
  - 🎓 학습 목표 섹션 추가
  - 📊 완료된 프로젝트 섹션 추가
    - SPEC-PANDAS-002 설명
    - SPEC-SQL-002 설명

- **SPEC-SQL-002 메타데이터 업데이트**
  - status: PLANNED → COMPLETED
  - completed_at: 2025-11-29 추가

### 기술 사항

**SQL 분석 사례**:

```sql
-- CTE + 윈도우 함수 예시
WITH TEMP_SIDO_AGRDE AS (
    SELECT
        ADMINIST_ZONE_NO,
        ADMINIST_ZONE_NM,
        AGRDE_SE_CD,
        SUM(POPLTN_CNT) AS POPLTN_CNT
    FROM TB_POPLTN
    WHERE STD_MT = '202304'
    GROUP BY ADMINIST_ZONE_NO, ADMINIST_ZONE_NM, AGRDE_SE_CD
),
TEMP_AGRDE_RANK AS (
    SELECT
        *,
        RANK() OVER(PARTITION BY AGRDE_SE_CD ORDER BY POPLTN_CNT DESC) AS RANK
    FROM TEMP_SIDO_AGRDE
)
SELECT * FROM TEMP_AGRDE_RANK WHERE RANK = 1;
```

**Plotly 대시보드**:
```python
from plotly.subplots import make_subplots

fig = make_subplots(
    rows=4, cols=2,
    subplot_titles=('분석1', '분석2', ...)
)

# 각 분석 결과를 서브플롯에 추가
fig.add_trace(..., row=1, col=1)
fig.add_trace(..., row=1, col=2)
...
fig.show()
```

---

## [2025-11-28] 버전 0.3.0

### 추가 (Added)

#### SPEC-SQL-001: SQL 기초 분석 완료

- **파일 생성**: `notebooks/sql/population_analysis.sql`
  - MySQL 인구통계 데이터 기초 쿼리
  - 연령대별, 성별, 지역별 분석 쿼리

#### SPEC-PANDAS-002: pandas 기반 인구 데이터 분석 완료

- **파일 생성**: `notebooks/pandas/population_analysis.ipynb`
  - pandas를 이용한 인구 데이터 로드 및 분석
  - matplotlib/seaborn을 이용한 시각화
  - 연령대별, 성별, 세대별 분석

**분석 항목**:
- ✅ 연령대별 인구 분포
- ✅ 성별 인구 비율
- ✅ 지역별 연령대 최다 인구
- ✅ 청년층/노년층 비율 분석

### 기술 사항

**Python 환경 설정**:
- pandas >= 2.1.0
- numpy >= 1.24.0
- matplotlib >= 3.7.0
- seaborn >= 0.12.0
- plotly >= 5.17.0
- pymysql >= 1.1.0
- sqlalchemy >= 2.0.0

**한글 폰트 자동 설정**:
```python
import platform

system = platform.system()
if system == 'Darwin':
    plt.rcParams['font.family'] = ['AppleGothic']
elif system == 'Windows':
    plt.rcParams['font.sans-serif'] = ['Malgun Gothic']
else:
    plt.rcParams['font.sans-serif'] = ['Noto Sans CJK KR']
```

---

## [2025-11-22] 버전 0.2.0

### 추가 (Added)

#### Python 기초 학습 자료 추가

- `notebooks/01_파이썬 변수.ipynb`
- `notebooks/02_문자열.ipynb`
- `notebooks/03_컬렉션 데이터 타입.ipynb`
- `notebooks/04_연산자.ipynb`
- `notebooks/05_제어문.ipynb`
- `notebooks/06_function.ipynb`
- `notebooks/07_Class.ipynb`

#### pandas 기초 학습 자료

- `notebooks/pandas/01_[Pandas]_Series와_DataFrame.ipynb`
- `notebooks/pandas/02_[Pandas]_데이터_불러오기.ipynb`

### 변경 (Changed)

- Docker Compose 설정 최적화
- MySQL 초기 데이터 로드 개선
- Jupyter Lab 한글 폰트 설정

---

## [2025-11-01] 버전 0.1.0

### 초기 릴리스

#### 프로젝트 구조 수립

- Docker Compose 설정
  - MySQL 8.0 서비스
  - Python 3.11 Jupyter Lab 서비스
  - 한글 폰트 지원

- 디렉토리 구조
  - `notebooks/`: Jupyter 노트북 저장소
  - `mysql/`: MySQL 초기화 스크립트 및 데이터
  - `data/`: 데이터 파일 저장소

#### 기본 설정

- ✅ MySQL 연동 설정
- ✅ Python 환경 설정
- ✅ 한글 폰트 설정 (macOS, Windows, Linux)
- ✅ Jupyter Lab 기본 설정

### 기술 스택

- **Database**: MySQL 8.0
- **Backend**: Python 3.11
- **Notebook**: Jupyter Lab
- **Visualization**: matplotlib, seaborn, plotly
- **Data Analysis**: pandas, numpy
- **Container**: Docker, Docker Compose

---

## 마일스톤 진행 상황

### 완료된 SPEC

| SPEC ID | 제목 | 상태 | 완료일 |
|---------|------|------|--------|
| SPEC-PANDAS-001 | pandas 기초 학습 | ✅ COMPLETED | 2025-11-22 |
| SPEC-PANDAS-002 | pandas 인구 분석 | ✅ COMPLETED | 2025-11-28 |
| SPEC-SQL-001 | SQL 기초 분석 | ✅ COMPLETED | 2025-11-28 |
| SPEC-SQL-002 | SQL 대시보드 | ✅ COMPLETED | 2025-11-29 |
| SPEC-NOTION-001 | Notion 데이터 동기화 | ⏳ IN PROGRESS | - |
| SPEC-STLIT-001 | Streamlit 앱 기초 | ⏳ IN PROGRESS | - |

### 예정된 SPEC

| SPEC ID | 제목 | 상태 | 예정 |
|---------|------|------|------|
| SPEC-NOTION-002 | Notion API 고급 활용 | 📅 PLANNED | 2025-12-15 |
| SPEC-STLIT-002 | Streamlit 대시보드 | 📅 PLANNED | 2025-12-20 |

---

## 버전 관리 규칙

### 버전 번호 (Semantic Versioning)

- **MAJOR**: 프로젝트 전체 구조 변화 (0.x → 1.0)
- **MINOR**: 새로운 기능 추가 (0.x → 0.x+1)
- **PATCH**: 버그 수정, 소규모 개선 (0.x.x → 0.x.x+1)

### SPEC 완료 조건

- ✅ 모든 요구사항 구현
- ✅ 테스트 완료
- ✅ 문서화 완료
- ✅ 코드 리뷰 완료
- ✅ README 업데이트

### 커밋 메시지 규칙

```
feat(domain): SPEC-XXX 설명
fix(domain): 버그 수정 설명
docs(domain): 문서 업데이트
refactor: 코드 리팩토링
```

---

## 연락처 및 지원

문제 발생 시 다음을 확인하세요:

1. **MySQL 연결 오류**: `docker-compose logs mysql` 확인
2. **Jupyter 접속 불가**: `docker-compose restart python` 실행
3. **한글 깨짐**: 노트북에서 폰트 설정 확인

---

**마지막 업데이트**: 2025-11-29
