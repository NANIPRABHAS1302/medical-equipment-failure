"""KALMAN Devices Page - Device Browser"""

import streamlit as st
import pandas as pd


def render(df):
    """Render the Devices page"""

    st.markdown("""
    <div style='padding: 0 0 1rem 0;'>
        <h2 style='margin: 0; font-size: 1.5rem; color: #E8EAED;'>DEVICE BROWSER</h2>
        <p style='margin: 0.5rem 0 0 0; color: #9AA0A6; font-size: 0.9rem;'>
            Search and filter medical equipment from the fleet
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ========================================================================
    # FILTERS
    # ========================================================================

    st.markdown("""
    <div class='engineering-card'>
        <h3>FILTERS</h3>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        search_device = st.text_input("Device ID", placeholder="Search device ID")

    with col2:
        risk_classes = df['risk_class'].dropna().unique()
        selected_class = st.multiselect("Risk Class", options=sorted(risk_classes), default=[])

    with col3:
        priorities = ['LOW', 'MEDIUM', 'HIGH']
        selected_priority = st.multiselect("Priority", options=priorities, default=[])

    with col4:
        risk_range = st.slider("Risk Score Range", 0.0, 1.0, (0.0, 1.0))

    # Apply filters
    filtered_df = df.copy()

    if search_device:
        filtered_df = filtered_df[filtered_df['device_id'].astype(str).str.contains(search_device)]

    if selected_class:
        filtered_df = filtered_df[filtered_df['risk_class'].isin(selected_class)]

    if selected_priority:
        filtered_df = filtered_df[filtered_df['priority'].isin(selected_priority)]

    filtered_df = filtered_df[
        (filtered_df['risk_score'] >= risk_range[0]) &
        (filtered_df['risk_score'] <= risk_range[1])
    ]

    # ========================================================================
    # DEVICE TABLE
    # ========================================================================

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    st.markdown(f"""
    <div class='engineering-card'>
        <h3>DEVICES ({len(filtered_df):,})</h3>
    </div>
    """, unsafe_allow_html=True)

    # Prepare display dataframe
    display_df = pd.DataFrame({
        'DEVICE ID': filtered_df['device_id'].astype(str),
        'TYPE': filtered_df['device_type'].str[:35],
        'MANUFACTURER': filtered_df['manufacturer'].str[:25],
        'RISK CLASS': filtered_df['risk_class'],
        'RISK SCORE': filtered_df['risk_score'].apply(lambda x: f'{x:.1%}'),
        'PRIORITY': filtered_df['priority'],
    }).reset_index(drop=True)

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ========================================================================
    # DEVICE DETAIL SELECTION
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>DEVICE DETAIL</h3>
    </div>
    """, unsafe_allow_html=True)

    selected_device_id = st.selectbox(
        "Select a device to view details:",
        options=filtered_df['device_id'].values if len(filtered_df) > 0 else [],
        format_func=lambda x: f"Device {x}",
        key="device_selector"
    )

    if selected_device_id is not None and len(filtered_df) > 0:
        device_row = filtered_df[filtered_df['device_id'] == selected_device_id].iloc[0]

        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>DEVICE METADATA</h3>
                <div style='font-size: 0.9rem; line-height: 1.8;'>
                    <div><strong>Device ID:</strong> <span class='monospace'>{device_row['device_id']}</span></div>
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
                <div style='font-size: 1rem; font-weight: 600; color: {risk_color}; margin: 0.5rem 0;'>
                    {device_row['priority']} PRIORITY
                </div>
                <div style='font-size: 0.85rem; color: #9AA0A6; margin-top: 1rem;'>
                    Model: Random Forest<br/>
                    Strategy: Risk-based prioritization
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
                <div style='font-size: 0.75rem; color: #9AA0A6; margin-top: 1rem; border-top: 1px solid #262D33; padding-top: 0.75rem;'>
                    ⓘ All telemetry is synthetically generated for demonstration
                </div>
            </div>
            """, unsafe_allow_html=True)
