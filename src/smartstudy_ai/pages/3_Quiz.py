import streamlit as st
from modules.quiz_generator import generate_quiz
from modules.tracker import save_attempt
from utils.custom_style import inject_custom_css

st.set_page_config(page_title="Quiz - SmartStudyAI", page_icon="🧠")
inject_custom_css()
st.title("🧠 Generate & Take a Quiz")

doc_id = st.session_state.get("current_doc_id")

if not doc_id:
    st.warning("Please upload a document on the main page first.")
else:
    st.caption(f"Document: {st.session_state.get('current_doc_name')}")

    col1, col2 = st.columns([2, 1])
    with col1:
        topic = st.text_input("Topic (leave blank for a whole-document quiz)")
    with col2:
        num_questions = st.number_input("Number of questions", min_value=3, max_value=15, value=5)

    if st.button("Generate Quiz", type="primary"):
        with st.spinner("Generating quiz..."):
            quiz = generate_quiz(doc_id, topic=topic or None, n=num_questions)
            st.session_state["current_quiz"] = quiz
            st.session_state["quiz_submitted"] = False

    quiz = st.session_state.get("current_quiz")
    if quiz:
        st.subheader(f"Quiz: {quiz['topic']}")

        user_answers = {}
        with st.form("quiz_form"):
            for i, q in enumerate(quiz["questions"]):
                option_labels = [f"{opt['id']}. {opt['text']}" for opt in q["options"]]
                selected_label = st.radio(
                    f"{i + 1}. {q['question']}", option_labels, key=f"q_{i}", index=None
                )
                # Pull just the id ("A") back out of the displayed "A. full text" label.
                user_answers[i] = selected_label.split(".", 1)[0] if selected_label else None
            submitted = st.form_submit_button("Submit Quiz")

        if submitted:
            score = 0
            for i, q in enumerate(quiz["questions"]):
                is_correct = user_answers[i] == q["correct_option_id"]
                score += int(is_correct)
                icon = "✅" if is_correct else "❌"
                st.write(f"{icon} **Q{i+1}:** {q['question']}")
                if not is_correct:
                    correct_opt = next(o for o in q["options"] if o["id"] == q["correct_option_id"])
                    st.caption(f"Correct answer: {correct_opt['id']}. {correct_opt['text']} — {q['explanation']}")

            total = len(quiz["questions"])
            st.success(f"Score: {score}/{total}")

            save_attempt(doc_id, quiz["topic"], score, total)
            st.session_state["quiz_submitted"] = True
