import os
import tempfile
import streamlit as st

from modules.extractor import extract_text
from modules.chunker import chunk_pages
from modules.vector_store import index_chunks
from modules.tracker import init_db
from utils.validators import validate_upload
from utils.logger import get_logger
from utils.custom_style import inject_custom_css


logger = get_logger(__name__)

st.set_page_config(page_title="SmartStudy AI", page_icon="📘", layout="wide")
inject_custom_css()
init_db()

st.title("📘 SmartStudy AI")
st.caption("Upload a PDF or PPT to get summaries, ask questions, generate quizzes, and track your mastery.")

uploaded_file = st.file_uploader("Upload a PDF or PPTX file", type=["pdf", "pptx"])

if uploaded_file:
    is_valid, error = validate_upload(uploaded_file.name, uploaded_file.size)
    if not is_valid:
        st.error(error)
    else:
        doc_id = uploaded_file.name.rsplit(".", 1)[0].replace(" ", "_").lower()
        file_type = uploaded_file.name.rsplit(".", 1)[-1].lower()

        if st.session_state.get("current_doc_id") != doc_id:
            with st.spinner("Processing document - extracting text and building search index..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_type}") as tmp:
                    tmp.write(uploaded_file.read())
                    tmp_path = tmp.name

                pages = extract_text(tmp_path, file_type)
                chunks = chunk_pages(pages)
                index_chunks(doc_id, chunks)

                os.unlink(tmp_path)

            st.session_state["current_doc_id"] = doc_id
            st.session_state["current_doc_name"] = uploaded_file.name
            logger.info(f"Document '{uploaded_file.name}' processed and indexed as '{doc_id}'.")

        st.success(f"'{uploaded_file.name}' is ready. Use the sidebar to navigate to Summary, Q&A, Quiz, or Dashboard.")
        st.info("👈 Use the pages in the left sidebar to continue.")
else:
    st.info("Upload a document to get started.")
