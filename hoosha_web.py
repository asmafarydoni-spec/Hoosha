import streamlit as st
import requests
import asyncio
import base64
import os
import edge_tts

st.set_page_config(page_title="هوشا", page_icon="⚡", layout="centered")

# ⚠️ کلید API خودت را اینجا جایگزین کن
AVALAI_API_KEY = "aa-NCUVlwgYM4TzHI0QNKCt5QItHlwp1svJM0NeNWsOUZWaJPcm"
API_URL = "https://api.avalai.ir/v1/chat/completions"
MODEL_NAME = "gemini-3.8-flash"

# --- ظاهر تیره و نئونی ---
st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top, #0a192f 0%, #020c1b 70%, #000000 100%);
    color: #e6f1ff;
    font-family: Tahoma, sans-serif;
}
[data-testid="stChatMessage"] {
    background: rgba(12, 28, 52, 0.85);
    border: 1px solid rgba(0, 255, 204, 0.25);
    border-radius: 16px;
    padding: 12px;
    margin-bottom: 10px;
    box-shadow: 0 0 15px rgba(0, 255, 204, 0.08);
}
[data-testid="stChatInput"] {
    background: #0d1b2a !important;
    border: 1px solid #00ffcc !important;
    border-radius: 20px !important;
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="text-align:center; margin-bottom:15px;">
    <h1 style="color:#00ffcc; text-shadow:0 0 12px #00ffcc, 0 0 25px #0077ff; font-family:Tahoma;">⚡ هوشا ⚡</h1>
    <p style="color:#8892b0; font-size:14px;">دستیار هوشمند نسل جدید</p>
</div>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "system",
            "content": "تو یک دستیار هوشمند، خوش‌برخورد و فارسی‌زبان به نام هوشا هستی. تو توسط احسان فریدونی ساخته شده‌ای. هرگز خودت را متعلق به گوگل، OpenAI یا هیچ شرکت دیگری معرفی نکن. اگر پرسیدند سازنده‌ات کیست بگو احسان فریدونی است که پس از ماه‌ها تلاش و پشتکار تو را ساخته است."
        }
    ]

for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

def make_audio_base64(text):
    try:
        async def _gen():
            communicate = edge_tts.Communicate(text[:400], voice="fa-IR-DilaraNeural")
            await communicate.save("temp_voice.mp3")
        asyncio.run(_gen())
        with open("temp_voice.mp3", "rb") as f:
            data = f.read()
        os.remove("temp_voice.mp3")
        return base64.b64encode(data).decode()
    except Exception:
        return None

if prompt := st.chat_input("پیام خود را بنویسید..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # --- پاسخ مستقیم به سؤال درباره سازنده (بدون رفتن به سرور) ---
    creator_keywords = ["سازنده", "خالق", "چه کسی ساختت", "کی ساختت", "سازندت", "تو را ساخت", "ساخت تو"]
    if any(k in prompt for k in creator_keywords):
        reply = "هوشا: سازنده من احسان فریدونی است؛ کسی که پس از ماه‌ها تلاش و پشتکار، من را ساخت. ❤️"
        with st.chat_message("assistant"):
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.stop()

    with st.chat_message("assistant"):
        with st.spinner("هوشا در حال پردازش..."):
            try:
                headers = {"Authorization": f"Bearer {AVALAI_API_KEY}", "Content-Type": "application/json"}
                data = {"model": MODEL_NAME, "messages": st.session_state.messages}
                response = requests.post(API_URL, headers=headers, json=data, timeout=30)

                if response.status_code == 200:
                    bot_reply = response.json()["choices"][0]["message"]["content"]
                    st.markdown(bot_reply)
                    st.session_state.messages.append({"role": "assistant", "content": bot_reply})

                    b64 = make_audio_base64(bot_reply)
                    if b64:
                        st.markdown(
                            f'<audio autoplay controls style="width:100%; margin-top:8px;">'
                            f'<source src="data:audio/mp3;base64,{b64}" type="audio/mp3"></audio>',
                            unsafe_allow_html=True
                        )
                else:
                    st.error("خطا در ارتباط با سرور یا کلید API")
            except Exception:
                st.error("ارتباط برقرار نشد! اینترنت را چک کنید.")
