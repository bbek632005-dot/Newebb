import streamlit as st
import json
import os
# تأكد من تثبيت مكتبة google-genai الحديثة
from google import genai

# إعداد واجهة الاستخدام
st.title("Master English via Mistakes (Streamlit Version)")

# 1. قراءة الأسئلة من ملف JSON بنفس التنسيق
try:
    with open("src/data/questions.json", "r", encoding="utf-8") as f:
        questions = json.load(f)
except FileNotFoundError:
    st.error("لم يتم العثور على ملف questions.json!")
    questions = []

# اختيار السؤال الحالي
if 'current_idx' not in st.session_state:
    st.session_state.current_idx = 0

if questions:
    q = questions[st.session_state.current_idx]
    
    st.subheader(f"السؤال: {q['question']}")
    
    # عرض الخيارات كأزرار راديو
    choice = st.radio("اختر الإجابة الصحيحة:", q["options"], index=None)
    
    if st.button("تحقق من الإجابة"):
        if choice == q["answer"]:
            st.success("إجابة صحيحة وممتازة! 🎉")
        else:
            st.error(f"خطأ رائع ومفيد! الإجابة الصحيحة هي: {q['answer']}")
            st.info(f"الفخ الشائع: {q['common_mistake']}")
            
            # 2. طلب شرح من ذكاء Gemini الاصطناعي باستخدام API Key
            api_key = os.environ.get("GEMINI_API_KEY")
            if api_key:
                try:
                    client = genai.Client(api_key=api_key)
                    prompt = f"Explain simply why '{choice}' is wrong and '{q['answer']}' is correct for: {q['question']}"
                    response = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=prompt,
                    )
                    st.write("💡 شرح الذكاء الاصطناعي:")
                    st.write(response.text)
                except Exception as e:
                    st.warning("لم نتمكن من جلب الشرح من الذكاء الاصطناعي حالياً.")

    # زر الانتقال للسؤال التالي
    if st.button("السؤال التالي ➡️"):
        st.session_state.current_idx = (st.session_state.current_idx + 1) % len(questions)
        st.rerun()