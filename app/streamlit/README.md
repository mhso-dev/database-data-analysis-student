# Streamlit 기반 인구 분석 대시보드

## 개요

이 Streamlit 대시보드는 2023년 4월 기준 전국 인구 데이터를 시각화하고 분석합니다. MySQL 데이터베이스에 저장된 인구 통계 데이터를 다양한 관점에서 분석하고 인터랙티브 차트로 표현합니다.

**프로젝트명**: SPEC-STLIT-002: Streamlit 기반 인구 분석 대시보드
**상태**: 완료
**기술**: Streamlit, MySQL, Plotly, Pandas

## 주요 기능

### 1. 연령대별 분석
- 전국 시/도 기준 연령대별 인구 합계
- 연령대별 인구 분포 막대 그래프
- 연령대별 인구 비율 파이 차트
- 연령대별 인구 데이터 테이블

### 2. 성별 분석
- 전국 시/도 기준 성별(남성/여성) 인구 합계
- 성별 인구 비교 막대 그래프
- 성별 비율 파이 차트
- 성별 인구 데이터 테이블

### 3. 지역별 분석
- 읍/면/동 단위에서 연령대별 인구가 가장 많은 지역 Top N
- 연령대 선택 드롭다운 메뉴
- Top N 슬라이더 (5~20개 지역)
- 지역별 인구 Top N 막대 그래프
- 지역별 인구 데이터 테이블

### 4. 세대 비율 분석
- 시/도별 청년층(010, 020, 030) 인구 비율
- 시/도별 노년층(060, 070, 080, 090, 100) 인구 비율
- 청년층/노년층 비율이 1.0 이상인 지역 식별
- 청년층/노년층 비율 비교 막대 그래프
- 시/도별 세대 비율 데이터 테이블

## 설치 및 실행

### 필수 요구사항

- Python 3.10 이상
- Docker 및 docker-compose (MySQL 컨테이너 실행)
- 필수 Python 패키지:
  - streamlit >= 1.36.0
  - pandas >= 2.2.0
  - plotly >= 5.22.0
  - mysql-connector-python >= 8.2.0 또는 pymysql >= 1.1.0
  - python-dotenv

### 환경 변수 설정

프로젝트 루트 디렉토리에 `.env` 파일을 생성하여 데이터베이스 접속 정보를 설정합니다:

```bash
# .env 파일 생성
cat > .env << EOF
DB_HOST=localhost
DB_PORT=3306
DB_USER=user
DB_PASSWORD=1111
DB_NAME=analysis_db
EOF
```

**Docker 환경에서 실행하는 경우**:
```bash
# .env 파일에서 host를 'mysql'로 변경
DB_HOST=mysql
DB_PORT=3306
DB_USER=user
DB_PASSWORD=1111
DB_NAME=analysis_db
```

### 1. Docker 환경에서 실행

#### Step 1: MySQL 컨테이너 실행
```bash
# 프로젝트 루트 디렉토리에서
docker-compose up -d --build
```

#### Step 2: Python 컨테이너로 접속
```bash
docker exec -it practice_python bash
```

#### Step 3: Streamlit 앱 실행
```bash
# 컨테이너 내부에서
streamlit run app/streamlit/population_dashboard.py
```

#### Step 4: 브라우저에서 접속
```
http://localhost:8501
```

### 2. 로컬 환경에서 실행 (Windows/Mac/Linux)

#### Step 1: Python 환경 설정
```bash
# 가상 환경 생성 (선택사항)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 또는
venv\Scripts\activate  # Windows
```

#### Step 2: 패키지 설치
```bash
pip install streamlit pandas plotly mysql-connector-python python-dotenv
```

#### Step 3: Streamlit 앱 실행
```bash
streamlit run app/streamlit/population_dashboard.py
```

#### Step 4: 브라우저에서 접속
```
http://localhost:8501
```

## 사용 방법

### 사이드바 네비게이션

좌측 사이드바에서 분석 카테고리를 선택하여 원하는 분석을 수행합니다:

1. **분석 카테고리 선택**: 라디오 버튼으로 4가지 분석 중 선택
2. **데이터 새로고침**: "데이터 새로고침" 버튼으로 MySQL에서 최신 데이터 로드
3. **데이터 상태 표시**: 데이터 로드 상태 및 통계

### 인터랙티브 차트 기능

모든 차트는 다음 기능을 제공합니다:

- **호버 정보**: 마우스를 차트 위로 이동하여 데이터값 확인
- **확대/축소**: 드래그로 확대, 더블 클릭으로 축소
- **범례 클릭**: 범례를 클릭하여 데이터 시리즈 on/off
- **다운로드**: 차트 우측 상단의 카메라 아이콘으로 PNG 다운로드

### 필터링 및 커스터마이징

**지역별 분석에서**:
- 연령대 드롭다운 메뉴에서 특정 연령대 선택
- Top N 슬라이더로 표시 범위 조정 (5~20개 지역)

## 기술 스택

### 프로임워크 및 라이브러리

| 라이브러리 | 버전 | 목적 |
|-----------|------|------|
| Streamlit | 1.36.0+ | 웹 대시보드 프레임워크 |
| Pandas | 2.2.0+ | 데이터 처리 및 분석 |
| Plotly | 5.22.0+ | 인터랙티브 시각화 |
| MySQL Connector | 8.2.0+ | MySQL 데이터베이스 연동 |
| python-dotenv | - | 환경 변수 관리 |

### 데이터베이스

- **MySQL 8.0**: 인구 통계 데이터 저장소
- **테이블**: TB_POPLTN (인구 통계 마스터 테이블)

### 주요 컬럼

| 컬럼명 | 설명 | 예시 |
|--------|------|------|
| STD_MT | 기준 월 | 202304 |
| ADMINIST_ZONE_NO | 행정 구역 코드 | 11000000 (서울) |
| ADMINIST_ZONE_NM | 행정 구역 명 | 서울특별시 |
| AGRDE_SE_CD | 연령대 코드 | 000 (0-9세), 010 (10-19세) |
| POPLTN_SE_CD | 인구 구분 | T (전체), M (남성), F (여성) |
| POPLTN_CNT | 인구수 | 1000000 |

## 코드 구조

### 파일 경로
```
app/streamlit/
├── README.md                    # 이 문서
├── population_dashboard.py      # 메인 Streamlit 애플리케이션
└── __init__.py                  # Python 패키지 초기화
```

### 코드 조직

**population_dashboard.py** 구조:
```python
# 1. 라이브러리 import
# 2. 페이지 설정 (st.set_page_config)
# 3. 데이터 로드 함수 (@st.cache_data)
# 4. 데이터 처리 함수 (필터링, 계산)
# 5. 시각화 함수 (plotly 차트 생성)
# 6. 메인 앱 로직 (사이드바, 페이지 콘텐츠)
```

### 주요 함수

#### `load_population_data()`
MySQL에서 2023년 4월 인구 데이터 로드 (캐싱 적용)

```python
@st.cache_data
def load_population_data() -> Optional[pd.DataFrame]:
    """MySQL 데이터베이스에서 인구 데이터를 로드합니다."""
    # 환경 변수에서 DB 정보 읽기
    # 데이터베이스 연결 및 쿼리 실행
    # 결과를 DataFrame으로 반환
```

#### `analyze_by_age()`
연령대별 인구 분석 및 시각화

```python
def analyze_by_age(df: pd.DataFrame) -> None:
    """연령대별 인구를 분석하고 시각화합니다."""
    # 연령대별 인구 집계
    # 막대 그래프 생성
    # 파이 차트 생성
    # 데이터 테이블 표시
```

#### `analyze_by_gender()`
성별 인구 분석 및 시각화

```python
def analyze_by_gender(df: pd.DataFrame) -> None:
    """성별 인구를 분석하고 시각화합니다."""
    # 성별 인구 집계
    # 비교 그래프 생성
    # 통계 정보 표시
```

#### `analyze_by_region()`
지역별 분석 및 인터랙티브 필터링

```python
def analyze_by_region(df: pd.DataFrame) -> None:
    """지역별 인구를 분석합니다."""
    # 연령대 선택 드롭다운
    # Top N 슬라이더
    # 지역별 순위 표시
```

#### `analyze_by_generation()`
세대별 비율 분석

```python
def analyze_by_generation(df: pd.DataFrame) -> None:
    """청년층/노년층 비율을 분석합니다."""
    # 세대 구분 및 비율 계산
    # 비교 시각화
    # 세대 비율 높은 지역 식별
```

## FAQ 및 문제 해결

### Q1: MySQL 연결 오류가 발생합니다

**증상**: `Access denied for user 'user'@'...'`

**해결방법**:
1. .env 파일 확인: DB_HOST, DB_USER, DB_PASSWORD, DB_NAME 정확성 확인
2. MySQL 컨테이너 상태 확인:
   ```bash
   docker-compose ps
   ```
3. 환경 변수 재설정 후 Streamlit 앱 재실행

### Q2: 데이터가 로드되지 않습니다

**증상**: "데이터베이스 연결 오류" 메시지 표시

**해결방법**:
1. MySQL 컨테이너 실행 확인:
   ```bash
   docker-compose logs mysql
   ```
2. 테이블 존재 확인:
   ```bash
   docker exec -it practice_mysql mysql -u user -p1111 -e "SELECT COUNT(*) FROM analysis_db.TB_POPLTN;"
   ```
3. Python 패키지 재설치:
   ```bash
   pip install --upgrade mysql-connector-python
   ```

### Q3: 포트 8501이 이미 사용 중입니다

**증상**: "Address already in use" 오류

**해결방법**:
```bash
# 다른 포트에서 실행
streamlit run app/streamlit/population_dashboard.py --server.port 8502
```

### Q4: 차트가 렌더링되지 않습니다

**증상**: 빈 공간만 표시됨

**해결방법**:
1. 브라우저 캐시 초기화
2. Streamlit 앱 재실행:
   ```bash
   streamlit run app/streamlit/population_dashboard.py --logger.level=debug
   ```
3. Plotly 버전 확인 및 업데이트:
   ```bash
   pip install --upgrade plotly
   ```

### Q5: 성능이 느립니다

**증상**: 차트 렌더링에 시간이 오래 걸림

**해결방법**:
1. 데이터 새로고침 버튼으로 캐시 초기화
2. MySQL 인덱스 확인
3. 시스템 메모리 확인

## 개발자 가이드

### 코드 추가 또는 수정

#### 새로운 분석 카테고리 추가

1. 분석 함수 작성:
```python
def analyze_by_new_category(df: pd.DataFrame) -> None:
    """새로운 분석 카테고리를 처리합니다."""
    # 데이터 필터링
    # 시각화 생성
    # 결과 표시
```

2. 사이드바에 옵션 추가:
```python
category = st.sidebar.radio(
    "카테고리 선택:",
    ["연령대별 분석", "성별 분석", "지역별 분석", "세대 비율 분석", "새로운 분석"]
)
```

3. 조건문 추가:
```python
elif category == "새로운 분석":
    analyze_by_new_category(df)
```

#### 차트 커스터마이징

모든 Plotly 차트는 다음과 같이 커스터마이징할 수 있습니다:

```python
fig = px.bar(
    df,
    x='column_x',
    y='column_y',
    title='차트 제목',
    labels={'column_x': 'X축 레이블', 'column_y': 'Y축 레이블'},
    color='column_color',
    color_continuous_scale='Blues'
)

# 레이아웃 수정
fig.update_layout(
    height=500,
    font=dict(family="Arial", size=12),
    title=dict(x=0.5),  # 중앙 정렬
    hovermode='x unified'
)

# 축 수정
fig.update_xaxes(title_text="새로운 X축 레이블")
fig.update_yaxes(title_text="새로운 Y축 레이블")

st.plotly_chart(fig, use_container_width=True)
```

### 성능 최적화

#### 1. 데이터 캐싱
```python
@st.cache_data
def expensive_computation(param1, param2):
    """계산 결과를 캐시합니다."""
    # 비용이 많이 드는 작업
    return result
```

#### 2. 필터링 범위 제한
```python
# 필요한 컬럼만 로드
df = pd.read_sql(
    "SELECT col1, col2, col3 FROM TB_POPLTN WHERE STD_MT = '202304'",
    connection
)
```

#### 3. 샘플링
```python
# 대용량 데이터의 경우 샘플링
df_sample = df.sample(n=10000, random_state=42)
```

## 관련 문서

- **SQL 분석 참고**: `notebooks/sql/population_analysis.sql`
- **Jupyter 노트북 (Pandas)**: `notebooks/pandas/population_analysis.ipynb` (SPEC-PANDAS-002)
- **프로젝트 README**: `README.md`
- **SPEC 문서**: `.moai/specs/SPEC-STLIT-002/`

## 학습 목표

이 프로젝트를 통해 다음을 학습합니다:

- Streamlit을 이용한 웹 대시보드 개발
- MySQL 데이터베이스 연동
- Plotly를 이용한 인터랙티브 데이터 시각화
- Pandas를 이용한 데이터 처리 및 분석
- 웹 애플리케이션의 성능 최적화 (캐싱, 필터링)
- 초보자 친화적인 코드 작성 (주석, 문서화)

## 향후 개선 사항

- 추가 필터링 옵션 (시간 범위 선택 등)
- 여러 월 데이터 비교 분석
- 트렌드 분석 (연도별, 분기별 변화)
- 데이터 내보내기 기능 (CSV, Excel)
- 다국어 지원
- 모바일 반응형 디자인 개선

## 라이선스

이 프로젝트는 교육용입니다.

## 연락처

질문 및 피드백: 프로젝트 관리자 연락
