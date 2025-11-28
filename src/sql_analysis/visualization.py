"""
Visualization module for population data analysis.

This module provides functions to create interactive Plotly visualizations
and an integrated dashboard for population analysis.

@SPEC:SQL-002 → @CODE:VIZ-001
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict


def create_age_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create age distribution bar chart.

    Args:
        df: DataFrame with columns: 연령대, AGRDE_POPLTN_CNT

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=df['연령대'],
        y=df['AGRDE_POPLTN_CNT'],
        name='인구수',
        marker=dict(color='#636EFA'),
        hovertemplate='<b>%{x}</b><br>인구수: %{y:,.0f}<extra></extra>'
    ))

    fig.update_layout(
        title="연령대별 인구 분포",
        xaxis_title="연령대",
        yaxis_title="인구수",
        hovermode='x unified'
    )

    return fig


def create_gender_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create gender distribution pie and bar chart.

    Args:
        df: DataFrame with columns: 성별, SE_POPLTN_CNT

    Returns:
        Plotly Figure object
    """
    fig = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "bar"}, {"type": "pie"}]],
        subplot_titles=("남녀 인구 비교", "성별 비율")
    )

    # Bar chart
    fig.add_trace(
        go.Bar(
            x=df['성별'],
            y=df['SE_POPLTN_CNT'],
            name='인구수',
            marker=dict(color='#EF553B'),
            hovertemplate='<b>%{x}</b><br>인구수: %{y:,.0f}<extra></extra>'
        ),
        row=1, col=1
    )

    # Pie chart
    fig.add_trace(
        go.Pie(
            labels=df['성별'],
            values=df['SE_POPLTN_CNT'],
            hovertemplate='<b>%{label}</b><br>인구수: %{value:,.0f}<br>비율: %{percent}<extra></extra>'
        ),
        row=1, col=2
    )

    fig.update_layout(height=400, showlegend=False)

    return fig


def create_population_pyramid_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create population pyramid chart (age by gender).

    Args:
        df: DataFrame with columns: 연령대, 남성, 여성

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    # Males (negative values for left side)
    fig.add_trace(go.Bar(
        y=df['연령대'],
        x=-df['남성'],
        name='남성',
        marker=dict(color='#636EFA'),
        orientation='h',
        hovertemplate='<b>%{y}</b><br>남성: %{x:,.0f}<extra></extra>'
    ))

    # Females (positive values for right side)
    fig.add_trace(go.Bar(
        y=df['연령대'],
        x=df['여성'],
        name='여성',
        marker=dict(color='#EF553B'),
        orientation='h',
        hovertemplate='<b>%{y}</b><br>여성: %{x:,.0f}<extra></extra>'
    ))

    fig.update_layout(
        title="인구 피라미드",
        xaxis_title="인구수",
        yaxis_title="연령대",
        barmode='relative',
        height=500,
        hovermode='closest'
    )

    fig.update_xaxes(tickformat=',.0f')

    return fig


def create_regional_age_rank_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create regional ranking by age group chart.

    Args:
        df: DataFrame with columns: 연령대, ADMINIST_ZONE_NM, POPLTN_CNT

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=df['ADMINIST_ZONE_NM'],
        x=df['POPLTN_CNT'],
        name='인구수',
        marker=dict(color='#00CC96'),
        orientation='h',
        hovertemplate='<b>%{y}</b><br>인구수: %{x:,.0f}<extra></extra>'
    ))

    fig.update_layout(
        title="연령대별 인구 최다 지역",
        xaxis_title="인구수",
        yaxis_title="지역명",
        height=500,
        hovermode='closest'
    )

    fig.update_xaxes(tickformat=',.0f')

    return fig


def create_youth_elderly_ratio_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create youth vs elderly ratio stacked bar chart.

    Args:
        df: DataFrame with columns: ADMINIST_ZONE_NM, YOUTH_RATE, ELDERLY_RATE

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=df['ADMINIST_ZONE_NM'],
        y=df['YOUTH_RATE'],
        name='청년층 (10-30대)',
        marker=dict(color='#636EFA'),
        hovertemplate='<b>%{x}</b><br>청년층: %{y:.1%}<extra></extra>'
    ))

    fig.add_trace(go.Bar(
        x=df['ADMINIST_ZONE_NM'],
        y=df['ELDERLY_RATE'],
        name='노년층 (60세+)',
        marker=dict(color='#EF553B'),
        hovertemplate='<b>%{x}</b><br>노년층: %{y:.1%}<extra></extra>'
    ))

    fig.update_layout(
        title="시/도별 청년층 vs 노년층 비율",
        xaxis_title="시/도",
        yaxis_title="비율",
        barmode='group',
        height=400,
        xaxis_tickangle=-45,
        hovermode='x unified'
    )

    fig.update_yaxes(tickformat='.1%')

    return fig


def create_young_population_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create young population (20-30s) top 10 chart.

    Args:
        df: DataFrame with columns: ADMINIST_ZONE_NM, YOUNG_RATE

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=df['ADMINIST_ZONE_NM'],
        x=df['YOUNG_RATE'],
        name='젊은층 비율',
        marker=dict(color='#AB63FA'),
        orientation='h',
        hovertemplate='<b>%{y}</b><br>젊은층 비율: %{x:.1%}<extra></extra>'
    ))

    fig.update_layout(
        title="젊은층(20-30대) 비율 Top 10",
        xaxis_title="비율",
        yaxis_title="지역명",
        height=400,
        hovermode='closest'
    )

    fig.update_xaxes(tickformat='.1%')

    return fig


def create_elderly_population_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create elderly population (60+) top 10 chart.

    Args:
        df: DataFrame with columns: ADMINIST_ZONE_NM, POP_60PLUS_RATE

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=df['ADMINIST_ZONE_NM'],
        x=df['POP_60PLUS_RATE'],
        name='고령층 비율',
        marker=dict(color='#FFA15A'),
        orientation='h',
        hovertemplate='<b>%{y}</b><br>고령층 비율: %{x:.1%}<extra></extra>'
    ))

    fig.update_layout(
        title="고령인구(60세+) 비율 Top 10",
        xaxis_title="비율",
        yaxis_title="지역명",
        height=400,
        hovermode='closest'
    )

    fig.update_xaxes(tickformat='.1%')

    return fig


def create_dashboard(data: Dict) -> go.Figure:
    """
    Create integrated dashboard with all analyses.

    Args:
        data: Dictionary with DataFrames for each analysis:
              - age_dist: Age distribution
              - gender_dist: Gender distribution
              - pyramid: Population pyramid
              - regional_rank: Regional ranking
              - youth_elderly: Youth/elderly ratio
              - young_top10: Young population top 10
              - elderly_top10: Elderly population top 10

    Returns:
        Plotly Figure object with subplots
    """
    fig = make_subplots(
        rows=4, cols=2,
        subplot_titles=(
            "연령대별 인구 분포", "성별 인구 비율",
            "인구 피라미드", "연령대별 인구 최다 지역",
            "청년층 vs 노년층 비율", "젊은층(20-30대) Top 10",
            "고령인구(60세+) Top 10", "주요 통계"
        ),
        specs=[
            [{"type": "bar"}, {"type": "pie"}],
            [{"type": "bar"}, {"type": "bar"}],
            [{"type": "bar", "colspan": 2}, None],
            [{"type": "bar"}, {"type": "table"}]
        ],
        vertical_spacing=0.1,
        horizontal_spacing=0.12,
        row_heights=[0.25, 0.25, 0.25, 0.25]
    )

    # Row 1: Age distribution
    age_df = data["age_dist"]
    age_col = '연령대' if '연령대' in age_df.columns else age_df.columns[0]
    pop_col = 'AGRDE_POPLTN_CNT' if 'AGRDE_POPLTN_CNT' in age_df.columns else age_df.columns[1]

    fig.add_trace(
        go.Bar(
            x=age_df[age_col],
            y=age_df[pop_col],
            marker=dict(color='#636EFA'),
            name='인구수',
            hovertemplate='<b>%{x}</b><br>인구: %{y:,.0f}<extra></extra>',
            showlegend=False
        ),
        row=1, col=1
    )

    # Row 1: Gender pie
    gender_df = data["gender_dist"]
    gender_col = '성별' if '성별' in gender_df.columns else gender_df.columns[0]
    gender_pop_col = 'SE_POPLTN_CNT' if 'SE_POPLTN_CNT' in gender_df.columns else gender_df.columns[1]

    fig.add_trace(
        go.Pie(
            labels=gender_df[gender_col],
            values=gender_df[gender_pop_col],
            hovertemplate='<b>%{label}</b><br>인구: %{value:,.0f}<extra></extra>',
            showlegend=False
        ),
        row=1, col=2
    )

    # Row 2: Population pyramid
    pyramid_df = data["pyramid"]
    if not pyramid_df.empty:
        gender_col_p = '성별' if '성별' in pyramid_df.columns else 'POPLTN_SE_CD'
        age_col_p = '연령대' if '연령대' in pyramid_df.columns else 'AGRDE_SE_CD'
        pop_col_p = 'POPLTN_CNT' if 'POPLTN_CNT' in pyramid_df.columns else pyramid_df.columns[2]

        males = pyramid_df[pyramid_df[gender_col_p] == '남성'][pop_col_p].values
        females = pyramid_df[pyramid_df[gender_col_p] == '여성'][pop_col_p].values
        ages = pyramid_df[age_col_p].unique()

        fig.add_trace(
            go.Bar(
                y=ages,
                x=-males[:len(ages)] if len(males) >= len(ages) else -males,
                name='남성',
                marker=dict(color='#636EFA'),
                orientation='h',
                hovertemplate='<b>%{y}</b><br>남성: %{x:,.0f}<extra></extra>',
                showlegend=False
            ),
            row=2, col=1
        )

        fig.add_trace(
            go.Bar(
                y=ages,
                x=females[:len(ages)] if len(females) >= len(ages) else females,
                name='여성',
                marker=dict(color='#EF553B'),
                orientation='h',
                hovertemplate='<b>%{y}</b><br>여성: %{x:,.0f}<extra></extra>',
                showlegend=False
            ),
            row=2, col=1
        )

    # Row 2: Regional ranking
    region_df = data["regional_rank"]
    region_col = 'ADMINIST_ZONE_NM'
    region_pop_col = 'POPLTN_CNT'

    fig.add_trace(
        go.Bar(
            y=region_df[region_col],
            x=region_df[region_pop_col],
            marker=dict(color='#00CC96'),
            orientation='h',
            hovertemplate='<b>%{y}</b><br>인구: %{x:,.0f}<extra></extra>',
            showlegend=False
        ),
        row=2, col=2
    )

    # Row 3: Youth/Elderly ratio
    ye_df = data["youth_elderly"]
    fig.add_trace(
        go.Bar(
            x=ye_df['ADMINIST_ZONE_NM'],
            y=ye_df['YOUTH_RATE'],
            name='청년층',
            marker=dict(color='#636EFA'),
            hovertemplate='<b>%{x}</b><br>청년층: %{y:.1%}<extra></extra>',
            showlegend=False
        ),
        row=3, col=1
    )

    fig.add_trace(
        go.Bar(
            x=ye_df['ADMINIST_ZONE_NM'],
            y=ye_df['ELDERLY_RATE'],
            name='노년층',
            marker=dict(color='#EF553B'),
            hovertemplate='<b>%{x}</b><br>노년층: %{y:.1%}<extra></extra>',
            showlegend=False
        ),
        row=3, col=1
    )

    # Row 4: Young top 10
    young_df = data["young_top10"].head(10)
    fig.add_trace(
        go.Bar(
            y=young_df['ADMINIST_ZONE_NM'],
            x=young_df['YOUNG_RATE'],
            marker=dict(color='#AB63FA'),
            orientation='h',
            hovertemplate='<b>%{y}</b><br>비율: %{x:.1%}<extra></extra>',
            showlegend=False
        ),
        row=4, col=1
    )

    # Row 4: Statistics table
    stats_data = create_statistics_table(data)
    fig.add_trace(
        go.Table(
            header=dict(
                values=['항목', '값'],
                fill_color='#636EFA',
                font=dict(color='white'),
                align='left'
            ),
            cells=dict(
                values=[stats_data['labels'], stats_data['values']],
                fill_color='white',
                align='left'
            )
        ),
        row=4, col=2
    )

    # Update layout
    fig.update_layout(
        title_text="2023년 4월 전국 인구 분석 대시보드",
        title_x=0.5,
        height=1600,
        width=1200,
        showlegend=False,
        template="plotly_white",
        font=dict(family="Arial, sans-serif", size=11)
    )

    # Update axes
    fig.update_xaxes(tickformat=',.0f', row=2, col=1)
    fig.update_xaxes(tickformat=',.0f', row=2, col=2)
    fig.update_xaxes(tickformat='.1%', row=3, col=1)
    fig.update_xaxes(tickformat='.1%', row=4, col=1)

    return fig


def create_statistics_table(data: Dict) -> Dict:
    """
    Create statistics summary for dashboard.

    Args:
        data: Dictionary with analysis DataFrames

    Returns:
        Dictionary with labels and values for table
    """
    try:
        age_df = data["age_dist"]
        gender_df = data["gender_dist"]
        ye_df = data["youth_elderly"]
        young_df = data["young_top10"]
        elderly_df = data["elderly_top10"]

        # Get age column names
        age_col = '연령대' if '연령대' in age_df.columns else 'AGRDE_SE_CD'
        pop_col = 'AGRDE_POPLTN_CNT' if 'AGRDE_POPLTN_CNT' in age_df.columns else age_df.columns[1]

        # Get max values
        max_age_idx = age_df[pop_col].idxmax()
        max_age = age_df.loc[max_age_idx, age_col]
        max_age_pop = age_df.loc[max_age_idx, pop_col]

        # Get gender column names
        gender_col = '성별' if '성별' in gender_df.columns else 'POPLTN_SE_CD'
        gender_pop_col = 'SE_POPLTN_CNT' if 'SE_POPLTN_CNT' in gender_df.columns else gender_df.columns[1]

        male_pop = gender_df[gender_df[gender_col] == '남성'][gender_pop_col].values[0]
        female_pop = gender_df[gender_df[gender_col] == '여성'][gender_pop_col].values[0]
        total_pop = male_pop + female_pop

        youth_max_region = ye_df.loc[ye_df['YOUTH_RATE'].idxmax(), 'ADMINIST_ZONE_NM']
        youth_max_rate = ye_df['YOUTH_RATE'].max()

        elderly_max_region = elderly_df.loc[elderly_df['POP_60PLUS_RATE'].idxmax(), 'ADMINIST_ZONE_NM']
        elderly_max_rate = elderly_df['POP_60PLUS_RATE'].max()

        return {
            "labels": [
                "전체 인구수",
                "남성 인구",
                "여성 인구",
                "남녀 비율",
                "최다 연령대",
                "청년 최다 지역",
                "고령 최다 지역"
            ],
            "values": [
                f"{total_pop:,.0f}",
                f"{male_pop:,.0f}",
                f"{female_pop:,.0f}",
                f"{male_pop/female_pop:.2f}:1",
                f"{max_age} ({max_age_pop:,.0f})",
                f"{youth_max_region} ({youth_max_rate:.1%})",
                f"{elderly_max_region} ({elderly_max_rate:.1%})"
            ]
        }
    except Exception as e:
        # Return default values if there's an error
        return {
            "labels": ["통계", "데이터"],
            "values": ["준비 중", "준비 중"]
        }
