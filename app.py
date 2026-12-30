import streamlit as st
import joblib

# Load ML model
model = joblib.load("model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

st.set_page_config(
    page_title="CampusMate AI",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.title {
    font-size: 38px;
    font-weight: bold;
    color: #2446a6;
}
.subtitle {
    color: gray;
    font-size: 17px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🎓 CampusMate AI")
    st.caption("Your Smart College Assistant")
    st.divider()

    st.subheader("Navigation")
    st.write("🏠 Home")
    st.write("💬 AI Chat")
    st.write("📚 College FAQs")
    st.write("ℹ️ About Project")

    st.divider()
    st.caption("Developed using Python, ML and Streamlit")

# Main heading
st.markdown(
    '<p class="title">Welcome to CampusMate AI 👋</p>',
    unsafe_allow_html=True
)
st.markdown(
    '<p class="subtitle">Your personal AI-powered college assistant.</p>',
    unsafe_allow_html=True
)

st.divider()

# FAQ answers
answers = {
    "Attendance": "Check your attendance through your college attendance portal.",
    "Examination": "Check your college examination portal for exam updates.",
    "Fees": "Contact your college accounts department for fee-related queries.",
    "Timetable": "Please check your latest timetable from your department.",
    "Faculty": "You can contact your faculty members through your department.",
    "Library": "Visit your college library for books and study materials.",
    "Placement": "Contact your placement cell for internships and placement opportunities.",
    "Holiday": "Check official college notices for holiday updates.",
    "Events": "Check your college notice board for upcoming events."
}

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Suggested questions
st.subheader("💡 Suggested Questions")

suggestions = [
    "How can I check my attendance?",
    "When are my exams?",
    "How can I pay college fees?"
]

cols = st.columns(3)

for i, question in enumerate(suggestions):
    with cols[i]:
        if st.button(question, use_container_width=True):
            st.session_state.selected_question = question

st.divider()

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message["role"] == "assistant":
            st.caption(message["details"])

# Chat input
user_input = st.chat_input("Ask anything about your college...")

if "selected_question" in st.session_state:
    user_input = st.session_state.pop("selected_question")

if user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.write(user_input)

    question_vector = vectorizer.transform([user_input])
    category = model.predict(question_vector)[0]

    probabilities = model.predict_proba(question_vector)[0]
    confidence = max(probabilities) * 100

    response = answers.get(
        category,
        "Sorry, I could not understand your question."
    )

    with st.chat_message("assistant"):
        st.write(response)
        st.caption("Category: " + category)
        st.progress(int(confidence))
        st.write(f"AI Confidence: {confidence:.2f}%")

    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "details": f"Category: {category} | Confidence: {confidence:.2f}%"
    })

# Clear chat
if st.sidebar.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()

st.divider()
st.caption("CampusMate AI | Python + Machine Learning + Streamlit")