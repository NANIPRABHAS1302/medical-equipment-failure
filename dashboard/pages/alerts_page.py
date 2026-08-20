"""KALMAN Alerts Page - Alert Console"""

import streamlit as st
import pandas as pd


def render(alerts_df, df):
    """Render the Alerts page"""

    st.markdown("""
    <div style='padding: 0 0 1rem 0;'>
        <h2 style='margin: 0; font-size: 1.5rem; color: #E8EAED;'>ALERT CONSOLE</h2>
        <p style='margin: 0.5rem 0 0 0; color: #9AA0A6; font-size: 0.9rem;'>
            Active safety alerts and warnings for high-risk devices
        </p>
    </div>
    """, unsafe_allow_html=True)

    if len(alerts_df) == 0:
        st.info("No alerts currently active.")
        return

    # ========================================================================
    # ALERT STATISTICS
    # ========================================================================

    col1, col2, col3, col4 = st.columns(4, gap="small")

    open_alerts = (alerts_df['status'] == 'OPEN').sum()

    with col1:
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>TOTAL ALERTS</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #FFAB00;'>
                {len(alerts_df)}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>OPEN</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #FFAB00;'>
                {open_alerts}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        high_risk_alerts = (alerts_df['priority'] == 'HIGH').sum()
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>HIGH PRIORITY</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #F28482;'>
                {high_risk_alerts}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        avg_risk = alerts_df['risk_score'].mean()
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>AVG RISK SCORE</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #00D4FF;'>
                {avg_risk:.1%}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ========================================================================
    # ALERT TABLE
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>ACTIVE ALERTS</h3>
    </div>
    """, unsafe_allow_html=True)

    # Merge alerts with device info
    alerts_display = alerts_df.merge(
        df[['device_id', 'device_type', 'manufacturer']],
        on='device_id',
        how='left'
    )

    display_df = pd.DataFrame({
        'ALERT ID': alerts_display['alert_id'],
        'DEVICE': alerts_display['device_id'].astype(str),
        'TYPE': alerts_display['device_type'].str[:30],
        'RISK SCORE': alerts_display['risk_score'].apply(lambda x: f'{x:.1%}'),
        'PRIORITY': alerts_display['priority'],
        'STATUS': alerts_display['status'],
        'TIMESTAMP': alerts_display['timestamp'].astype(str).str[:19],
    }).reset_index(drop=True)

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ========================================================================
    # ALERT DETAILS
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>ALERT DETAILS</h3>
    </div>
    """, unsafe_allow_html=True)

    selected_alert = st.selectbox(
        "Select an alert to view details:",
        options=alerts_df['alert_id'].values if len(alerts_df) > 0 else [],
        key="alert_selector"
    )

    if selected_alert is not None:
        alert_row = alerts_df[alerts_df['alert_id'] == selected_alert].iloc[0]
        device_row = df[df['device_id'] == alert_row['device_id']].iloc[0] if len(df[df['device_id'] == alert_row['device_id']]) > 0 else None

        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>ALERT METADATA</h3>
                <div style='font-size: 0.9rem; line-height: 1.8;'>
                    <div><strong>Alert ID:</strong> <span class='monospace'>{alert_row['alert_id']}</span></div>
                    <div><strong>Device ID:</strong> <span class='monospace'>{alert_row['device_id']}</span></div>
                    <div><strong>Type:</strong> {alert_row['alert_type']}</div>
                    <div><strong>Status:</strong> {alert_row['status']}</div>
                    <div><strong>Timestamp:</strong> <span class='monospace' style='font-size: 0.8rem;'>{alert_row['timestamp']}</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            risk_color = '#F28482' if alert_row['priority'] == 'HIGH' else '#FFAB00'
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>RISK METRICS</h3>
                <div style='font-size: 2rem; font-weight: 600; font-family: IBM Plex Mono; color: {risk_color}; margin: 1rem 0;'>
                    {alert_row['risk_score']:.1%}
                </div>
                <div style='font-size: 0.9rem; color: #9AA0A6; margin-top: 1rem;'>
                    <div><strong>Priority:</strong> {alert_row['priority']}</div>
                    <div style='margin-top: 0.5rem;'><strong>Trigger:</strong> Risk Score ≥ 0.75</div>
                    <div style='margin-top: 0.5rem;'><strong>Action:</strong> Requires Review</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            if device_row is not None:
                st.markdown(f"""
                <div class='engineering-card'>
                    <h3>DEVICE INFO</h3>
                    <div style='font-size: 0.9rem; line-height: 1.8;'>
                        <div><strong>Type:</strong> {device_row['device_type'][:40]}</div>
                        <div><strong>Manufacturer:</strong> {device_row['manufacturer']}</div>
                        <div><strong>Country:</strong> {device_row['country']}</div>
                        <div><strong>Risk Class:</strong> {device_row['risk_class']}</div>
                        <div style='margin-top: 1rem;'><strong>Service Age:</strong> {int(device_row['service_age_days'])} days</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
