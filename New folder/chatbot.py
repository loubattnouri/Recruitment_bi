import streamlit as st
import re
import random

st.set_page_config(page_title="سیستم جامع منابع انسانی", page_icon="🤖")
st.title("🤖 دستیار هوشمند منابع انسانی (HR DSS)")

# دیتابیس مشاغل
JOB_REQUIREMENTS = {
    "data analyst": {"skills": ["sql", "python", "excel", "powerbi"], "min_exp": 2},
    "senior python developer": {"skills": ["python", "django", "sql", "api", "docker"], "min_exp": 4},
    "hr generalist": {"skills": ["recruitment", "communication", "excel", "payroll"], "min_exp": 2}
}

# لینک داشبورد شما (بعداً لینک واقعی خودت رو جایگزین کن)
LOOKER_STUDIO_LINK = "https://lookerstudio.google.com/"

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "به سیستم هوشمند منابع انسانی خوش آمدید.\n\nلطفاً نقش خود را انتخاب کنید:\n۱. کارجو (ثبت رزومه)\n۲. کارشناس منابع انسانی (جستجوی استعداد)\n۳. مدیر ارشد (گزارش‌گیری)"}
    ]
if "step" not in st.session_state:
    st.session_state.step = 0
if "user_data" not in st.session_state:
    st.session_state.user_data = {}
if "user_role" not in st.session_state:
    st.session_state.user_role = ""

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("پیام خود را اینجا بنویسید..."):
    # بررسی "کامل بودن" داده (خالی نبودن ورودی)
    if not prompt.strip():
        st.warning("⚠️ لطفاً یک مقدار معتبر وارد کنید و کادر را خالی نگذارید.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # --- مرحله صفر: تعیین نقش ---
    if st.session_state.step == 0:
        if prompt in ["1", "۱"]:
            st.session_state.user_role = "Applicant"
            reply = f"شما به عنوان **کارجو** وارد شدید. مشاغل فعال ما:\n{', '.join(JOB_REQUIREMENTS.keys())}\n\nبرای کدام موقعیت قصد ارسال رزومه دارید؟"
            st.session_state.step = 1
        elif prompt in ["2", "۲"]:
            st.session_state.user_role = "HR"
            reply = "شما به عنوان **کارشناس HR** وارد شدید. لطفاً مهارتی که به دنبال آن هستید را وارد کنید (مثلاً Python)."
            st.session_state.step = 10
        elif prompt in ["3", "۳"]:
            st.session_state.user_role = "Manager"
            reply = "شما به عنوان **مدیر ارشد** وارد شدید. آیا مایل به دریافت خلاصه وضعیت سیستم هستید؟ (بله/خیر)"
            st.session_state.step = 20
        else:
            reply = "⚠️ لطفاً فقط عدد ۱، ۲ یا ۳ را وارد کنید."

    # ==========================================
    # سناریوهای کارجو (Applicant)
    # ==========================================
    elif st.session_state.user_role == "Applicant":
        if st.session_state.step == 1:
            job_input = prompt.strip().lower()
            # اعتبارسنجی تطابق موجودیت (Entity Match)
            if job_input in JOB_REQUIREMENTS:
                st.session_state.user_data["job_title"] = job_input
                reply = f"موقعیت **{job_input.title()}** انتخاب شد. لطفاً نام کامل خود را وارد کنید."
                st.session_state.step = 2
            else:
                reply = "⚠️ این موقعیت شغلی در سیستم تعریف نشده است. لطفاً از لیست مشاغل فعال انتخاب کنید."

        elif st.session_state.step == 2:
            st.session_state.user_data["name"] = prompt.strip()
            reply = "حالا لطفاً آدرس ایمیل خود را وارد کنید."
            st.session_state.step = 3

        elif st.session_state.step == 3:
            # اعتبارسنجی فرمت ایمیل
            email_regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
            if re.match(email_regex, prompt.strip()):
                st.session_state.user_data["email"] = prompt.strip()
                reply = "ایمیل تایید شد ✔️. **چند سال** سابقه کار مرتبط دارید؟ (فقط عدد)"
                st.session_state.step = 4
            else:
                reply = "⚠️ فرمت ایمیل نامعتبر است. لطفاً اصلاح کنید."

        elif st.session_state.step == 4:
            # اعتبارسنجی بازه عددی و داده مشکوک
            if prompt.strip().isdigit():
                exp = int(prompt.strip())
                if 0 <= exp <= 40:
                    st.session_state.user_data["experience"] = exp
                    reply = "سابقه تایید شد. لطفاً مهارت‌های اصلی خود را با کاما جدا کرده و بنویسید (مثلاً: Python, SQL)."
                    st.session_state.step = 5
                else:
                    reply = "🚨 **داده مشکوک:** سابقه کار وارد شده منطقی به نظر نمی‌رسد (باید بین ۰ تا ۴۰ سال باشد)."
            else:
                reply = "⚠️ سابقه کار باید فقط شامل **عدد** باشد."

        elif st.session_state.step == 5:
            user_skills = [s.strip().lower() for s in prompt.split(",")]
            job_selected = st.session_state.user_data["job_title"]
            req_skills = JOB_REQUIREMENTS[job_selected]["skills"]
            req_exp = JOB_REQUIREMENTS[job_selected]["min_exp"]
            
            # موتور تحلیل و امتیازدهی
            matched_skills = [s for s in user_skills if s in req_skills]
            skill_score = (len(matched_skills) / len(req_skills)) * 70 if req_skills else 0
            user_exp = st.session_state.user_data["experience"]
            exp_score = min((user_exp / req_exp) * 30, 30) if req_exp > 0 else 30
            match_score = round(skill_score + exp_score)
            
            tracking_code = f"HR-{random.randint(1000, 9999)}"
            
            reply = (f"**درخواست ثبت شد.** ✔️\n\n"
                     f"📊 **تحلیل هوشمند تطابق:** امتیاز شما **{match_score}٪** محاسبه شد.\n"
                     f"📋 **شماره پیگیری:** `{tracking_code}`\n\n"
                     f"این کد را برای پیگیری‌های بعدی یادداشت کنید.")
            st.session_state.step = 99

    # ==========================================
    # سناریوهای کارشناس و مدیر
    # ==========================================
    elif st.session_state.user_role == "HR":
        if st.session_state.step == 10:
            mock_count = random.randint(2, 15)
            reply = (f"🔍 **نتیجه جستجو:** تعداد {mock_count} رزومه دارای مهارت `{prompt}` یافت شد.\n\n"
                     f"[🔗 ورود به داشبورد تخصصی Looker Studio برای بررسی جزئیات]({LOOKER_STUDIO_LINK})")

    elif st.session_state.user_role == "Manager":
        if st.session_state.step == 20:
            reply = ("📊 **گزارش کلان سیستم:**\n"
                     "- کل رزومه‌های دریافتی: ۱۲۴ عدد\n"
                     "- موقعیت با بیشترین تقاضا: Data Analyst\n"
                     "- میانگین تطابق سیستمیک: ۶۵٪\n\n"
                     f"[🔗 مشاهده گزارش کامل در Looker Studio]({LOOKER_STUDIO_LINK})")
            st.session_state.step = 99

    if "reply" in locals():
        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)