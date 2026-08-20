"""KALMAN Risk Analysis Page"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px


def render(df):
    """Render the Risk Analysis page"""

    st.markdown("""
    <div style='padding: 0 0 1rem 0;'>
        <h2 style='margin: 0; font-size: 1.5rem; color: #E8EAED;'>RISK ANALYSIS</h2>
        <p style='margin: 0.5rem 0 0 0; color: #9AA0A6; font-size: 0.9rem;'>
            Comprehensive analysis of fleet risk factors and trends
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ========================================================================
    # FAILURE RATE BY RISK CLASS
    # ========================================================================

    st.markdown("""
    <div class='engineering-card'>
        <h3>FAILURE RATE BY RISK CLASS</h3>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        risk_class_failure = df.groupby('risk_class').agg({
            'failure_flag': 'mean',
            'device_id': 'count'
        }).reset_index()
        risk_class_failure.columns = ['risk_class', 'failure_rate', 'count']

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=risk_class_failure['risk_class'],
            y=risk_class_failure['failure_rate'],
            marker=dict(color='#00D4FF'),
            hovertemplate='%{x}<br>Failure Rate: %{y:.1%}<extra></extra>'
        ))

        fig.update_layout(
            plot_bgcolor='#11161B',
            paper_bgcolor='#11161B',
            font=dict(color='#E8EAED', family='IBM Plex Sans'),
            height=300,
            margin=dict(l=40, r=20, t=20, b=40),
            showlegend=False,
            xaxis=dict(title='Risk Class', showgrid=False, zeroline=False),
            yaxis=dict(title='Failure Rate', showgrid=True, gridwidth=1, gridcolor='#262D33', zeroline=False),
        )

        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    with col2:
        st.markdown("""
        <div class='engineering-card'>
            <h3>CLASS STATISTICS</h3>
        </div>
        """, unsafe_allow_html=True)

        for _, row in risk_class_failure.iterrows():
            st.markdown(f"""
            <div style='margin-bottom: 1rem; padding-bottom: 1rem; border-bottom: 1px solid #262D33;'>
                <div style='font-weight: 600; color: #E8EAED;'>Risk Class {row['risk_class']}</div>
                <div style='font-size: 0.9rem; color: #9AA0A6; margin-top: 0.25rem;'>
                    Devices: <span class='monospace'>{int(row['count']):,}</span> |
                    Failure Rate: <span class='monospace'>{row['failure_rate']:.1%}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ========================================================================
    # FEATURE CORRELATION WITH FAILURE
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>FEATURE CORRELATION WITH FAILURE RISK</h3>
    </div>
    """, unsafe_allow_html=True)

    corr_features = ['usage_hours', 'temperature', 'vibration', 'error_code_count',
                     'recall_history_count', 'service_age_days']
    corr_data = df[corr_features + ['failure_flag']].corr()['failure_flag'].drop('failure_flag').sort_values()

    fig = go.Figure()

    colors = ['#31A24C' if x >= 0 else '#F28482' for x in corr_data.values]

    fig.add_trace(go.Bar(
        y=[f.replace('_', ' ').title() for f in corr_data.index],
        x=corr_data.values,
        orientation='h',
        marker=dict(color=colors),
        hovertemplate='%{y}<br>Correlation: %{x:.3f}<extra></extra>'
    ))

    fig.update_layout(
        plot_bgcolor='#11161B',
        paper_bgcolor='#11161B',
        font=dict(color='#E8EAED', family='IBM Plex Sans'),
        height=300,
        margin=dict(l=150, r=20, t=20, b=40),
        showlegend=False,
        xaxis=dict(title='Correlation Coefficient', showgrid=True, gridwidth=1, gridcolor='#262D33', zeroline=True),
        yaxis=dict(showgrid=False, zeroline=False),
    )

    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    # ========================================================================
    # PRIORITY DISTRIBUTION
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown("""
        <div class='engineering-card'>
            <h3>PRIORITY DISTRIBUTION</h3>
        </div>
        """, unsafe_allow_html=True)

        priority_counts = df['priority'].value_counts()

        fig = go.Figure()

        colors_map = {
            'HIGH': '#F28482',
            'MEDIUM': '#FFAB00',
            'LOW': '#31A24C'
        }

        fig.add_trace(go.Pie(
            labels=priority_counts.index,
            values=priority_counts.values,
            marker=dict(colors=[colors_map.get(x, '#00D4FF') for x in priority_counts.index]),
            hovertemplate='%{label}<br>Count: %{value:,}<br>Percentage: %{percent}<extra></extra>'
        ))

        fig.update_layout(
            plot_bgcolor='#11161B',
            paper_bgcolor='#11161B',
            font=dict(color='#E8EAED', family='IBM Plex Sans'),
            height=300,
            margin=dict(l=20, r=20, t=20, b=20),
            showlegend=True,
        )

        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    with col2:
        st.markdown("""
        <div class='engineering-card'>
            <h3>RISK SCORE STATISTICS</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div style='font-size: 0.9rem; line-height: 2;'>
            <div><strong>Mean:</strong> <span class='monospace'>{df['risk_score'].mean():.3f}</span></div>
            <div><strong>Median:</strong> <span class='monospace'>{df['risk_score'].median():.3f}</span></div>
            <div><strong>Std Dev:</strong> <span class='monospace'>{df['risk_score'].std():.3f}</span></div>
            <div style='margin-top: 1rem;'><strong>Min:</strong> <span class='monospace'>{df['risk_score'].min():.3f}</span></div>
            <div><strong>Max:</strong> <span class='monospace'>{df['risk_score'].max():.3f}</span></div>
            <div style='margin-top: 1rem;'>
                <strong>Percentiles:</strong><br/>
                <div style='margin-left: 1rem; font-size: 0.85rem; color: #9AA0A6;'>
                    25th: <span class='monospace'>{df['risk_score'].quantile(0.25):.3f}</span><br/>
                    75th: <span class='monospace'>{df['risk_score'].quantile(0.75):.3f}</span><br/>
                    95th: <span class='monospace'>{df['risk_score'].quantile(0.95):.3f}</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
