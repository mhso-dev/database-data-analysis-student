# Docker 기반 데이터 분석 실습 환경

MySQL과 Python(Jupyter Lab)을 Docker Compose로 구성한 데이터 분석 실습 환경입니다.

## 📋 구성 요소

- **MySQL 8.0**: 데이터베이스 서버
- **Python 3.11**: 데이터 분석 환경
- **Jupyter Lab**: 대화형 노트북 환경
- **한글 폰트**: matplotlib, seaborn, plotly 한글 지원
- **Streamlit**: 데이터 대시보드 개발
- **Google BigQuery**: 클라우드 데이터 웨어하우스 연동 지원

## 📁 디렉토리 구조

```
database-data-analysis/
├── docker-compose.yml              # Docker Compose 설정 파일
├── python/
│   ├── Dockerfile                  # Python 이미지 설정
│   └── requirements.txt            # Python 패키지 목록
├── mysql/
│   ├── init.sql                    # MySQL 초기 스키마
│   └── 02_product_review/          # 상품평 데이터 분석
│       └── product_review.sql
├── notebooks/
│   ├── 01_파이썬 변수.ipynb
│   ├── 02_문자열.ipynb
│   ├── 03_컬렉션 데이터 타입.ipynb
│   ├── 04_연산자.ipynb
│   ├── 05_제어문.ipynb
│   ├── 06_function.ipynb
│   ├── 07_Class.ipynb
│   ├── pandas/
│   │   ├── population_analysis.ipynb      # pandas 기반 인구 데이터 분석
│   │   ├── 01_[Pandas]_Series와_DataFrame.ipynb
│   │   └── 02_[Pandas]_데이터_불러오기.ipynb
│   └── sql/
│       ├── population_analysis.sql             # SQL 인구 데이터 분석 쿼리
│       └── population_analysis_dashboard.ipynb # SQL 기반 대시보드 분석
├── .moai/
│   └── specs/                      # SPEC 문서 저장소
│       ├── SPEC-PANDAS-001/
│       ├── SPEC-PANDAS-002/
│       ├── SPEC-SQL-001/
│       └── SPEC-SQL-002/
├── data/                           # 데이터 파일 저장 (로컬 동기화)
├── streamlit_apps/                 # Streamlit 앱 저장 (로컬 동기화)
├── reset.ps1                       # Windows 파워쉘 초기화 스크립트
├── reset.bat                       # Windows 배치 파일
└── reset.sh                        # Linux/Mac 초기화 스크립트
```

## 🎓 학습 목표

이 실습 환경은 다음과 같은 데이터 분석 기술을 학습하도록 설계되었습니다:

### 기초 Python
- **변수와 데이터 타입**: Python의 기본 타입 (int, str, list, dict 등)
- **문자열 처리**: 문자열 생성, 수정, 포매팅
- **컬렉션 자료구조**: List, Tuple, Set, Dictionary 활용법
- **제어문**: if/elif/else, for, while 루프
- **함수**: 함수 정의, 매개변수, 반환값

### 중급 Python
- **OOP 개념**: 클래스, 인스턴스, 메서드, 상속
- **모듈과 패키지**: 코드 재사용성 향상

### 데이터 분석 (Pandas)
- **SPEC-PANDAS-002**: pandas를 이용한 인구 데이터 분석
  - DataFrame 생성 및 조작
  - 데이터 필터링, 정렬, 그룹화
  - 기본 통계 분석
  - matplotlib/seaborn 시각화

### 데이터베이스 (SQL)
- **SPEC-SQL-001**: MySQL 인구 데이터 기초 분석
  - SELECT, WHERE, GROUP BY 쿼리
  - JOIN을 이용한 다중 테이블 쿼리
  - 윈도우 함수 (RANK, PARTITION BY)

- **SPEC-SQL-002**: SQL 기반 인구 데이터 대시보드
  - CTE (Common Table Expression) 활용
  - 복합 쿼리 작성
  - SQL 결과를 Plotly로 대시보드화

### 웹 대시보드 개발 (Streamlit)
- **SPEC-STLIT-002**: Streamlit 기반 인구 분석 대시보드
  - MySQL 데이터베이스 연동
  - Streamlit 대시보드 구성
  - Plotly 인터랙티브 시각화
  - 카테고리별 분석 (연령대, 성별, 지역, 세대 비율)

## 📊 완료된 프로젝트

### SPEC-PANDAS-002: pandas 기반 인구 데이터 분석
**파일**: `notebooks/pandas/population_analysis.ipynb`
- 연령대별 인구 분석 (막대 그래프, 파이 차트)
- 성별 인구 비율 분석 (Plotly 인터랙티브 차트)
- 지역별 연령대 최다 인구 분석
- 청년층(10-39세) vs 노년층(60세 이상) 비율 분석
- 시/도별 세대 구성 분석
- **핵심 기술**: pandas DataFrame 조작, matplotlib/seaborn 시각화

### SPEC-SQL-002: SQL 기반 인구 데이터 대시보드
**파일**: `notebooks/sql/population_analysis_dashboard.ipynb`
- **SPEC-NOTEBOOK-001 적용**: 모듈 의존성 완전 제거, 자기 완결적 노트북
- SQL 쿼리를 이용한 직접 분석
- 연령대별 인구 분포 분석
- 성별 인구 분석 (Plotly)
- **인구 피라미드**: 연령대별 남성/여성 비교
- 지역별 연령대별 최다 인구 조회
- 청년층/노년층 비율 분석
- 젊은층(20-30대) 비율 Top 10 지역
- 고령인구(60세 이상) 비율 Top 10 지역
- **통합 대시보드**: Plotly make_subplots을 활용한 인터랙티브 대시보드
- **핵심 기술**: SQL CTE, 윈도우 함수, Plotly 대시보드
- **개선사항**: 환경변수 기반 데이터베이스 연결, Phase별 명확한 구조, 교육 친화적 주석

### SPEC-STLIT-002: Streamlit 기반 인구 분석 대시보드
**파일**: `app/streamlit/population_dashboard.py`
- Streamlit 프레임워크를 이용한 웹 대시보드
- **4가지 분석 카테고리**:
  1. **연령대별 분석**: 연령대별 인구 분포 및 비율 (막대 그래프, 파이 차트)
  2. **성별 분석**: 남성/여성 인구 비교 및 비율 (막대 그래프, 파이 차트)
  3. **지역별 분석**: 선택한 연령대별 지역 Top N 인구 (인터랙티브 슬라이더)
  4. **세대 비율 분석**: 청년층(10-30대) vs 노년층(60세 이상) 비율 비교
- **기술 스택**:
  - Streamlit: 웹 대시보드 프레임워크
  - MySQL: 데이터베이스 연동
  - Plotly: 인터랙티브 시각화
  - Pandas: 데이터 처리 및 분석
- **실행 방법**:
  ```bash
  docker exec -it practice_python bash
  streamlit run app/streamlit/population_dashboard.py
  # 브라우저: http://localhost:8501
  ```
- **초보자 친화적**: 모든 코드에 한글 주석 포함, 실행 방법 명시
- **성능 최적화**: @st.cache_data를 이용한 데이터 캐싱

## 🚀 시작하기

### 1. 컨테이너 실행

**Windows (파워쉘):**
```powershell
docker-compose up -d --build
```

**Linux/Mac:**
```bash
docker-compose up -d --build
```

### 2. 접속 정보

| 서비스 | URL | 비고 |
|--------|-----|------|
| Jupyter Lab | http://localhost:8888 | 토큰 없이 접속 가능 |
| Streamlit | http://localhost:8501 | 앱 실행 후 접속 |
| MySQL | localhost:3306 | 외부 클라이언트 접속용 |

### 3. MySQL 접속 정보

| 항목 | 값 |
|------|-----|
| Host | `localhost` (외부) / `mysql` (컨테이너 내부) |
| Port | 3306 |
| Database | analysis_db |
| Username | user |
| Password | 1111 |
| Root Password | 1111 |

## 📦 설치된 Python 패키지

- **데이터 분석**: pandas, numpy
- **시각화**: matplotlib, seaborn, plotly
- **데이터베이스**: pymysql, sqlalchemy, cryptography
- **웹 앱**: streamlit
- **클라우드**: google-cloud-bigquery, pandas-gbq
- **개발 환경**: jupyterlab

## 💻 사용 방법

### Jupyter Lab에서 MySQL 연결

```python
import pymysql
from sqlalchemy import create_engine
import pandas as pd

# PyMySQL 직접 연결
connection = pymysql.connect(
    host='mysql',
    port=3306,
    user='user',
    password='1111',
    database='analysis_db'
)

# 쿼리 실행
with connection.cursor() as cursor:
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()
    print(f"MySQL 버전: {version[0]}")

connection.close()

# SQLAlchemy + Pandas
engine = create_engine('mysql+pymysql://user:1111@mysql:3306/analysis_db')

# 데이터 읽기
df = pd.read_sql("SELECT * FROM your_table", engine)

# 데이터 쓰기
df.to_sql('new_table', engine, if_exists='replace', index=False)
```

### 한글 폰트 설정

```python
import matplotlib.pyplot as plt

# 한글 폰트 설정
plt.rcParams['font.family'] = 'NanumGothic'
plt.rcParams['axes.unicode_minus'] = False

# 이제 한글이 정상적으로 표시됩니다
plt.figure(figsize=(10, 6))
plt.plot([1, 2, 3, 4], [1, 4, 2, 3])
plt.title('한글 제목 테스트')
plt.xlabel('X축')
plt.ylabel('Y축')
plt.show()
```

### Streamlit 앱 실행

```bash
# Python 컨테이너 내부로 접속
docker exec -it practice_python bash

# Streamlit 앱 실행
streamlit run streamlit_apps/your_app.py
```

그리고 브라우저에서 http://localhost:8501 접속

## 🔧 유용한 명령어

### 컨테이너 관리

```bash
# 컨테이너 상태 확인
docker-compose ps

# 로그 확인
docker-compose logs -f
docker-compose logs -f python
docker-compose logs -f mysql

# 컨테이너 재시작
docker-compose restart

# 컨테이너 중지
docker-compose stop

# 컨테이너 삭제 (볼륨 유지)
docker-compose down

# 컨테이너 및 볼륨 완전 삭제
docker-compose down -v
```

### 컨테이너 내부 접속

```bash
# Python 컨테이너
docker exec -it practice_python bash

# MySQL 컨테이너
docker exec -it practice_mysql bash

# MySQL 직접 접속
docker exec -it practice_mysql mysql -u user -p1111
docker exec -it practice_mysql mysql -u root -p1111
```

## 🔄 완전 초기화

MySQL 데이터를 완전히 초기화하고 새로 시작하려면:

**Windows (파워쉘):**
```powershell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
.\reset.ps1
```

**Linux/Mac:**
```bash
chmod +x reset.sh
bash ./reset.sh
```

**수동 실행:**
```bash
docker-compose down -v
docker volume rm docker-practice_mysql_data
docker-compose up -d --build
```

## 🐛 문제 해결

### MySQL 연결 오류

**문제**: `Access denied for user 'user'@'...'`

**해결**:
```bash
# 볼륨 삭제 후 재시작
docker-compose down -v
docker-compose up -d --build
```

### DBeaver 연결 오류

**문제**: `Public Key Retrieval is not allowed`

**해결**: DBeaver 연결 설정에서 다음 추가
- Driver properties → `allowPublicKeyRetrieval` = `true`
- Driver properties → `useSSL` = `false`

또는 URL에 추가:
```
jdbc:mysql://localhost:3306/analysis_db?allowPublicKeyRetrieval=true&useSSL=false
```

### 한글 깨짐 문제

**해결**: 노트북 상단에서 폰트 설정
```python
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'NanumGothic'
plt.rcParams['axes.unicode_minus'] = False
```

### Jupyter Lab 접속 안 됨

**해결**:
1. 컨테이너 상태 확인: `docker-compose ps`
2. 로그 확인: `docker-compose logs python`
3. 포트 충돌 확인 후 docker-compose.yml에서 포트 변경

### 패키지 추가 설치

**방법 1**: 컨테이너 내부에서 직접 설치
```bash
docker exec -it practice_python bash
pip install package_name
```

**방법 2**: requirements.txt 수정 후 재빌드
```bash
# requirements.txt에 패키지 추가
docker-compose up -d --build python
```

## 📊 Google BigQuery 사용 (선택사항)

### 1. 서비스 계정 키 준비

1. Google Cloud Console에서 서비스 계정 키(JSON) 생성
2. 프로젝트 루트에 `credentials/` 디렉토리 생성
3. JSON 파일을 `credentials/` 디렉토리에 저장

### 2. docker-compose.yml 수정

```yaml
python:
  volumes:
    - ./credentials:/workspace/credentials
  environment:
    - GOOGLE_APPLICATION_CREDENTIALS=/workspace/credentials/your-key.json
```

### 3. 사용 예제

```python
from google.cloud import bigquery
import pandas_gbq

# BigQuery 클라이언트 생성
client = bigquery.Client()

# 쿼리 실행
query = """
SELECT name, SUM(number) as total
FROM `bigquery-public-data.usa_names.usa_1910_current`
WHERE year = 2000
GROUP BY name
ORDER BY total DESC
LIMIT 10
"""

df = client.query(query).to_dataframe()
print(df)
```

## 📝 노트북 현대화 및 개선

### SPEC-NOTEBOOK-001: Jupyter Notebook 모듈 의존성 제거

**완료 일자**: 2025-11-29
**상태**: ✅ 완료 (모든 테스트 케이스 통과, 검증율 100%)

이 SPEC을 통해 SQL 기반 인구 분석 노트북을 자기 완결적으로 개선했습니다:

#### 주요 개선사항

1. **모듈 의존성 제거**
   - `src.sql_analysis.*` 모듈 import 완전 제거
   - 모든 함수를 노트북 내부에서 정의
   - 외부 파일 참조 없이 단독 실행 가능

2. **함수 인라인화**
   - `create_db_engine()`: 데이터베이스 연결 함수
   - `test_connection()`: 연결 테스트 함수
   - 모든 SQL 쿼리: Phase별 직접 작성
   - 시각화 함수: 노트북 내 정의

3. **교육 친화성 개선**
   - Phase별 명확한 구조 (Phase 1-12)
   - 모든 코드에 한글 주석 포함
   - SQL 쿼리 결과를 바로 확인 가능
   - 코드 흐름을 한눈에 파악 가능

4. **보안 강화**
   - 환경변수 기반 데이터베이스 연결
   - 하드코딩된 접속 정보 제거
   - 동적 설정 지원

#### 검증 결과

| 항목 | 결과 |
|------|------|
| 데이터베이스 연결 | ✅ 성공 |
| 연령대 분석 | ✅ 기존 결과와 동일 |
| 성별 분석 | ✅ 기존 결과와 동일 |
| 인구 피라미드 | ✅ 기존 결과와 동일 |
| 지역별 분석 | ✅ 기존 결과와 동일 |
| 세대 비율 분석 | ✅ 기존 결과와 동일 |
| 시각화 대시보드 | ✅ 정상 생성 |
| 노트북 단독 실행 | ✅ 성공 |

#### 관련 문서

- **SPEC**: `.moai/specs/SPEC-NOTEBOOK-001/spec.md`
- **노트북**: `notebooks/sql/population_analysis_dashboard.ipynb`
- **동기화 보고서**: `.moai/reports/sync-report-SPEC-NOTEBOOK-001.md`