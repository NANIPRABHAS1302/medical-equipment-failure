"""KALMAN Overview Page - System Dashboard"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np


def render(df, alerts_df, tickets_df):
    """Render the Overview page"""

    st.markdown("""
    <div style='padding: 0 0 1rem 0;'>
        <h2 style='margin: 0; font-size: 1.5rem; color: #E8EAED;'>SYSTEM OVERVIEW</h2>
        <p style='margin: 0.5rem 0 0 0; color: #9AA0A6; font-size: 0.9rem;'>
            Real-time decision-support view of medical equipment risk
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ========================================================================
    # KPI CARDS
    # ========================================================================

    col1, col2, col3, col4, col5 = st.columns(5, gap="small")

    total_devices = len(df)
    high_risk = (df['priority'] == 'HIGH').sum()
    medium_risk = (df['priority'] == 'MEDIUM').sum()
    low_risk = (df['priority'] == 'LOW').sum()
    avg_risk = df['risk_score'].mean()
    active_alerts = len(alerts_df)
    pending_tickets = len(tickets_df[tickets_df['status'] == 'pending_human_approval'])

    with col1:
        st.markdown("""
        <div class='engineering-card'>
            <h3>TOTAL DEVICES</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #00D4FF; margin: 0.5rem 0;'>
                {:,}
            </div>
        </div>
        """.format(total_devices), unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class='engineering-card'>
            <h3>HIGH RISK</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #F28482; margin: 0.5rem 0;'>
                {:,}
            </div>
            <div style='font-size: 0.85rem; color: #9AA0A6;'>
                {:.1f}% of fleet
            </div>
        </div>
        """.format(high_risk, (high_risk / total_devices * 100)), unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class='engineering-card'>
            <h3>MEDIUM RISK</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #FFAB00; margin: 0.5rem 0;'>
                {:,}
            </div>
            <div style='font-size: 0.85rem; color: #9AA0A6;'>
                {:.1f}% of fleet
            </div>
        </div>
        """.format(medium_risk, (medium_risk / total_devices * 100)), unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class='engineering-card'>
            <h3>ACTIVE ALERTS</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #FFAB00; margin: 0.5rem 0;'>
                {}
            </div>
            <div style='font-size: 0.85rem; color: #9AA0A6;'>
                OPEN STATUS
            </div>
        </div>
        """.format(len(alerts_df)), unsafe_allow_html=True)

    with col5:
        st.markdown("""
        <div class='engineering-card'>
            <h3>PENDING REVIEW</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #F28482; margin: 0.5rem 0;'>
                {}
            </div>
            <div style='font-size: 0.85rem; color: #9AA0A6;'>
                TICKETS
            </div>
        </div>
        """.format(pending_tickets), unsafe_allow_html=True)

    # ========================================================================
    # RISK DISTRIBUTION
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown("""
        <div class='engineering-card'>
            <h3>RISK DISTRIBUTION</h3>
        </div>
        """, unsafe_allow_html=True)

        # Horizontal stacked bar
        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=[low_risk],
            y=['Fleet'],
            orientation='h',
            name='LOW',
            marker=dict(color='#31A24C'),
            hovertemplate='LOW: %{x:,} devices<extra></extra>'
        ))

        fig.add_trace(go.Bar(
            x=[medium_risk],
            y=['Fleet'],
            orientation='h',
            name='MEDIUM',
            marker=dict(color='#FFAB00'),
            hovertemplate='MEDIUM: %{x:,} devices<extra></extra>'
        ))

        fig.add_trace(go.Bar(
            x=[high_risk],
            y=['Fleet'],
            orientation='h',
            name='HIGH',
            marker=dict(color='#F28482'),
            hovertemplate='HIGH: %{x:,} devices<extra></extra>'
        ))

        fig.update_layout(
            barmode='stack',
            plot_bgcolor='#11161B',
            paper_bgcolor='#11161B',
            font=dict(color='#E8EAED', family='IBM Plex Sans'),
            hovermode='closest',
            height=120,
            margin=dict(l=0, r=0, t=0, b=0),
            showlegend=True,
            legend=dict(orientation='h', y=-0.3, x=0),
            xaxis=dict(showgrid=False, showline=False, zeroline=False),
            yaxis=dict(showgrid=False, showline=False, zeroline=False),
        )

        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    with col2:
        st.markdown("""
        <div class='engineering-card'>
            <h3>AVERAGE RISK SCORE</h3>
            <div style='font-size: 3rem; font-weight: 600; font-family: IBM Plex Mono; color: #00D4FF; margin: 1rem 0;'>
                {:.0%}
            </div>
            <div style='font-size: 0.9rem; color: #9AA0A6; margin-top: 1rem;'>
                <div>Risk Score Range: {:.2%} – {:.2%}</div>
                <div style='margin-top: 0.5rem;'>Median: {:.2%}</div>
            </div>
        </div>
        """.format(avg_risk, df['risk_score'].min(), df['risk_score'].max(), df['risk_score'].median()), unsafe_allow_html=True)

    # ========================================================================
    # RISK SCORE HISTOGRAM
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>RISK SCORE DISTRIBUTION</h3>
    </div>
    """, unsafe_allow_html=True)

    fig = go.Figure()

    fig.add_trace(go.Histogram(
        x=df['risk_score'],
        nbinsx=50,
        name='Devices',
        marker=dict(color='#00D4FF'),
        hovertemplate='Risk Score: %{x:.2f}<br>Count: %{y}<extra></extra>'
    ))

    fig.update_layout(
        plot_bgcolor='#11161B',
        paper_bgcolor='#11161B',
        font=dict(color='#E8EAED', family='IBM Plex Sans'),
        height=300,
        margin=dict(l=40, r=20, t=20, b=40),
        showlegend=False,
        xaxis=dict(
            title='Risk Score',
            showgrid=True,
            gridwidth=1,
            gridcolor='#262D33',
            zeroline=False
        ),
        yaxis=dict(
            title='Number of Devices',
            showgrid=True,
            gridwidth=1,
            gridcolor='#262D33',
            zeroline=False
        ),
    )

    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    # ========================================================================
    # TOP ALERTS
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    if len(alerts_df) > 0:
        st.markdown("""
        <div class='engineering-card'>
            <h3>HIGHEST RISK DEVICES</h3>
        </div>
        """, unsafe_allow_html=True)

        # Get top 10 highest risk devices
        top_risk = df.nlargest(10, 'risk_score')[['device_id', 'device_type', 'manufacturer', 'risk_score', 'priority']]

        display_df = pd.DataFrame({
            'DEVICE': top_risk['device_id'].astype(str),
            'TYPE': top_risk['device_type'].str[:40],
            'MANUFACTURER': top_risk['manufacturer'].str[:25],
            'RISK': top_risk['risk_score'].apply(lambda x: f'{x:.1%}'),
            'PRIORITY': top_risk['priority'],
        })

        st.dataframe(display_df, use_container_width=True, hide_index=True)
