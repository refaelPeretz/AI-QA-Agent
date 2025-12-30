import streamlit as st
from groq import Groq
import pandas as pd
import io

# Page and UI Configuration
st.set_page_config(page_title="Refael Peretz | AI-QA Agent", page_icon="🤖", layout="centered")

# Global RTL and UI Styling
st.markdown("""
    <style>
    /* Force Global RTL alignment for the entire application */
    .stApp, .main, [data-testid="stChatMessage"] { 
        direction: rtl; 
        text-align: right; 
    }
    
    /* Global Typography Alignment */
    h1, h2, h3, h4, p, span, label, .stMarkdown { 
        text-align: right !important; 
        direction: rtl !important; 
    }

    /* Input Fields RTL Fix */
    .stTextArea textarea, .stTextInput input { 
        direction: rtl !important; 
        text-align: right !important; 
    }

    /* Action Button Layout */
    div.stButton > button { 
        width: 100%; 
        border-radius: 5px; 
    }
    </style>
    """, unsafe_allow_html=True)

# Application Headers
st.title("🤖 AI-QA Agent")
st.subheader("ניתוח דרישות והפקת מסמכי STD מבוססי למידה")

# Persistent Chat State
if "messages" not in st.session_state:
    st.session_state.messages = []

# API Client Initialization
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

def generate_response(user_input):
    """Handles inference and message history management"""
    st.session_state.messages.append({"role": "user", "content": user_input})
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "אתה מומחה QA בכיר. ענה תמיד בעברית וספק טבלאות STD מפורטות."},
                *st.session_state.messages
            ],
            temperature=0.6,
        )
        response = completion.choices[0].message.content
        st.session_state.messages.append({"role": "assistant", "content": response})
        return response
    except Exception as e:
        return f"Error: {str(e)}"

# --- Data Ingestion Layer ---
if not st.session_state.messages:
    prd_input = st.text_area(
        "הזן דרישות מוצר (PRD) להתחלת הניתוח:", 
        height=150,
        placeholder="למשל: דף התחברות עם אימייל וסיסמה, כולל כפתור שחזור סיסמה ובדיקת תקינות..."
    )
    if st.button("התחל ניתוח והפקת בדיקות"):
        if prd_input:
            with st.spinner("Processing..."):
                generate_response(f"צור טבלת STD עבור הדרישות הבאות: {prd_input}")
        else:
            st.warning("נא להזין דרישות מוצר.")

# --- Results and Export Layer ---
if st.session_state.messages:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Table Export Processing
    last_response = st.session_state.messages[-1]["content"]
    if "|" in last_response:
        lines = [l.strip() for l in last_response.split('\n') if '|' in l]
        if len(lines) > 2:
            cols = [c.strip() for c in lines[0].split('|') if c.strip()]
            rows = [[cell.strip() for cell in l.split('|') if cell.strip()] for l in lines[2:]]
            df = pd.DataFrame([r for r in rows if len(r) == len(cols)], columns=cols)
            
            output_buffer = io.BytesIO()
            with pd.ExcelWriter(output_buffer, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='QA_Scenarios')
            
            st.download_button(
                label="📥 הורד טבלה נוכחית ל-Excel",
                data=output_buffer.getvalue(),
                file_name="QA_Analysis_Report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

    # Iterative Analysis Input
    st.markdown("---")
    follow_up = st.text_input("יש לך שאלות נוספות? (למשל: 'הוסף מקרי קצה', 'פרט על פיצ'ר X'):")
    if st.button("שלח שאילתת המשך"):
        if follow_up:
            with st.spinner("Processing..."):
                generate_response(follow_up)
                st.rerun()

# Professional Footer Branding
st.markdown("---")
st.caption("Developed by Refael Peretz | Advanced AI QA Engineering")