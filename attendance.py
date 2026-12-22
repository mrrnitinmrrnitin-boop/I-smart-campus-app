import streamlit as st
import json
import os
from datetime import date, datetime

ATT_FILE = "attendance_data.json"

def load_attendance():
    if os.path.exists(ATT_FILE):
        with open(ATT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_attendance(data):
    with open(ATT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def format_date_indian(iso_date_str):
    # YYYY-MM-DD चे रूपांतर DD-MM-YYYY मध्ये करते
    try:
        dt = datetime.strptime(iso_date_str, "%Y-%m-%d")
        return dt.strftime("%d-%m-%Y")
    except Exception:
        return iso_date_str

def show_attendance_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    st.header("📅 Daily Attendance Portal")
    att_data = load_attendance()

    # =========================================================
    # १. फक्त TEACHER आणि PRINCIPAL साठी रोजची हजेरी टाकण्याचा विभाग
    # =========================================================
    if st.session_state.role in ["Teacher", "Principal"]:
        st.subheader("👨‍🏫 रोजची हजेरी लावा (Date-wise Attendance)")
        
        col_d, col_s, col_e = st.columns(3)
        with col_d:
            selected_date = str(st.date_input("आजची / कोणतीही तारीख निवडा:", value=date.today()))
        with col_s:
            start_roll = st.number_input("सुरुवातीचा रोल नंबर:", min_value=1, max_value=1000, value=1)
        with col_e:
            end_roll = st.number_input("शेवटचा रोल नंबर:", min_value=1, max_value=1000, value=10)

        if start_roll > end_roll:
            st.error("सुरुवातीचा नंबर शेवटच्या नंबरपेक्षा लहान असावा!")
        else:
            st.divider()
            st.write(f"**तारीख {format_date_indian(selected_date)} साठी हजेरी निवडा:**")

            existing_day = att_data.get(selected_date, {}).get("records", {})
            current_records = {}

            for roll in range(int(start_roll), int(end_roll) + 1):
                roll_str = str(roll)
                default_idx = 1 if existing_day.get(roll_str) == "Absent" else 0

                c1, c2, c3 = st.columns([1.5, 2.5, 2])
                with c1:
                    st.write(f"**Roll No: {roll}**")
                with c2:
                    status = st.radio(
                        f"Status_{roll}",
                        ["Present", "Absent"],
                        index=default_idx,
                        horizontal=True,
                        label_visibility="collapsed",
                        key=f"att_{selected_date}_{roll}"
                    )
                    current_records[roll_str] = status
                with c3:
                    if status == "Present":
                        st.markdown(
                            "<span style='background-color:#28a745; color:white; padding:4px 14px; border-radius:6px; font-weight:bold;'>🟢 Present</span>",
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            "<span style='background-color:#dc3545; color:white; padding:4px 14px; border-radius:6px; font-weight:bold;'>🔴 Absent</span>",
                            unsafe_allow_html=True
                        )

            st.write("")
            if st.button("💾 या तारखेची Attendance Save करा", type="primary", use_container_width=True):
                att_data[selected_date] = {
                    "teacher": st.session_state.username,
                    "records": current_records
                }
                save_attendance(att_data)
                st.success(f"✅ तारीख {format_date_indian(selected_date)} ची हजेरी सेव्ह झाली! ही तारीख विद्यार्थ्यांच्या यादीत जोडली गेली आहे.")

    # =========================================================
    # २. फक्त STUDENT साठी: रोजची हजेरी तारखेनुसार एकाच ओळीत Add होत जाईल
    # =========================================================
    elif st.session_state.role == "Student":
        my_roll = st.session_state.get("roll_no", "").strip()
        st.subheader(f"🎓 तुमची रोजची हजेरी (Roll No: {my_roll})")

        if not att_data:
            st.info("अद्याप शिक्षकांनी कोणत्याही तारखेची हजेरी टाकलेली नाही.")
        else:
            # सर्व तारखा जुन्या ते नवीन अशा क्रमाने लावणे (जेणेकरून रोज नवीन तारीख पुढे जोडली जाईल)
            sorted_dates = sorted(list(att_data.keys()))
            
            my_history = []
            present_count = 0
            for d in sorted_dates:
                recs = att_data[d].get("records", {})
                if my_roll in recs:
                    stat = recs[my_roll]
                    my_history.append((d, stat))
                    if stat == "Present":
                        present_count += 1

            if len(my_history) == 0:
                st.warning(f"रोल नंबर **{my_roll}** ची हजेरी अद्याप कोणत्याही तारखेला नोंदवलेली नाही.")
            else:
                total_days = len(my_history)
                percentage = (present_count / total_days) * 100

                m1, m2, m3 = st.columns(3)
                m1.metric("एकूण नोंदवलेले दिवस", f"{total_days}")
                m2.metric("हजर दिवस (Present)", f"{present_count}")
                m3.metric("हजेरी टक्केवारी (%)", f"{percentage:.1f}%")

                st.divider()
                st.write("**तारीखनिहाय हजेरी (रोज नवीन तारीख पुढे जोडली जाईल):**")

                # फक्त तारीख आणि Present/Absent असलेले कार्ड्स एकाच आडव्या ओळीत
                cards_html = "<div style='display:flex; flex-direction:row; gap:12px; overflow-x:auto; padding:12px 4px;'>"
                
                for d_str, status in my_history:
                    clean_date = format_date_indian(d_str)
                    if status == "Present":
                        bg_color = "#28a745"
                        label = "🟢 Present"
                    else:
                        bg_color = "#dc3545"
                        label = "🔴 Absent"

                    cards_html += f"""
                    <div style='min-width:130px; background-color:{bg_color}; color:white; padding:14px 10px; border-radius:10px; text-align:center; box-shadow:0 2px 6px rgba(0,0,0,0.15); flex-shrink:0;'>
                        <div style='font-size:15px; font-weight:bold; margin-bottom:8px;'>📅 {clean_date}</div>
                        <div style='font-size:14px; font-weight:bold; background:rgba(0,0,0,0.22); padding:5px 8px; border-radius:6px;'>{label}</div>
                    </div>
                    """
                cards_html += "</div>"

                st.markdown(cards_html, unsafe_allow_html=True)