import mediapipe as mp

def is_web_shoot_gesture(hand_landmarks):
    """Detect Spiderman web-shoot hand pose"""
    if hand_landmarks is None:
        return False
        
    lm = hand_landmarks.landmark
    try:
        index_up = lm[8].y < lm[6].y
        middle_dn = lm[12].y > lm[10].y
        ring_dn = lm[16].y > lm[14].y
        pinky_up = lm[20].y < lm[18].y
        
        return index_up and middle_dn and ring_dn and pinky_up
    except:
        return False

def is_hand_raised(pose_landmarks):
    """Detect if either wrist is above the corresponding shoulder"""
    if pose_landmarks is None:
        return False
        
    lm = pose_landmarks.landmark
    try:
        left_raised = lm[15].y < lm[11].y   # left wrist above left shoulder
        right_raised = lm[16].y < lm[12].y  # right wrist above right shoulder
        return left_raised or right_raised
    except:
        return False

class LandmarkSmoother:
    """Apply exponential smoothing to reduce landmark jitter"""
    def __init__(self, alpha=0.7):
        self.alpha = alpha
        self.prev_landmarks = {}
    
    def smooth_landmarks(self, landmarks, landmark_type="pose"):
        """Apply exponential smoothing to landmarks"""
        if landmarks is None:
            return None
            
        key = f"{landmark_type}_landmarks"
        smoothed_landmarks = landmarks
        
        if key in self.prev_landmarks:
            prev = self.prev_landmarks[key]
            for i, landmark in enumerate(landmarks.landmark):
                if i < len(prev.landmark):
                    # Smooth x coordinate
                    landmark.x = self.alpha * landmark.x + (1 - self.alpha) * prev.landmark[i].x
                    # Smooth y coordinate
                    landmark.y = self.alpha * landmark.y + (1 - self.alpha) * prev.landmark[i].y
                    # Smooth z coordinate
                    landmark.z = self.alpha * landmark.z + (1 - self.alpha) * prev.landmark[i].z
        
        # Store current landmarks for next frame
        self.prev_landmarks[key] = smoothed_landmarks
        return smoothed_landmarks
