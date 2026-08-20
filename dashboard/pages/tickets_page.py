"""KALMAN Tickets Page - Maintenance & Safety Tickets"""

import streamlit as st
import pandas as pd


def render(tickets_df, df):
    """Render the Tickets page"""

    st.markdown("""
    <div style='padding: 0 0 1rem 0;'>
        <h2 style='margin: 0; font-size: 1.5rem; color: #E8EAED;'>MAINTENANCE & SAFETY TICKETS</h2>
        <p style='margin: 0.5rem 0 0 0; color: #9AA0A6; font-size: 0.9rem;'>
            All generated tickets require explicit human review and approval
        </p>
    </div>
    """, unsafe_allow_html=True)

    if len(tickets_df) == 0:
        st.info("No tickets generated.")
        return

    # ========================================================================
    # TICKET STATISTICS
    # ========================================================================

    col1, col2, col3, col4 = st.columns(4, gap="small")

    pending = (tickets_df['status'] == 'pending_human_approval').sum()
    high_pri = (tickets_df['priority'] == 'HIGH').sum()

    with col1:
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>TOTAL TICKETS</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #00D4FF;'>
                {len(tickets_df)}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>PENDING APPROVAL</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #F28482;'>
                {pending}
            </div>
            <div style='font-size: 0.85rem; color: #9AA0A6; margin-top: 0.5rem;'>
                Requires human review
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>HIGH PRIORITY</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #F28482;'>
                {high_pri}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        avg_risk = tickets_df['risk_score'].mean()
        st.markdown(f"""
        <div class='engineering-card'>
            <h3>AVG RISK SCORE</h3>
            <div style='font-size: 2.5rem; font-weight: 600; font-family: IBM Plex Mono; color: #00D4FF;'>
                {avg_risk:.1%}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ========================================================================
    # CRITICAL HUMAN APPROVAL WARNING
    # ========================================================================

    st.markdown("""
    <div class='warning-banner' style='margin-top: 1.5rem;'>
        <strong>⚠ HUMAN APPROVAL REQUIRED</strong><br/>
        Every ticket in this system requires explicit human review and approval.
        No automated actions can be taken. All maintenance decisions rest with human operators.
    </div>
    """, unsafe_allow_html=True)

    # ========================================================================
    # TICKET TABLE
    # ========================================================================

    st.markdown("""
    <div class='engineering-card' style='margin-top: 1.5rem;'>
        <h3>TICKETS</h3>
    </div>
    """, unsafe_allow_html=True)

    display_df = pd.DataFrame({
        'TICKET ID': tickets_df['ticket_id'],
        'DEVICE': tickets_df['device_id'].astype(str),
        'ISSUE': tickets_df['issue'].str[:40],
        'RISK SCORE': tickets_df['risk_score'].apply(lambda x: f'{x:.1%}'),
        'PRIORITY': tickets_df['priority'],
        'STATUS': tickets_df['status'],
        'APPROVAL': tickets_df['requires_human_approval'].apply(lambda x: 'YES' if x else 'NO'),
    }).reset_index(drop=True)

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ========================================================================
    # TICKET DETAIL VIEW
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>TICKET DETAIL</h3>
    </div>
    """, unsafe_allow_html=True)

    selected_ticket = st.selectbox(
        "Select a ticket to view details:",
        options=tickets_df['ticket_id'].values if len(tickets_df) > 0 else [],
        key="ticket_selector"
    )

    if selected_ticket is not None:
        ticket_row = tickets_df[tickets_df['ticket_id'] == selected_ticket].iloc[0]
        device_row = df[df['device_id'] == ticket_row['device_id']].iloc[0] if len(df[df['device_id'] == ticket_row['device_id']]) > 0 else None

        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>TICKET METADATA</h3>
                <div style='font-size: 0.9rem; line-height: 1.8;'>
                    <div><strong>Ticket ID:</strong> <span class='monospace'>{ticket_row['ticket_id']}</span></div>
                    <div><strong>Device ID:</strong> <span class='monospace'>{ticket_row['device_id']}</span></div>
                    <div><strong>Issue:</strong> {ticket_row['issue']}</div>
                    <div><strong>Created:</strong> <span class='monospace' style='font-size: 0.8rem;'>{ticket_row['timestamp']}</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            risk_color = '#F28482' if ticket_row['priority'] == 'HIGH' else '#FFAB00'
            approval_text = 'REQUIRED' if ticket_row['requires_human_approval'] else 'NOT REQUIRED'
            approval_color = '#F28482'

            st.markdown(f"""
            <div class='engineering-card'>
                <h3>APPROVAL STATUS</h3>
                <div style='font-size: 1rem; font-weight: 600; color: {approval_color}; margin: 1rem 0;'>
                    {approval_text}
                </div>
                <div style='font-size: 0.9rem; color: #9AA0A6;'>
                    <div><strong>Status:</strong> {ticket_row['status']}</div>
                    <div style='margin-top: 0.5rem;'><strong>Risk Score:</strong> {ticket_row['risk_score']:.1%}</div>
                    <div style='margin-top: 0.5rem;'><strong>Priority:</strong> {ticket_row['priority']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class='engineering-card'>
                <h3>RECOMMENDED ACTION</h3>
                <div style='font-size: 0.95rem; line-height: 1.6; color: #E8EAED;'>
                    {ticket_row['recommended_action']}
                </div>
                <div style='font-size: 0.85rem; color: #9AA0A6; margin-top: 1rem;'>
                    <strong>Top Factors:</strong><br/>
                    {ticket_row['top_contributing_features']}
                </div>
            </div>
            """, unsafe_allow_html=True)
