import cv2
import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration
import av

class VideoHandler:
    """Handle real-time video streaming"""
    
    def __init__(self):
        self.rtc_configuration = RTCConfiguration(
            {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
        )
    
    def video_frame_callback(self, frame):
        """Process video frames"""
        img = frame.to_ndarray(format="bgr24")
        
        # Add overlay text
        cv2.putText(img, "Interview in Progress", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return av.VideoFrame.from_ndarray(img, format="bgr24")
    
    def start_video_stream(self, key="video"):
        """Start real-time video streaming"""
        return webrtc_streamer(
            key=key,
            mode=WebRtcMode.SENDRECV,
            rtc_configuration=self.rtc_configuration,
            video_frame_callback=self.video_frame_callback,
            media_stream_constraints={"video": True, "audio": True},
            async_processing=True,
        )
