import pandas as pd
import plotly.express as px
import streamlit as st
from modules.tracker import get_mastery_by_topic, get_attempt_history
from utils.custom_style import inject_custom_css

st.set_page_config(page_title="Dashboard - SmartStudyAI", page_icon="📊")
inject_custom_css()
st.title("📊 Performance Dashboard")

doc_id = st.session_state.get("current_doc_id")

if not doc_id:
    st.warning("Please upload a document on the main page first.")
else:
    st.caption(f"Document: {st.session_state.get('current_doc_name')}")

    mastery = get_mastery_by_topic(doc_id)
    history = get_attempt_history(doc_id)

    if not mastery:
        st.info("No quiz attempts yet. Take a quiz first to see your performance here.")
    else:
        df_mastery = pd.DataFrame(mastery)
        fig = px.bar(
            df_mastery, x="topic", y="mastery_pct",
            labels={"mastery_pct": "Mastery %", "topic": "Topic"},
            title="Mastery by Topic", range_y=[0, 100],
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Attempt History")
        df_history = pd.DataFrame(history)
        st.dataframe(df_history, use_container_width=True)
