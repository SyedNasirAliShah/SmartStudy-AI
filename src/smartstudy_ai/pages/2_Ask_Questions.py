import streamlit as st
from modules.qa_engine import answer_question
from modules.llm_client import LLMError

st.set_page_config(page_title="Ask Questions - SmartStudyAI", page_icon="💬")
st.title("💬 Ask Questions About Your Document")

doc_id = st.session_state.get("current_doc_id")

with st.sidebar:
    st.markdown("### ⚙️ Answer Settings")
    allow_fallback = st.checkbox(
        "Enable General Knowledge Fallback",
        value=False,
        help="If ON: when the document doesn't contain the answer, the AI may answer "
             "using its own general knowledge instead, and will clearly label that it "
             "did so. If OFF: the AI only answers from the document and says so when it can't."
    )

if not doc_id:
    st.warning("Please upload a document on the main page first.")
else:
    st.caption(f"Document: {st.session_state.get('current_doc_name')}")

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    for role, message in st.session_state["chat_history"]:
        with st.chat_message(role):
            st.markdown(message)

    question = st.chat_input("Ask a question about the document...")
    if question:
        st.session_state["chat_history"].append(("user", question))
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    answer = answer_question(doc_id, question, allow_general_knowledge=allow_fallback)
                    st.markdown(answer)
                    st.session_state["chat_history"].append(("assistant", answer))
                except LLMError as e:
                    st.error(str(e))