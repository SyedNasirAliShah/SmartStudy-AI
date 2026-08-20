import streamlit as st
from modules.summarizer import summarize_document
from utils.custom_style import inject_custom_css

st.set_page_config(page_title="Summary - SmartStudyAI", page_icon="📝")
inject_custom_css()

st.title("📝 Document Summary")

doc_id = st.session_state.get("current_doc_id")

if not doc_id:
    st.warning("Please upload a document on the main page first.")
else:
    st.caption(f"Document: {st.session_state.get('current_doc_name')}")

    topic = st.text_input("Topic (leave blank to summarize the whole document)")

    if st.button("Generate Summary", type="primary"):
        with st.spinner("Generating summary..."):
            summary = summarize_document(doc_id, topic=topic or None)
            st.session_state["last_summary"] = summary
            st.session_state["last_summary_topic"] = topic or "Whole document"

    if "last_summary" in st.session_state:
        st.caption(f"Summary of: {st.session_state.get('last_summary_topic')}")
        st.markdown(st.session_state["last_summary"])