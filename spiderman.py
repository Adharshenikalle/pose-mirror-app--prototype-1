import cv2
import numpy as np
import math
from utils.gestures import is_web_shoot_gesture
from utils.effects import chromatic_aberration, InkSplatter

# Body connections for drawing skeleton
BODY_CONNECTIONS = [
    (11, 12),   # shoulders
    (11, 23),   # left shoulder to left hip
    (12, 24),   # right shoulder to right hip
    (23, 24),   # hips
    (11, 13), (13, 15),   # left arm
    (12, 14), (14, 16),   # right arm
    (23, 25), (25, 27),   # left leg
    (24, 26), (26, 28),   # right leg
]


class Web:
    """Represents a web shot from hand"""

    def __init__(self, origin_x, origin_y, angle):
        self.origin_x = origin_x
        self.origin_y = origin_y
        self.angle = angle
        self.length = 0
        self.max_length = 400
        self.growth_rate = 18
        self.alpha = 255
        self.fading = False
        self.active = True

    def update(self, gesture_active):
        """Update web state"""
        if gesture_active:
            # Grow web while gesture is active
            if self.length < self.max_length:
                self.length += self.growth_rate
            self.fading = False
            self.alpha = 255
        else:
            # Start fading when gesture is released
            self.fading = True

        if self.fading:
            self.alpha -= 25
            if self.alpha <= 0:
                self.active = False

    def get_end_point(self):
        """Calculate web endpoint"""
        end_x = self.origin_x + int(self.length * math.cos(self.angle))
        end_y = self.origin_y + int(self.length * math.sin(self.angle))
        return end_x, end_y

    def draw(self, frame):
        """Draw the web"""
        if not self.active or self.alpha <= 0:
            return

        end_x, end_y = self.get_end_point()

        # Clamp to frame boundaries
        end_x = max(0, min(end_x, frame.shape[1] - 1))
        end_y = max(0, min(end_y, frame.shape[0] - 1))

        # Create semi-transparent overlay
        overlay = frame.copy()

        # Main web line
        cv2.line(overlay, (self.origin_x, self.origin_y), (end_x, end_y),
                 (240, 240, 240), 2)

        # Secondary lines for 3-strand effect
        perp_angle = self.angle + math.pi / 2
        offset = 4

        # Left strand
        left_x1 = self.origin_x + int(offset * math.cos(perp_angle))
        left_y1 = self.origin_y + int(offset * math.sin(perp_angle))
        left_x2 = end_x + int(offset * math.cos(perp_angle))
        left_y2 = end_y + int(offset * math.sin(perp_angle))
        cv2.line(overlay, (left_x1, left_y1), (left_x2, left_y2),
                 (180, 180, 180), 1)

        # Right strand
        right_x1 = self.origin_x - int(offset * math.cos(perp_angle))
        right_y1 = self.origin_y - int(offset * math.sin(perp_angle))
        right_x2 = end_x - int(offset * math.cos(perp_angle))
        right_y2 = end_y - int(offset * math.sin(perp_angle))
        cv2.line(overlay, (right_x1, right_y1), (right_x2, right_y2),
                 (180, 180, 180), 1)

        # Cross-thread lines every 20px
        segment_length = 20
        num_segments = int(self.length / segment_length)
        for i in range(1, num_segments + 1):
            seg_x = self.origin_x + \
                int(i * segment_length * math.cos(self.angle))
            seg_y = self.origin_y + \
                int(i * segment_length * math.sin(self.angle))

            # Clamp segment position
            seg_x = max(0, min(seg_x, frame.shape[1] - 1))
            seg_y = max(0, min(seg_y, frame.shape[0] - 1))

            # Cross line
            cross_x1 = seg_x + int(offset * math.cos(perp_angle))
            cross_y1 = seg_y + int(offset * math.sin(perp_angle))
            cross_x2 = seg_x - int(offset * math.cos(perp_angle))
            cross_y2 = seg_y - int(offset * math.sin(perp_angle))
            cv2.line(overlay, (cross_x1, cross_y1), (cross_x2, cross_y2),
                     (240, 240, 240), 1)

        # Web tip
        cv2.circle(overlay, (end_x, end_y), 4, (240, 240, 240), -1)

        # Blend with main frame
        alpha_ratio = self.alpha / 255.0
        frame[:] = cv2.addWeighted(
            frame, 1 - alpha_ratio, overlay, alpha_ratio, 0)


class SpidermanFilter:
    def __init__(self, width=860, height=620):
        self.width = width
        self.height = height
        self.ink_splatter = InkSplatter()
        self.webs = {}  # Track webs for left and right hands
        self.prev_gestures = {"left": False, "right": False}

        # Load background
        from assets.backgrounds.cityscape import cityscape_background
        self.background = cityscape_background.copy()

    def _landmark_to_pixel(self, landmark, frame_shape):
        """Convert normalized landmark to pixel coordinates"""
        h, w = frame_shape[:2]
        x = int(landmark.x * w)
        y = int(landmark.y * h)
        return x, y

    def _draw_avatar(self, frame, landmarks):
        """Draw Spiderman avatar using body landmarks"""
        if landmarks is None:
            return None, None, None, None

        h, w = frame.shape[:2]

        # Get key landmark positions
        points = {}
        for idx, lm in enumerate(landmarks.landmark):
            points[idx] = self._landmark_to_pixel(lm, frame.shape)

        # Find bounding box for avatar
        all_x = [p[0] for p in points.values() if p]
        all_y = [p[1] for p in points.values() if p]
        if not all_x or not all_y:
            return None, None, None, None

        bbox_x1, bbox_x2 = max(0, min(all_x) - 20), min(w, max(all_x) + 20)
        bbox_y1, bbox_y2 = max(0, min(all_y) - 20), min(h, max(all_y) + 20)

        # Draw skeleton connections
        for start_idx, end_idx in BODY_CONNECTIONS:
            if start_idx in points and end_idx in points:
                start_pt = points[start_idx]
                end_pt = points[end_idx]

                if start_pt and end_pt:
                    # Determine body part type for styling
                    if start_idx in [11, 12] and end_idx in [11, 12, 23, 24]:
                        # Torso connections - thicker lines
                        color = (180, 20, 20)  # Deep red
                        thickness = 20
                    elif start_idx in [13, 14, 15, 16] or end_idx in [13, 14, 15, 16]:
                        # Arms - red
                        color = (200, 30, 30)  # Red
                        thickness = 14
                    elif start_idx in [25, 26, 27, 28] or end_idx in [25, 26, 27, 28]:
                        # Legs - dark navy
                        color = (20, 20, 120)  # Dark navy
                        thickness = 16
                    else:
                        # Default
                        color = (180, 20, 20)
                        thickness = 12

                    # Draw black outline first
                    cv2.line(frame, start_pt, end_pt, (0, 0, 0), thickness + 6)
                    # Draw colored line on top
                    cv2.line(frame, start_pt, end_pt, color, thickness)

        # Draw head
        if 0 in points:  # Nose landmark for head position
            head_x, head_y = points[0]
            # Black head circle
            cv2.circle(frame, (head_x, head_y), 28, (15, 15, 15), -1)
            cv2.circle(frame, (head_x, head_y), 28, (0, 0, 0), 3)

            # Spiderman mask eyes
            eye_y = head_y - 5
            eye_width = 15
            eye_height = 8

            # Left eye
            left_eye_pts = np.array([
                [head_x - eye_width - 5, eye_y],
                [head_x - 5, eye_y - eye_height],
                [head_x - 5, eye_y + eye_height]
            ], dtype=np.int32)
            cv2.fillPoly(frame, [left_eye_pts], (255, 255, 255))
            cv2.polylines(frame, [left_eye_pts], True, (0, 0, 0), 2)

            # Right eye
            right_eye_pts = np.array([
                [head_x + eye_width + 5, eye_y],
                [head_x + 5, eye_y - eye_height],
                [head_x + 5, eye_y + eye_height]
            ], dtype=np.int32)
            cv2.fillPoly(frame, [right_eye_pts], (255, 255, 255))
            cv2.polylines(frame, [right_eye_pts], True, (0, 0, 0), 2)

        # Draw hands and feet
        hand_foot_landmarks = [15, 16, 27, 28]  # Wrists and ankles
        for idx in hand_foot_landmarks:
            if idx in points:
                x, y = points[idx]
                cv2.circle(frame, (x, y), 8, (200, 30, 30), -1)
                cv2.circle(frame, (x, y), 8, (0, 0, 0), 2)

        # Draw web pattern on limbs
        for start_idx, end_idx in BODY_CONNECTIONS:
            if start_idx in points and end_idx in points:
                start_pt = points[start_idx]
                end_pt = points[end_idx]

                if start_pt and end_pt:
                    # Draw web lines along limbs
                    dist = math.sqrt(
                        (end_pt[0] - start_pt[0])**2 + (end_pt[1] - start_pt[1])**2)
                    num_lines = max(2, int(dist / 30))

                    for i in range(1, num_lines):
                        t = i / num_lines
                        web_x = int(start_pt[0] + t *
                                    (end_pt[0] - start_pt[0]))
                        web_y = int(start_pt[1] + t *
                                    (end_pt[1] - start_pt[1]))

                        # Draw perpendicular web lines
                        angle = math.atan2(
                            end_pt[1] - start_pt[1], end_pt[0] - start_pt[0])
                        perp_angle = angle + math.pi / 2

                        for offset in [-8, 0, 8]:
                            line_x = web_x + int(offset * math.cos(perp_angle))
                            line_y = web_y + int(offset * math.sin(perp_angle))
                            cv2.line(frame, (web_x, web_y), (line_x, line_y),
                                     (220, 220, 220), 1)

        # Draw halftone dots on limbs
        for start_idx, end_idx in BODY_CONNECTIONS:
            if start_idx in points and end_idx in points:
                start_pt = points[start_idx]
                end_pt = points[end_idx]

                if start_pt and end_pt:
                    # Sample points along limb
                    dist = math.sqrt(
                        (end_pt[0] - start_pt[0])**2 + (end_pt[1] - start_pt[1])**2)
                    num_dots = max(1, int(dist / 12))

                    for i in range(num_dots):
                        t = i / max(1, num_dots - 1)
                        dot_x = int(start_pt[0] + t *
                                    (end_pt[0] - start_pt[0]))
                        dot_y = int(start_pt[1] + t *
                                    (end_pt[1] - start_pt[1]))
                        cv2.circle(frame, (dot_x, dot_y), 3, (230, 80, 80), -1)

        # Draw spider logo on chest
        if 11 in points and 12 in points and 23 in points and 24 in points:
            # Calculate chest center
            chest_x = (points[11][0] + points[12][0] +
                       points[23][0] + points[24][0]) // 4
            chest_y = (points[11][1] + points[12][1] +
                       points[23][1] + points[24][1]) // 4

            # Simple spider shape using contours
            spider_pts = np.array([
                [chest_x, chest_y - 8],
                [chest_x - 6, chest_y - 4],
                [chest_x - 8, chest_y],
                [chest_x - 6, chest_y + 4],
                [chest_x, chest_y + 6],
                [chest_x + 6, chest_y + 4],
                [chest_x + 8, chest_y],
                [chest_x + 6, chest_y - 4]
            ], dtype=np.int32)
            cv2.fillPoly(frame, [spider_pts], (0, 0, 0))

        return bbox_x1, bbox_y1, bbox_x2, bbox_y2

    def _update_webs(self, frame, results):
        """Update and draw web shooting effects"""
        if results is None or results.left_hand_landmarks is None or results.right_hand_landmarks is None:
            return

        h, w = frame.shape[:2]

        # Check left hand gesture
        left_gesture = is_web_shoot_gesture(results.left_hand_landmarks)
        if left_gesture and not self.prev_gestures["left"]:
            # New gesture - create web
            wrist = results.left_hand_landmarks.landmark[0]
            middle_finger = results.left_hand_landmarks.landmark[12]

            origin_x = int(wrist.x * w)
            origin_y = int(wrist.y * h)

            dx = middle_finger.x - wrist.x
            dy = middle_finger.y - wrist.y
            angle = math.atan2(dy, dx)

            self.webs["left"] = Web(origin_x, origin_y, angle)
            self.ink_splatter.add_splatter(origin_x, origin_y)

        # Check right hand gesture
        right_gesture = is_web_shoot_gesture(results.right_hand_landmarks)
        if right_gesture and not self.prev_gestures["right"]:
            # New gesture - create web
            wrist = results.right_hand_landmarks.landmark[0]
            middle_finger = results.right_hand_landmarks.landmark[12]

            origin_x = int(wrist.x * w)
            origin_y = int(wrist.y * h)

            dx = middle_finger.x - wrist.x
            dy = middle_finger.y - wrist.y
            angle = math.atan2(dy, dx)

            self.webs["right"] = Web(origin_x, origin_y, angle)
            self.ink_splatter.add_splatter(origin_x, origin_y)

        # Update existing webs
        if "left" in self.webs:
            self.webs["left"].update(left_gesture)
            if self.webs["left"].active:
                self.webs["left"].draw(frame)
            else:
                del self.webs["left"]

        if "right" in self.webs:
            self.webs["right"].update(right_gesture)
            if self.webs["right"].active:
                self.webs["right"].draw(frame)
            else:
                del self.webs["right"]

        # Update gesture states
        self.prev_gestures["left"] = left_gesture
        self.prev_gestures["right"] = right_gesture

    def render(self, frame, results):
        """Render Spiderman filter"""
        if frame is None:
            return self.background.copy()

        # Start with background
        output = self.background.copy()

        # Resize frame to match background if needed
        if frame.shape[:2] != (self.height, self.width):
            frame = cv2.resize(frame, (self.width, self.height))

        # Draw avatar
        bbox_x1, bbox_y1, bbox_x2, bbox_y2 = self._draw_avatar(
            output, results.pose_landmarks)

        # Update and draw webs
        self._update_webs(output, results)

        # Draw ink splatters
        self.ink_splatter.update_and_draw(output)

        # Apply chromatic aberration to avatar region only
        if bbox_x1 is not None and bbox_x2 is not None and bbox_y1 is not None and bbox_y2 is not None:
            # Ensure bounding box is within frame bounds
            bbox_x1 = max(0, bbox_x1)
            bbox_y1 = max(0, bbox_y1)
            bbox_x2 = min(self.width, bbox_x2)
            bbox_y2 = min(self.height, bbox_y2)

            if bbox_x2 > bbox_x1 and bbox_y2 > bbox_y1:
                avatar_region = output[bbox_y1:bbox_y2, bbox_x1:bbox_x2]
                output[bbox_y1:bbox_y2, bbox_x1:bbox_x2] = chromatic_aberration(
                    avatar_region, shift=3)

        return output
