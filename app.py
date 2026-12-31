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

# =========================================
# SESSION STATES
# =========================================

defaults = {
    "logged_in": False,
    "is_admin": False,
    "student_name": "",
    "student_email": "",
    "messages": [],
    "selected_question": None,
    "dark_mode": True,
    "admin_page": "Overview",
    "student_page": "Dashboard"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================
# THEME AND CUSTOM CSS
# =========================================

dark = st.session_state.dark_mode

if dark:
    background = "#101827"
    sidebar_bg = "#111C30"
    card_bg = "#1E293B"
    text_color = "#F8FAFC"
    muted_color = "#A8B3CF"
    border_color = "rgba(255,255,255,0.12)"
else:
    background = "#E9EDF7"
    sidebar_bg = "#17243B"
    card_bg = "#FFFFFF"
    text_color = "#18213A"
    muted_color = "#68738D"
    border_color = "rgba(55,65,120,0.15)"

st.markdown(
    f"""
    <style>

    /* Main background */

    .stApp {{
        background: {background};
        color: {text_color};
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    .block-container {{
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }}

    /* Sidebar */

    [data-testid="stSidebar"] {{
        background: {sidebar_bg};
        border-right: 1px solid {border_color};
    }}

    [data-testid="stSidebar"] * {{
        color: #F8FAFC;
    }}

    /* Typography */

    h1, h2, h3, h4 {{
        color: {text_color} !important;
        font-weight: 750 !important;
    }}

    p, label {{
        color: {text_color};
    }}

    [data-testid="stCaptionContainer"] {{
        color: {muted_color};
    }}

    /* Hero section */

    .hero {{
        padding: 30px;
        border-radius: 20px;
        background: linear-gradient(
            120deg,
            #172554 0%,
            #3730A3 50%,
            #6D28D9 100%
        );
        color: white !important;
        margin-bottom: 25px;
        border: 1px solid rgba(255,255,255,0.12);
        box-shadow: 0 12px 30px rgba(0,0,0,0.25);
        animation: fadeUp 0.6s ease;
    }}

    .hero h1 {{
        color: white !important;
        font-size: 34px;
        margin-bottom: 8px;
    }}

    .hero p {{
        color: #E0E7FF !important;
        font-size: 15px;
        margin-bottom: 0;
    }}

    /* Metric cards */

    [data-testid="stMetric"] {{
        background: {card_bg};
        border: 1px solid {border_color};
        padding: 20px;
        border-radius: 17px;
        box-shadow: 0 5px 18px rgba(0,0,0,0.15);
        transition: transform 0.25s ease;
    }}

    [data-testid="stMetric"]:hover {{
        transform: translateY(-4px);
        border-color: #8B5CF6;
    }}

    [data-testid="stMetricLabel"] {{
        color: {muted_color} !important;
    }}

    [data-testid="stMetricValue"] {{
        color: {text_color} !important;
        font-weight: 750;
    }}

    /* BUTTON DESIGN - PREMIUM PURPLE */

div[data-testid="stButton"] button,
div[data-testid="stFormSubmitButton"] button,
div.stButton > button,
div.stFormSubmitButton > button {{
    background: linear-gradient(135deg, #4338CA, #6D28D9) !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #8B5CF6 !important;
    border-radius: 11px !important;
    min-height: 46px !important;
    font-weight: 700 !important;
    transition: all 0.25s ease !important;
    box-shadow: 0 4px 12px rgba(109,40,217,0.20) !important;
}}

div[data-testid="stButton"] button p,
div[data-testid="stFormSubmitButton"] button p {{
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-weight: 700 !important;
}}

div[data-testid="stButton"] button:hover,
div[data-testid="stFormSubmitButton"] button:hover {{
    background: linear-gradient(135deg, #5B21B6, #7C3AED) !important;
    border-color: #C4B5FD !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(139,92,246,0.35) !important;
}}

div[data-testid="stButton"] button:disabled,
div[data-testid="stFormSubmitButton"] button:disabled {{
    opacity: 0.55 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}}
    /* INPUT VISIBILITY FIX */

    div[data-baseweb="input"] {{
        background-color: #FFFFFF !important;
        border: 1px solid #94A3B8 !important;
        border-radius: 9px !important;
    }}

    div[data-baseweb="input"] > div {{
        background-color: #FFFFFF !important;
        border-radius: 9px !important;
    }}

    div[data-baseweb="input"] input,
    div[data-baseweb="input"] input:focus {{
        color: #111827 !important;
        -webkit-text-fill-color: #111827 !important;
        background-color: #FFFFFF !important;
        opacity: 1 !important;
    }}

    div[data-baseweb="input"] input::placeholder {{
        color: #64748B !important;
        -webkit-text-fill-color: #64748B !important;
        opacity: 1 !important;
    }}

    div[data-baseweb="textarea"] {{
        background-color: #FFFFFF !important;
        border-radius: 9px !important;
    }}

    div[data-baseweb="textarea"] textarea {{
        color: #111827 !important;
        -webkit-text-fill-color: #111827 !important;
        background-color: #FFFFFF !important;
    }}

    /* Expanders */

    [data-testid="stExpander"] {{
        background: {card_bg};
        border: 1px solid {border_color};
        border-radius: 13px;
    }}

    /* Dataframes */

    [data-testid="stDataFrame"] {{
        border-radius: 12px;
        overflow: hidden;
    }}

    /* Sidebar brand */

    .brand {{
        font-size: 24px;
        font-weight: 850;
        background: linear-gradient(90deg, #818CF8, #C084FC);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
    }}

    .sidebar-subtitle {{
        color: #A8B3CF;
        font-size: 12px;
        margin-bottom: 20px;
    }}

    .section-label {{
        font-size: 13px;
        font-weight: 750;
        color: {muted_color};
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 12px;
    }}

    /* Animation */

    @keyframes fadeUp {{
        from {{
            opacity: 0;
            transform: translateY(12px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}

    .main .block-container {{
        animation: fadeUp 0.45s ease;
    }}

    /* Responsive */

    @media (max-width: 640px) {{
        .block-container {{
            padding-left: 1rem;
            padding-right: 1rem;
        }}

        .hero {{
            padding: 20px;
        }}

        .hero h1 {{
            font-size: 26px;
        }}
    }}
   /* Login Error Message Styling */

div[data-testid="stAlert"] {{
    background-color: #FEE2E2 !important;
    border: 1px solid #FCA5A5 !important;
    border-radius: 10px !important;
}}

div[data-testid="stAlert"] p {{
    color: #991B1B !important;
}}
    </style>
    """,
    unsafe_allow_html=True
)

# =========================================
# DATABASE AND ML MODEL
# =========================================

init_db()

model = joblib.load("model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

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


def show_hero(title, subtitle):
    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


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

    st.bar_chart(chart_df, use_container_width=True)


def theme_sidebar():
    st.sidebar.markdown(
        '<div class="brand">🎓 CampusMate AI</div>',
        unsafe_allow_html=True
    )

    st.sidebar.markdown(
        '<div class="sidebar-subtitle">AI Student Support Platform</div>',
        unsafe_allow_html=True
    )

    st.sidebar.checkbox(
        "🌙 Dark Mode",
        key="dark_mode"
    )


# =========================================
# LOGIN AND REGISTRATION
# =========================================

if not st.session_state.logged_in and not st.session_state.is_admin:

    st.markdown(
        """
        <div class="hero">
            <h1>🎓 CampusMate AI</h1>
            <p>AI Chatbot for Student Support Services</p>
            <p>Your digital college assistant for attendance,
            notices and student support.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Welcome to your college portal")

    theme_sidebar()

    login_tab, register_tab, admin_tab = st.tabs(
        ["🎓 Student Login", "📝 Create Account", "🛡️ Admin Login"]
    )

    with login_tab:
        st.subheader("Student Login")

        with st.form("student_login_form"):
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")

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
                "Create Account",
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

    with admin_tab:
        st.subheader("Administrator Login")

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
# ADMIN SIDEBAR NAVIGATION
# =========================================

if st.session_state.is_admin:

    theme_sidebar()

    st.sidebar.markdown("---")
    st.sidebar.caption("ADMINISTRATION")

    admin_pages = [
        "Overview",
        "Registered Students",
        "Attendance Analytics",
        "Mark Attendance",
        "Attendance Management",
        "Notice Management"
    ]

    admin_icons = {
        "Overview": "🏠",
        "Registered Students": "👨‍🎓",
        "Attendance Analytics": "📊",
        "Mark Attendance": "📝",
        "Attendance Management": "📋",
        "Notice Management": "📢"
    }

    selected_admin_page = st.sidebar.radio(
        "Admin Navigation",
        admin_pages,
        key="admin_page",
        format_func=lambda x: f"{admin_icons[x]}  {x}",
        label_visibility="collapsed"
    )

    st.sidebar.markdown("---")
    st.sidebar.write("🛡️ Administrator")

    if st.sidebar.button("🚪 Logout", use_container_width=True):
        logout_user()

    # ADMIN OVERVIEW

    if selected_admin_page == "Overview":

        stats = get_admin_statistics()

        show_hero(
            "Admin Dashboard 🛡️",
            "Welcome back, Administrator! Manage your college platform."
        )

        st.markdown("### 📊 Dashboard Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Registered Students", stats["students"])

        with col2:
            st.metric("Published Notices", stats["notices"])

        with col3:
            st.metric("Total Classes", stats["total_classes"])

        with col4:
            st.metric(
                "Overall Attendance",
                f'{stats["attendance_percentage"]:.1f}%'
            )

        st.markdown("### 📈 Overall Attendance Progress")

        st.progress(
            min(max(int(stats["attendance_percentage"]), 0), 100)
        )

        st.caption(
            f'Current overall attendance: '
            f'{stats["attendance_percentage"]:.1f}%'
        )

        st.info(
            "Use the left sidebar to manage students, "
            "attendance and college notices."
        )

    # REGISTERED STUDENTS

    elif selected_admin_page == "Registered Students":

        show_hero(
            "Registered Students 👨‍🎓",
            "View and search student accounts."
        )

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
                student_table = [
                    {
                        "Student ID": student[0],
                        "Student Name": student[1],
                        "Email Address": student[2]
                    }
                    for student in filtered_students
                ]

                st.dataframe(
                    student_table,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No matching student found.")
        else:
            st.info("No students registered yet.")

    # ATTENDANCE ANALYTICS

    elif selected_admin_page == "Attendance Analytics":

        show_hero(
            "Attendance Analytics 📊",
            "Monitor subject-wise attendance performance."
        )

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

            st.markdown("### 📈 Subject-wise Attendance")

            st.bar_chart(
                subject_df,
                use_container_width=True
            )

            st.markdown("### 📋 Attendance Details")

            st.dataframe(
                subject_df,
                use_container_width=True
            )
        else:
            st.info(
                "Attendance analytics will appear after attendance is added."
            )

    # MARK ATTENDANCE

    elif selected_admin_page == "Mark Attendance":

        show_hero(
            "Mark Student Attendance 📝",
            "Add or update attendance records for students."
        )

        students = get_all_students()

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
                    "💾 Save Attendance",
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
            st.info(
                "Register students before marking attendance."
            )

    # ATTENDANCE MANAGEMENT

    elif selected_admin_page == "Attendance Management":

        show_hero(
            "Attendance Management 📋",
            "View individual student attendance records."
        )

        students = get_all_students()

        if students:
            selected_student_view = st.selectbox(
                "Select Student",
                options=[
                    f"{student[1]} ({student[2]})"
                    for student in students
                ]
            )

            selected_email = (
                selected_student_view.split(" (")[-1].rstrip(")")
            )

            selected_profile = get_student_profile(selected_email)

            if selected_profile:
                records = get_student_attendance(selected_profile[0])

                if records:
                    attendance_table = []

                    for record in records:
                        subject, total, attended = record

                        percentage = attendance_percentage(
                            attended,
                            total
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

    # NOTICE MANAGEMENT

    elif selected_admin_page == "Notice Management":

        show_hero(
            "Notice Management 📢",
            "Publish, edit and manage college announcements."
        )

        notice_categories = [
            "Examination",
            "Holiday",
            "Events",
            "Placement",
            "General Announcement"
        ]

        st.markdown("### 📢 Publish College Notice")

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
                if (
                    not notice_title.strip()
                    or not notice_content.strip()
                ):
                    st.warning("Please fill all notice fields.")
                else:
                    success, message = add_notice(
                        notice_title.strip(),
                        notice_category,
                        notice_content.strip()
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

        st.markdown("---")

        notices = get_all_notices()

        if notices:
            st.markdown("### ✏️ Edit Published Notice")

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
                    index=(
                        notice_categories.index(current_category)
                        if current_category in notice_categories else 0
                    )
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
                    if (
                        not edited_title.strip()
                        or not edited_content.strip()
                    ):
                        st.warning(
                            "Title and description cannot be empty."
                        )
                    else:
                        success, message = update_notice(
                            selected_edit_notice[0],
                            edited_title.strip(),
                            edited_category,
                            edited_content.strip()
                        )

                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

            st.markdown("---")
            st.markdown("### 🗑️ Delete Published Notice")

            selected_delete_label = st.selectbox(
                "Select Notice to Delete",
                options=list(notice_options.keys()),
                key="delete_notice_select"
            )

            selected_delete_notice = notice_options[
                selected_delete_label
            ]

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

            st.markdown("---")
            st.markdown("### 📋 All Published Notices")

            for notice in notices:
                with st.expander(
                    f"📢 {notice[1]} | {notice[2]}"
                ):
                    st.write(notice[3])
                    st.caption("Published: " + str(notice[4]))
        else:
            st.info("No notices published yet.")

    st.stop()


# =========================================
# STUDENT SIDEBAR NAVIGATION
# =========================================

if st.session_state.logged_in:

    theme_sidebar()

    st.sidebar.markdown("---")
    st.sidebar.caption("STUDENT PORTAL")

    student_pages = [
        "Dashboard",
        "My Profile",
        "My Attendance",
        "College Notices",
        "AI Chatbot"
    ]

    student_icons = {
        "Dashboard": "🏠",
        "My Profile": "👤",
        "My Attendance": "📊",
        "College Notices": "📢",
        "AI Chatbot": "🤖"
    }

    selected_student_page = st.sidebar.radio(
        "Student Navigation",
        student_pages,
        key="student_page",
        format_func=lambda x: f"{student_icons[x]}  {x}",
        label_visibility="collapsed"
    )

    st.sidebar.markdown("---")
    st.sidebar.write("👋 " + st.session_state.student_name)

    if st.sidebar.button("🚪 Logout", use_container_width=True):
        logout_user()

    if selected_student_page == "AI Chatbot":
        if st.sidebar.button(
            "🧹 Clear Chat",
            use_container_width=True
        ):
            st.session_state.messages = []
            st.rerun()


# =========================================
# STUDENT DASHBOARD
# =========================================

if selected_student_page == "Dashboard":

    show_hero(
        "Welcome to CampusMate AI 👋",
        "Your personal college assistant. Everything you need in one place."
    )

    student = get_student_profile(
        st.session_state.student_email
    )

    if student:
        attendance_records = get_student_attendance(student[0])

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

        st.markdown("### 📊 Your Academic Overview")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Overall Attendance", f"{percentage:.1f}%")

        with col2:
            st.metric("Attended Classes", attended_classes)

        with col3:
            st.metric("Total Classes", total_classes)

        if attendance_records:
            st.progress(min(int(percentage), 100))

            if percentage >= 75:
                st.success(
                    "Great! Your overall attendance is 75% or above."
                )
            else:
                st.warning(
                    "Your attendance is below 75%. "
                    "Try to attend more classes."
                )
        else:
            st.info("Your attendance information will appear here.")

        st.markdown("### 📢 Latest College Notices")

        dashboard_notices = get_all_notices()

        if dashboard_notices:
            for notice in dashboard_notices[:3]:
                with st.expander(
                    f"📢 {notice[1]} | {notice[2]}"
                ):
                    st.write(notice[3])
                    st.caption("Published: " + str(notice[4]))
        else:
            st.info("No college notices available yet.")
    else:
        st.warning("Student profile not found.")


# =========================================
# STUDENT PROFILE
# =========================================

elif selected_student_page == "My Profile":

    show_hero(
        "My Profile 👤",
        "View your registered student information."
    )

    student = get_student_profile(
        st.session_state.student_email
    )

    if student:
        col1, col2 = st.columns(2)

        with col1:
            st.metric("Student ID", student[0])
            st.markdown("### Full Name")
            st.write(student[1])

        with col2:
            st.markdown("### Email Address")
            st.write(student[2])
    else:
        st.warning("Student profile not found.")


# =========================================
# STUDENT ATTENDANCE
# =========================================

elif selected_student_page == "My Attendance":

    show_hero(
        "My Attendance Progress 📊",
        "Track your attendance and academic progress."
    )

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
                st.metric("Attended Classes", attended_classes)

            with col3:
                st.metric("Total Classes", total_classes)

            st.progress(min(int(percentage), 100))

            if percentage >= 75:
                st.success(
                    "Great! Your overall attendance is 75% or above."
                )
            else:
                st.warning(
                    "Your attendance is below 75%. "
                    "Try to attend more classes."
                )

            st.markdown("### 📈 Subject-wise Attendance Chart")

            show_attendance_chart(attendance_records)

            st.markdown("### 📚 Attendance Details")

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

elif selected_student_page == "College Notices":

    show_hero(
        "College Notice Board 📢",
        "Stay updated with college announcements and important information."
    )

    student_notices = get_all_notices()

    if student_notices:
        for notice in student_notices:
            with st.expander(
                f"📢 {notice[1]} | {notice[2]}"
            ):
                st.write(notice[3])
                st.caption("Published: " + str(notice[4]))
    else:
        st.info("No college notices available yet.")


# =========================================
# AI CHATBOT
# =========================================

elif selected_student_page == "AI Chatbot":

    show_hero(
        "AI Student Support Chatbot 🤖",
        "Ask questions about attendance, examinations, fees and college services."
    )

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

    st.markdown("### 💡 Suggested Questions")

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
                st.rerun()

    st.markdown("### 💬 Chat")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

            if message["role"] == "assistant":
                st.caption(message["details"])

    user_input = st.chat_input(
        "Ask anything about your college..."
    )

    if st.session_state.selected_question:
        user_input = st.session_state.selected_question
        st.session_state.selected_question = None

    if user_input:
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        question_vector = vectorizer.transform([user_input])

        category = model.predict(question_vector)[0]

        probabilities = model.predict_proba(question_vector)[0]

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
