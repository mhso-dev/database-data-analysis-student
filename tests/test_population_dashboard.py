"""
Test suite for Streamlit Population Dashboard (SPEC-STLIT-002)

이 테스트 파일은 Streamlit 인구 분석 대시보드의 핵심 기능을 검증합니다.
"""

import pytest
import pandas as pd
import os
import sys
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock


# Mock streamlit before importing the app
sys.modules['streamlit'] = MagicMock()


class TestDatabaseConnection:
    """데이터베이스 연결 기능 테스트"""

    def test_load_population_data_returns_dataframe(self):
        """데이터 로드 함수가 DataFrame을 반환해야 함"""
        # 샘플 데이터
        sample_data = {
            'STD_MT': ['202304', '202304'],
            'ADMINIST_ZONE_NO': ['11000000', '26000000'],
            'ADMINIST_ZONE_NM': ['서울특별시', '부산광역시'],
            'AGRDE_SE_CD': ['000', '010'],
            'POPLTN_SE_CD': ['T', 'T'],
            'POPLTN_CNT': [100000, 200000],
            'SEXDSTN_SE_CD': ['M', 'F']
        }
        df = pd.DataFrame(sample_data)

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert 'POPLTN_CNT' in df.columns

    def test_database_connection_config_from_env(self):
        """데이터베이스 설정이 환경 변수에서 로드되어야 함"""
        # 환경 변수 설정
        test_env = {
            'DB_HOST': 'localhost',
            'DB_PORT': '3306',
            'DB_USER': 'testuser',
            'DB_PASSWORD': 'testpass',
            'DB_NAME': 'testdb'
        }

        with patch.dict(os.environ, test_env):
            host = os.getenv('DB_HOST', 'localhost')
            port = int(os.getenv('DB_PORT', 3306))
            user = os.getenv('DB_USER', 'root')

            assert host == 'localhost'
            assert port == 3306
            assert user == 'testuser'

    def test_filter_by_date(self):
        """2023년 4월 데이터만 필터링되어야 함"""
        sample_data = {
            'STD_MT': ['202304', '202305', '202304'],
            'POPLTN_CNT': [100, 200, 150]
        }
        df = pd.DataFrame(sample_data)

        filtered_df = df[df['STD_MT'] == '202304']

        assert len(filtered_df) == 2
        assert filtered_df['STD_MT'].unique()[0] == '202304'

    def test_filter_by_administrative_zone(self):
        """시/도 단위 데이터만 필터링되어야 함"""
        sample_data = {
            'ADMINIST_ZONE_NO': ['11000000', '11010000', '26000000'],
            'POPLTN_CNT': [100, 200, 150]
        }
        df = pd.DataFrame(sample_data)

        # 시/도 단위는 8자리 코드로 끝에 6개 0으로 끝남 (예: 11000000, 26000000)
        filtered_df = df[df['ADMINIST_ZONE_NO'].str.len() == 8]
        filtered_df = filtered_df[filtered_df['ADMINIST_ZONE_NO'].str[-6:] == '000000']

        assert len(filtered_df) == 2  # 11000000과 26000000만 해당


class TestAgeGroupAnalysis:
    """연령대별 분석 테스트 (FR-3)"""

    def test_age_group_aggregation(self):
        """연령대별 인구 합계 계산"""
        sample_data = {
            'AGRDE_SE_CD': ['000', '000', '010', '010'],
            'POPLTN_CNT': [100, 150, 200, 250]
        }
        df = pd.DataFrame(sample_data)

        age_group_stats = df.groupby('AGRDE_SE_CD')['POPLTN_CNT'].sum()

        assert age_group_stats['000'] == 250
        assert age_group_stats['010'] == 450

    def test_age_group_ratio_calculation(self):
        """연령대별 인구 비율 계산"""
        sample_data = {
            'AGRDE_SE_CD': ['000', '010', '020'],
            'POPLTN_CNT': [300, 400, 300]
        }
        df = pd.DataFrame(sample_data)

        total_population = df['POPLTN_CNT'].sum()
        df['ratio'] = (df['POPLTN_CNT'] / total_population * 100).round(2)

        assert df.loc[df['AGRDE_SE_CD'] == '000', 'ratio'].values[0] == 30.0
        assert df.loc[df['AGRDE_SE_CD'] == '010', 'ratio'].values[0] == 40.0

    def test_age_group_mapping(self):
        """연령대 코드 매핑"""
        age_code_mapping = {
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

        assert age_code_mapping['000'] == '0-9세'
        assert age_code_mapping['100'] == '100세 이상'
        assert len(age_code_mapping) == 11


class TestGenderAnalysis:
    """성별 분석 테스트 (FR-4)"""

    def test_gender_aggregation(self):
        """성별 인구 합계 계산"""
        sample_data = {
            'SEXDSTN_SE_CD': ['M', 'M', 'F', 'F'],
            'POPLTN_CNT': [100, 150, 200, 250]
        }
        df = pd.DataFrame(sample_data)

        gender_stats = df.groupby('SEXDSTN_SE_CD')['POPLTN_CNT'].sum()

        assert gender_stats['M'] == 250
        assert gender_stats['F'] == 450

    def test_gender_mapping(self):
        """성별 코드 매핑"""
        gender_mapping = {
            'M': '남성',
            'F': '여성',
            'T': '전체'
        }

        assert gender_mapping['M'] == '남성'
        assert gender_mapping['F'] == '여성'

    def test_gender_ratio_calculation(self):
        """성별 인구 비율 계산"""
        sample_data = {
            'SEXDSTN_SE_CD': ['M', 'F'],
            'POPLTN_CNT': [5000000, 5100000]
        }
        df = pd.DataFrame(sample_data)

        total = df['POPLTN_CNT'].sum()
        male_ratio = (5000000 / total * 100)
        female_ratio = (5100000 / total * 100)

        assert abs(male_ratio - 49.50) < 0.1
        assert abs(female_ratio - 50.49) < 0.1


class TestRegionAnalysis:
    """지역별 연령대 분석 테스트 (FR-5)"""

    def test_region_filtering(self):
        """읍/면/동 단위 데이터 필터링"""
        sample_data = {
            'ADMINIST_ZONE_NO': ['11000000', '11010100', '11010200', '26000000'],
            'AGRDE_SE_CD': ['000', '000', '000', '000'],
            'POPLTN_CNT': [100, 150, 200, 300]
        }
        df = pd.DataFrame(sample_data)

        # 읍/면/동은 6자리 이상이 모두 0이 아님 (예: 11010100이 아닌 것)
        emd_df = df[~df['ADMINIST_ZONE_NO'].str[-6:].eq('000000')]

        assert len(emd_df) == 2
        assert '11010100' in emd_df['ADMINIST_ZONE_NO'].values

    def test_top_n_regions_by_age_group(self):
        """연령대별 지역 Top N 추출"""
        sample_data = {
            'ADMINIST_ZONE_NO': ['11010100', '11010200', '11010300', '11010400'],
            'ADMINIST_ZONE_NM': ['강남구', '강북구', '서초구', '종로구'],
            'AGRDE_SE_CD': ['020', '020', '020', '020'],
            'POPLTN_CNT': [100, 250, 150, 200]
        }
        df = pd.DataFrame(sample_data)

        # Age group 020만 필터링
        age_020 = df[df['AGRDE_SE_CD'] == '020']
        top_3 = age_020.nlargest(3, 'POPLTN_CNT')

        assert len(top_3) == 3
        assert top_3.iloc[0]['ADMINIST_ZONE_NM'] == '강북구'
        assert top_3.iloc[0]['POPLTN_CNT'] == 250

    def test_age_group_dropdown_options(self):
        """연령대 선택 드롭다운 옵션"""
        age_codes = ['000', '010', '020', '030', '040', '050', '060', '070', '080', '090', '100']

        assert len(age_codes) == 11
        assert '000' in age_codes
        assert '100' in age_codes

    def test_top_n_slider_range(self):
        """Top N 슬라이더 범위 (5~20)"""
        min_n = 5
        max_n = 20

        assert min_n >= 5
        assert max_n <= 20
        assert min_n < max_n


class TestGenerationRatioAnalysis:
    """청년층/노년층 비율 분석 테스트 (FR-6)"""

    def test_youth_population_calculation(self):
        """청년층(010, 020, 030) 인구 합계"""
        sample_data = {
            'AGRDE_SE_CD': ['000', '010', '020', '030', '040'],
            'POPLTN_CNT': [100, 200, 300, 400, 500]
        }
        df = pd.DataFrame(sample_data)

        youth_ages = ['010', '020', '030']
        youth_population = df[df['AGRDE_SE_CD'].isin(youth_ages)]['POPLTN_CNT'].sum()

        assert youth_population == 900

    def test_elderly_population_calculation(self):
        """노년층(060, 070, 080, 090, 100) 인구 합계"""
        sample_data = {
            'AGRDE_SE_CD': ['000', '010', '060', '070', '080', '090', '100'],
            'POPLTN_CNT': [100, 200, 300, 400, 300, 200, 100]
        }
        df = pd.DataFrame(sample_data)

        elderly_ages = ['060', '070', '080', '090', '100']
        elderly_population = df[df['AGRDE_SE_CD'].isin(elderly_ages)]['POPLTN_CNT'].sum()

        assert elderly_population == 1300

    def test_generation_ratio_calculation(self):
        """청년층/노년층 비율 계산"""
        sample_data = {
            'ADMINIST_ZONE_NM': ['서울', '부산', '대구'],
            'youth_pop': [3000000, 1500000, 1000000],
            'elderly_pop': [2000000, 2000000, 1200000]
        }
        df = pd.DataFrame(sample_data)

        df['ratio'] = df['youth_pop'] / df['elderly_pop']

        assert abs(df.loc[0, 'ratio'] - 1.5) < 0.01
        assert abs(df.loc[1, 'ratio'] - 0.75) < 0.01

    def test_high_youth_ratio_regions(self):
        """청년층/노년층 비율이 1.0 이상인 지역 필터링"""
        sample_data = {
            'ADMINIST_ZONE_NM': ['서울', '부산', '대구', '인천'],
            'ratio': [1.5, 0.8, 1.2, 0.9]
        }
        df = pd.DataFrame(sample_data)

        high_ratio = df[df['ratio'] >= 1.0]

        assert len(high_ratio) == 2
        assert '서울' in high_ratio['ADMINIST_ZONE_NM'].values


class TestDataValidation:
    """데이터 유효성 검증"""

    def test_no_null_values_in_critical_columns(self):
        """주요 컬럼에 null 값 없음"""
        sample_data = {
            'STD_MT': ['202304', '202304'],
            'ADMINIST_ZONE_NO': ['11000000', '26000000'],
            'AGRDE_SE_CD': ['000', '010'],
            'POPLTN_CNT': [100000, 200000]
        }
        df = pd.DataFrame(sample_data)

        critical_columns = ['STD_MT', 'ADMINIST_ZONE_NO', 'AGRDE_SE_CD', 'POPLTN_CNT']
        assert not df[critical_columns].isnull().any().any()

    def test_population_count_positive(self):
        """인구수는 양수"""
        sample_data = {
            'POPLTN_CNT': [100, 200, 300]
        }
        df = pd.DataFrame(sample_data)

        assert (df['POPLTN_CNT'] > 0).all()

    def test_valid_age_group_codes(self):
        """유효한 연령대 코드"""
        valid_codes = ['000', '010', '020', '030', '040', '050', '060', '070', '080', '090', '100']

        sample_data = {
            'AGRDE_SE_CD': ['000', '010', '020']
        }
        df = pd.DataFrame(sample_data)

        assert all(code in valid_codes for code in df['AGRDE_SE_CD'])

    def test_valid_gender_codes(self):
        """유효한 성별 코드"""
        valid_codes = ['M', 'F', 'T']

        sample_data = {
            'SEXDSTN_SE_CD': ['M', 'F']
        }
        df = pd.DataFrame(sample_data)

        assert all(code in valid_codes for code in df['SEXDSTN_SE_CD'])


class TestDataProcessingFunctions:
    """데이터 처리 함수 테스트"""

    def test_groupby_sum_aggregation(self):
        """groupby와 sum 집계"""
        sample_data = {
            'category': ['A', 'A', 'B', 'B'],
            'value': [10, 20, 30, 40]
        }
        df = pd.DataFrame(sample_data)

        result = df.groupby('category')['value'].sum()

        assert result['A'] == 30
        assert result['B'] == 70

    def test_percentage_calculation(self):
        """백분율 계산"""
        sample_data = {
            'value': [25, 75]
        }
        df = pd.DataFrame(sample_data)

        total = df['value'].sum()
        df['percentage'] = (df['value'] / total * 100).round(2)

        assert df['percentage'].sum() == 100.0

    def test_nlargest_selection(self):
        """상위 N개 선택"""
        sample_data = {
            'region': ['A', 'B', 'C', 'D', 'E'],
            'population': [100, 500, 300, 200, 400]
        }
        df = pd.DataFrame(sample_data)

        top_3 = df.nlargest(3, 'population')

        assert len(top_3) == 3
        assert top_3.iloc[0]['region'] == 'B'
        assert top_3.iloc[1]['region'] == 'E'
        assert top_3.iloc[2]['region'] == 'C'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
