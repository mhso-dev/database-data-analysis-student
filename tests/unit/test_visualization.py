"""
Unit tests for visualization module.

Tests for Plotly dashboard creation and visualization functions.

@SPEC:SQL-002 → @TEST:VIZ-001
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch


class TestVisualization:
    """Test visualization and dashboard creation."""

    def test_age_distribution_chart(self):
        """RED: Test creating age distribution chart."""
        from src.sql_analysis.visualization import create_age_distribution_chart

        # Create mock data
        df = pd.DataFrame({
            "연령대": ["0-9세", "10-19세", "20-29세", "30-39세", "40-49세"],
            "AGRDE_POPLTN_CNT": [1000000, 1100000, 1200000, 1100000, 1000000]
        })

        fig = create_age_distribution_chart(df)

        assert fig is not None
        assert hasattr(fig, "data")
        assert len(fig.data) > 0

    def test_gender_distribution_chart(self):
        """RED: Test creating gender distribution chart."""
        from src.sql_analysis.visualization import create_gender_distribution_chart

        df = pd.DataFrame({
            "성별": ["남성", "여성"],
            "SE_POPLTN_CNT": [25000000, 26000000]
        })

        fig = create_gender_distribution_chart(df)

        assert fig is not None
        assert hasattr(fig, "data")

    def test_population_pyramid_chart(self):
        """RED: Test creating population pyramid chart."""
        from src.sql_analysis.visualization import create_population_pyramid_chart

        df = pd.DataFrame({
            "연령대": ["0-9세", "10-19세", "20-29세"],
            "남성": [500000, 550000, 600000],
            "여성": [480000, 540000, 620000]
        })

        fig = create_population_pyramid_chart(df)

        assert fig is not None
        assert hasattr(fig, "data")

    def test_regional_age_rank_chart(self):
        """RED: Test creating regional age rank chart."""
        from src.sql_analysis.visualization import create_regional_age_rank_chart

        df = pd.DataFrame({
            "연령대": ["0-9세", "10-19세", "20-29세"],
            "ADMINIST_ZONE_NM": ["서울시", "부산시", "대구시"],
            "POPLTN_CNT": [500000, 450000, 420000]
        })

        fig = create_regional_age_rank_chart(df)

        assert fig is not None
        assert hasattr(fig, "data")

    def test_youth_elderly_ratio_chart(self):
        """RED: Test creating youth/elderly ratio chart."""
        from src.sql_analysis.visualization import create_youth_elderly_ratio_chart

        df = pd.DataFrame({
            "ADMINIST_ZONE_NM": ["서울", "부산", "대구", "인천"],
            "YOUTH_RATE": [0.25, 0.23, 0.22, 0.24],
            "ELDERLY_RATE": [0.15, 0.18, 0.20, 0.16]
        })

        fig = create_youth_elderly_ratio_chart(df)

        assert fig is not None
        assert hasattr(fig, "data")

    def test_young_population_chart(self):
        """RED: Test creating young population (20-30s) chart."""
        from src.sql_analysis.visualization import create_young_population_chart

        df = pd.DataFrame({
            "ADMINIST_ZONE_NM": ["강남구", "서초구", "송파구"],
            "YOUNG_RATE": [0.30, 0.28, 0.27]
        })

        fig = create_young_population_chart(df)

        assert fig is not None
        assert hasattr(fig, "data")

    def test_elderly_population_chart(self):
        """RED: Test creating elderly population (60+) chart."""
        from src.sql_analysis.visualization import create_elderly_population_chart

        df = pd.DataFrame({
            "ADMINIST_ZONE_NM": ["강진군", "진안군", "임실군"],
            "POP_60PLUS_RATE": [0.45, 0.42, 0.40]
        })

        fig = create_elderly_population_chart(df)

        assert fig is not None
        assert hasattr(fig, "data")

    def test_dashboard_creation(self):
        """RED: Test creating integrated dashboard."""
        from src.sql_analysis.visualization import create_dashboard

        # Create mock data
        mock_data = {
            "age_dist": pd.DataFrame({
                "연령대": ["0-9세", "10-19세"],
                "AGRDE_POPLTN_CNT": [1000000, 1100000]
            }),
            "gender_dist": pd.DataFrame({
                "성별": ["남성", "여성"],
                "SE_POPLTN_CNT": [25000000, 26000000]
            }),
            "pyramid": pd.DataFrame({
                "연령대": ["0-9세", "0-9세"],
                "성별": ["남성", "여성"],
                "POPLTN_CNT": [500000, 480000]
            }),
            "regional_rank": pd.DataFrame({
                "ADMINIST_ZONE_NM": ["서울"],
                "POPLTN_CNT": [500000]
            }),
            "youth_elderly": pd.DataFrame({
                "ADMINIST_ZONE_NM": ["서울"],
                "YOUTH_RATE": [0.25],
                "ELDERLY_RATE": [0.15]
            }),
            "young_top10": pd.DataFrame({
                "ADMINIST_ZONE_NM": ["강남구"],
                "YOUNG_RATE": [0.30]
            }),
            "elderly_top10": pd.DataFrame({
                "ADMINIST_ZONE_NM": ["강진군"],
                "POP_60PLUS_RATE": [0.45]
            })
        }

        dashboard = create_dashboard(mock_data)

        assert dashboard is not None
        assert hasattr(dashboard, "data")
        assert hasattr(dashboard, "layout")

    def test_dashboard_has_multiple_subplots(self):
        """RED: Test that dashboard contains multiple subplots."""
        from src.sql_analysis.visualization import create_dashboard

        mock_data = {
            "age_dist": pd.DataFrame({
                "연령대": ["0-9세"],
                "AGRDE_POPLTN_CNT": [1000000]
            }),
            "gender_dist": pd.DataFrame({
                "성별": ["남성", "여성"],
                "SE_POPLTN_CNT": [25000000, 26000000]
            }),
            "pyramid": pd.DataFrame({
                "연령대": ["0-9세", "0-9세"],
                "성별": ["남성", "여성"],
                "POPLTN_CNT": [500000, 480000]
            }),
            "regional_rank": pd.DataFrame({
                "ADMINIST_ZONE_NM": ["서울"],
                "POPLTN_CNT": [500000]
            }),
            "youth_elderly": pd.DataFrame({
                "ADMINIST_ZONE_NM": ["서울"],
                "YOUTH_RATE": [0.25],
                "ELDERLY_RATE": [0.15]
            }),
            "young_top10": pd.DataFrame({
                "ADMINIST_ZONE_NM": ["강남구"],
                "YOUNG_RATE": [0.30]
            }),
            "elderly_top10": pd.DataFrame({
                "ADMINIST_ZONE_NM": ["강진군"],
                "POP_60PLUS_RATE": [0.45]
            })
        }

        dashboard = create_dashboard(mock_data)

        # Should have at least 7 data traces (one per analysis)
        assert len(dashboard.data) >= 7
