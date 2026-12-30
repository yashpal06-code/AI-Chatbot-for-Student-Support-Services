import sqlite3
import hashlib
import secrets
import hmac

DB_NAME = "campusmate.db"


# =====================================
# DATABASE INITIALIZATION
# =====================================

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            total_classes INTEGER NOT NULL DEFAULT 0,
            attended_classes INTEGER NOT NULL DEFAULT 0,
            UNIQUE(student_id, subject),
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# =====================================
# STUDENT REGISTRATION
# =====================================

def register_user(name, email, password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    conn = sqlite3.connect(DB_NAME)

    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO students
            (name, email, password_hash, salt)
            VALUES (?, ?, ?, ?)
        """, (name.strip(), email.strip().lower(), password_hash, salt))

        conn.commit()
        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "This email is already registered."

    finally:
        conn.close()


# =====================================
# STUDENT LOGIN
# =====================================

def login_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, password_hash, salt
        FROM students
        WHERE email = ?
    """, (email.strip().lower(),))

    user = cursor.fetchone()
    conn.close()

    if user is None:
        return False, None

    name, stored_hash, salt = user

    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    if hmac.compare_digest(entered_hash, stored_hash):
        return True, name

    return False, None


# =====================================
# GET ALL STUDENTS
# =====================================

def get_all_students():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email
        FROM students
        ORDER BY id DESC
    """)

    students = cursor.fetchall()
    conn.close()
    return students


# =====================================
# GET STUDENT PROFILE
# =====================================

def get_student_profile(email):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email
        FROM students
        WHERE email = ?
    """, (email.strip().lower(),))

    student = cursor.fetchone()
    conn.close()
    return student


# =====================================
# ADD / UPDATE ATTENDANCE
# =====================================

def add_attendance(student_id, subject, total_classes, attended_classes):
    if total_classes < 1:
        return False, "Total classes must be at least 1."

    if attended_classes < 0:
        return False, "Attended classes cannot be negative."

    if attended_classes > total_classes:
        return False, "Attended classes cannot exceed total classes."

    conn = sqlite3.connect(DB_NAME)

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO attendance
            (student_id, subject, total_classes, attended_classes)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(student_id, subject)
            DO UPDATE SET
                total_classes = excluded.total_classes,
                attended_classes = excluded.attended_classes
        """, (
            student_id,
            subject.strip(),
            int(total_classes),
            int(attended_classes)
        ))

        conn.commit()
        return True, "Attendance saved successfully!"

    except sqlite3.Error as error:
        return False, str(error)

    finally:
        conn.close()


# =====================================
# GET STUDENT ATTENDANCE
# =====================================

def get_student_attendance(student_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT subject, total_classes, attended_classes
        FROM attendance
        WHERE student_id = ?
        ORDER BY subject
    """, (student_id,))

    records = cursor.fetchall()
    conn.close()
    return records


# =====================================
# ADMIN ATTENDANCE ANALYTICS
# =====================================

def get_attendance_analytics():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(total_classes), 0),
            COALESCE(SUM(attended_classes), 0)
        FROM attendance
    """)

    result = cursor.fetchone()
    conn.close()

    return result


def get_subject_analytics():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            subject,
            SUM(total_classes),
            SUM(attended_classes)
        FROM attendance
        GROUP BY subject
        ORDER BY subject
    """)

    records = cursor.fetchall()
    conn.close()
    return records


# =====================================
# ADD COLLEGE NOTICE
# =====================================

def add_notice(title, category, content):
    conn = sqlite3.connect(DB_NAME)

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO notices (title, category, content)
            VALUES (?, ?, ?)
        """, (
            title.strip(),
            category.strip(),
            content.strip()
        ))

        conn.commit()
        return True, "Notice published successfully!"

    except sqlite3.Error as error:
        return False, str(error)

    finally:
        conn.close()


# =====================================
# GET ALL COLLEGE NOTICES
# =====================================

def get_all_notices():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, category, content, created_at
        FROM notices
        ORDER BY id DESC
    """)

    notices = cursor.fetchall()
    conn.close()
    return notices


# =====================================
# UPDATE NOTICE
# =====================================

def update_notice(notice_id, title, category, content):
    conn = sqlite3.connect(DB_NAME)

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE notices
            SET title = ?, category = ?, content = ?
            WHERE id = ?
        """, (
            title.strip(),
            category.strip(),
            content.strip(),
            notice_id
        ))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Notice not found."

        return True, "Notice updated successfully!"

    except sqlite3.Error as error:
        return False, str(error)

    finally:
        conn.close()


# =====================================
# DELETE NOTICE
# =====================================

def delete_notice(notice_id):
    conn = sqlite3.connect(DB_NAME)

    try:
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM notices WHERE id = ?",
            (notice_id,)
        )

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Notice not found."

        return True, "Notice deleted successfully!"

    except sqlite3.Error as error:
        return False, str(error)

    finally:
        conn.close()


# =====================================
# ADMIN DASHBOARD STATISTICS
# =====================================

def get_admin_statistics():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM notices")
    total_notices = cursor.fetchone()[0]

    cursor.execute("""
        SELECT
            COALESCE(SUM(total_classes), 0),
            COALESCE(SUM(attended_classes), 0)
        FROM attendance
    """)

    total_classes, attended_classes = cursor.fetchone()

    overall_percentage = (
        attended_classes / total_classes * 100
        if total_classes > 0 else 0
    )

    conn.close()

    return {
        "students": total_students,
        "notices": total_notices,
        "total_classes": total_classes,
        "attended_classes": attended_classes,
        "attendance_percentage": overall_percentage
    }