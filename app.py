import streamlit as st
import PyPDF2
import google.generativeai as genai
import time
import random
import os
from dotenv import load_dotenv
import pdf
import tempfile
import io
# Page configuration
st.set_page_config(
    page_title="Zouq-ul-ilm - AI Notes Generator",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for beautiful styling
st.markdown("""
<style>
    /* Main background gradient */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Content container */
    .main-container {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
    }
    
    /* Headers */
    h1 {
        color: #667eea;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        font-weight: 700;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        text-align: center;
        color: #6c757d;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* File uploader */
    .uploadedFile {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        border-left: 4px solid #667eea;
    }
    
    /* Topic items */
    .topic-item {
        background: white;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        border-left: 3px solid #667eea;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        transition: all 0.2s ease;
    }
    
    .topic-item:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        transform: translateX(5px);
    }
    
    /* Success message */
    .success-box {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-weight: 600;
        margin: 1rem 0;
    }
    
    /* Progress bar custom styling */
    .stProgress > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Info boxes */
    .info-box {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        border-radius: 10px;
        padding: 1rem;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'topics' not in st.session_state:
    st.session_state.topics = []
if 'notes_generated' not in st.session_state:
    st.session_state.notes_generated = False
if 'uploaded_file_path' not in st.session_state:
    st.session_state.uploaded_file_path = None

# Load environment variables
load_dotenv()

# Configure Gemini API
num = random.randint(1, 10)
api_key = os.getenv(f"{num}")
if api_key:
    genai.configure(api_key=api_key)

# Header
st.markdown("<h1>📚 Zouq-ul-ilm</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>AI-Powered Notes Generator for Students</p>", unsafe_allow_html=True)

# Main container
with st.container():
    st.markdown("<div class='main-container'>", unsafe_allow_html=True)
    
    # Step 1: File Upload
    st.markdown("### 📄 Step 1: Upload Course Outline")
    st.markdown("<div class='info-box'>Upload your course outline (PDF format) to extract topics automatically.</div>", unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Drag and drop your file here",
        type=['pdf'],
        help="Upload a PDF file containing your course outline"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            st.session_state.uploaded_file_path = tmp_file.name
        
        st.success(f"✅ File uploaded: {uploaded_file.name}")
        
        # Step 2: Extract Topics
        st.markdown("---")
        st.markdown("### 🔍 Step 2: Extract Topics")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🚀 Extract Topics", use_container_width=True):
                with st.spinner("🔄 Analyzing course outline and extracting topics..."):
                    try:
                        # Extract topics using the backend function
                        extracted_text = ""
                        with open(st.session_state.uploaded_file_path, 'rb') as file:
                            reader = PyPDF2.PdfReader(file)
                            for i in range(len(reader.pages)):
                                page = reader.pages[i]
                                text1 = page.extract_text()
                                
                                # Call send_content function
                                generation_config = {
                                    "temperature": 0.8,
                                    "top_k": 60,
                                    "top_p": 0.9,
                                    "max_output_tokens": 300,
                                    "response_mime_type": "text/plain",
                                }
                                model = genai.GenerativeModel(
                                    model_name="gemini-2.0-flash",
                                    generation_config=generation_config,
                                )
                                chat_session = model.start_chat()
                                response = chat_session.send_message(f"""Analyze the outline and write done topics are included:
                                {text1}
                                i just need topics not anything else follow it strictly. don't write the heading of "topics included" also ignore to write any information attendance and 
                                presentation and don't write the name of books. just write topics not anything else in briefly. they should be short and simple**""")
                                
                                extracted_text += response.text + "\n\n"
                                time.sleep(2)
                        
                        # Parse topics
                        topics_list = [line.strip() for line in extracted_text.split("\n") if line.strip()]
                        st.session_state.topics = list(topics_list)
                        
                        st.success(f"✅ Extracted {len(st.session_state.topics)} topics successfully!")
                    except Exception as e:
                        st.error(f"❌ Error extracting topics: {str(e)}")
    
    # Step 3: Display and Edit Topics
    if st.session_state.topics:
        st.markdown("---")
        st.markdown("### ✏️ Step 3: Review & Edit Topics")
        st.markdown("<div class='info-box'>Review the extracted topics below. You can add new topics or remove unwanted ones.</div>", unsafe_allow_html=True)
        
        # Add new topic
        col1, col2 = st.columns([3, 1])
        with col1:
            new_topic = st.text_input("Add a new topic", placeholder="Enter topic name...")
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("➕ Add Topic"):
                if new_topic and new_topic.strip():
                    st.session_state.topics.append(new_topic.strip())
                    st.rerun()
        
        # Display topics with delete option
        st.markdown("#### 📋 Current Topics")
        for idx, topic in enumerate(st.session_state.topics):
            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown(f"<div class='topic-item'>{idx + 1}. {topic}</div>", unsafe_allow_html=True)
            with col2:
                if st.button("🗑️", key=f"delete_{idx}"):
                    st.session_state.topics.pop(idx)
                    st.rerun()
        
        # Step 4: Generate Notes
        st.markdown("---")
        st.markdown("### 🤖 Step 4: Generate Comprehensive Notes")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("✨ Generate Notes", use_container_width=True):
                st.session_state.notes_generated = False
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    ext_text = ""
                    models = ["gemini-2.5-flash", 'gemini-2.0-flash-lite', 'gemini-2.5-flash-lite', 
                             'gemini-2.0-flash', 'gemini-2.0-flash-exp']
                    
                    total_topics = len(st.session_state.topics)
                    mod = 0
                    
                    for p, topic in enumerate(st.session_state.topics):
                        status_text.text(f"📝 Generating notes for topic {p + 1} of {total_topics}: {topic[:50]}...")
                        progress_bar.progress((p + 1) / total_topics)
                        
                        if mod == 4:
                            mod = 1
                        if p % 5 == 0:
                            mod = mod + 1
                        
                        # Generate notes
                        generation_config = {
                            "temperature": 0.8,
                            "top_k": 60,
                            "top_p": 0.9,
                            "max_output_tokens": 1000,
                            "response_mime_type": "text/plain",
                        }
                        model = genai.GenerativeModel(
                            model_name=models[mod],
                            generation_config=generation_config,
                        )
                        chat_session = model.start_chat()
                        response = chat_session.send_message(f"""Make detailed yet easy-to-understand notes on {topic}. 
                        Cover all key points from a university syllabus in simple, clear language. 
                        Ensure the notes are brief, complete, and informative for students' exam preparation—no important detail should be missed.""")
                        
                        if response.text:
                            ext_text += response.text + "\n\n"
                        
                        time.sleep(3)
                    
                    # Generate PDF
                    status_text.text("📄 Creating PDF document...")
                    pdf.pdf1(ext_text)
                    
                    st.session_state.notes_generated = True
                    progress_bar.progress(1.0)
                    status_text.empty()
                    
                    st.markdown("<div class='success-box'>✅ Notes generated successfully!</div>", unsafe_allow_html=True)
                    st.balloons()
                    
                except Exception as e:
                    st.error(f"❌ Error generating notes: {str(e)}")
        
        # Step 5: Download Notes
        if st.session_state.notes_generated:
            st.markdown("---")
            st.markdown("### 📥 Step 5: Download Your Notes")
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                try:
                    with open("notes.pdf", "rb") as f:
                        pdf_bytes = f.read()

                    pdf_buf = io.BytesIO(pdf_bytes)

                    st.title("My notes")
                    st.download_button(
                        label="📄 Download Notes (PDF)",
                        data=pdf_buf,                       # BytesIO is fine
                        file_name="my_course_notes.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                except FileNotFoundError:
                    st.warning("⚠️ Notes file not found. Please generate notes first.")
    
    st.markdown("</div>", unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("<p style='text-align: center; color: white; padding: 1rem;'>Made with ❤️ by Zouq-ul-ilm Team | Powered by Google Gemini AI</p>", unsafe_allow_html=True)