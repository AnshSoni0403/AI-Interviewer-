import speech_recognition as sr
from gtts import gTTS
import pygame
import tempfile
import os
import time

class AudioHandler:
    """Handle real-time audio recording and text-to-speech"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        pygame.mixer.init()
        self.is_speaking = False
    
    def transcribe_audio(self, audio_data):
        """Transcribe audio to text using speech recognition"""
        try:
            # Convert audio to text
            text = self.recognizer.recognize_google(audio_data)
            return text
        except sr.UnknownValueError:
            return "[Could not understand audio]"
        except sr.RequestError as e:
            return f"[Recognition error: {e}]"
    
    def speak_text(self, text):
        """Convert text to speech and play it"""
        try:
            self.is_speaking = True
            # Create temporary file for audio
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
                temp_file = fp.name
            
            # Generate speech
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(temp_file)
            
            # Play audio
            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()
            
            # Wait for audio to finish
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            
            # Cleanup
            pygame.mixer.music.unload()
            os.unlink(temp_file)
            self.is_speaking = False
            
            return True
        except Exception as e:
            print(f"Speech error: {e}")
            self.is_speaking = False
            return False
    
    def record_audio(self, duration=5):
        """Record audio from microphone for specified duration"""
        try:
            with sr.Microphone() as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
                return audio
        except Exception as e:
            print(f"Recording error: {e}")
            return None
