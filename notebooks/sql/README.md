# SQL 기반 데이터 분석 가이드

이 디렉토리는 MySQL 데이터베이스의 데이터를 SQL 쿼리로 직접 분석하고 시각화하는 Jupyter Notebook들을 포함합니다.

## 📚 파일 구조

```
sql/
├── README.md                           # 이 파일
├── population_analysis.sql             # SQL 분석 쿼리 모음
└── population_analysis_dashboard.ipynb # SQL 기반 대시보드 분석 노트북
```

## 🚀 빠른 시작

### 1. 필수 패키지 설치

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pymysql
from sqlalchemy import create_engine
import os
```

### 2. 데이터베이스 연결

```python
# 환경 변수 또는 기본값 사용
MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_PORT = os.getenv('MYSQL_PORT', '3306')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'analyze_db')
MYSQL_USER = os.getenv('MYSQL_USER', 'user')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '1111')

# SQLAlchemy 엔진 생성
engine = create_engine(
    f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}'
)
```

## 📊 SQL 분석 노트북 가이드

### population_analysis_dashboard.ipynb

이 노트북은 인구통계 데이터(TB_POPLTN)를 SQL로 분석하고 대시보드 형태로 시각화합니다.

#### 주요 분석 항목

1. **연령대별 인구 분석**
   - SQL: 연령대별 인구 합계 조회
   - 시각화: 막대 그래프 + 파이 차트

2. **성별 인구 분석**
   - SQL: 성별 인구 합계 조회
   - 시각화: Plotly 서브플롯 (막대 그래프 + 파이 차트)

3. **인구 피라미드**
   - SQL: 연령대별, 성별 인구 조회
   - 시각화: 좌우 대칭 막대 그래프

4. **지역별 연령대 최다 인구**
   - SQL: 윈도우 함수 활용 (RANK, PARTITION BY)
   - 시각화: 수평 막대 그래프

5. **청년층/노년층 비율 분석**
   - SQL: CTE + CASE 문 활용
   - 시각화: 스택 막대 그래프 + 비율 비교 차트

6. **젊은층(20-30대) 비율 Top 10 지역**
   - SQL: 시/군/구별 청년 인구 비율 상위 10개
   - 시각화: 수평 막대 그래프

7. **고령인구(60세 이상) 비율 Top 10 지역**
   - SQL: 읍/면/동별 고령 인구 비율 상위 10개
   - 시각화: 수평 막대 그래프

8. **통합 대시보드**
   - Plotly `make_subplots`를 사용한 4행 2열 그리드 레이아웃
   - 모든 차트를 하나의 인터랙티브 대시보드로 통합

#### 한글 폰트 설정

노트북은 OS별로 자동으로 한글 폰트를 설정합니다:

- **macOS**: AppleGothic
- **Windows**: Malgun Gothic
- **Linux**: Noto Sans CJK KR

```python
import platform

system = platform.system()

if system == 'Darwin':  # macOS
    plt.rcParams['font.family'] = ['AppleGothic']
elif system == 'Windows':
    plt.rcParams['font.sans-serif'] = ['Malgun Gothic']
else:  # Linux
    plt.rcParams['font.sans-serif'] = ['Noto Sans CJK KR']

plt.rcParams['axes.unicode_minus'] = False
```

## 📖 SQL 쿼리 실행 패턴

모든 SQL 분석은 다음과 같은 패턴을 따릅니다:

```python
# 1. SQL 쿼리 작성
query = """
SELECT AGRDE_SE_CD, SUM(POPLTN_CNT) AS POPLTN_CNT
FROM TB_POPLTN
WHERE STD_MT = '202304'
  AND ADMINIST_ZONE_NO LIKE '__00000000'
  AND POPLTN_SE_CD = 'T'
GROUP BY AGRDE_SE_CD
ORDER BY AGRDE_SE_CD
"""

# 2. pandas DataFrame으로 쿼리 결과 로드
df = pd.read_sql(query, engine)

# 3. 결과 확인
print(df)

# 4. 시각화
fig, ax = plt.subplots(figsize=(12, 6))
ax.bar(df['AGRDE_SE_CD'], df['POPLTN_CNT'])
plt.show()
```

## 🔑 주요 SQL 문법

### CTE (Common Table Expression)

복잡한 쿼리를 읽기 쉽게 작성하기 위해 WITH 절을 사용합니다:

```sql
WITH TEMP_SIDO_AGRDE AS (
    SELECT
        ADMINIST_ZONE_NO,
        ADMINIST_ZONE_NM,
        AGRDE_SE_CD,
        SUM(POPLTN_CNT) AS POPLTN_CNT
    FROM TB_POPLTN
    WHERE STD_MT = '202304'
    GROUP BY ADMINIST_ZONE_NO, ADMINIST_ZONE_NM, AGRDE_SE_CD
)
SELECT * FROM TEMP_SIDO_AGRDE
ORDER BY POPLTN_CNT DESC;
```

### 윈도우 함수

RANK(), ROW_NUMBER(), PARTITION BY를 사용하여 순위 계산:

```sql
SELECT
    AGRDE_SE_CD,
    ADMINIST_ZONE_NM,
    POPLTN_CNT,
    RANK() OVER(PARTITION BY AGRDE_SE_CD ORDER BY POPLTN_CNT DESC) AS POPLTN_RANK
FROM TB_POPLTN
WHERE STD_MT = '202304'
  AND POPLTN_SE_CD = 'T'
ORDER BY AGRDE_SE_CD, POPLTN_RANK;
```

### CASE 문

조건부 로직을 구현하여 청년층/노년층 분류:

```sql
SELECT
    ADMINIST_ZONE_NM,
    SUM(CASE WHEN AGRDE_SE_CD IN ('010', '020', '030') THEN POPLTN_CNT ELSE 0 END) AS YOUTH_CNT,
    SUM(CASE WHEN AGRDE_SE_CD IN ('060', '070', '080', '090', '100') THEN POPLTN_CNT ELSE 0 END) AS ELDERLY_CNT
FROM TB_POPLTN
WHERE STD_MT = '202304'
  AND POPLTN_SE_CD = 'T'
GROUP BY ADMINIST_ZONE_NM;
```

## 📈 데이터 소스

### TB_POPLTN 테이블

통계청 인구조사 데이터:

| 컬럼명 | 설명 | 예시 |
|--------|------|------|
| ADMINIST_ZONE_NO | 행정 구역 코드 (10자리) | 1100000000 (서울) |
| ADMINIST_ZONE_NM | 행정 구역명 | 서울특별시 |
| STD_MT | 기준 월 (YYYYMM) | 202304 (2023년 4월) |
| POPLTN_SE_CD | 인구 구분 코드 | T(전체), M(남성), F(여성) |
| AGRDE_SE_CD | 연령대 구분 코드 | 000(0-9세), 010(10-19세) 등 |
| POPLTN_CNT | 인구수 | 1000 |

### 행정 구역 코드 형식

```
SSGGGGDDDD (총 10자리)
├── SS: 시/도 코드 (2자리)
├── GGGG: 시/군/구 코드 (4자리)
└── DDDD: 읍/면/동 코드 (4자리)

예시:
- 1100000000: 서울특별시 전체
- 1101000000: 서울 종로구 전체
- 1101010100: 서울 종로구 종로1가
```

## 💡 활용 팁

### 1. 쿼리 실행 시간 단축

필요한 필터 조건을 WHERE 절에서 미리 적용하여 데이터 양을 줄입니다:

```python
# ❌ 비효율적: 전체 데이터를 로드 후 필터링
df = pd.read_sql("SELECT * FROM TB_POPLTN", engine)
df_filtered = df[df['STD_MT'] == '202304']

# ✅ 효율적: 데이터베이스에서 필터링
query = "SELECT * FROM TB_POPLTN WHERE STD_MT = '202304'"
df = pd.read_sql(query, engine)
```

### 2. 시각화 색상 설정

```python
# seaborn 색상 팔레트 활용
colors = sns.color_palette('husl', len(data))  # 무지개 색상
colors = sns.color_palette('Set2')             # 부드러운 색상
colors = sns.color_palette('coolwarm')         # 핫맵 스타일
```

### 3. Plotly 인터랙티브 기능

```python
# 대시보드에서 호버 정보 설정
fig.update_traces(hovertemplate='<b>%{x}</b><br>인구: %{y:,.0f}<extra></extra>')

# 범례 위치 조정
fig.update_layout(legend=dict(x=0.7, y=0.95))

# 다크 테마 적용
fig.update_layout(template='plotly_dark')
```

## 🐛 문제 해결

### MySQL 연결 오류

```
Error: Access denied for user 'user'@'localhost'
```

**해결**:
```bash
# 컨테이너의 MySQL이 실행 중인지 확인
docker-compose ps

# MySQL 로그 확인
docker-compose logs mysql

# 볼륨 삭제 후 재시작
docker-compose down -v
docker-compose up -d --build
```

### 한글이 깨지는 문제

```
UnicodeDecodeError: 'utf-8' codec can't decode
```

**해결**:
1. 노트북 상단에서 한글 폰트 설정 확인
2. OS별 폰트 설치 확인
3. 커널 재시작

### 메모리 부족

대용량 쿼리 실행 시 메모리 부족 발생:

```python
# 청킹을 이용한 처리
for chunk in pd.read_sql(query, engine, chunksize=10000):
    process_chunk(chunk)
```

## 📚 참고 자료

- **MySQL 공식 문서**: https://dev.mysql.com/doc/
- **pandas 공식 문서**: https://pandas.pydata.org/docs/
- **Plotly 공식 문서**: https://plotly.com/python/
- **SQL 윈도우 함수**: https://dev.mysql.com/doc/refman/8.0/en/window-functions.html

## 작성자

- **Manager-Docs**: 문서 동기화 및 가이드 작성
- **Manager-TDD**: SQL 분석 구현

## 마지막 수정 일자

2025-11-29
