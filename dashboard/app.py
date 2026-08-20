"""
KALMAN - Medical Equipment Safety Intelligence System
Professional Engineering Dashboard

State Estimation - Risk Analysis - Human Oversight
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent))
from src import config
from src.agents.llm_agent import create_agent
from src.agents.audit import AuditLogger

# PAGE CONFIG
st.set_page_config(
    page_title="KALMAN - Medical Equipment Safety Intelligence",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CUSTOM CSS
custom_css = """
<style>
:root {
    --bg-primary: #0A0D10;
    --bg-secondary: #11161B;
    --bg-tertiary: #151B21;
    --text-primary: #E8EAED;
    --text-secondary: #9AA0A6;
    --border-color: #262D33;
    --accent-cyan: #00D4FF;
    --accent-blue: #0A84FF;
    --warning-amber: #FFAB00;
    --critical-red: #F28482;
    --healthy-green: #31A24C;
}

* {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--bg-primary);
    color: var(--text-primary);
}

[data-testid="stSidebar"] {
    background-color: var(--bg-secondary);
    border-right: 1px solid var(--border-color);
}

.stMetric {
    background-color: var(--bg-secondary);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 1.5rem;
}

.engineering-card {
    background-color: var(--bg-secondary);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}

.engineering-card h3 {
    color: var(--text-primary);
    font-size: 0.875rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin: 0 0 1rem 0;
    border-bottom: 1px solid var(--border-color);
    padding-bottom: 0.75rem;
}

.warning-banner {
    background-color: rgba(255, 171, 0, 0.1);
    border-left: 3px solid var(--warning-amber);
    padding: 1rem;
    margin-bottom: 2rem;
    border-radius: 4px;
    color: var(--text-primary);
}

.monospace {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.875rem;
}
</style>
"""

st.markdown(custom_css, unsafe_allow_html=True)

# DATA LOADING
@st.cache_data
def load_all_data():
    try:
        device_master = pd.read_csv(config.DATA_PROCESSED_DIR / "device_master.csv")
        training_data = pd.read_csv(config.DATA_PROCESSED_DIR / "medical_device_training.csv")
        predictions = pd.read_csv(config.OUTPUTS_PREDICTIONS_DIR / "predictions.csv")

        df = device_master.merge(
            training_data[['device_id', 'failure_flag', 'usage_hours', 'temperature',
                          'vibration', 'error_code_count', 'service_age_days']],
            on='device_id', how='left'
        )
        df = df.merge(
            predictions[['device_id', 'risk_score', 'priority']],
            on='device_id', how='left'
        )
        return df
    except Exception as e:
        st.error(f"Data Load Error: {e}")
        return None

@st.cache_data
def load_alerts_data():
    try:
        alerts_path = config.OUTPUTS_ALERTS_DIR / "alerts.csv"
        if alerts_path.exists():
            return pd.read_csv(alerts_path)
        return pd.DataFrame()
    except:
        return pd.DataFrame()

@st.cache_data
def load_tickets_data():
    try:
        tickets_path = config.OUTPUTS_TICKETS_DIR / "tickets.csv"
        if tickets_path.exists():
            return pd.read_csv(tickets_path)
        return pd.DataFrame()
    except:
        return pd.DataFrame()

@st.cache_data
def load_audit_data():
    try:
        audit_path = config.OUTPUTS_AUDIT_DIR / "audit_log.csv"
        if audit_path.exists():
            return pd.read_csv(audit_path)
        return pd.DataFrame()
    except:
        return pd.DataFrame()

@st.cache_resource
def init_llm_agent():
    try:
        agent = create_agent()
        return agent if agent.is_available() else None
    except:
        return None

# LOAD DATA
df = load_all_data()
alerts_df = load_alerts_data()
tickets_df = load_tickets_data()
audit_df = load_audit_data()
llm_agent = init_llm_agent()

if df is None:
    st.error("Cannot load system data. Check configuration.")
    st.stop()

# SESSION STATE
if 'page' not in st.session_state:
    st.session_state.page = "OVERVIEW"

# HEADER
col_logo, col_spacer, col_status = st.columns([2, 3, 3])

with col_logo:
    st.markdown("""
    <div style='padding: 1rem 0;'>
        <h1 style='margin: 0; font-size: 2rem; letter-spacing: 0.15em; color: #00D4FF;'>K A L M A N</h1>
        <p style='margin: 0.25rem 0 0 0; font-size: 0.75rem; color: #9AA0A6; letter-spacing: 0.05em; text-transform: uppercase;'>
            MEDICAL EQUIPMENT SAFETY INTELLIGENCE
        </p>
    </div>
    """, unsafe_allow_html=True)

with col_status:
    st.markdown(f"""
    <div style='text-align: right; padding: 1rem 0;'>
        <div style='font-size: 0.9rem; margin-bottom: 0.5rem;'>
            <span style='color: #31A24C;'>ONLINE</span>
        </div>
        <div style='font-size: 0.9rem; margin-bottom: 0.5rem;'>
            <span style='color: #31A24C;'>ML ENGINE READY</span>
        </div>
        <div style='font-size: 0.7rem; color: #9AA0A6; margin-top: 1rem;'>
            {datetime.now().strftime('%d %b %Y - %H:%M:%S')}
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='border-top: 1px solid #262D33; margin: 2rem 0;'></div>", unsafe_allow_html=True)

# WARNING
st.markdown("""
<div class='warning-banner'>
    <strong>DECISION SUPPORT SYSTEM</strong><br/>
    NOT A CERTIFIED CLINICAL OR DIAGNOSTIC DEVICE - SYNTHETIC TELEMETRY IS USED IN THIS PROTOTYPE
</div>
""", unsafe_allow_html=True)

# SIDEBAR NAVIGATION
with st.sidebar:
    st.markdown("<h3 style='font-size: 0.75rem; color: #9AA0A6; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 1.5rem;'>NAVIGATION</h3>", unsafe_allow_html=True)

    nav_items = ["OVERVIEW", "DEVICES", "RISK ANALYSIS", "ALERTS", "TICKETS", "AUDIT TRAIL", "AI ASSISTANT"]

    for label in nav_items:
        if st.button(label, key=f"nav_{label}", use_container_width=True):
            st.session_state.page = label

    st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

    st.markdown("<h3 style='font-size: 0.75rem; color: #9AA0A6; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 1rem;'>SYSTEM STATUS</h3>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Devices", f"{len(df):,}")
    with col2:
        high_risk_count = (df['priority'] == 'HIGH').sum()
        st.metric("High Risk", f"{high_risk_count:,}")

# PAGE ROUTING
if st.session_state.page == "OVERVIEW":
    st.markdown("<h2 style='font-size: 1.5rem; color: #E8EAED;'>SYSTEM OVERVIEW</h2>", unsafe_allow_html=True)

    col1, col2, col3, col4, col5 = st.columns(5, gap="small")

    total_devices = len(df)
    high_risk = (df['priority'] == 'HIGH').sum()
    medium_risk = (df['priority'] == 'MEDIUM').sum()
    avg_risk = df['risk_score'].mean()

    with col1:
        st.metric("TOTAL DEVICES", f"{total_devices:,}")
    with col2:
        st.metric("HIGH RISK", f"{high_risk:,}")
    with col3:
        st.metric("MEDIUM RISK", f"{medium_risk:,}")
    with col4:
        st.metric("ACTIVE ALERTS", f"{len(alerts_df)}")
    with col5:
        st.metric("AVG RISK", f"{avg_risk:.1%}")

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown("<div class='engineering-card'><h3>RISK DISTRIBUTION</h3></div>", unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=[high_risk], y=['Fleet'], orientation='h', name='HIGH', marker=dict(color='#F28482')))
        fig.add_trace(go.Bar(x=[medium_risk], y=['Fleet'], orientation='h', name='MEDIUM', marker=dict(color='#FFAB00')))
        low_risk = len(df) - high_risk - medium_risk
        fig.add_trace(go.Bar(x=[low_risk], y=['Fleet'], orientation='h', name='LOW', marker=dict(color='#31A24C')))
        fig.update_layout(
            barmode='stack', plot_bgcolor='#11161B', paper_bgcolor='#11161B',
            font=dict(color='#E8EAED'), height=120, margin=dict(l=0, r=0, t=0, b=0),
            showlegend=True, xaxis=dict(showgrid=False), yaxis=dict(showgrid=False)
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    with col2:
        st.markdown("<div class='engineering-card'><h3>AVERAGE RISK SCORE</h3></div>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style='font-size: 3rem; font-weight: 600; font-family: IBM Plex Mono; color: #00D4FF; margin: 1rem 0;'>
            {avg_risk:.0%}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
    st.markdown("<div class='engineering-card'><h3>RISK SCORE DISTRIBUTION</h3></div>", unsafe_allow_html=True)

    fig = go.Figure()
    fig.add_trace(go.Histogram(x=df['risk_score'], nbinsx=50, name='Devices', marker=dict(color='#00D4FF')))
    fig.update_layout(
        plot_bgcolor='#11161B', paper_bgcolor='#11161B', font=dict(color='#E8EAED'), height=300,
        showlegend=False, xaxis=dict(title='Risk Score', showgrid=True, gridcolor='#262D33'),
        yaxis=dict(title='Number of Devices', showgrid=True, gridcolor='#262D33')
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

elif st.session_state.page == "DEVICES":
    st.markdown("<h2 style='font-size: 1.5rem; color: #E8EAED;'>DEVICE BROWSER</h2>", unsafe_allow_html=True)

    st.markdown("<div class='engineering-card'><h3>FILTERS</h3></div>", unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        search_device = st.text_input("Device ID", placeholder="Search device ID")
    with col2:
        risk_classes = sorted(df['risk_class'].dropna().unique())
        selected_class = st.multiselect("Risk Class", options=risk_classes, default=[])
    with col3:
        selected_priority = st.multiselect("Priority", options=['LOW', 'MEDIUM', 'HIGH'], default=[])
    with col4:
        risk_range = st.slider("Risk Score Range", 0.0, 1.0, (0.0, 1.0))

    filtered_df = df.copy()
    if search_device:
        filtered_df = filtered_df[filtered_df['device_id'].astype(str).str.contains(search_device)]
    if selected_class:
        filtered_df = filtered_df[filtered_df['risk_class'].isin(selected_class)]
    if selected_priority:
        filtered_df = filtered_df[filtered_df['priority'].isin(selected_priority)]
    filtered_df = filtered_df[(filtered_df['risk_score'] >= risk_range[0]) & (filtered_df['risk_score'] <= risk_range[1])]

    st.markdown(f"<div class='engineering-card'><h3>DEVICES ({len(filtered_df):,})</h3></div>", unsafe_allow_html=True)

    display_df = pd.DataFrame({
        'DEVICE ID': filtered_df['device_id'].astype(str),
        'TYPE': filtered_df['device_type'].str[:35],
        'MANUFACTURER': filtered_df['manufacturer'].str[:25],
        'RISK CLASS': filtered_df['risk_class'],
        'RISK SCORE': filtered_df['risk_score'].apply(lambda x: f'{x:.1%}'),
        'PRIORITY': filtered_df['priority'],
    }).reset_index(drop=True)

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    if len(filtered_df) > 0:
        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("<div class='engineering-card'><h3>DEVICE DETAIL</h3></div>", unsafe_allow_html=True)

        selected_device_id = st.selectbox("Select device:", options=filtered_df['device_id'].values, format_func=lambda x: f"Device {x}")

        device_row = filtered_df[filtered_df['device_id'] == selected_device_id].iloc[0]

        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>DEVICE METADATA</h3>
                <div style='font-size: 0.9rem; line-height: 1.8;'>
                    <div><strong>Device ID:</strong> {device_row['device_id']}</div>
                    <div><strong>Type:</strong> {device_row['device_type'][:50]}</div>
                    <div><strong>Manufacturer:</strong> {device_row['manufacturer']}</div>
                    <div><strong>Country:</strong> {device_row['country']}</div>
                    <div><strong>Risk Class:</strong> {device_row['risk_class']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            risk_color = '#F28482' if device_row['priority'] == 'HIGH' else '#FFAB00' if device_row['priority'] == 'MEDIUM' else '#31A24C'
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>RISK ASSESSMENT</h3>
                <div style='font-size: 3rem; font-weight: 600; font-family: IBM Plex Mono; color: {risk_color}; margin: 1rem 0;'>
                    {device_row['risk_score']:.1%}
                </div>
                <div style='font-size: 1rem; font-weight: 600; color: {risk_color};'>
                    {device_row['priority']} PRIORITY
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>SIMULATED TELEMETRY</h3>
                <div style='font-size: 0.9rem; line-height: 1.8; font-family: IBM Plex Mono;'>
                    <div><strong>Usage:</strong> {device_row['usage_hours']:.0f} hrs</div>
                    <div><strong>Temp:</strong> {device_row['temperature']:.1f}°C</div>
                    <div><strong>Vibration:</strong> {device_row['vibration']:.2f}</div>
                    <div><strong>Errors:</strong> {int(device_row['error_code_count'])}</div>
                    <div><strong>Service Age:</strong> {int(device_row['service_age_days'])} d</div>
                    <div><strong>Recalls:</strong> {int(device_row['recall_history_count'])}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

elif st.session_state.page == "RISK ANALYSIS":
    st.markdown("<h2 style='font-size: 1.5rem; color: #E8EAED;'>RISK ANALYSIS</h2>", unsafe_allow_html=True)

    st.markdown("<div class='engineering-card'><h3>FAILURE RATE BY RISK CLASS</h3></div>", unsafe_allow_html=True)

    risk_class_failure = df.groupby('risk_class').agg({'failure_flag': 'mean', 'device_id': 'count'}).reset_index()

    fig = go.Figure()
    fig.add_trace(go.Bar(x=risk_class_failure['risk_class'], y=risk_class_failure['failure_flag'], marker=dict(color='#00D4FF')))
    fig.update_layout(plot_bgcolor='#11161B', paper_bgcolor='#11161B', font=dict(color='#E8EAED'), height=300)
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
    st.markdown("<div class='engineering-card'><h3>FEATURE CORRELATION WITH FAILURE</h3></div>", unsafe_allow_html=True)

    corr_features = ['usage_hours', 'temperature', 'vibration', 'error_code_count', 'recall_history_count', 'service_age_days']
    corr_data = df[corr_features + ['failure_flag']].corr()['failure_flag'].drop('failure_flag').sort_values()

    fig = go.Figure()
    colors = ['#31A24C' if x >= 0 else '#F28482' for x in corr_data.values]
    fig.add_trace(go.Bar(y=[f.replace('_', ' ').title() for f in corr_data.index], x=corr_data.values, orientation='h', marker=dict(color=colors)))
    fig.update_layout(plot_bgcolor='#11161B', paper_bgcolor='#11161B', font=dict(color='#E8EAED'), height=300)
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

elif st.session_state.page == "ALERTS":
    st.markdown("<h2 style='font-size: 1.5rem; color: #E8EAED;'>ALERT CONSOLE</h2>", unsafe_allow_html=True)

    if len(alerts_df) == 0:
        st.info("No alerts currently active.")
    else:
        col1, col2, col3, col4 = st.columns(4, gap="small")

        with col1:
            st.metric("TOTAL ALERTS", len(alerts_df))
        with col2:
            st.metric("OPEN", (alerts_df['status'] == 'OPEN').sum())
        with col3:
            st.metric("HIGH PRIORITY", (alerts_df['priority'] == 'HIGH').sum())
        with col4:
            st.metric("AVG RISK", f"{alerts_df['risk_score'].mean():.1%}")

        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("<div class='engineering-card'><h3>ACTIVE ALERTS</h3></div>", unsafe_allow_html=True)

        display_df = pd.DataFrame({
            'ALERT ID': alerts_df['alert_id'],
            'DEVICE': alerts_df['device_id'].astype(str),
            'RISK SCORE': alerts_df['risk_score'].apply(lambda x: f'{x:.1%}'),
            'PRIORITY': alerts_df['priority'],
            'STATUS': alerts_df['status'],
        }).reset_index(drop=True)

        st.dataframe(display_df, use_container_width=True, hide_index=True)

elif st.session_state.page == "TICKETS":
    st.markdown("<h2 style='font-size: 1.5rem; color: #E8EAED;'>MAINTENANCE AND SAFETY TICKETS</h2>", unsafe_allow_html=True)

    if len(tickets_df) == 0:
        st.info("No tickets generated.")
    else:
        col1, col2, col3, col4 = st.columns(4, gap="small")

        pending = (tickets_df['status'] == 'pending_human_approval').sum()

        with col1:
            st.metric("TOTAL TICKETS", len(tickets_df))
        with col2:
            st.metric("PENDING APPROVAL", pending)
        with col3:
            st.metric("HIGH PRIORITY", (tickets_df['priority'] == 'HIGH').sum())
        with col4:
            st.metric("AVG RISK", f"{tickets_df['risk_score'].mean():.1%}")

        st.markdown("""
        <div class='warning-banner'>
            <strong>HUMAN APPROVAL REQUIRED</strong><br/>
            Every ticket requires explicit human review and approval. No automated actions can be taken.
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='engineering-card'><h3>TICKETS</h3></div>", unsafe_allow_html=True)

        display_df = pd.DataFrame({
            'TICKET ID': tickets_df['ticket_id'],
            'DEVICE': tickets_df['device_id'].astype(str),
            'ISSUE': tickets_df['issue'].str[:40],
            'RISK SCORE': tickets_df['risk_score'].apply(lambda x: f'{x:.1%}'),
            'PRIORITY': tickets_df['priority'],
            'STATUS': tickets_df['status'],
        }).reset_index(drop=True)

        st.dataframe(display_df, use_container_width=True, hide_index=True)

elif st.session_state.page == "AUDIT TRAIL":
    st.markdown("<h2 style='font-size: 1.5rem; color: #E8EAED;'>AUDIT TRAIL</h2>", unsafe_allow_html=True)

    if len(audit_df) == 0:
        st.info("No audit events logged yet.")
    else:
        col1, col2 = st.columns(2, gap="small")

        with col1:
            st.metric("TOTAL EVENTS", len(audit_df))
        with col2:
            st.metric("UNIQUE DEVICES", audit_df['device_id'].nunique())

        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("<div class='engineering-card'><h3>EVENT LOG</h3></div>", unsafe_allow_html=True)

        audit_sorted = audit_df.sort_values('timestamp', ascending=False)

        display_df = pd.DataFrame({
            'TIMESTAMP': audit_sorted['timestamp'].astype(str).str[:19],
            'EVENT ID': audit_sorted['event_id'],
            'DEVICE': audit_sorted['device_id'].astype(str),
            'ACTOR': audit_sorted['actor'],
            'ACTION': audit_sorted['action'],
        }).reset_index(drop=True)

        st.dataframe(display_df, use_container_width=True, hide_index=True)

elif st.session_state.page == "AI ASSISTANT":
    st.markdown("<h2 style='font-size: 1.5rem; color: #E8EAED;'>KALMAN AI ASSISTANT</h2>", unsafe_allow_html=True)
    st.write("System Interpretation Assistant")

    if not llm_agent or not llm_agent.is_available():
        st.markdown("""
        <div class='warning-banner'>
            <strong>AI ASSISTANT NOT CONFIGURED</strong><br/>
            Set the OPENAI_API_KEY environment variable to enable the assistant.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("<div class='engineering-card'><h3>SELECT DEVICE CONTEXT</h3></div>", unsafe_allow_html=True)

        selected_device_id = st.selectbox("Device:", options=df['device_id'].values, format_func=lambda x: f"Device {x}", key="ai_device")

        device_row = df[df['device_id'] == selected_device_id].iloc[0]

        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            st.metric("Risk Score", f"{device_row['risk_score']:.1%}")
        with col2:
            priority_color = '#F28482' if device_row['priority'] == 'HIGH' else '#FFAB00'
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>PRIORITY</h3>
                <div style='font-size: 1.5rem; font-weight: 600; color: {priority_color};'>
                    {device_row['priority']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>MANUFACTURER</h3>
                <div style='font-size: 0.95rem; color: #E8EAED;'>
                    {device_row['manufacturer'][:25]}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("<div class='engineering-card'><h3>ASK KALMAN AI</h3></div>", unsafe_allow_html=True)

        question = st.text_area("Your question:", placeholder="Type a question about this device...", height=100)

        if st.button("ASK AI", use_container_width=True):
            if question.strip():
                with st.spinner("Analyzing..."):
                    device_context = llm_agent.build_device_context(
                        device_id=selected_device_id,
                        device_data={
                            'device_type': device_row['device_type'],
                            'manufacturer': device_row['manufacturer'],
                            'country': device_row['country'],
                            'risk_class': device_row['risk_class'],
                            'usage_hours': device_row['usage_hours'],
                            'temperature': device_row['temperature'],
                            'vibration': device_row['vibration'],
                            'error_code_count': device_row['error_code_count'],
                            'service_age_days': device_row['service_age_days'],
                            'recall_history_count': device_row['recall_history_count'],
                        },
                        predictions_data={
                            'risk_score': device_row['risk_score'],
                            'priority': device_row['priority'],
                            'failure_flag': device_row['failure_flag'],
                        }
                    )

                    response = llm_agent.answer(question, device_context)

                    if response:
                        try:
                            audit_logger = AuditLogger()
                            llm_agent.log_query(device_id=selected_device_id, question=question, response=response, audit_logger=audit_logger)
                        except:
                            pass

                        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
                        st.markdown("<div class='engineering-card'><h3>ANALYSIS</h3></div>", unsafe_allow_html=True)
                        st.markdown(response)
                    else:
                        st.error("No response from AI assistant. Please try again.")
            else:
                st.warning("Please enter a question.")

# FOOTER
st.markdown("<div style='margin-top: 4rem; padding-top: 2rem; border-top: 1px solid #262D33; font-size: 0.7rem; color: #9AA0A6; text-align: center;'>KALMAN Medical Equipment Safety Intelligence System - For Decision Support Only</div>", unsafe_allow_html=True)
