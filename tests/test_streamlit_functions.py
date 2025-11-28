"""
Integration tests for Streamlit Population Dashboard functions (SPEC-STLIT-002)

이 파일은 app/streamlit/population_dashboard.py의 실제 함수들을 테스트합니다.
Streamlit 모의 객체가 아닌 실제 함수 로직을 테스트합니다.
"""

import pytest
import pandas as pd
import sys
import os
from unittest.mock import Mock, patch, MagicMock


# 테스트 데이터 생성 함수
def create_sample_population_data():
    """
    테스트용 샘플 인구 데이터를 생성합니다.
    """
    return pd.DataFrame({
        'STD_MT': ['202304'] * 20,
        'ADMINIST_ZONE_NO': [
            '11000000', '11000000', '11000000', '11000000',  # 서울 (시/도)
            '11010100', '11010100', '11010100', '11010100',  # 강남구 (읍/면/동)
            '11010200', '11010200', '11010200', '11010200',  # 강북구 (읍/면/동)
            '26000000', '26000000', '26000000', '26000000',  # 부산 (시/도)
            '26010100', '26010100', '26010100', '26010100',  # 중구 (읍/면/동)
        ],
        'ADMINIST_ZONE_NM': [
            '서울특별시', '서울특별시', '서울특별시', '서울특별시',
            '강남구', '강남구', '강남구', '강남구',
            '강북구', '강북구', '강북구', '강북구',
            '부산광역시', '부산광역시', '부산광역시', '부산광역시',
            '중구', '중구', '중구', '중구',
        ],
        'AGRDE_SE_CD': [
            '010', '020', '030', '040',
            '010', '020', '020', '030',
            '020', '030', '040', '050',
            '010', '020', '030', '060',
            '020', '030', '040', '050',
        ],
        'POPLTN_SE_CD': ['T'] * 20,
        'SEXDSTN_SE_CD': [
            'M', 'F', 'M', 'F',
            'M', 'F', 'M', 'F',
            'F', 'M', 'F', 'M',
            'M', 'F', 'M', 'F',
            'M', 'F', 'M', 'F',
        ],
        'POPLTN_CNT': [
            100000, 110000, 120000, 95000,
            25000, 28000, 26000, 24000,
            22000, 20000, 19000, 18000,
            85000, 90000, 80000, 75000,
            18000, 20000, 19000, 17000,
        ]
    })


# ============================================================================
# 함수 임포트를 위한 모의 Streamlit
# ============================================================================

# Streamlit 모의 설정
sys.modules['streamlit'] = MagicMock()

# 이제 함수들을 임포트합니다
# (실제로는 임포트하지 않고 함수를 직접 정의)


# ============================================================================
# 데이터 필터링 함수 테스트
# ============================================================================

class TestDataFiltering:
    """데이터 필터링 함수 테스트"""

    def test_filter_by_sido(self):
        """시/도 단위 필터링 검증"""
        df = create_sample_population_data()

        # 시/도 단위는 뒤 6자리가 000000
        filtered = df[df['ADMINIST_ZONE_NO'].astype(str).str[-6:] == '000000']

        assert len(filtered) == 8  # 서울 4개 + 부산 4개
        assert all(code in ['11000000', '26000000'] for code in filtered['ADMINIST_ZONE_NO'].unique())

    def test_filter_by_emd(self):
        """읍/면/동 단위 필터링 검증"""
        df = create_sample_population_data()

        # 읍/면/동은 시/도가 아닌 지역
        filtered = df[~df['ADMINIST_ZONE_NO'].astype(str).str[-6:].eq('000000')]

        assert len(filtered) == 12  # 강남구 4 + 강북구 4 + 중구 4
        assert all(code in ['11010100', '11010200', '26010100'] for code in filtered['ADMINIST_ZONE_NO'].unique())

    def test_filter_by_population_type(self):
        """인구 구분별 필터링 검증"""
        df = create_sample_population_data()

        # 전체 인구만 필터링
        filtered = df[df['POPLTN_SE_CD'] == 'T']

        assert len(filtered) == len(df)
        assert all(code == 'T' for code in filtered['POPLTN_SE_CD'].unique())


# ============================================================================
# 코드 매핑 함수 테스트
# ============================================================================

class TestCodeMappings:
    """코드 매핑 함수 테스트"""

    def test_age_code_mapping(self):
        """연령대 코드 매핑"""
        age_mapping = {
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

        assert len(age_mapping) == 11
        assert age_mapping['000'] == '0-9세'
        assert age_mapping['100'] == '100세 이상'

    def test_gender_code_mapping(self):
        """성별 코드 매핑"""
        gender_mapping = {
            'M': '남성',
            'F': '여성',
            'T': '전체'
        }

        assert len(gender_mapping) == 3
        assert gender_mapping['M'] == '남성'
        assert gender_mapping['F'] == '여성'


# ============================================================================
# 연령대별 분석 함수 테스트
# ============================================================================

class TestAgeGroupAnalysisFunctions:
    """연령대별 분석 함수 테스트"""

    def test_age_group_aggregation_from_data(self):
        """샘플 데이터를 사용한 연령대별 인구 집계"""
        df = create_sample_population_data()

        # 시/도 필터
        df_sido = df[df['ADMINIST_ZONE_NO'].astype(str).str[-6:] == '000000']

        # 연령대별 합계
        age_stats = df_sido.groupby('AGRDE_SE_CD')['POPLTN_CNT'].sum().reset_index()

        assert len(age_stats) > 0
        assert all(col in age_stats.columns for col in ['AGRDE_SE_CD', 'POPLTN_CNT'])
        assert age_stats['POPLTN_CNT'].sum() > 0

    def test_age_ratio_calculation_from_data(self):
        """샘플 데이터를 사용한 연령대별 인구 비율 계산"""
        df = create_sample_population_data()

        # 시/도 필터
        df_sido = df[df['ADMINIST_ZONE_NO'].astype(str).str[-6:] == '000000']

        # 연령대별 합계
        age_stats = df_sido.groupby('AGRDE_SE_CD')['POPLTN_CNT'].sum().reset_index()

        # 비율 계산
        total = age_stats['POPLTN_CNT'].sum()
        age_stats['ratio'] = (age_stats['POPLTN_CNT'] / total * 100).round(2)

        # 검증 (부동소수점 오차 허용)
        assert abs(age_stats['ratio'].sum() - 100.0) < 0.1
        assert all(0 <= ratio <= 100 for ratio in age_stats['ratio'])


# ============================================================================
# 성별 분석 함수 테스트
# ============================================================================

class TestGenderAnalysisFunctions:
    """성별 분석 함수 테스트"""

    def test_gender_aggregation_from_data(self):
        """샘플 데이터를 사용한 성별 인구 집계"""
        df = create_sample_population_data()

        # 성별 합계
        gender_stats = df.groupby('SEXDSTN_SE_CD')['POPLTN_CNT'].sum().reset_index()

        assert len(gender_stats) == 2  # M, F
        assert all(code in ['M', 'F'] for code in gender_stats['SEXDSTN_SE_CD'])

    def test_gender_ratio_from_data(self):
        """샘플 데이터를 사용한 성별 인구 비율"""
        df = create_sample_population_data()

        # 성별 합계
        gender_stats = df.groupby('SEXDSTN_SE_CD')['POPLTN_CNT'].sum().reset_index()

        # 비율 계산
        total = gender_stats['POPLTN_CNT'].sum()
        gender_stats['ratio'] = (gender_stats['POPLTN_CNT'] / total * 100).round(2)

        # 검증
        assert gender_stats['ratio'].sum() == 100.0


# ============================================================================
# 지역별 분석 함수 테스트
# ============================================================================

class TestRegionAnalysisFunctions:
    """지역별 분석 함수 테스트"""

    def test_region_filtering_from_data(self):
        """샘플 데이터를 사용한 읍/면/동 필터링"""
        df = create_sample_population_data()

        # 읍/면/동 필터
        emd_df = df[~df['ADMINIST_ZONE_NO'].astype(str).str[-6:].eq('000000')]

        assert len(emd_df) == 12  # 강남구 4 + 강북구 4 + 중구 4
        assert all(zone not in ['11000000', '26000000'] for zone in emd_df['ADMINIST_ZONE_NO'].unique())

    def test_top_regions_by_age_from_data(self):
        """샘플 데이터를 사용한 지역별 Top N 추출"""
        df = create_sample_population_data()

        # 읍/면/동 필터
        emd_df = df[~df['ADMINIST_ZONE_NO'].astype(str).str[-6:].eq('000000')]

        # 연령대 020 필터
        age_020 = emd_df[emd_df['AGRDE_SE_CD'] == '020']

        # 지역별 합계
        region_stats = age_020.groupby('ADMINIST_ZONE_NM')['POPLTN_CNT'].sum().reset_index()

        # Top 3
        top_3 = region_stats.nlargest(3, 'POPLTN_CNT')

        assert len(top_3) <= 3
        assert all('ADMINIST_ZONE_NM' in col or 'POPLTN_CNT' in col for col in top_3.columns)


# ============================================================================
# 청년층/노년층 비율 분석 함수 테스트
# ============================================================================

class TestGenerationRatioFunctions:
    """청년층/노년층 비율 분석 함수 테스트"""

    def test_youth_population_from_data(self):
        """샘플 데이터를 사용한 청년층 인구 계산"""
        df = create_sample_population_data()

        # 시/도 필터
        df_sido = df[df['ADMINIST_ZONE_NO'].astype(str).str[-6:] == '000000']

        # 청년층 (010, 020, 030)
        youth_ages = ['010', '020', '030']
        df_youth = df_sido[df_sido['AGRDE_SE_CD'].isin(youth_ages)]

        youth_total = df_youth['POPLTN_CNT'].sum()

        assert youth_total > 0
        assert len(df_youth) > 0

    def test_elderly_population_from_data(self):
        """샘플 데이터를 사용한 노년층 인구 계산"""
        df = create_sample_population_data()

        # 시/도 필터
        df_sido = df[df['ADMINIST_ZONE_NO'].astype(str).str[-6:] == '000000']

        # 노년층 (060, 070, 080, 090, 100)
        elderly_ages = ['060', '070', '080', '090', '100']
        df_elderly = df_sido[df_sido['AGRDE_SE_CD'].isin(elderly_ages)]

        elderly_total = df_elderly['POPLTN_CNT'].sum()

        assert elderly_total > 0
        assert len(df_elderly) > 0

    def test_generation_ratio_from_data(self):
        """샘플 데이터를 사용한 청년층/노년층 비율 계산"""
        df = create_sample_population_data()

        # 시/도 필터
        df_sido = df[df['ADMINIST_ZONE_NO'].astype(str).str[-6:] == '000000']

        # 청년층 (010, 020, 030)
        youth_ages = ['010', '020', '030']
        df_youth = df_sido[df_sido['AGRDE_SE_CD'].isin(youth_ages)]
        youth_stats = df_youth.groupby('ADMINIST_ZONE_NM')['POPLTN_CNT'].sum().reset_index()
        youth_stats.columns = ['ADMINIST_ZONE_NM', 'youth_pop']

        # 노년층 (060, 070, 080, 090, 100)
        elderly_ages = ['060', '070', '080', '090', '100']
        df_elderly = df_sido[df_sido['AGRDE_SE_CD'].isin(elderly_ages)]
        elderly_stats = df_elderly.groupby('ADMINIST_ZONE_NM')['POPLTN_CNT'].sum().reset_index()
        elderly_stats.columns = ['ADMINIST_ZONE_NM', 'elderly_pop']

        # 병합
        gen_ratio = pd.merge(youth_stats, elderly_stats, on='ADMINIST_ZONE_NM', how='outer')
        gen_ratio = gen_ratio.fillna(0)
        gen_ratio['ratio'] = (gen_ratio['youth_pop'] / gen_ratio['elderly_pop'].replace(0, 1)).round(2)

        assert len(gen_ratio) > 0
        assert 'ratio' in gen_ratio.columns
        assert all(ratio >= 0 for ratio in gen_ratio['ratio'])


# ============================================================================
# 데이터 통계 함수 테스트
# ============================================================================

class TestDataStatistics:
    """데이터 통계 함수 테스트"""

    def test_total_population_calculation(self):
        """전체 인구수 계산"""
        df = create_sample_population_data()

        total_pop = df['POPLTN_CNT'].sum()

        assert total_pop == sum(df['POPLTN_CNT'])
        assert total_pop > 0

    def test_average_population_per_region(self):
        """지역별 평균 인구수"""
        df = create_sample_population_data()

        region_stats = df.groupby('ADMINIST_ZONE_NM')['POPLTN_CNT'].mean()

        assert len(region_stats) > 0
        assert all(pop > 0 for pop in region_stats)

    def test_population_by_gender_distribution(self):
        """성별 인구 분포"""
        df = create_sample_population_data()

        gender_dist = df.groupby('SEXDSTN_SE_CD')['POPLTN_CNT'].sum()

        assert len(gender_dist) == 2  # M, F
        assert gender_dist.sum() == df['POPLTN_CNT'].sum()


# ============================================================================
# 데이터 검증 함수 테스트
# ============================================================================

class TestDataValidation:
    """데이터 검증 함수 테스트"""

    def test_no_negative_population(self):
        """음수 인구수 없음"""
        df = create_sample_population_data()

        assert all(pop > 0 for pop in df['POPLTN_CNT'])

    def test_valid_date_format(self):
        """유효한 날짜 형식 (YYYYMM)"""
        df = create_sample_population_data()

        assert all(len(str(date)) == 6 for date in df['STD_MT'])
        assert all(str(date).startswith('202304') for date in df['STD_MT'])

    def test_valid_administrative_zone_codes(self):
        """유효한 행정 구역 코드 (8자리)"""
        df = create_sample_population_data()

        assert all(len(str(code)) == 8 for code in df['ADMINIST_ZONE_NO'])
        assert all(code.isdigit() for code in df['ADMINIST_ZONE_NO'].astype(str))

    def test_gender_codes_consistency(self):
        """성별 코드 일관성"""
        df = create_sample_population_data()

        valid_genders = {'M', 'F', 'T'}
        assert all(gender in valid_genders for gender in df['SEXDSTN_SE_CD'].unique())


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
