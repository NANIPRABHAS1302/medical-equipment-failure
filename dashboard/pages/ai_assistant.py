"""KALMAN AI Assistant Page - LLM-Powered System Interpretation"""

import streamlit as st
import pandas as pd
from src.agents.audit import AuditLogger


def render(df, llm_agent):
    """Render the AI Assistant page"""

    st.markdown("""
    <div style='padding: 0 0 1rem 0;'>
        <h2 style='margin: 0; font-size: 1.5rem; color: #E8EAED;'>K A L M A N  A I</h2>
        <p style='margin: 0.5rem 0 0 0; color: #9AA0A6; font-size: 0.9rem;'>
            SYSTEM INTERPRETATION ASSISTANT
        </p>
        <p style='margin: 0.5rem 0 0 0; color: #9AA0A6; font-size: 0.85rem;'>
            Ask about model predictions, device risk, alerts and safety priorities
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ========================================================================
    # API KEY STATUS
    # ========================================================================

    if not llm_agent or not llm_agent.is_available():
        st.markdown("""
        <div class='warning-banner'>
            <strong>⚠ AI ASSISTANT NOT CONFIGURED</strong><br/>
            Set the OPENAI_API_KEY environment variable to enable the assistant.
        </div>
        """, unsafe_allow_html=True)
        return

    # ========================================================================
    # DEVICE SELECTOR
    # ========================================================================

    st.markdown("""
    <div class='engineering-card'>
        <h3>SELECT DEVICE CONTEXT</h3>
    </div>
    """, unsafe_allow_html=True)

    selected_device_id = st.selectbox(
        "Device:",
        options=df['device_id'].values,
        format_func=lambda x: f"Device {x}",
        key="ai_device_selector"
    )

    if selected_device_id is not None:
        device_row = df[df['device_id'] == selected_device_id].iloc[0]

        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            st.metric("Risk Score", f"{device_row['risk_score']:.1%}")

        with col2:
            priority_color = '#F28482' if device_row['priority'] == 'HIGH' else '#FFAB00' if device_row['priority'] == 'MEDIUM' else '#31A24C'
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

    # ========================================================================
    # EXAMPLE QUESTIONS
    # ========================================================================

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>SUGGESTED QUESTIONS</h3>
    </div>
    """, unsafe_allow_html=True)

    suggested_questions = [
        "Why is this device high risk?",
        "What are the top risk drivers?",
        "Why was a ticket generated?",
        "What should a human reviewer check?",
        "Summarize this device."
    ]

    cols = st.columns(len(suggested_questions), gap="small")
    for i, question in enumerate(suggested_questions):
        with cols[i]:
            if st.button(question, key=f"q_{i}", use_container_width=True):
                st.session_state.ai_question = question

    # ========================================================================
    # QUESTION INPUT
    # ========================================================================

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='engineering-card'>
        <h3>ASK KALMAN AI</h3>
    </div>
    """, unsafe_allow_html=True)

    question = st.text_area(
        "Your question:",
        value=st.session_state.get('ai_question', ''),
        placeholder="Type a question about this device...",
        height=100,
        key="ai_question_input"
    )

    col1, col2 = st.columns([1, 4])

    with col1:
        ask_button = st.button("ASK AI", use_container_width=True)

    if ask_button and question.strip():
        with st.spinner("Analyzing..."):
            # Build device context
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

            # Get LLM response
            response = llm_agent.answer(question, device_context)

            if response:
                # Log to audit trail
                try:
                    audit_logger = AuditLogger()
                    llm_agent.log_query(
                        device_id=selected_device_id,
                        question=question,
                        response=response,
                        audit_logger=audit_logger
                    )
                except:
                    pass

                # Display response
                st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

                st.markdown("""
                <div class='engineering-card'>
                    <h3>ANALYSIS</h3>
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div style='font-size: 0.95rem; line-height: 1.6; color: #E8EAED;'>
                    {response}
                </div>
                """, unsafe_allow_html=True)

                st.markdown("""
                <div style='font-size: 0.75rem; color: #9AA0A6; margin-top: 1.5rem; padding-top: 1rem; border-top: 1px solid #262D33;'>
                    ⓘ This analysis is generated by a language model. Final decisions remain with human operators.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.error("No response from AI assistant. Please try again or check your API key.")

    elif ask_button:
        st.warning("Please enter a question.")

    # ========================================================================
    # DISCLAIMER
    # ========================================================================

    st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='warning-banner'>
        <strong>ⓘ AI ASSISTANT LIMITATIONS</strong><br/>
        This assistant explains model outputs and provides context.
        It does not make predictions or approve decisions.
        All final determinations rest with human expert review.
    </div>
    """, unsafe_allow_html=True)
