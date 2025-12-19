import streamlit as st
import time
from datetime import datetime
import json
from utils.resume_parser import ResumeParser
from utils.ollama_interface import OllamaInterface
from utils.interview_manager import InterviewManager
from utils.report_generator import ReportGenerator
from utils.audio_handler import AudioHandler
from utils.video_handler import VideoHandler
import threading

# Page configuration
st.set_page_config(
    page_title="AI Interview Pipeline",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for dark theme
st.markdown("""
<style>
    .stApp {
        background-color: #0a0e1a;
        color: #e4e6eb;
    }
    
    /* Professional, sober styling */
    .main-header {
        font-size: 2.5rem;
        font-weight: 600;
        text-align: center;
        color: #ffffff;
        margin-bottom: 2.5rem;
        padding: 1.5rem;
        letter-spacing: 0.5px;
    }
    
    .phase-card {
        background: #12171f;
        border-radius: 8px;
        padding: 2rem;
        margin: 1rem 0;
        border: 1px solid #2a2f3a;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
    }
    
    .phase-header {
        font-size: 1.5rem;
        color: #ffffff;
        margin-bottom: 1.5rem;
        font-weight: 600;
        padding-bottom: 0.75rem;
        border-bottom: 2px solid #3a4556;
    }
    
    .skill-tag {
        display: inline-block;
        background: #1e2936;
        color: #94a3b8;
        padding: 0.4rem 0.9rem;
        border-radius: 6px;
        margin: 0.25rem;
        font-size: 0.85rem;
        border: 1px solid #2a3544;
        font-weight: 500;
    }
    
    .question-box {
        background: #1a1f2e;
        border-left: 3px solid #4a5568;
        padding: 1.25rem;
        margin: 1rem 0;
        border-radius: 4px;
        font-size: 1rem;
        line-height: 1.6;
    }
    
    .status-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 6px;
        font-weight: 500;
        margin: 0.5rem 0;
        font-size: 0.9rem;
    }
    
    .status-active {
        background: #1e3a2e;
        color: #6ee7b7;
        border: 1px solid #34d399;
    }
    
    .status-pending {
        background: #2a2a3a;
        color: #9ca3af;
        border: 1px solid #4b5563;
    }
    
    .status-complete {
        background: #1e2d3a;
        color: #7dd3fc;
        border: 1px solid #38bdf8;
    }
    
    .report-section {
        background: #12171f;
        border-radius: 6px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid #2a2f3a;
    }
    
    .rating-circle {
        width: 140px;
        height: 140px;
        border-radius: 50%;
        background: #1e2936;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 3rem;
        font-weight: 600;
        margin: 1.5rem auto;
        border: 3px solid #4a5568;
        color: #ffffff;
    }
    
    .stButton>button {
        background: #2a3544;
        color: #ffffff;
        border: 1px solid #3a4556;
        padding: 0.65rem 1.75rem;
        font-size: 1rem;
        border-radius: 6px;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    
    .stButton>button:hover {
        background: #3a4556;
        border-color: #4a5568;
    }
    
    .video-container {
        border: 2px solid #2a2f3a;
        border-radius: 8px;
        padding: 1rem;
        background: #0f1419;
    }
    
    /* Clean, professional text styling */
    h1, h2, h3 {
        color: #ffffff;
        font-weight: 600;
    }
    
    .stProgress > div > div {
        background-color: #4a5568;
    }
    
    .stTextInput input, .stTextArea textarea {
        background-color: #1a1f2e;
        border: 1px solid #2a3544;
        color: #e4e6eb;
    }
    
    .stFileUploader {
        background-color: #12171f;
        border: 1px dashed #3a4556;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'phase' not in st.session_state:
    st.session_state.phase = 0
    st.session_state.resume_data = None
    st.session_state.interview_manager = InterviewManager()
    st.session_state.conversation_history = []
    st.session_state.current_question_index = 0
    st.session_state.answers = {}
    st.session_state.recording = False
    st.session_state.interview_questions = None
    st.session_state.audio_transcript = ""
    st.session_state.ai_speaking = False
    st.session_state.intro_question = None

def initialize_components():
    """Initialize OLLAMA and other components"""
    if 'ollama' not in st.session_state:
        st.session_state.ollama = OllamaInterface()
    if 'resume_parser' not in st.session_state:
        st.session_state.resume_parser = ResumeParser()
    if 'report_generator' not in st.session_state:
        st.session_state.report_generator = ReportGenerator()
    if 'audio_handler' not in st.session_state:
        st.session_state.audio_handler = AudioHandler()
    if 'video_handler' not in st.session_state:
        st.session_state.video_handler = VideoHandler()

def render_header():
    """Render main header"""
    st.markdown('<h1 class="main-header">AI Interview Pipeline</h1>', unsafe_allow_html=True)

def render_phase_indicator():
    """Render phase progress indicator"""
    phases = ["📄 Resume Upload", "👋 Introduction", "💼 Interview", "📊 Report"]
    cols = st.columns(4)
    
    for idx, (col, phase_name) in enumerate(zip(cols, phases)):
        with col:
            if idx < st.session_state.phase:
                st.markdown(f'<div class="status-badge status-complete">{phase_name}</div>', unsafe_allow_html=True)
            elif idx == st.session_state.phase:
                st.markdown(f'<div class="status-badge status-active">{phase_name}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="status-badge status-pending">{phase_name}</div>', unsafe_allow_html=True)

def phase_0_resume_upload():
    """Phase 0: Resume Upload and Parsing"""
    st.markdown('<div class="phase-card">', unsafe_allow_html=True)
    st.markdown('<div class="phase-header">Phase 1: Upload Resume</div>', unsafe_allow_html=True)
    
    st.write("Upload your resume in PDF or DOCX format. The AI will analyze your skills and projects.")
    
    uploaded_file = st.file_uploader("Choose your resume", type=['pdf', 'docx'], key="resume_upload")
    
    if uploaded_file is not None:
        with st.spinner("Analyzing resume..."):
            # Parse resume
            resume_text = st.session_state.resume_parser.extract_text(uploaded_file)
            
            with st.expander("View extracted text"):
                st.text(resume_text[:500] + "..." if len(resume_text) > 500 else resume_text)
            
            # Use OLLAMA to extract skills and projects
            resume_analysis = st.session_state.ollama.analyze_resume(resume_text)
            st.session_state.resume_data = resume_analysis
            
            # Display parsed information
            st.success("Resume analyzed successfully")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### Skills Identified")
                skills = resume_analysis.get('skills', [])
                if skills:
                    for skill in skills:
                        st.markdown(f'<span class="skill-tag">{skill}</span>', unsafe_allow_html=True)
                else:
                    st.info("No skills detected. Please check resume format.")
            
            with col2:
                st.markdown("### Projects Found")
                projects = resume_analysis.get('projects', [])
                if projects:
                    for idx, project in enumerate(projects, 1):
                        st.markdown(f"{idx}. {project}")
                else:
                    st.info("No projects detected. Please check resume format.")
            
            if st.button("Continue to Introduction", key="to_intro"):
                st.session_state.phase = 1
                st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def phase_1_introduction():
    """Phase 1: Introduction"""
    st.markdown('<div class="phase-card">', unsafe_allow_html=True)
    st.markdown('<div class="phase-header">Phase 2: Introduction</div>', unsafe_allow_html=True)
    
    st.write("Welcome to the interview. Let's start with a brief introduction.")
    
    # Display candidate info
    if st.session_state.resume_data:
        st.markdown("### Your Profile Summary")
        skills = st.session_state.resume_data.get('skills', [])
        projects = st.session_state.resume_data.get('projects', [])
        st.write(f"**Skills**: {', '.join(skills[:5]) if skills else 'Not detected'}")
        st.write(f"**Projects**: {len(projects)} identified")
    
    if st.session_state.intro_question is None:
        with st.spinner("Generating introduction question..."):
            st.session_state.intro_question = st.session_state.ollama.generate_introduction(st.session_state.resume_data)
    
    intro_question = st.session_state.intro_question
    st.markdown(f'<div class="question-box">{intro_question}</div>', unsafe_allow_html=True)
    
    st.markdown("### Video Interview Interface")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Start real-time video stream
        webrtc_ctx = st.session_state.video_handler.start_video_stream(key="intro_video")
    
    with col2:
        st.markdown("### Controls")
        
        if st.button("🔊 Hear Question (AI)", key="speak_intro", use_container_width=True):
            with st.spinner("AI speaking..."):
                st.session_state.audio_handler.speak_text(intro_question)
        
        st.markdown("---")
        
        if not st.session_state.recording:
            if st.button("🎙️ Start Recording", key="start_intro_rec", use_container_width=True, type="primary"):
                st.session_state.recording = True
                st.session_state.audio_transcript = ""
                st.rerun()
        else:
            st.markdown("🔴 **Recording in progress...**")
            if st.button("⏹️ Stop Recording", key="stop_intro_rec", use_container_width=True, type="secondary"):
                st.session_state.recording = False
                st.session_state.answers['introduction'] = st.session_state.audio_transcript or "Recorded response"
                st.success("✓ Recording saved")
                time.sleep(1)
                st.rerun()
    
    if st.session_state.recording:
        st.markdown("### Live Transcript")
        transcript_placeholder = st.empty()
        if not st.session_state.audio_transcript:
            st.session_state.audio_transcript = "Listening for your response..."
        transcript_placeholder.info(st.session_state.audio_transcript)
    
    # Response textarea for manual input (fallback)
    st.markdown("### Type Your Introduction (Alternative)")
    intro_response = st.text_area("Your introduction:", height=150, key="intro_text", 
                                   placeholder="Tell us about yourself, your background, and what interests you...")
    
    if st.button("Continue to Interview Questions", key="to_questions", type="primary"):
        if intro_response or st.session_state.answers.get('introduction'):
            if intro_response:
                st.session_state.answers['introduction'] = intro_response
            
            with st.spinner("Generating personalized interview questions based on your resume..."):
                st.session_state.interview_questions = st.session_state.interview_manager.generate_questions(
                    st.session_state.resume_data,
                    st.session_state.ollama
                )
            
            st.session_state.phase = 2
            st.rerun()
        else:
            st.warning("⚠️ Please provide an introduction before continuing (either record or type)")
    
    st.markdown('</div>', unsafe_allow_html=True)

def phase_2_interview():
    """Phase 2: Technical, Project, and HR Questions"""
    st.markdown('<div class="phase-card">', unsafe_allow_html=True)
    st.markdown('<div class="phase-header">Phase 3: Interview Questions</div>', unsafe_allow_html=True)
    
    if st.session_state.interview_questions is None:
        st.error("⚠️ Interview questions not generated. Generating now...")
        with st.spinner("Generating questions..."):
            st.session_state.interview_questions = st.session_state.interview_manager.generate_questions(
                st.session_state.resume_data,
                st.session_state.ollama
            )
        st.rerun()
        return
    
    questions = st.session_state.interview_questions
    current_idx = st.session_state.current_question_index
    
    # Progress indicator
    total_questions = len(questions['technical']) + len(questions['project']) + len(questions['hr'])
    progress = (current_idx) / total_questions
    st.progress(progress)
    st.write(f"Question {current_idx + 1} of {total_questions}")
    
    # Determine current question
    all_questions = []
    all_questions.extend([('Technical', q) for q in questions['technical']])
    all_questions.extend([('Project', q) for q in questions['project']])
    all_questions.extend([('HR', q) for q in questions['hr']])
    
    if current_idx < len(all_questions):
        q_type, question = all_questions[current_idx]
        
        st.markdown(f"### {q_type} Question {current_idx + 1}")
        st.markdown(f'<div class="question-box"><strong>Question:</strong> {question}</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Real-time video stream
            webrtc_ctx = st.session_state.video_handler.start_video_stream(key=f"interview_video_{current_idx}")
        
        with col2:
            st.markdown("### Controls")
            
            if st.button("🔊 AI Speak Question", key=f"speak_q_{current_idx}", use_container_width=True):
                with st.spinner("AI speaking..."):
                    st.session_state.audio_handler.speak_text(question)
            
            st.markdown("---")
            
            if not st.session_state.recording:
                if st.button("🎙️ Start Answer", key=f"start_q_{current_idx}", use_container_width=True, type="primary"):
                    st.session_state.recording = True
                    st.session_state.audio_transcript = ""
                    st.rerun()
            else:
                st.markdown("🔴 **Recording**")
                if st.button("⏹️ Stop & Submit", key=f"stop_q_{current_idx}", use_container_width=True, type="secondary"):
                    st.session_state.recording = False
                    answer_key = f"q_{current_idx}"
                    answer_text = st.session_state.audio_transcript or 'Recorded audio response'
                    
                    st.session_state.answers[answer_key] = {
                        'question': question,
                        'type': q_type,
                        'answer': answer_text,
                        'timestamp': datetime.now().isoformat()
                    }
                    st.session_state.current_question_index += 1
                    
                    st.session_state.conversation_history.append({
                        'role': 'interviewer',
                        'content': question,
                        'type': q_type
                    })
                    st.session_state.conversation_history.append({
                        'role': 'candidate',
                        'content': answer_text
                    })
                    
                    st.success("✓ Answer submitted")
                    time.sleep(1)
                    st.rerun()
        
        if st.session_state.recording:
            st.markdown("### Live Transcript")
            if not st.session_state.audio_transcript:
                st.session_state.audio_transcript = "Listening for your response..."
            st.info(st.session_state.audio_transcript)
        
        # Text fallback
        st.markdown("### Type Your Answer (Alternative)")
        answer_text = st.text_area(f"Your answer:", height=150, key=f"answer_{current_idx}",
                                    placeholder="Type your answer here...")
        
        if st.button("Submit Answer", key=f"submit_{current_idx}", type="primary"):
            if answer_text:
                answer_key = f"q_{current_idx}"
                st.session_state.answers[answer_key] = {
                    'question': question,
                    'type': q_type,
                    'answer': answer_text,
                    'timestamp': datetime.now().isoformat()
                }
                
                st.session_state.conversation_history.append({
                    'role': 'interviewer',
                    'content': question,
                    'type': q_type
                })
                st.session_state.conversation_history.append({
                    'role': 'candidate',
                    'content': answer_text
                })
                
                st.session_state.current_question_index += 1
                st.success("✓ Answer submitted")
                time.sleep(1)
                st.rerun()
            else:
                st.warning("⚠️ Please provide an answer first")
    
    else:
        st.success("✅ All questions completed!")
        if st.button("Generate Interview Report", key="to_report", type="primary"):
            st.session_state.phase = 3
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def phase_3_report():
    """Phase 3: Generate Report"""
    st.markdown('<div class="phase-card">', unsafe_allow_html=True)
    st.markdown('<div class="phase-header">Phase 4: Interview Report</div>', unsafe_allow_html=True)
    
    with st.spinner("Analyzing interview performance..."):
        report = st.session_state.report_generator.generate_report(
            st.session_state.resume_data,
            st.session_state.answers,
            st.session_state.conversation_history,
            st.session_state.ollama
        )
        
        # Display rating
        rating = report['overall_rating']
        st.markdown(f'<div class="rating-circle">{rating}/10</div>', unsafe_allow_html=True)
        st.markdown(f"<h3 style='text-align: center;'>Overall Rating: {rating}/10</h3>", unsafe_allow_html=True)
        
        # Report sections
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="report-section">', unsafe_allow_html=True)
            st.markdown("### Strengths")
            for strength in report['strengths']:
                st.markdown(f"• {strength}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="report-section">', unsafe_allow_html=True)
            st.markdown("### Technical Assessment")
            st.write(f"**Score**: {report['technical_score']}/10")
            st.write(report['technical_feedback'])
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="report-section">', unsafe_allow_html=True)
            st.markdown("### Areas for Improvement")
            for area in report['improvements']:
                st.markdown(f"• {area}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="report-section">', unsafe_allow_html=True)
            st.markdown("### Project Discussion")
            st.write(f"**Score**: {report['project_score']}/10")
            st.write(report['project_feedback'])
            st.markdown('</div>', unsafe_allow_html=True)
        
        # HR Assessment
        st.markdown('<div class="report-section">', unsafe_allow_html=True)
        st.markdown("### HR Assessment")
        st.write(f"**Score**: {report['hr_score']}/10")
        st.write(report['hr_feedback'])
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Detailed conversation log
        with st.expander("Full Conversation Transcript"):
            for entry in st.session_state.conversation_history:
                if entry['role'] == 'interviewer':
                    st.markdown(f"**Interviewer ({entry.get('type', 'General')}):** {entry['content']}")
                else:
                    st.markdown(f"**Candidate:** {entry['content']}")
                st.markdown("---")
        
        # Download report
        report_json = json.dumps(report, indent=2)
        st.download_button(
            label="Download Report (JSON)",
            data=report_json,
            file_name=f"interview_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
        
        # Restart option
        if st.button("Start New Interview", key="restart"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def main():
    """Main application flow"""
    initialize_components()
    render_header()
    render_phase_indicator()
    
    # Phase routing
    if st.session_state.phase == 0:
        phase_0_resume_upload()
    elif st.session_state.phase == 1:
        phase_1_introduction()
    elif st.session_state.phase == 2:
        phase_2_interview()
    elif st.session_state.phase == 3:
        phase_3_report()

if __name__ == "__main__":
    main()
