import streamlit as st
import requests

st.set_page_config(page_title="هوشا", page_icon="🤖", layout="centered")

# ⚠️ کد API خودت رو جایگزین کن (بین دوتا دابل کوت)
AVALAI_API_KEY = "aa-NCUVlwgYM4TzHI0QNKCt5QItHlwp1svJM0NeNWsOUZWaJPcm" 
API_URL = "https://api.avalai.ir/v1/chat/completions"
MODEL_NAME = "gemini-3.8-flash" 

st.title("🤖 هوشا - دستیار هوشمند")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "تو یک دستیار هوشمند، خوش‌برخورد و فارسی زبان به نام هوشا هستی. پاسخ‌هایت باید دقیق و کامل باشد."}
    ]

for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

if prompt := st.chat_input("پیام خود را بنویسید..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("هوشا در حال فکر کردن است..."):
            try:
                headers = {"Authorization": f"Bearer {AVALAI_API_KEY}", "Content-Type": "application/json"}
                data = {"model": MODEL_NAME, "messages": st.session_state.messages}
                response = requests.post(API_URL, headers=headers, json=data)
                
                if response.status_code == 200:
                    bot_reply = response.json()["choices"][0]["message"]["content"]
                    st.markdown(bot_reply)
                    st.session_state.messages.append({"role": "assistant", "content": bot_reply})
                else:
                    st.error("خطا در ارتباط با سرور. کلید API را چک کنید.")
            except Exception as e:
                st.error("ارتباط برقرار نشد! اینترنت خود را چک کنید.")