-- ===================================================================
-- Section 1: 기초 집계 분석
-- ===================================================================

-- [그림 5-1 결과]
-- 목적: 부문(Division)별 평균 평점을 비교하여 전체적인 만족도 차이를 파악
-- 결과: Intimates, General, General Petite 부문의 평균 평점을 내림차순으로 확인 가능
-- 참고: group by 1은 첫 번째 select 컬럼(Division Name)을 의미, order by 2는 두 번째 컬럼(avg_rate)을 의미
select "division name",
avg(rating) avg_rate
from fashion_db.product_reviews
group by 1
order by 2 desc;

-- [그림 5-2 결과]
-- 목적: 부서(Department)별 평균 평점을 비교하여 어떤 제품 카테고리가 인기가 높은지 분석
-- 결과: Intimate, Dresses, Bottoms, Tops, Trend 등 부서별 평균 평점을 높은 순서로 확인
-- 참고: Department는 Division보다 세분화된 분류 단위
select "department name",
avg(rating) avg_rate
from fashion_db.product_reviews
group by 1
order by 2 desc;

-- ===================================================================
-- Section 2: 특정 부서 저평점 분석
-- ===================================================================

-- [그림 5-3 결과]
-- 목적: Trend 부서의 평점 3점 이하 리뷰를 조회하여 불만족 고객 특성 파악
-- 결과: Trend 부서의 저평점 리뷰 전체 데이터(고객 나이, 리뷰 텍스트, 평점 등)
-- 참고: 저평점 원인 분석을 위한 기초 데이터 추출 단계
select *
from fashion_db.product_reviews
where "department name" = 'Trend'
and rating <= 3;

-- ===================================================================
-- Section 3: 연령대 그룹화 분석
-- ===================================================================

-- [그림 5-4 결과]
-- 목적: case 문을 사용하여 연령대를 10년 단위 그룹으로 분류하는 방법 학습
-- 결과: 0-9세는 '0009', 10-19세는 '1019' 형식으로 연령대 그룹 레이블 생성
-- 참고: case 문은 조건이 많을 때 코드가 길어지는 단점이 있음
select case when age between 0 and 9 then '0009'
when age between 10 and 19 then '1019'
when age between 20 and 29 then '2029'
when age between 30 and 39 then '3039'
when age between 40 and 49 then '4049'
when age between 50 and 59 then '5059'
when age between 60 and 69 then '6069'
when age between 70 and 79 then '7079'
when age between 80 and 89 then '8089'
when age between 90 and 99 then '9099' end ageband,
age
from fashion_db.product_reviews
where "department name" = 'Trend'
and rating <= 3;

-- [그림 5-5 결과]
-- 목적: floor 함수를 사용하여 연령대를 더 간결하게 그룹화하는 방법 학습
-- 결과: 나이를 10으로 나눈 후 다시 10을 곱하여 20대는 20, 30대는 30으로 표현
-- 참고: case 문보다 간결하고 효율적인 방법 (floor(age/10)*10)
select floor(age/10)*10 ageband,
age
from fashion_db.product_reviews
where "department name" = 'Trend'
and rating <= 3;

-- [그림 5-6 결과]
-- 목적: Trend 부서 저평점 리뷰를 연령대별로 집계하여 어느 연령대가 불만족이 많은지 파악
-- 결과: 각 연령대(20, 30, 40, 50...)별 저평점 리뷰 건수를 많은 순서로 정렬
-- 참고: count(*)는 해당 그룹의 전체 행 수를 집계
select floor(age/10)*10 ageband,
count(*) cnt
from fashion_db.product_reviews
where "department name" = 'Trend'
and rating <= 3
group by 1
order by 2 desc;

-- [그림 5-7 결과]
-- 목적: Trend 부서 전체 리뷰를 연령대별로 집계하여 연령대별 리뷰 참여도 확인
-- 결과: 저평점 필터 없이 Trend 부서의 연령대별 전체 리뷰 건수
-- 참고: 그림 5-6과 비교하여 저평점 비율을 계산할 수 있음
select floor(age/10)*10 ageband,
count(*) cnt
from fashion_db.product_reviews
where "department name" = 'Trend'
group by 1
order by 2 desc;

-- [그림 5-8 결과]
-- 목적: Trend 부서의 50대 저평점 리뷰 상위 10건을 조회하여 구체적인 불만 내용 확인
-- 결과: 50대 고객의 평점 3점 이하 리뷰 10건의 상세 데이터
-- 참고: between 50 and 59는 50세 이상 60세 미만을 의미, limit 10으로 상위 10건만 조회
select *
from fashion_db.product_reviews
where "department name" = 'Trend'
and rating <= 3
and age between 50 and 59
limit 10;

-- ===================================================================
-- Section 4: 상품별 평점 분석
-- ===================================================================

-- [그림 5-9 결과]
-- 목적: 부서별, 상품별 평균 평점을 계산하여 개별 상품의 성과 파악
-- 결과: 각 부서 내 모든 상품(Clothing ID)의 평균 평점
-- 참고: group by 1,2는 부서와 상품 ID 두 컬럼으로 그룹화
select "department name",
"clothing id",
avg(rating) avg_rate
from fashion_db.product_reviews
group by 1,2;

-- [그림 5-10, 5-11 결과]
-- 목적: 부서별로 상품 평점 순위를 매겨 저평점 상품을 식별
-- 결과: 각 부서 내에서 평균 평점이 낮은 순서대로 순위(rnk) 부여
-- 참고: row_number() 윈도우 함수는 partition by로 부서별 그룹을 나누고, order by로 정렬 순서 지정
select *,
row_number() over(partition by "department name"
order by avg_rate) rnk
from
(select "department name",
"clothing id",
avg(rating) avg_rate
from fashion_db.product_reviews
group by 1,2) a;

-- [그림 5-12 결과]
-- 목적: 각 부서에서 평점이 가장 낮은 상위 10개 상품을 추출하여 개선 대상 식별
-- 결과: 부서별 하위 10개 상품의 ID와 평균 평점
-- 참고: where rnk <= 10으로 순위 1~10위까지만 필터링
select *
from
(select *,
row_number() over(partition by "department name" order by avg_rate) rnk
from
(select "department name",
"clothing id",
avg(rating) avg_rate
from fashion_db.product_reviews
group by 1,2) a) a
where rnk <= 10;

-- ===================================================================
-- Section 5: 서브쿼리 활용
-- ===================================================================

-- [그림 5-13 결과]
-- 목적: fashion_db.product_stats 테이블에서 Bottoms 부서의 상품 ID 목록 조회
-- 결과: Bottoms 부서에 속한 상품 ID 리스트
-- 참고: 이 결과를 다음 쿼리의 서브쿼리로 활용하여 in 조건 구성
select "clothing id"
from fashion_db.product_stats
where "department name" = 'Bottoms';

-- [138 페이지]
-- 목적: 서브쿼리와 in 연산자를 사용하여 Bottoms 부서 상품의 전체 리뷰 데이터 조회
-- 결과: Bottoms 부서 상품들의 모든 리뷰 정보를 상품 ID 순으로 정렬
-- 참고: in (select ...)는 서브쿼리 결과에 포함된 값들만 필터링
select *
from fashion_db.product_reviews
where "clothing id" in
(select "clothing id"
from fashion_db.product_stats
where "department name" = 'Bottoms')
order by "clothing id";

-- ===================================================================
-- Section 6: 연령대-부서 교차 분석
-- ===================================================================

-- [그림 5-15 결과]
-- 목적: 부서별, 연령대별 평균 평점을 계산하여 세분화된 고객 만족도 분석
-- 결과: 각 부서와 연령대 조합의 평균 평점 (예: Dresses 부서 30대 평점)
-- 참고: 2차원 교차 분석으로 마케팅 전략 수립에 유용
select "department name",
floor(age/10)*10 ageband,
avg(rating) avg_rating
from fashion_db.product_reviews
group by 1,2;

-- [그림 5-16 결과]
-- 목적: 연령대별로 부서 평점 순위를 매겨 어느 연령대가 어떤 부서를 선호하는지 분석
-- 결과: 각 연령대 내에서 부서별 평점 순위
-- 참고: partition by ageband로 연령대별 그룹 분리
select *,
row_number() over(partition by ageband order by avg_rating) rnk
from
(select "department name",
floor(age/10)*10 ageband,
avg(rating) avg_rating
from fashion_db.product_reviews
group by 1,2) a;

-- [그림 5-17 결과]
-- 목적: 각 연령대에서 평점이 가장 높은 부서(1위) 추출
-- 결과: 연령대별 최고 평점을 받은 부서 정보
-- 참고: where rnk = 1로 각 연령대의 1등 부서만 선택
select *
from
(select *,
row_number() over(partition by ageband order by avg_rating) rnk
from
(select "department name",
floor(age/10)*10 ageband,
avg(rating) avg_rating
from fashion_db.product_reviews
group by 1,2) a) a
where rnk = 1;

-- ===================================================================
-- Section 7: 텍스트 마이닝 - 사이즈 키워드 분석
-- ===================================================================

-- [표 5-2 결과]
-- 목적: 리뷰 텍스트에 'size' 키워드가 포함되어 있는지 확인하는 방법 학습
-- 결과: 각 리뷰에 대해 size 키워드 포함 여부를 1(포함) 또는 0(미포함)으로 표시
-- 참고: like '%size%'는 대소문자 구분 없이 size가 포함된 모든 텍스트 검색
select "review text",
case when "review text" like '%size%' then 1 else 0 end size_yn
from fashion_db.product_reviews;

-- [그림 5-18 결과]
-- 목적: 전체 리뷰 중 사이즈 관련 언급이 얼마나 있는지 집계
-- 결과: size 키워드 포함 리뷰 건수(n_size)와 전체 리뷰 건수(n_total)
-- 참고: sum(case when ...)은 조건을 만족하는 행의 개수를 집계
select sum(case when "review text" like '%size%' then 1 else 0 end) n_size,
count(*) n_total
from fashion_db.product_reviews;

-- [그림 5-19 결과]
-- 목적: 사이즈 관련 다양한 키워드(size, large, loose, small, tight)의 언급 빈도 분석
-- 결과: 각 키워드별 언급 건수와 전체 리뷰 수
-- 참고: 사이즈 관련 불만이 어떤 키워드로 표현되는지 파악 가능
select sum(case when "review text" like '%size%' then 1 else 0 end) n_size,
sum(case when "review text" like '%large%' then 1 else 0 end) n_large,
sum(case when "review text" like '%loose%' then 1 else 0 end) n_loose,
sum(case when "review text" like '%small%' then 1 else 0 end) n_small,
sum(case when "review text" like '%tight%' then 1 else 0 end) n_tight,
sum(1) n_total
from fashion_db.product_reviews;

-- [그림 5-20 결과]
-- 목적: 부서별로 사이즈 관련 키워드 언급 빈도를 분석하여 어느 부서에서 사이즈 문제가 많은지 파악
-- 결과: 각 부서의 사이즈 키워드별 언급 건수
-- 참고: group by 1로 부서별 집계
select "department name",
sum(case when "review text" like '%size%' then 1 else 0 end) n_size,
sum(case when "review text" like '%large%' then 1 else 0 end) n_large,
sum(case when "review text" like '%loose%' then 1 else 0 end) n_loose,
sum(case when "review text" like '%small%' then 1 else 0 end) n_small,
sum(case when "review text" like '%tight%' then 1 else 0 end) n_tight,
sum(1) n_total
from fashion_db.product_reviews
group by 1;

-- [그림 5-21 결과]
-- 목적: 연령대와 부서를 교차하여 사이즈 키워드 언급 건수를 세분화 분석
-- 결과: 연령대별, 부서별 사이즈 키워드 언급 건수
-- 참고: group by 1,2로 연령대와 부서 두 차원으로 집계
select floor(age/10)*10 ageband,
"department name",
sum(case when "review text" like '%size%' then 1 else 0 end) n_size,
sum(case when "review text" like '%large%' then 1 else 0 end) n_large,
sum(case when "review text" like '%loose%' then 1 else 0 end) n_loose,
sum(case when "review text" like '%small%' then 1 else 0 end) n_small,
sum(case when "review text" like '%tight%' then 1 else 0 end) n_tight,
sum(1) n_total
from fashion_db.product_reviews
group by 1,2
order by 1,2;

-- [그림 5-23 결과]
-- 목적: 연령대와 부서별 사이즈 키워드 언급 비율을 계산하여 상대적 비교
-- 결과: 각 연령대-부서 조합에서 사이즈 키워드가 차지하는 비율 (0~1 사이 값)
-- 참고: sum(...)/sum(1)로 비율 계산, 건수 대신 비율로 표현하여 규모가 다른 그룹 간 비교 가능
select floor(age/10)*10 ageband,
"department name",
sum(case when "review text" like '%size%' then 1 else 0 end)/sum(1) n_size,
sum(case when "review text" like '%large%' then 1 else 0 end)/sum(1) n_large,
sum(case when "review text" like '%loose%' then 1 else 0 end)/sum(1) n_loose,
sum(case when "review text" like '%small%' then 1 else 0 end)/sum(1) n_small,
sum(case when "review text" like '%tight%' then 1 else 0 end)/sum(1) n_tight
from fashion_db.product_reviews
group by 1,2
order by 1,2;

-- ===================================================================
-- Section 8: 상품별 사이즈 키워드 분석
-- ===================================================================

-- [그림 5-25 결과]
-- 목적: 상품별로 size 키워드 언급 건수를 집계하여 어떤 상품에서 사이즈 문제가 많은지 파악
-- 결과: 각 상품(Clothing ID)의 size 키워드 언급 건수
-- 참고: 상품 개선 우선순위 결정에 활용 가능
select "clothing id",
sum(case when "review text" like '%size%' then 1 else 0 end) n_size
from fashion_db.product_reviews
group by 1;

-- [그림 5-26 결과]
-- 목적: 상품별 사이즈 키워드 상세 분석 - 건수와 비율 모두 계산
-- 결과: 각 상품의 사이즈 관련 키워드 언급 건수(n_size_t)와 비율(n_size, n_large 등)
-- 참고: 비율을 통해 리뷰 수가 적은 상품과 많은 상품을 공정하게 비교 가능
select "clothing id",
sum(case when "review text" like '%size%' then 1 else 0 end) n_size_t,
sum(case when "review text" like '%size%' then 1 else 0 end)/sum(1) n_size,
sum(case when "review text" like '%large%' then 1 else 0 end)/sum(1) n_large,
sum(case when "review text" like '%loose%' then 1 else 0 end)/sum(1) n_loose,
sum(case when "review text" like '%small%' then 1 else 0 end)/sum(1) n_small,
sum(case when "review text" like '%tight%' then 1 else 0 end)/sum(1) n_tight
from fashion_db.product_reviews
group by 1;

-- ===================================================================
-- Section 9: 분석 결과 테이블 저장
-- ===================================================================

-- [151 페이지 쿼리]
-- 목적: 상품별 사이즈 통계 분석 결과를 size_stats 테이블로 저장하여 반복 조회 최적화
-- 결과: fashion_db.size_stats 테이블 생성 및 상품별 사이즈 키워드 통계 저장
-- 참고: create table as select(ctas) 문법으로 쿼리 결과를 테이블로 저장
create table fashion_db.size_stats as
select "clothing id",
sum(case when "review text" like '%size%' then 1 else 0 end) n_size_t,
sum(case when "review text" like '%size%' then 1 else 0 end)/sum(1) n_size,
sum(case when "review text" like '%large%' then 1 else 0 end)/sum(1) n_large,
sum(case when "review text" like '%loose%' then 1 else 0 end)/sum(1) n_loose,
sum(case when "review text" like '%small%' then 1 else 0 end)/sum(1) n_small,
sum(case when "review text" like '%tight%' then 1 else 0 end)/sum(1) n_tight
from fashion_db.product_reviews
group by 1;
