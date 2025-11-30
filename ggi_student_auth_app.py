import streamlit as st
import json
import os
import hashlib
from datetime import datetime

# ------------------- CONFIG -------------------
APP_TITLE = "GGI ADVANCED STUDENT MANAGEMENT SYSTEM (AUTH)"
DATA_FILE = "students_auth.json"

ADMIN_USERNAME = "Shubh"
ADMIN_PASSWORD = "1234"
ADMIN_PASSWORD_HASH = hashlib.sha256(ADMIN_PASSWORD.encode()).hexdigest()

# ------------------- HELPER FUNCTIONS -------------------
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

# ------------------- UI THEME -------------------
st.set_page_config(page_title=APP_TITLE, layout="centered")

st.markdown("""
    <style>
        body { background-color: #2E2E2E; }
        .stButton>button { 
            background-color: #0084FF; 
            color: white; 
            border-radius: 8px;
            font-size: 16px;
            padding: 8px 20px;
        }
        .delete-button>button {
            background-color: #FF4B4B !important;
            color: white !important;
        }
        .green-button>button {
            background-color: #13C213 !important;
            color: white !important;
        }
        .blue-box {
            padding: 12px;
            background-color: #1E90FF;
            border-radius: 10px;
            color: white;
            font-size: 18px;
            text-align: center;
        }
    </style>
""", unsafe_allow_html=True)

# ------------------- APP HEADER -------------------
st.markdown(f"<div class='blue-box'>{APP_TITLE}</div>", unsafe_allow_html=True)
st.write("### Secure Login → Admin / Student Access")

students = load_data()

# ------------------- SESSION -------------------
if "role" not in st.session_state:
    st.session_state.role = None
if "user" not in st.session_state:
    st.session_state.user = None

# ------------------- LOGIN PANEL -------------------
if st.session_state.role is None:

    st.write("## Login Panel")
    choice = st.selectbox("Choose Login Type", ["Select", "Admin", "Student"])

    if choice == "Admin":
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Login as Admin"):
            if u == ADMIN_USERNAME and hash_password(p) == ADMIN_PASSWORD_HASH:
                st.session_state.role = "admin"
                st.success("Admin Login Successful!")
                st.experimental_rerun()
            else:
                st.error("Invalid Admin Credentials")

    elif choice == "Student":
        roll = st.text_input("Enter Roll Number")
        if st.button("Login as Student"):
            target = [s for s in students if s["roll"] == roll]
            if target:
                st.session_state.role = "student"
                st.session_state.user = roll
                st.success("Student Login Successful!")
                st.experimental_rerun()
            else:
                st.error("Roll Number Not Found")

# ------------------- ADMIN DASHBOARD -------------------
elif st.session_state.role == "admin":

    st.write("## 🛠 Admin Dashboard")

    page = st.selectbox("Choose Action", [
        "Add Student", "View All Students", "Edit Student", "Delete Student", "Search Student"
    ])

    # ADD STUDENT
    if page == "Add Student":
        st.write("### Add Student Record")
        name = st.text_input("Name")
        roll = st.text_input("Roll Number")
        course = st.text_input("Course")
        year = st.selectbox("Year", ["1st", "2nd", "3rd", "4th"])
        phone = st.text_input("Phone Number")
        email = st.text_input("Email")
        marks = st.number_input("Marks", min_value=0, max_value=100)

        if st.button("Save Student", key="add_student", help="Click to Save"):
            if name and roll:
                if any(s["roll"] == roll for s in students):
                    st.error("Roll Number Already Exists")
                else:
                    students.append({
                        "name": name,
                        "roll": roll,
                        "course": course,
                        "year": year,
                        "phone": phone,
                        "email": email,
                        "marks": int(marks),
                        "created": datetime.now().isoformat()
                    })
                    save_data(students)
                    st.success("Student Added Successfully!")
            else:
                st.error("Name and Roll Cannot be Empty")

    # VIEW ALL
    elif page == "View All Students":
        st.write("### All Student Records")
        st.table(students)

    # SEARCH STUDENT
    elif page == "Search Student":
        search_roll = st.text_input("Enter Roll Number to Search")
        if st.button("Search"):
            res = [s for s in students if s["roll"] == search_roll]
            if res:
                st.json(res[0])
            else:
                st.error("Not Found")

    # EDIT
    elif page == "Edit Student":
        edit_roll = st.text_input("Enter Roll Number to Edit")

        st.write("")
        if st.button("Load Data"):
            record = next((s for s in students if s["roll"] == edit_roll), None)
            if record:
                st.write("### Edit Student Details")
                record["name"] = st.text_input("Name", value=record["name"])
                record["course"] = st.text_input("Course", value=record["course"])
                record["year"] = st.selectbox("Year", ["1st", "2nd", "3rd", "4th"], index=["1st","2nd","3rd","4th"].index(record["year"]))
                record["phone"] = st.text_input("Phone", value=record["phone"])
                record["email"] = st.text_input("Email", value=record["email"])
                record["marks"] = st.number_input("Marks", min_value=0, max_value=100, value=record["marks"])
                
                if st.button("Save Changes", key="save_edit"):
                    for i,s in enumerate(students):
                        if s["roll"] == edit_roll:
                            students[i] = record
                            save_data(students)
                            st.success("Record Updated Successfully!")
                            break
            else:
                st.error("Record Not Found")

    # DELETE
    elif page == "Delete Student":
        del_roll = st.text_input("Enter Roll Number to Delete")
        if st.button("Delete", key="delete_button"):
            before = len(students)
            students = [s for s in students if s["roll"] != del_roll]
            if len(students) < before:
                save_data(students)
                st.success("Deleted Successfully!")
            else:
                st.error("Roll Number Not Found")

    st.markdown("---")
    if st.button("Logout"):
        st.session_state.role = None
        st.experimental_rerun()

# ------------------- STUDENT PANEL -------------------
elif st.session_state.role == "student":
    st.write("## 👨‍🎓 Student Dashboard")
    roll = st.session_state.user
    record = next((s for s in students if s["roll"] == roll), None)
    if record:
        st.json(record)
    else:
        st.error("Your Record Not Found")

    if st.button("Logout"):
        st.session_state.role = None
        st.experimental_rerun()