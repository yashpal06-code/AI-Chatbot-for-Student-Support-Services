import streamlit as st
import joblib
import hmac
import pandas as pd

from auth import (
    init_db,
    register_user,
    login_user,
    get_all_students,
    get_student_profile,
    add_attendance,
    get_student_attendance,
    get_attendance_analytics,
    get_subject_analytics,
    add_notice,
    get_all_notices,
    update_notice,
    delete_notice,
    get_admin_statistics
)


# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="CampusMate AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Responsive and modern UI styling
st.markdown("""
<style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    h1, h2, h3 {
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.18);
        padding: 15px;
        border-radius: 12px;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        border-radius: 9px;
        min-height: 42px;
        font-weight: 600;
    }

    div[data-testid="stExpander"] {
        border-radius: 10px;
    }

    @media (max-width: 640px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)


# =========================================
# DATABASE AND ML MODEL
# =========================================

init_db()

model = joblib.load("model.pkl")
vectorizer = joblib.load("vectorizer.pkl")


# =========================================
# SESSION STATES
# =========================================

defaults = {
    "logged_in": False,
    "is_admin": False,
    "student_name": "",
    "student_email": "",
    "messages": [],
    "selected_question": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================
# HELPER FUNCTIONS
# =========================================

def logout_user():
    st.session_state.logged_in = False
    st.session_state.is_admin = False
    st.session_state.student_name = ""
    st.session_state.student_email = ""
    st.session_state.messages = []
    st.session_state.selected_question = None
    st.rerun()


def attendance_percentage(attended, total):
    if total <= 0:
        return 0
    return attended / total * 100


def show_attendance_chart(records):
    if not records:
        st.info("No attendance records available yet.")
        return

    chart_data = []

    for record in records:
        subject, total, attended = record

        chart_data.append({
            "Subject": subject,
            "Attendance (%)": round(
                attendance_percentage(attended, total), 2
            )
        })

    chart_df = pd.DataFrame(chart_data).set_index("Subject")

    st.bar_chart(
        chart_df,
        y="Attendance (%)",
        use_container_width=True
    )


# =========================================
# LOGIN AND REGISTRATION
# =========================================

if not st.session_state.logged_in and not st.session_state.is_admin:

    st.title("🎓 CampusMate AI")
    st.subheader("AI Chatbot for Student Support Services")
    st.write(
        "Your digital college assistant for attendance, notices "
        "and student support."
    )

    login_tab, register_tab, admin_tab = st.tabs(
        ["Student Login", "Create Account", "Admin Login"]
    )

    # STUDENT LOGIN
    with login_tab:

        st.subheader("Student Login")

        with st.form("student_login_form"):

            email = st.text_input("Email Address")
            password = st.text_input(
                "Password",
                type="password"
            )

            login_submit = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if login_submit:

                success, name = login_user(
                    email.strip(),
                    password
                )

                if success:
                    st.session_state.logged_in = True
                    st.session_state.is_admin = False
                    st.session_state.student_name = name
                    st.session_state.student_email = email.strip().lower()
                    st.rerun()

                else:
                    st.error("Invalid email or password.")

    # STUDENT REGISTRATION
    with register_tab:

        st.subheader("Create Student Account")

        with st.form("student_register_form"):

            name = st.text_input("Full Name")
            new_email = st.text_input("Email Address")

            new_password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_submit = st.form_submit_button(
                "Register",
                use_container_width=True
            )

            if register_submit:

                if (
                    not name.strip()
                    or not new_email.strip()
                    or not new_password
                ):
                    st.warning("Please fill all the fields.")

                elif "@" not in new_email or "." not in new_email:
                    st.warning("Enter a valid email address.")

                elif len(new_password) < 8:
                    st.warning(
                        "Password must be at least 8 characters."
                    )

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    success, message = register_user(
                        name.strip(),
                        new_email.strip(),
                        new_password
                    )

                    if success:
                        st.success(message + " Please login.")
                    else:
                        st.error(message)

    # ADMIN LOGIN
    with admin_tab:

        st.subheader("Admin Login")

        with st.form("admin_login_form"):

            admin_username = st.text_input("Admin Username")

            admin_password = st.text_input(
                "Admin Password",
                type="password"
            )

            admin_submit = st.form_submit_button(
                "Admin Login",
                use_container_width=True
            )

            if admin_submit:

                try:
                    saved_username = st.secrets["admin"]["username"]
                    saved_password = st.secrets["admin"]["password"]

                    username_ok = hmac.compare_digest(
                        admin_username.strip(),
                        saved_username
                    )

                    password_ok = hmac.compare_digest(
                        admin_password,
                        saved_password
                    )

                    if username_ok and password_ok:
                        st.session_state.is_admin = True
                        st.session_state.logged_in = False
                        st.rerun()

                    else:
                        st.error("Invalid admin credentials.")

                except Exception:
                    st.error(
                        "Admin credentials are not configured properly."
                    )

    st.stop()


# =========================================
# ADMIN DASHBOARD
# =========================================

if st.session_state.is_admin:

    st.title("🛡️ CampusMate AI")
    st.subheader("Admin Dashboard")
    st.write("Welcome, Administrator!")

    if st.button("🚪 Admin Logout"):
        logout_user()

    stats = get_admin_statistics()

    # ADMIN ANALYTICS
    st.divider()
    st.header("📊 Dashboard Analytics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Registered Students",
            stats["students"]
        )

    with col2:
        st.metric(
            "Published Notices",
            stats["notices"]
        )

    with col3:
        st.metric(
            "Total Classes",
            stats["total_classes"]
        )

    with col4:
        st.metric(
            "Overall Attendance",
            f'{stats["attendance_percentage"]:.1f}%'
        )

    st.progress(
        min(
            int(stats["attendance_percentage"]),
            100
        )
    )

    # STUDENT LIST
    st.divider()
    st.header("👨‍🎓 Registered Students")

    students = get_all_students()

    if students:

        search = st.text_input(
            "🔍 Search Student",
            placeholder="Enter student name or email..."
        )

        filtered_students = [
            student for student in students
            if search.lower() in student[1].lower()
            or search.lower() in student[2].lower()
        ]

        st.caption(
            f"Showing {len(filtered_students)} "
            f"of {len(students)} students"
        )

        if filtered_students:

            st.dataframe(
                [
                    {
                        "Student ID": student[0],
                        "Student Name": student[1],
                        "Email Address": student[2]
                    }
                    for student in filtered_students
                ],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No matching student found.")

    else:
        st.info("No students registered yet.")

    # ADMIN SUBJECT ANALYTICS
    st.divider()
    st.subheader("📈 Subject-wise Attendance Analytics")

    subject_records = get_subject_analytics()

    if subject_records:

        subject_chart_data = []

        for subject, total, attended in subject_records:

            subject_chart_data.append({
                "Subject": subject,
                "Attendance (%)": round(
                    attendance_percentage(attended, total), 2
                )
            })

        subject_df = pd.DataFrame(
            subject_chart_data
        ).set_index("Subject")

        st.bar_chart(
            subject_df,
            y="Attendance (%)",
            use_container_width=True
        )

    else:
        st.info("Attendance analytics will appear after attendance is added.")

    # ATTENDANCE ENTRY
    st.divider()
    st.header("📝 Mark Student Attendance")

    if students:

        student_options = {
            f"{student[1]} ({student[2]})": student[0]
            for student in students
        }

        with st.form("attendance_form"):

            selected_student = st.selectbox(
                "Select Student",
                options=list(student_options.keys())
            )

            subject = st.text_input(
                "Subject Name",
                placeholder="Example: Data Structures"
            )

            total_classes = st.number_input(
                "Total Classes",
                min_value=1,
                step=1
            )

            attended_classes = st.number_input(
                "Attended Classes",
                min_value=0,
                step=1
            )

            submit_attendance = st.form_submit_button(
                "Save Attendance",
                use_container_width=True
            )

            if submit_attendance:

                if not subject.strip():
                    st.warning("Please enter subject name.")

                elif attended_classes > total_classes:
                    st.error(
                        "Attended classes cannot exceed total classes."
                    )

                else:

                    student_id = student_options[selected_student]

                    success, message = add_attendance(
                        student_id,
                        subject.strip(),
                        int(total_classes),
                        int(attended_classes)
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

    else:
        st.info("Register students before marking attendance.")

    # ATTENDANCE MANAGEMENT
    st.divider()
    st.header("📋 Attendance Management")

    if students:

        selected_student_view = st.selectbox(
            "Select Student to View Attendance",
            options=[
                f"{student[1]} ({student[2]})"
                for student in students
            ],
            key="admin_attendance_view"
        )

        selected_email = selected_student_view.split(" (")[-1].rstrip(")")
        selected_profile = get_student_profile(selected_email)

        if selected_profile:

            records = get_student_attendance(selected_profile[0])

            if records:

                attendance_table = []

                for record in records:

                    subject, total, attended = record
                    percentage = attendance_percentage(
                        attended, total
                    )

                    attendance_table.append({
                        "Subject": subject,
                        "Total Classes": total,
                        "Attended Classes": attended,
                        "Attendance": f"{percentage:.2f}%"
                    })

                st.dataframe(
                    attendance_table,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No attendance records found.")

        else:
            st.warning("Student profile not found.")

    else:
        st.info("No students available.")

    # PUBLISH NOTICE
    st.divider()
    st.header("📢 Publish College Notice")

    notice_categories = [
        "Examination",
        "Holiday",
        "Events",
        "Placement",
        "General Announcement"
    ]

    with st.form("notice_form"):

        notice_title = st.text_input(
            "Notice Title",
            placeholder="Example: Semester Examination Notice"
        )

        notice_category = st.selectbox(
            "Notice Category",
            notice_categories
        )

        notice_content = st.text_area(
            "Notice Description",
            placeholder="Enter complete notice details..."
        )

        publish_notice = st.form_submit_button(
            "📢 Publish Notice",
            use_container_width=True
        )

        if publish_notice:

            if not notice_title.strip() or not notice_content.strip():
                st.warning("Please fill all notice fields.")

            else:

                success, message = add_notice(
                    notice_title,
                    notice_category,
                    notice_content
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    # EDIT NOTICE
    st.divider()
    st.header("✏️ Edit Published Notice")

    notices = get_all_notices()

    if notices:

        notice_options = {
            f"#{notice[0]} - {notice[1]} ({notice[2]})": notice
            for notice in notices
        }

        selected_edit_label = st.selectbox(
            "Select Notice to Edit",
            options=list(notice_options.keys()),
            key="edit_notice_select"
        )

        selected_edit_notice = notice_options[selected_edit_label]

        with st.form("edit_notice_form"):

            edited_title = st.text_input(
                "Notice Title",
                value=selected_edit_notice[1]
            )

            current_category = selected_edit_notice[2]

            edited_category = st.selectbox(
                "Notice Category",
                notice_categories,
                index=notice_categories.index(current_category)
                if current_category in notice_categories else 0
            )

            edited_content = st.text_area(
                "Notice Description",
                value=selected_edit_notice[3]
            )

            update_submit = st.form_submit_button(
                "💾 Update Notice",
                use_container_width=True
            )

            if update_submit:

                if not edited_title.strip() or not edited_content.strip():
                    st.warning("Title and description cannot be empty.")

                else:

                    success, message = update_notice(
                        selected_edit_notice[0],
                        edited_title,
                        edited_category,
                        edited_content
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

        # DELETE NOTICE
        st.divider()
        st.header("🗑️ Delete Published Notice")

        selected_delete_label = st.selectbox(
            "Select Notice to Delete",
            options=list(notice_options.keys()),
            key="delete_notice_select"
        )

        selected_delete_notice = notice_options[selected_delete_label]

        confirm_delete = st.checkbox(
            "I confirm that I want to permanently delete this notice.",
            key="confirm_notice_delete"
        )

        if st.button(
            "🗑️ Delete Notice",
            disabled=not confirm_delete,
            use_container_width=True
        ):

            success, message = delete_notice(
                selected_delete_notice[0]
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

        # DISPLAY NOTICES
        st.divider()
        st.subheader("📋 All Published Notices")

        for notice in notices:

            with st.expander(
                f"📢 {notice[1]} | {notice[2]}"
            ):

                st.write(notice[3])
                st.caption(
                    "Published: " + str(notice[4])
                )

    else:
        st.info("No notices published yet.")

    st.stop()


# =========================================
# STUDENT DASHBOARD
# =========================================

st.sidebar.title("🎓 CampusMate AI")

st.sidebar.write(
    "Welcome, " + st.session_state.student_name
)

if st.sidebar.button("🚪 Logout"):
    logout_user()

st.title("Welcome to CampusMate AI 👋")
st.caption("Your personal college assistant.")


# =========================================
# STUDENT PROFILE
# =========================================

with st.expander("👤 My Profile", expanded=False):

    student = get_student_profile(
        st.session_state.student_email
    )

    if student:

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Student ID:**")
            st.write(student[0])

            st.write("**Full Name:**")
            st.write(student[1])

        with col2:
            st.write("**Email Address:**")
            st.write(student[2])

    else:
        st.warning("Student profile not found.")


# =========================================
# STUDENT ATTENDANCE AND PROGRESS CHART
# =========================================

st.divider()
st.header("📊 My Attendance Progress")

student = get_student_profile(
    st.session_state.student_email
)

if student:

    attendance_records = get_student_attendance(student[0])

    if attendance_records:

        total_classes = sum(
            record[1] for record in attendance_records
        )

        attended_classes = sum(
            record[2] for record in attendance_records
        )

        percentage = attendance_percentage(
            attended_classes,
            total_classes
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Overall Attendance",
                f"{percentage:.2f}%"
            )

        with col2:
            st.metric(
                "Attended Classes",
                attended_classes
            )

        with col3:
            st.metric(
                "Total Classes",
                total_classes
            )

        st.progress(min(int(percentage), 100))

        if percentage >= 75:
            st.success("Great! Your overall attendance is 75% or above.")
        else:
            st.warning(
                "Your attendance is below 75%. "
                "Try to attend more classes."
            )

        st.subheader("📈 Subject-wise Attendance Chart")

        show_attendance_chart(attendance_records)

        st.subheader("📚 Subject-wise Attendance Details")

        attendance_data = []

        for record in attendance_records:

            subject, total, attended = record

            subject_percentage = attendance_percentage(
                attended,
                total
            )

            attendance_data.append({
                "Subject": subject,
                "Attended Classes": attended,
                "Total Classes": total,
                "Attendance": f"{subject_percentage:.2f}%"
            })

        st.dataframe(
            attendance_data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No attendance records available yet.")

else:
    st.warning("Student profile not found.")


# =========================================
# STUDENT NOTICE BOARD
# =========================================

st.divider()
st.header("📢 College Notice Board")

student_notices = get_all_notices()

if student_notices:

    for notice in student_notices:

        with st.expander(
            f"📢 {notice[1]} | {notice[2]}"
        ):

            st.write(notice[3])
            st.caption(
                "Published: " + str(notice[4])
            )

else:
    st.info("No college notices available yet.")


# =========================================
# AI CHATBOT
# =========================================

answers = {
    "Attendance": (
        "Check your attendance through your college attendance portal."
    ),
    "Examination": (
        "Check your college examination portal for exam updates."
    ),
    "Fees": (
        "Contact your college accounts department for fee-related queries."
    ),
    "Timetable": (
        "Please check your latest timetable from your department."
    ),
    "Faculty": (
        "You can contact your faculty members through your department."
    ),
    "Library": (
        "Visit your college library for books and study materials."
    ),
    "Placement": (
        "Contact your placement cell for internships and placement opportunities."
    ),
    "Holiday": (
        "Check official college notices for holiday updates."
    ),
    "Events": (
        "Check your college notice board for upcoming events."
    )
}


# =========================================
# SUGGESTED QUESTIONS
# =========================================

st.divider()
st.header("🤖 AI Student Support Chatbot")

st.subheader("💡 Suggested Questions")

suggestions = [
    "How can I check my attendance?",
    "When are my exams?",
    "How can I pay college fees?"
]

cols = st.columns(3)

for i, question in enumerate(suggestions):

    with cols[i]:

        if st.button(
            question,
            use_container_width=True
        ):

            st.session_state.selected_question = question


# =========================================
# CHAT HISTORY
# =========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message["role"] == "assistant":
            st.caption(message["details"])


# =========================================
# CHAT INPUT
# =========================================

user_input = st.chat_input(
    "Ask anything about your college..."
)

if st.session_state.selected_question:

    user_input = st.session_state.selected_question
    st.session_state.selected_question = None


# =========================================
# PROCESS USER QUESTION
# =========================================

if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    question_vector = vectorizer.transform(
        [user_input]
    )

    category = model.predict(
        question_vector
    )[0]

    probabilities = model.predict_proba(
        question_vector
    )[0]

    confidence = max(probabilities) * 100

    response = answers.get(
        category,
        "Sorry, I could not understand your question."
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "details": (
            f"Category: {category} | "
            f"Confidence: {confidence:.2f}%"
        )
    })

    st.rerun()


# =========================================
# CLEAR CHAT
# =========================================

if st.sidebar.button("🧹 Clear Chat"):

    st.session_state.messages = []
    st.rerun()
