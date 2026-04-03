import streamlit as st
import requests
import json

#  Backend API URL
API_URL = "http://127.0.0.1:8000/design"

#  Page Config
st.set_page_config(page_title="AI System Designer", layout="wide")

#  Custom CSS Styling
st.markdown("""
    <style>
    .main {
        background-color: #0E1117;
    }
    .stTextArea textarea {
        background-color: #1E1E1E;
        color: white;
    }
    .card {
        padding: 15px;
        border-radius: 12px;
        background-color: #1c1c1c;
        box-shadow: 0px 0px 10px rgba(0,0,0,0.5);
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

#  Title
st.title(" AI System Design Generator")
st.caption("Generate scalable system architectures instantly")


#  SESSION STATE

if "result" not in st.session_state:
    st.session_state.result = None

if "history" not in st.session_state:
    st.session_state.history = []

#  USER INPUT
user_input = st.text_area(
    "💡 Enter your system idea:",
    placeholder="e.g. Design a hotel management system"
)

# GENERATE BUTTON

if st.button("⚡ Generate Design"):

    if not user_input.strip():
        st.warning("⚠️ Please enter something")
    else:
        with st.spinner("⚡ Generating design..."):

            try:
                response = requests.post(
                    API_URL,
                    json={"text": user_input}   
                )

                if response.status_code == 200:
                    result = response.json()

                    st.session_state.result = result

                    st.session_state.history.append({
                        "user": user_input,
                        "response": result
                    })

                else:
                    st.error(f"❌ API Error: {response.text}")

            except Exception as e:
                st.error(f" Backend not running: {e}")

#  DISPLAY RESULT

if st.session_state.result:

    data = st.session_state.result.get("data", {})

    st.success("✅ Design Generated Successfully")

    #  Tabs Layout
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📌 Requirements",
        "🏗 Architecture",
        "💻 Tech Stack",
        "🗄 Database & APIs",
        "📈 Scaling"
    ])

    # 📌 REQUIREMENTS

    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### ✅ Functional")
            for item in data.get("requirements", {}).get("functional", []):
                st.success(item)

        with col2:
            st.markdown("### ⚙️ Non-Functional")
            for item in data.get("requirements", {}).get("non_functional", []):
                st.info(item)

    # 🏗 ARCHITECTURE

    with tab2:
        arch = data.get("architecture", {})

        st.markdown(f"###  Type: `{arch.get('type', 'N/A')}`")

        st.markdown("### 🔧 Services")
        for service in arch.get("services", []):
            st.markdown(f"- 🟢 {service}")

    # 💻 TECH STACK

    with tab3:
        tech = data.get("tech_stack", {})

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### 🖥 Backend")
            for b in tech.get("backend", []):
                st.markdown(f"- 🔹 {b}")

        with col2:
            st.markdown("### 🌐 Frontend")
            for f in tech.get("frontend", []):
                st.markdown(f"- 🔸 {f}")

        with col3:
            st.markdown("### 🛠 Tools")
            for t in tech.get("tools", []):
                st.markdown(f"- ⚙️ {t}")

    # 🗄 DATABASE + APIs

    with tab4:
        db = data.get("database", {})

        st.markdown(f"### 🗄 Database Type: `{db.get('type', 'N/A')}`")

        st.markdown("###  Tables")
        for table in db.get("tables", []):
            st.markdown(f"-  {table}")

        st.markdown("### 🔗 APIs")
        for api in data.get("apis", []):
            st.code(api)

    #  SCALING

    with tab5:
        for s in data.get("scaling", []):
            st.markdown(f"-  {s}")

    #  DOWNLOAD

    st.download_button(
        label="📥 Download JSON",
        data=json.dumps(st.session_state.result, indent=2),
        file_name="system_design.json",
        mime="application/json"
    )

    # 🔍 RAW JSON
    with st.expander("🔍 View Raw JSON"):
        st.json(st.session_state.result)

#  HISTORY
st.subheader(" Memory (Previous Requests)")

if st.session_state.history:
    for i, chat in enumerate(st.session_state.history):
        with st.expander(f"📝 Request {i+1}: {chat['user']}"):
            st.json(chat["response"])
else:
    st.info("No history yet")