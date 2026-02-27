import streamlit as st
import requests
import os

# 1. Set up the web page styling (Wide layout, new title)
st.set_page_config(page_title="TailorTalk AI", page_icon="✨", layout="wide")

# 2. Inject Custom CSS to make it look like Gemini
st.markdown("""
<style>
    /* Hide Streamlit default UI elements (header, footer, menu) */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Main background to dark mode */
    .stApp {
        background-color: #131314;
        color: #E3E3E3;
    }
    
    /* Title styling */
    h1 {
        color: #A8C7FA;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        text-align: center;
        padding-top: 1rem;
    }
    
    /* Subtitle styling */
    .subtitle {
        text-align: center; 
        color: #8AB4F8; 
        font-size: 1.2rem; 
        margin-bottom: 3rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("✨ TailorTalk AI")
st.markdown("<div class='subtitle'>Ask me anything about the Titanic dataset.</div>", unsafe_allow_html=True)

# Initialize an empty chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages with custom avatars
for message in st.session_state.messages:
    # Use a generic user icon or a sparkle icon for the AI
    avatar = "👤" if message["role"] == "user" else "✨"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])
        if "image" in message and message["image"]:
            st.image(message["image"])

# Create the text input box for the user
if prompt := st.chat_input("Ask about passenger ages, survival rates, or ticket fares..."):
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="✨"):
        with st.spinner("Analyzing data..."):
            try:
                response = requests.post(
                    f"{os.getenv('BACKEND_URL', 'http://localhost:8000')}/api/chat",
                    json={"query": prompt}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "I couldn't find an answer.")
                    has_chart = data.get("has_chart", False)
                    
                    st.markdown(answer)
                    
                    image_path = None
                    if has_chart and os.path.exists("static/chart.png"):
                        st.image("static/chart.png")
                        image_path = "static/chart.png"
                        
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "image": image_path
                    })
                else:
                    st.error(f"Backend error: {response.status_code}")
            except Exception as e:
                st.error("Failed to connect to backend server. Is FastAPI running?")
