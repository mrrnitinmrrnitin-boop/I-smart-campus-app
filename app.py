import streamlit as st
import ai_chat
import exam
import online_course
import attendance
import notes
import principal_query
import lab_program
import personal_vault

st.set_page_config(page_title="Smart Campus App", page_icon="🎓", layout="wide")

# प्रत्येक रोलसाठी ठराविक पासवर्ड
ROLE_PASSWORDS = {
    "Student": "11111",
    "Teacher": "99999",
    "Principal": "33333"
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = ""
    st.session_state.username = ""
    st.session_state.roll_no = ""

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

# --- STEP 1: LOGIN PAGE ---
if not st.session_state.logged_in:
    st.title("🎓 Smart Campus Portal - Login")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        role = st.selectbox("तुम्ही कोण आहात? (Select Role)", ["Student", "Teacher", "Principal"])
        username = st.text_input("तुमचे नाव टाका (Username)")
        
        roll_no = ""
        if role == "Student":
            roll_no = st.text_input("तुमचा रोल नंबर टाका (Roll Number)", placeholder="उदा. 15")
            
        password = st.text_input("पासवर्ड टाका (Password)", type="password")
        
        if st.button("Login करा", use_container_width=True):
            if username.strip() == "" or password == "":
                st.error("कृपया नाव आणि पासवर्ड दोन्ही टाका!")
            elif role == "Student" and roll_no.strip() == "":
                st.error("कृपया तुमचा रोल नंबर टाका!")
            elif password != ROLE_PASSWORDS[role]:
                st.error(f"❌ {role} साठी चुकीचा पासवर्ड! कृपया योग्य पासवर्ड टाका.")
            else:
                st.session_state.logged_in = True
                st.session_state.role = role
                st.session_state.username = username.strip()
                st.session_state.roll_no = roll_no.strip()
                st.session_state.current_page = "Dashboard"
                
                personal_vault.record_login(username.strip(), role, roll_no.strip())
                st.rerun()

# --- STEP 2: MAIN APPLICATION ---
else:
    top_col1, top_col2 = st.columns([4, 1])
    with top_col1:
        st.title(f"👋 स्वागत आहे, {st.session_state.username}!")
        if st.session_state.role == "Student":
            st.caption(f"तुमचा रोल: **{st.session_state.role}** | रोल नंबर: **{st.session_state.roll_no}**")
        else:
            st.caption(f"तुमचा रोल: **{st.session_state.role}**")
    with top_col2:
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.vault_unlocked = False
            st.session_state.roll_no = ""
            st.session_state.current_page = "Dashboard"
            st.rerun()

    st.divider()

    # सर्व ८ विभागांचे पेज राउटिंग
    if st.session_state.current_page == "AI":
        ai_chat.show_ai_page()

    elif st.session_state.current_page == "Exam":
        exam.show_exam_page()

    elif st.session_state.current_page == "Course":
        online_course.show_course_page()

    elif st.session_state.current_page == "Attendance":
        attendance.show_attendance_page()

    elif st.session_state.current_page == "Notes":
        notes.show_notes_page()

    elif st.session_state.current_page == "Principal":
        principal_query.show_principal_page()

    elif st.session_state.current_page == "Lab":
        lab_program.show_lab_page()

    elif st.session_state.current_page == "Vault":
        personal_vault.show_vault_page()

    elif st.session_state.current_page == "Dashboard":
        # Row 1
        col1, col2, col3 = st.columns(3)
        with col1:
            with st.container(border=True):
                st.subheader("🤖 AI Assistant")
                st.write("अभ्यासातील शंका आणि प्रश्नांची उत्तरे.")
                if st.button("AI उघडा", key="btn_ai", use_container_width=True):
                    st.session_state.current_page = "AI"
                    st.rerun()

        with col2:
            with st.container(border=True):
                st.subheader("📝 Exam")
                st.write("ऑनलाइन टेस्ट आणि MCQ क्विझ.")
                if st.button("Exam उघडा", key="btn_exam", use_container_width=True):
                    st.session_state.current_page = "Exam"
                    st.rerun()

        with col3:
            with st.container(border=True):
                st.subheader("🎥 Online Course")
                st.write("व्हिडिओ लेक्चर्स आणि कोर्सेस.")
                if st.button("Course पहा", key="btn_course", use_container_width=True):
                    st.session_state.current_page = "Course"
                    st.rerun()

        # Row 2
        col4, col5, col6 = st.columns(3)
        with col4:
            with st.container(border=True):
                st.subheader("📅 Attendance")
                st.write("दैनंदिन हजेरी आणि रेकॉर्ड.")
                if st.button("Attendance पहा", key="btn_att", use_container_width=True):
                    st.session_state.current_page = "Attendance"
                    st.rerun()

        with col5:
            with st.container(border=True):
                st.subheader("📚 Teacher / Student Notes")
                st.write("PDF नोट्स अपलोड आणि डाउनलोड करा.")
                if st.button("Notes उघडा", key="btn_notes", use_container_width=True):
                    st.session_state.current_page = "Notes"
                    st.rerun()

        with col6:
            with st.container(border=True):
                st.subheader("🛡️ Only Principal la Question")
                st.write("थेट प्रिन्सिपलना प्रश्न किंवा तक्रार पाठवा.")
                if st.button("प्रश्न पाठवा", key="btn_prin", use_container_width=True):
                    st.session_state.current_page = "Principal"
                    st.rerun()

        # Row 3
        col7, col8, col9 = st.columns(3)
        with col7:
            with st.container(border=True):
                st.subheader("💻 Lab Course Program")
                st.write("C++ आणि Python प्रॅक्टिकल प्रोग्रॅम्स.")
                if st.button("C++ / Python Lab", key="btn_lab", use_container_width=True):
                    st.session_state.current_page = "Lab"
                    st.rerun()

        with col8:
            with st.container(border=True):
                st.subheader("🔒 Store All Data (Personal)")
                st.write("लॉगिन यादी आणि वैयक्तिक डेटा सुरक्षित ठेवा.")
                if st.button("Personal Vault", key="btn_data", use_container_width=True):
                    st.session_state.current_page = "Vault"
                    st.rerun()