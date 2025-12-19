# 🎤 AI Interview Pipeline with OLLAMA

A comprehensive AI-powered interview platform built with Streamlit and OLLAMA that conducts automated technical interviews with real-time video/audio capabilities.

## ✨ Features

### Phase 1: Resume Analysis
- Upload resume in PDF or DOCX format
- AI-powered parsing to extract skills and projects
- Automatic profile generation

### Phase 2: Introduction
- Personalized introduction questions
- Video/audio recording capabilities
- Real-time conversation interface

### Phase 3: Interview Questions
- **5 Technical Questions** - Based on your skills
- **3 Project Questions** - About your experience
- **2 HR Questions** - Behavioral and cultural fit
- **Real-time video feed** with WebRTC
- **Live audio recording** with transcription
- **AI speaks questions** using text-to-speech
- **Conversational interface** for natural interaction

### Phase 4: AI-Generated Report
- Overall rating out of 10
- Category-wise scores (Technical, Project, HR)
- Detailed strengths and improvement areas
- Complete conversation transcript
- Downloadable JSON report

## 🚀 Installation

### Prerequisites
1. **Python 3.8+**
2. **OLLAMA** - [Install OLLAMA](https://ollama.ai/download)
3. **Camera and microphone** for video/audio interview (optional, text fallback available)

### Setup Steps

1. **Clone or download the project**

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Install and start OLLAMA:**
```bash
# Install OLLAMA from https://ollama.ai/download

# Pull the model
ollama pull llama2

# Start OLLAMA (it should run on localhost:11434)
ollama serve
```

4. **Run the application:**
```bash
streamlit run app.py
```

5. **Open your browser** to `http://localhost:8501`

## 🎯 Usage

1. **Upload Resume**: Start by uploading your resume (PDF or DOCX)
2. **AI Analysis**: Wait for AI to analyze your skills and projects
3. **Introduction**: Provide your introduction (video/audio or text)
4. **Answer Questions**: Respond to 10 interview questions
   - Use video/audio recording OR
   - Type your answers in the text area
5. **Get Report**: Receive comprehensive AI-generated feedback

## 🔧 Configuration

### Change OLLAMA Model
Edit `utils/ollama_interface.py`:
```python
def __init__(self, base_url="http://localhost:11434", model="llama2"):
    # Change model to: mistral, codellama, etc.
    self.model = "mistral"
```

### Adjust Number of Questions
Edit counts in `utils/ollama_interface.py`:
- Technical: `generate_technical_questions(skills, count=5)`
- Project: `generate_project_questions(projects, count=3)`
- HR: `generate_hr_questions(count=2)`

### Enable/Disable Audio Features
Edit `app.py` to toggle features:
- Set `video_enabled = True` for real-time video
- Set `audio_enabled = True` for voice interaction
- Text fallback is always available

## 🎨 Features

- **Professional dark themed UI** with sober, clean design
- **Real-time video streaming** using WebRTC
- **Live audio recording** with speech recognition
- **AI text-to-speech** for conversational questions
- **AI-powered evaluation** using OLLAMA
- **Comprehensive reporting** with ratings
- **Download reports** in JSON format

## 🐛 Troubleshooting

### OLLAMA Connection Error
- Ensure OLLAMA is running: `ollama serve`
- Check if accessible at `http://localhost:11434`
- Verify model is pulled: `ollama pull llama2`

### Resume Upload Issues
- Supported formats: PDF, DOCX
- Check file is not corrupted
- Ensure file size is reasonable (<10MB)
- Resume parsing uses AI to extract skills/projects from actual content

### Video/Audio Not Working
- Grant camera and microphone permissions in browser
- Check if other apps are using camera/microphone
- Text input fallback is always available

### Session State Error
- If you see "st.session_state has no attribute" errors, restart the app
- Clear browser cache if issues persist

## 🔮 Future Enhancements

- Enhanced speech-to-text accuracy
- Multi-speaker diarization
- Video recording and playback
- Multi-language support
- Integration with HR systems
- Interview scheduling system

## 📄 License

MIT License - feel free to use and modify!
