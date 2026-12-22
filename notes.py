import streamlit as st
import json
import os
from datetime import datetime

NOTES_DB = "notes_data.json"
NOTES_FOLDER = "uploaded_notes"

if not os.path.exists(NOTES_FOLDER):
    os.makedirs(NOTES_FOLDER)

def load_notes():
    if os.path.exists(NOTES_DB):
        with open(NOTES_DB, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_notes(notes_list):
    with open(NOTES_DB, "w", encoding="utf-8") as f:
        json.dump(notes_list, f, ensure_ascii=False, indent=4)

def show_notes_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    st.header("📚 Teacher Notes Library")
    st.write("शिक्षकांनी अपलोड केलेल्या नोट्स येथे पहा आणि डाउनलोड करा.")

    # =========================================================
    # १. फक्त TEACHER आणि PRINCIPAL साठी नोट्स अपलोड करण्याचा पर्याय
    # =========================================================
    if st.session_state.role in ["Teacher", "Principal"]:
        with st.expander("➕ नवीन नोट्स अपलोड करा (फक्त शिक्षकांसाठी)", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                subject = st.text_input("विषयाचे नाव (Subject):", placeholder="उदा. Python, C++, English")
            with col2:
                note_title = st.text_input("नोट्सचे शीर्षक (Title):", placeholder="उदा. Unit 1 Complete Notes")
                
            uploaded_file = st.file_uploader(
                "नोट्सची फाइल निवडा (PDF, DOCX, TXT, JPG, PNG):",
                type=["pdf", "docx", "doc", "txt", "png", "jpg", "jpeg"]
            )

            if st.button("✅ Notes Upload करा", type="primary", use_container_width=True):
                if subject.strip() == "" or note_title.strip() == "":
                    st.error("कृपया विषयाचे नाव आणि नोट्सचे शीर्षक दोन्ही भरा!")
                elif uploaded_file is None:
                    st.error("कृपया अपलोड करण्यासाठी फाइल निवडा!")
                else:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    safe_filename = f"{timestamp}_{uploaded_file.name}"
                    file_path = os.path.join(NOTES_FOLDER, safe_filename)

                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    notes_list = load_notes()
                    notes_list.insert(0, {
                        "subject": subject.strip(),
                        "title": note_title.strip(),
                        "teacher": st.session_state.username,
                        "date": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
                        "file_name": uploaded_file.name,
                        "file_path": file_path
                    })
                    save_notes(notes_list)
                    st.success("🎉 तुमच्या नोट्स अपलोड झाल्या आहेत! आता सर्व विद्यार्थ्यांना त्या दिसतील.")
                    st.rerun()

        st.divider()

    # =========================================================
    # २. सर्व STUDENTS (आणि सर्वांसाठी) शिक्षकांच्या नोट्स पाहणे व डाउनलोड करणे
    # =========================================================
    notes_list = load_notes()

    if len(notes_list) == 0:
        st.info("सध्या शिक्षकांनी कोणतीही नोट्स फाइल अपलोड केलेली नाही.")
    else:
        search_query = st.text_input("🔍 विषय किंवा नोट्स शोधा:", placeholder="येथे विषयाचे नाव टाईप करा...")
        
        filtered_notes = [
            n for n in notes_list
            if search_query.lower() in n["subject"].lower() or search_query.lower() in n["title"].lower()
        ]

        st.subheader(f"📂 शिक्षकांनी दिलेल्या नोट्स ({len(filtered_notes)})")

        for idx, note in enumerate(filtered_notes):
            with st.container(border=True):
                c1, c2 = st.columns([4, 1.5])
                with c1:
                    st.subheader(f"📄 {note['title']} — [{note['subject']}]")
                    st.caption(f"👨‍🏫 शिक्षक: **{note.get('teacher', 'Teacher')}** | 📅 तारीख: {note['date']}")
                with c2:
                    st.write("")
                    if os.path.exists(note["file_path"]):
                        with open(note["file_path"], "rb") as file_bytes:
                            st.download_button(
                                label="⬇️ Download",
                                data=file_bytes,
                                file_name=note["file_name"],
                                key=f"dl_note_{idx}",
                                type="primary",
                                use_container_width=True
                            )
                    else:
                        st.error("फाइल सापडली नाही")