import streamlit as st
import mysql.connector
import pandas as pd
import plotly.express as px

# -------------------- DATABASE CONNECTION --------------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="yash",
        password="Yash@123",
        database="student_db"
    )

# -------------------- LOGIN SYSTEM --------------------
def login():
    st.title("🔐 Student Management System")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.success("✅ Logged in successfully!")
            st.rerun()
        else:
            st.error("❌ Invalid username or password")

# -------------------- MAIN APP --------------------
def main():
    st.sidebar.title("📘 Menu")
    menu = st.sidebar.radio(
        "Navigate",
        ["Add Student", "View Students", "Update / Delete", "Analytics Dashboard", "Logout"]
    )

    # ---------------- ADD STUDENT ----------------
    if menu == "Add Student":
        st.header("➕ Add New Student")
        roll = st.text_input("Roll Number")
        name = st.text_input("Name")
        student_class = st.text_input("Class")
        email = st.text_input("Email")
        phone = st.text_input("Phone")
        address = st.text_area("Address")

        if st.button("Save Student"):
            conn = get_connection()
            cursor = conn.cursor()
            query = """
                INSERT INTO students (roll, name, class, email, phone, address)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (roll, name, student_class, email, phone, address))
            conn.commit()
            conn.close()
            st.success(f"✅ Student '{name}' added successfully!")

    # ---------------- VIEW STUDENTS ----------------
    elif menu == "View Students":
        st.header("📋 All Student Records")
        conn = get_connection()
        df = pd.read_sql("SELECT * FROM students", conn)
        conn.close()

        st.dataframe(df, use_container_width=True)

    # ---------------- UPDATE / DELETE ----------------
    elif menu == "Update / Delete":
        st.header("✏️ Update or Delete Student Record")

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()
        conn.close()

        if rows:
            df = pd.DataFrame(rows)
            selected_roll = st.selectbox("Select Roll Number to Edit/Delete", df["roll"].tolist())
            selected_student = df[df["roll"] == selected_roll].iloc[0]

            name = st.text_input("Name", selected_student["name"])
            student_class = st.text_input("Class", selected_student["class"])
            email = st.text_input("Email", selected_student["email"])
            phone = st.text_input("Phone", selected_student["phone"])
            address = st.text_area("Address", selected_student["address"])

            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 Update Record"):
                    conn = get_connection()
                    cursor = conn.cursor()
                    query = """
                        UPDATE students
                        SET name=%s, class=%s, email=%s, phone=%s, address=%s
                        WHERE roll=%s
                    """
                    cursor.execute(query, (name, student_class, email, phone, address, selected_roll))
                    conn.commit()
                    conn.close()
                    st.success(f"✅ Record for Roll {selected_roll} updated successfully!")
                    st.rerun()

            with col2:
                if st.button("🗑️ Delete Record"):
                    confirm = st.radio("Are you sure?", ["No", "Yes"], horizontal=True)
                    if confirm == "Yes":
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("DELETE FROM students WHERE roll=%s", (selected_roll,))
                        conn.commit()
                        conn.close()
                        st.warning(f"🗑️ Record for Roll {selected_roll} deleted successfully!")
                        st.rerun()

        else:
            st.info("No student records available to update or delete.")

    # ---------------- ANALYTICS DASHBOARD ----------------
    elif menu == "Analytics Dashboard":
        st.header("📊 Business Analytics Dashboard")
        conn = get_connection()
        df = pd.read_sql("SELECT * FROM students", conn)
        conn.close()

        if not df.empty:
            st.subheader("🎓 Students per Class")
            class_chart = df["class"].value_counts().reset_index()
            class_chart.columns = ["Class", "Count"]
            fig1 = px.bar(class_chart, x="Class", y="Count", title="Number of Students per Class")
            st.plotly_chart(fig1, use_container_width=True)

            st.subheader("📧 Email Domain Distribution")
            df["domain"] = df["email"].apply(lambda x: x.split("@")[-1] if "@" in x else "unknown")
            domain_chart = df["domain"].value_counts().reset_index()
            domain_chart.columns = ["Email Domain", "Count"]
            fig2 = px.pie(domain_chart, names="Email Domain", values="Count", title="Email Domain Breakdown")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No data available for analytics.")

    # ---------------- LOGOUT ----------------
    elif menu == "Logout":
        st.session_state.logged_in = False
        st.success("✅ Logged out successfully!")
        st.rerun()

# -------------------- MAIN EXECUTION --------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    login()
else:
    main()
