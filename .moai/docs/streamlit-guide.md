# Streamlit 기술 가이드

Streamlit을 이용한 웹 대시보드 개발의 핵심 개념과 패턴을 설명합니다.

## 목차

1. [Streamlit 개요](#streamlit-개요)
2. [기본 개념](#기본-개념)
3. [페이지 설정](#페이지-설정)
4. [위젯 (Widget)](#위젯-widget)
5. [레이아웃](#레이아웃)
6. [성능 최적화](#성능-최적화)
7. [데이터베이스 연동](#데이터베이스-연동)
8. [시각화](#시각화)
9. [실전 패턴](#실전-패턴)

---

## Streamlit 개요

### Streamlit이란?

**Streamlit**은 Python으로 데이터 웹 앱을 빠르게 구축할 수 있는 프레임워크입니다.

**특징**:
- Python만으로 웹 앱 개발 가능
- HTML/CSS/JavaScript 불필요
- 라이브 코딩: 파일 저장 시 자동 새로고침
- 빠른 프로토타이핑
- 풍부한 위젯 및 시각화 라이브러리

### 설치

```bash
pip install streamlit
```

### 첫 번째 앱

```python
import streamlit as st

st.title("My First Streamlit App")
st.write("Hello, World!")
```

실행:
```bash
streamlit run app.py
```

브라우저: `http://localhost:8501`

---

## 기본 개념

### 앱 실행 모델

Streamlit 앱은 **위에서 아래로** 순서대로 실행됩니다:

```python
import streamlit as st

st.write("1번 실행")  # 맨 처음

x = st.slider("값 선택", 1, 100)  # 사용자 입력
st.write(f"선택한 값: {x}")  # 입력값 사용
```

### 상태 관리 (Session State)

Streamlit은 기본적으로 **불변 상태**입니다. 상태를 유지하려면 `st.session_state` 사용:

```python
import streamlit as st

# 처음 방문 시 초기화
if 'count' not in st.session_state:
    st.session_state.count = 0

# 버튼 클릭 시 증가
if st.button("증가"):
    st.session_state.count += 1

st.write(f"카운트: {st.session_state.count}")
```

### 캐싱 (Caching)

비용이 많이 드는 연산이나 데이터 로드는 캐싱하여 성능 최적화:

```python
import streamlit as st
import pandas as pd

# 데이터 로드 캐싱
@st.cache_data
def load_data():
    df = pd.read_csv("data.csv")
    return df

df = load_data()  # 첫 실행만 로드, 이후 캐시 사용
```

**캐시 종류**:
- `@st.cache_data`: 데이터 로드, 계산 결과 캐싱
- `@st.cache_resource`: 리소스 (DB 연결, ML 모델) 캐싱

---

## 페이지 설정

### 페이지 설정 함수

```python
import streamlit as st

st.set_page_config(
    page_title="대시보드",           # 브라우저 탭 제목
    page_icon="📊",                  # 아이콘
    layout="wide",                   # 레이아웃: "centered" 또는 "wide"
    initial_sidebar_state="expanded" # 사이드바: "expanded" 또는 "collapsed"
)
```

**주의**: `st.set_page_config`는 첫 번째 Streamlit 명령어여야 합니다.

### 메타데이터 설정

```python
st.set_page_config(
    page_title="내 앱",
    page_icon="🎯"
)

# SEO 설정
st.markdown("""
<meta name="description" content="내 앱 설명">
""", unsafe_allow_html=True)
```

---

## 위젯 (Widget)

### 텍스트 출력

```python
# 제목
st.title("제목")           # <h1>
st.header("헤더")         # <h2>
st.subheader("서브헤더")   # <h3>

# 일반 텍스트
st.write("일반 텍스트")
st.text("고정폭 텍스트")
st.markdown("**굵게** *기울임*")

# 코드
st.code("print('Hello')", language="python")

# 에러, 경고, 정보
st.error("에러 메시지")
st.warning("경고 메시지")
st.info("정보 메시지")
st.success("성공 메시지")
```

### 입력 위젯

```python
# 텍스트
name = st.text_input("이름 입력:", value="기본값")

# 텍스트 영역
comment = st.text_area("댓글:")

# 숫자
age = st.number_input("나이:", min_value=0, max_value=120, value=20)

# 슬라이더
score = st.slider("점수:", 0, 100, 50)

# 선택 박스
option = st.selectbox(
    "선택:",
    ["옵션1", "옵션2", "옵션3"]
)

# 라디오 버튼
choice = st.radio(
    "선택:",
    ["선택지1", "선택지2", "선택지3"]
)

# 멀티 선택
selections = st.multiselect(
    "여러 개 선택:",
    ["항목1", "항목2", "항목3"]
)

# 버튼
if st.button("클릭"):
    st.write("버튼이 클릭되었습니다!")

# 체크박스
agree = st.checkbox("동의합니다")
```

### 데이터 표시

```python
# 데이터프레임
import pandas as pd

df = pd.DataFrame({
    '이름': ['Alice', 'Bob'],
    '나이': [25, 30]
})

st.dataframe(df)           # 인터랙티브 표
st.table(df)               # 정적 표

# 메트릭
st.metric(label="온도", value="25°C", delta="1.2°C")
```

---

## 레이아웃

### 컬럼 (Columns)

```python
import streamlit as st

# 2개 컬럼
col1, col2 = st.columns(2)

with col1:
    st.write("컬럼 1")
    st.slider("슬라이더 1", 0, 100)

with col2:
    st.write("컬럼 2")
    st.slider("슬라이더 2", 0, 100)

# 비율 지정
col1, col2, col3 = st.columns([1, 2, 1])  # 1:2:1 비율
```

### 사이드바 (Sidebar)

```python
import streamlit as st

# 사이드바에 위젯 추가
st.sidebar.title("메뉴")

category = st.sidebar.radio(
    "카테고리 선택:",
    ["분석1", "분석2", "분석3"]
)

threshold = st.sidebar.slider("임계값:", 0.0, 1.0, 0.5)

# 메인 영역에서 사이드바 값 사용
if category == "분석1":
    st.write("분석1 표시")
```

### 탭 (Tabs)

```python
import streamlit as st

tab1, tab2, tab3 = st.tabs(["탭1", "탭2", "탭3"])

with tab1:
    st.write("탭1 콘텐츠")

with tab2:
    st.write("탭2 콘텐츠")

with tab3:
    st.write("탭3 콘텐츠")
```

### 확장 가능한 섹션 (Expander)

```python
import streamlit as st

with st.expander("더보기"):
    st.write("숨겨진 콘텐츠")
```

### 컨테이너 (Container)

```python
import streamlit as st

# 콘테이너에 콘텐츠 추가
container = st.container()
container.write("콘테이너 1")

container2 = st.container()
container2.write("콘테이너 2")
```

---

## 성능 최적화

### 1. 데이터 캐싱

```python
import streamlit as st
import pandas as pd

# 데이터 로드 캐싱
@st.cache_data
def load_data():
    df = pd.read_csv("large_file.csv")
    return df

df = load_data()  # 첫 실행만 로드
```

### 2. 리소스 캐싱

```python
import streamlit as st
import mysql.connector

# 데이터베이스 연결 캐싱
@st.cache_resource
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="user",
        password="password",
        database="db"
    )
    return conn

connection = get_db_connection()
```

### 3. 조건부 렌더링

```python
import streamlit as st

# 필요한 부분만 렌더링
if st.checkbox("상세 정보 표시"):
    st.write("상세 정보...")  # 체크 시에만 렌더링
```

### 4. 스피너 (진행 표시)

```python
import streamlit as st
import time

with st.spinner("처리 중..."):
    time.sleep(3)

st.success("완료!")
```

---

## 데이터베이스 연동

### MySQL 연동

```python
import streamlit as st
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
import os

# 환경 변수 로드
load_dotenv()

# 데이터베이스 연결 (캐싱)
@st.cache_resource
def get_db_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "password"),
        database=os.getenv("DB_NAME", "db")
    )
    return connection

# 데이터 로드 (캐싱)
@st.cache_data
def load_data(query):
    try:
        connection = get_db_connection()
        df = pd.read_sql(query, connection)
        return df
    except Exception as e:
        st.error(f"데이터 로드 오류: {e}")
        return None

# 데이터 로드 및 표시
query = "SELECT * FROM TB_POPLTN WHERE STD_MT = '202304' LIMIT 100"
df = load_data(query)

if df is not None:
    st.dataframe(df)
```

### SQLAlchemy 연동

```python
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import os

@st.cache_resource
def get_engine():
    db_url = f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}/{os.getenv('DB_NAME')}"
    engine = create_engine(db_url)
    return engine

@st.cache_data
def load_data(query):
    engine = get_engine()
    df = pd.read_sql(query, engine)
    return df

df = load_data("SELECT * FROM TB_POPLTN LIMIT 100")
st.dataframe(df)
```

---

## 시각화

### Plotly와 Streamlit

```python
import streamlit as st
import plotly.express as px
import pandas as pd

# 데이터 준비
df = pd.DataFrame({
    '카테고리': ['A', 'B', 'C', 'D'],
    '값': [10, 20, 15, 25]
})

# 막대 그래프
fig = px.bar(df, x='카테고리', y='값')
st.plotly_chart(fig, use_container_width=True)

# 파이 차트
fig = px.pie(df, names='카테고리', values='값')
st.plotly_chart(fig)

# 선 그래프
df_line = pd.DataFrame({
    'x': range(10),
    'y': [i**2 for i in range(10)]
})
fig = px.line(df_line, x='x', y='y')
st.plotly_chart(fig)
```

### 여러 차트 배치

```python
import streamlit as st
import plotly.express as px
import pandas as pd

# 샘플 데이터
df = pd.DataFrame({
    'A': range(10),
    'B': [i**2 for i in range(10)],
    'C': [i*3 for i in range(10)]
})

# 2x2 레이아웃
col1, col2 = st.columns(2)

with col1:
    fig1 = px.bar(df, x='A', y='B', title='막대 그래프')
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    fig2 = px.line(df, x='A', y='C', title='선 그래프')
    st.plotly_chart(fig2, use_container_width=True)
```

---

## 실전 패턴

### 패턴 1: 필터링된 대시보드

```python
import streamlit as st
import pandas as pd

# 제목
st.title("대시보드")

# 사이드바 필터
st.sidebar.title("필터")
selected_category = st.sidebar.selectbox(
    "카테고리 선택:",
    ["전체", "카테고리1", "카테고리2", "카테고리3"]
)

# 데이터 로드
@st.cache_data
def load_data():
    df = pd.DataFrame({
        '카테고리': ['카테고리1', '카테고리2', '카테고리3'],
        '값': [100, 200, 150]
    })
    return df

df = load_data()

# 필터링
if selected_category != "전체":
    df = df[df['카테고리'] == selected_category]

# 표시
st.dataframe(df)
```

### 패턴 2: 탭 기반 분석

```python
import streamlit as st
import pandas as pd
import plotly.express as px

st.title("분석 대시보드")

# 탭 생성
tab1, tab2, tab3 = st.tabs(["분석1", "분석2", "분석3"])

# 샘플 데이터
df = pd.DataFrame({
    'x': range(10),
    'y': [i**2 for i in range(10)]
})

with tab1:
    st.header("분석1: 막대 그래프")
    fig = px.bar(df, x='x', y='y')
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.header("분석2: 선 그래프")
    fig = px.line(df, x='x', y='y')
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.header("분석3: 데이터 테이블")
    st.dataframe(df)
```

### 패턴 3: 동적 폼

```python
import streamlit as st

st.title("폼 입력")

with st.form("my_form"):
    st.write("정보 입력")

    name = st.text_input("이름")
    age = st.slider("나이", 0, 100)
    email = st.text_input("이메일")

    submitted = st.form_submit_button("제출")

    if submitted:
        st.write(f"이름: {name}")
        st.write(f"나이: {age}")
        st.write(f"이메일: {email}")
```

### 패턴 4: 메트릭 대시보드

```python
import streamlit as st

st.title("메트릭 대시보드")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="총 사용자", value="1,234", delta="+123")

with col2:
    st.metric(label="총 매출", value="$45,678", delta="+12%")

with col3:
    st.metric(label="만족도", value="4.8/5", delta="+0.2")
```

---

## 팁 및 Best Practices

### 1. 함수로 구성

```python
import streamlit as st

def main():
    st.title("내 앱")

    # 사이드바
    sidebar_menu()

    # 메인 콘텐츠
    show_content()

def sidebar_menu():
    st.sidebar.title("메뉴")
    # ...

def show_content():
    st.write("콘텐츠")
    # ...

if __name__ == "__main__":
    main()
```

### 2. 환경 변수 사용

```python
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
```

### 3. 에러 처리

```python
import streamlit as st

try:
    # 위험한 코드
    data = risky_operation()
except Exception as e:
    st.error(f"오류 발생: {e}")
```

### 4. 로깅

```python
import streamlit as st
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info("정보 로그")
logger.error("에러 로그")
```

---

## 참고 자료

- [Streamlit 공식 문서](https://docs.streamlit.io/)
- [Streamlit API 참조](https://docs.streamlit.io/library/api-reference)
- [Streamlit 커뮤니티](https://discuss.streamlit.io/)

---

**마지막 업데이트**: 2025-11-29
**관리자**: manager-docs
**버전**: 1.0.0
