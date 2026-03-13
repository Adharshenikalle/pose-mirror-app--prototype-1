import cv2
import platform

class CameraManager:
    def __init__(self):
        self.cap = None
        self.is_running = False
        
    def start_camera(self):
        """Initialize camera with performance-optimized settings"""
        try:
            if platform.system() == "Windows":
                self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            else:
                self.cap = cv2.VideoCapture(0)
                
            if not self.cap.isOpened():
                return False
                
            # Performance settings for smooth operation
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            self.is_running = True
            return True
            
        except Exception:
            return False
    
    def read_frame(self):
        """Read and return a frame from camera"""
        if not self.is_running or self.cap is None:
            return None
            
        ret, frame = self.cap.read()
        if ret:
            # Flip horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            return frame
        return None
    
    def stop_camera(self):
        """Release camera resources"""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.is_running = False
    
    def __del__(self):
        self.stop_camera()
