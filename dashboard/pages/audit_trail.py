"""KALMAN Audit Trail Page - Event Log"""

import streamlit as st
import pandas as pd


def render(audit_df):
    """Render the Audit Trail page"""

    st.markdown("""
    <div style='padding: 0 0 1rem 0;'>
        <h2 style='margin: 0; font-size: 1.5rem; color: #E8EAED;'>AUDIT TRAIL</h2>
        <p style='margin: 0.5rem 0 0 0; color: #9AA0A6; font-size: 0.9rem;'>
            Complete system event log with full transparency and traceability
        </p>
    </div>
    """, unsafe_allow_html=True)

    if len(audit_df) == 0:
        st.info("No audit events logged yet.")
        return

    # ========================================================================
    # AUDIT STATISTICS
    # ========================================================================

    col1, col2 = st.columns(2, gap="small")

    total_events = len(audit_df)
    unique_devices = audit_df['device_id'].nunique()

    with col1:
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>TOTAL EVENTS</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #00D4FF;'>
                {total_events}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>UNIQUE DEVICES</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #00D4FF;'>
                {unique_devices}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ========================================================================
    # ACTION BREAKDOWN
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>EVENT BREAKDOWN</h3>
    </div>
    """, unsafe_allow_html=True)

    action_counts = audit_df['action'].value_counts()

    col1, col2 = st.columns([1, 2], gap="medium")

    with col1:
        for action, count in action_counts.items():
            st.markdown(f"""
            <div style='margin-bottom: 0.75rem; padding-bottom: 0.75rem; border-bottom: 1px solid #262D33;'>
                <div style='font-weight: 600; color: #E8EAED; font-size: 0.9rem;'>{action}</div>
                <div style='font-family: IBM Plex Mono; color: #00D4FF; font-weight: 600;'>{count}</div>
            </div>
            """, unsafe_allow_html=True)

    with col2:
        display_df = pd.DataFrame({
            'ACTION': action_counts.index,
            'COUNT': action_counts.values,
        }).reset_index(drop=True)

        import plotly.graph_objects as go

        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=action_counts.index,
            x=action_counts.values,
            orientation='h',
            marker=dict(color='#00D4FF'),
            hovertemplate='%{y}<br>Count: %{x}<extra></extra>'
        ))

        fig.update_layout(
            plot_bgcolor='#11161B',
            paper_bgcolor='#11161B',
            font=dict(color='#E8EAED', family='IBM Plex Sans'),
            height=250,
            margin=dict(l=150, r=20, t=20, b=40),
            showlegend=False,
            xaxis=dict(showgrid=True, gridwidth=1, gridcolor='#262D33', zeroline=False),
            yaxis=dict(showgrid=False, zeroline=False),
        )

        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    # ========================================================================
    # AUDIT LOG TABLE
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>EVENT LOG (MOST RECENT)</h3>
    </div>
    """, unsafe_allow_html=True)

    # Sort by timestamp descending
    audit_sorted = audit_df.sort_values('timestamp', ascending=False)

    display_df = pd.DataFrame({
        'TIMESTAMP': audit_sorted['timestamp'].astype(str).str[:19],
        'EVENT ID': audit_sorted['event_id'],
        'DEVICE': audit_sorted['device_id'].astype(str),
        'ACTOR': audit_sorted['actor'],
        'ACTION': audit_sorted['action'],
        'PRIORITY': audit_sorted['priority'].astype(str),
        'DETAILS': audit_sorted['details'].str[:50],
    }).reset_index(drop=True)

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ========================================================================
    # EVENT DETAIL VIEW
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>EVENT DETAIL</h3>
    </div>
    """, unsafe_allow_html=True)

    selected_event = st.selectbox(
        "Select an event to view details:",
        options=audit_sorted['event_id'].values if len(audit_sorted) > 0 else [],
        key="event_selector"
    )

    if selected_event is not None:
        event_row = audit_df[audit_df['event_id'] == selected_event].iloc[0]

        col1, col2 = st.columns(2, gap="medium")

        with col1:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>EVENT METADATA</h3>
                <div style='font-size: 0.9rem; line-height: 1.8;'>
                    <div><strong>Event ID:</strong> <span class='monospace'>{event_row['event_id']}</span></div>
                    <div><strong>Timestamp:</strong> <span class='monospace' style='font-size: 0.85rem;'>{event_row['timestamp']}</span></div>
                    <div><strong>Actor:</strong> <span class='monospace'>{event_row['actor']}</span></div>
                    <div><strong>Action:</strong> <span class='monospace'>{event_row['action']}</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>CONTEXT</h3>
                <div style='font-size: 0.9rem; line-height: 1.8;'>
                    <div><strong>Device:</strong> <span class='monospace'>{str(event_row['device_id'])}</span></div>
                    <div><strong>Priority:</strong> {str(event_row['priority']) if pd.notna(event_row['priority']) else '—'}</div>
                    <div><strong>Risk Score:</strong> {str(event_row['risk_score']) if pd.notna(event_row['risk_score']) else '—'}</div>
                    <div><strong>Ticket ID:</strong> <span class='monospace'>{str(event_row['ticket_id']) if pd.notna(event_row['ticket_id']) else '—'}</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class='engineering-card' style='margin-top: 1rem;'>
            <h3>DETAILS</h3>
            <div style='font-size: 0.9rem; color: #E8EAED; line-height: 1.6;'>
                {event_row['details']}
            </div>
        </div>
        """, unsafe_allow_html=True)


# Import pandas for pd.notna check
import pandas as pd
