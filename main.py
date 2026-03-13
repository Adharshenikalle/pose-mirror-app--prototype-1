from filters.disco import DiscoFilter
from filters.spiderman import SpidermanFilter
from utils.gestures import LandmarkSmoother
from utils.camera import CameraManager
import pygame
import cv2
import numpy as np
import mediapipe as mp
import sys
import os
from datetime import datetime

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


class PoseMirrorApp:
    def __init__(self):
        pygame.init()

        # Window dimensions
        self.WINDOW_WIDTH = 1100
        self.WINDOW_HEIGHT = 620
        self.MAIN_FEED_WIDTH = 860
        self.MAIN_FEED_HEIGHT = 620
        self.UI_PANEL_WIDTH = 240
        self.UI_PANEL_HEIGHT = 620

        # Create window
        self.screen = pygame.display.set_mode(
            (self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        pygame.display.set_caption(
            "Pose Mirror App - Spiderman + Disco Filters")

        # Colors
        self.BG_COLOR = (10, 10, 20)
        self.BUTTON_START_CAMERA = (30, 180, 100)
        self.BUTTON_STOP_CAMERA = (180, 40, 40)
        self.BUTTON_START_RECORDING = (180, 40, 40)
        self.BUTTON_STOP_RECORDING = (100, 100, 110)
        self.DIVIDER_COLOR = (30, 30, 50)
        self.TEXT_COLOR = (255, 255, 255)

        # Fonts
        self.font = pygame.font.SysFont("Arial", 16)
        self.title_font = pygame.font.SysFont("Arial", 20, bold=True)

        # Camera
        self.camera = CameraManager()

        # MediaPipe models (loaded on demand)
        self.holistic_model = None
        self.segmentation_model = None
        self.pose_model = None

        # Filters
        self.spiderman_filter = SpidermanFilter(
            self.MAIN_FEED_WIDTH, self.MAIN_FEED_HEIGHT)
        self.disco_filter = DiscoFilter(
            self.MAIN_FEED_WIDTH, self.MAIN_FEED_HEIGHT)
        self.current_filter = "spiderman"

        # Landmark smoothing
        self.smoother = LandmarkSmoother(alpha=0.7)

        # Recording
        self.recording = False
        self.video_writer = None

        # UI state
        self.camera_active = False
        self.fps_counter = 0
        self.clock = pygame.time.Clock()
        self.running = True

        # Button rectangles
        self._create_buttons()

        # Filter dropdown state
        self.dropdown_open = False
        self.dropdown_options = ["spiderman", "disco"]

    def _create_buttons(self):
        """Create UI button rectangles"""
        button_y = 100
        button_spacing = 50
        button_width = 200
        button_height = 35

        self.start_camera_btn = pygame.Rect(
            self.MAIN_FEED_WIDTH + 20, button_y, button_width, button_height
        )
        self.stop_camera_btn = pygame.Rect(
            self.MAIN_FEED_WIDTH + 20, button_y + button_spacing, button_width, button_height
        )
        self.start_recording_btn = pygame.Rect(
            self.MAIN_FEED_WIDTH + 20, button_y +
            button_spacing * 2, button_width, button_height
        )
        self.stop_recording_btn = pygame.Rect(
            self.MAIN_FEED_WIDTH + 20, button_y +
            button_spacing * 2, button_width, button_height
        )
        self.filter_dropdown_btn = pygame.Rect(
            self.MAIN_FEED_WIDTH + 20, button_y +
            button_spacing * 4, button_width, button_height
        )

    def _load_holistic_model(self):
        """Load MediaPipe Holistic model"""
        if self.holistic_model is None:
            self.holistic_model = mp.solutions.holistic.Holistic(
                model_complexity=0,
                smooth_landmarks=True,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.6
            )

    def _load_segmentation_model(self):
        """Load MediaPipe SelfieSegmentation model"""
        if self.segmentation_model is None:
            self.segmentation_model = mp.solutions.selfie_segmentation.SelfieSegmentation(
                model_selection=0
            )

    def _load_pose_model(self):
        """Load MediaPipe Pose model"""
        if self.pose_model is None:
            self.pose_model = mp.solutions.pose.Pose(
                model_complexity=0,
                smooth_landmarks=True,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.6
            )

    def _unload_models(self):
        """Unload all MediaPipe models"""
        if self.holistic_model:
            self.holistic_model.close()
            self.holistic_model = None
        if self.segmentation_model:
            self.segmentation_model.close()
            self.segmentation_model = None
        if self.pose_model:
            self.pose_model.close()
            self.pose_model = None

    def _switch_filter(self, filter_name):
        """Switch between filters"""
        if filter_name != self.current_filter:
            # Unload current models
            self._unload_models()

            # Switch filter
            self.current_filter = filter_name

            # Load appropriate models
            if filter_name == "spiderman":
                self._load_holistic_model()
            elif filter_name == "disco":
                self._load_segmentation_model()
                self._load_pose_model()

    def _start_recording(self):
        """Start video recording"""
        if not self.recording:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"recording_{timestamp}.mp4"

            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_writer = cv2.VideoWriter(
                filename, fourcc, 30, (self.MAIN_FEED_WIDTH,
                                       self.MAIN_FEED_HEIGHT)
            )

            if self.video_writer.isOpened():
                self.recording = True
                print(f"Recording started: {filename}")
            else:
                print("Failed to start recording")
                self.video_writer = None

    def _stop_recording(self):
        """Stop video recording"""
        if self.recording and self.video_writer:
            self.video_writer.release()
            self.video_writer = None
            self.recording = False
            print("Recording stopped")

    def _convert_cv2_to_pygame(self, cv2_image):
        """Convert OpenCV image to Pygame surface"""
        if cv2_image is None:
            return pygame.Surface((self.MAIN_FEED_WIDTH, self.MAIN_FEED_HEIGHT))

        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB)

        # Convert to Pygame surface
        height, width = rgb_image.shape[:2]
        pygame_surface = pygame.surfarray.make_surface(
            rgb_image.swapaxes(0, 1))

        return pygame_surface

    def _draw_ui_panel(self):
        """Draw the UI panel"""
        # Draw panel background
        panel_rect = pygame.Rect(self.MAIN_FEED_WIDTH,
                                 0, self.UI_PANEL_WIDTH, self.UI_PANEL_HEIGHT)
        pygame.draw.rect(self.screen, self.BG_COLOR, panel_rect)

        # Draw divider line
        pygame.draw.line(self.screen, self.DIVIDER_COLOR,
                         (self.MAIN_FEED_WIDTH, 0),
                         (self.MAIN_FEED_WIDTH, self.UI_PANEL_HEIGHT), 2)

        # Draw title
        title_text = self.title_font.render(
            "Pose Mirror App", True, self.TEXT_COLOR)
        title_rect = title_text.get_rect(
            centerx=self.MAIN_FEED_WIDTH + self.UI_PANEL_WIDTH // 2, y=20)
        self.screen.blit(title_text, title_rect)

        # Draw buttons
        # Start Camera button
        if not self.camera_active:
            pygame.draw.rect(self.screen, self.BUTTON_START_CAMERA,
                             self.start_camera_btn, border_radius=5)
            btn_text = self.font.render("Start Camera", True, self.TEXT_COLOR)
            btn_rect = btn_text.get_rect(center=self.start_camera_btn.center)
            self.screen.blit(btn_text, btn_rect)

        # Stop Camera button
        if self.camera_active:
            pygame.draw.rect(self.screen, self.BUTTON_STOP_CAMERA,
                             self.stop_camera_btn, border_radius=5)
            btn_text = self.font.render("Stop Camera", True, self.TEXT_COLOR)
            btn_rect = btn_text.get_rect(center=self.stop_camera_btn.center)
            self.screen.blit(btn_text, btn_rect)

        # Recording buttons
        if self.camera_active:
            if not self.recording:
                pygame.draw.rect(self.screen, self.BUTTON_START_RECORDING,
                                 self.start_recording_btn, border_radius=5)
                btn_text = self.font.render(
                    "Start Recording", True, self.TEXT_COLOR)
                btn_rect = btn_text.get_rect(
                    center=self.start_recording_btn.center)
                self.screen.blit(btn_text, btn_rect)
            else:
                pygame.draw.rect(self.screen, self.BUTTON_STOP_RECORDING,
                                 self.stop_recording_btn, border_radius=5)
                btn_text = self.font.render(
                    "Stop Recording", True, self.TEXT_COLOR)
                btn_rect = btn_text.get_rect(
                    center=self.stop_recording_btn.center)
                self.screen.blit(btn_text, btn_rect)

        # Filter dropdown
        filter_label = self.font.render("FILTER:", True, self.TEXT_COLOR)
        self.screen.blit(filter_label, (self.MAIN_FEED_WIDTH + 20, 280))

        # Dropdown button
        pygame.draw.rect(self.screen, (40, 40, 50),
                         self.filter_dropdown_btn, border_radius=5)
        pygame.draw.rect(self.screen, self.TEXT_COLOR,
                         self.filter_dropdown_btn, 2, border_radius=5)

        # Current filter text
        filter_text = self.font.render(
            f"> {self.current_filter.capitalize()}", True, self.TEXT_COLOR)
        self.screen.blit(
            filter_text, (self.filter_dropdown_btn.x + 10, self.filter_dropdown_btn.y + 8))

        # Dropdown arrow
        arrow_y = self.filter_dropdown_btn.centery
        if self.dropdown_open:
            # Up arrow
            pygame.draw.polygon(self.screen, self.TEXT_COLOR, [
                (self.filter_dropdown_btn.right - 20, arrow_y + 5),
                (self.filter_dropdown_btn.right - 10, arrow_y - 5),
                (self.filter_dropdown_btn.right - 30, arrow_y - 5)
            ])
        else:
            # Down arrow
            pygame.draw.polygon(self.screen, self.TEXT_COLOR, [
                (self.filter_dropdown_btn.right - 20, arrow_y - 5),
                (self.filter_dropdown_btn.right - 10, arrow_y + 5),
                (self.filter_dropdown_btn.right - 30, arrow_y + 5)
            ])

        # Dropdown options
        if self.dropdown_open:
            option_y = self.filter_dropdown_btn.bottom + 5
            for option in self.dropdown_options:
                option_rect = pygame.Rect(self.filter_dropdown_btn.x, option_y,
                                          self.filter_dropdown_btn.width, 30)
                pygame.draw.rect(self.screen, (40, 40, 50),
                                 option_rect, border_radius=3)

                option_text = self.font.render(
                    f"> {option.capitalize()}", True, self.TEXT_COLOR)
                self.screen.blit(
                    option_text, (option_rect.x + 10, option_rect.y + 5))

                option_y += 35

        # FPS counter
        fps_text = self.font.render(
            f"FPS: {int(self.clock.get_fps())}", True, self.TEXT_COLOR)
        self.screen.blit(fps_text, (self.MAIN_FEED_WIDTH + 20, 500))

        # Recording indicator
        if self.recording:
            rec_text = self.font.render("REC ●", True, (255, 0, 0))
            self.screen.blit(rec_text, (self.MAIN_FEED_WIDTH + 20, 530))

    def _handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()

                # Check button clicks
                if not self.camera_active and self.start_camera_btn.collidepoint(mouse_pos):
                    if self.camera.start_camera():
                        self.camera_active = True
                        self._switch_filter(self.current_filter)
                    else:
                        print("Failed to start camera")

                elif self.camera_active and self.stop_camera_btn.collidepoint(mouse_pos):
                    self.camera.stop_camera()
                    self.camera_active = False
                    self._unload_models()
                    if self.recording:
                        self._stop_recording()

                elif self.camera_active:
                    if not self.recording and self.start_recording_btn.collidepoint(mouse_pos):
                        self._start_recording()
                    elif self.recording and self.stop_recording_btn.collidepoint(mouse_pos):
                        self._stop_recording()

                # Check dropdown click
                if self.filter_dropdown_btn.collidepoint(mouse_pos):
                    self.dropdown_open = not self.dropdown_open
                elif self.dropdown_open:
                    # Check option clicks
                    option_y = self.filter_dropdown_btn.bottom + 5
                    for option in self.dropdown_options:
                        option_rect = pygame.Rect(self.filter_dropdown_btn.x, option_y,
                                                  self.filter_dropdown_btn.width, 30)
                        if option_rect.collidepoint(mouse_pos):
                            self._switch_filter(option)
                            self.dropdown_open = False
                            break
                        option_y += 35
                else:
                    self.dropdown_open = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    self.running = False
                elif event.key == pygame.K_s:
                    if not self.camera_active:
                        if self.camera.start_camera():
                            self.camera_active = True
                            self._switch_filter(self.current_filter)
                    else:
                        self.camera.stop_camera()
                        self.camera_active = False
                        self._unload_models()
                        if self.recording:
                            self._stop_recording()
                elif event.key == pygame.K_r and self.camera_active:
                    if not self.recording:
                        self._start_recording()
                    else:
                        self._stop_recording()
                elif event.key == pygame.K_1:
                    self._switch_filter("spiderman")
                elif event.key == pygame.K_2:
                    self._switch_filter("disco")

    def run(self):
        """Main application loop"""
        while self.running:
            self._handle_events()

            # Clear screen
            self.screen.fill((0, 0, 0))

            if self.camera_active:
                # Read frame from camera
                frame = self.camera.read_frame()

                if frame is not None:
                    # Process frame based on current filter
                    processed_frame = None

                    if self.current_filter == "spiderman" and self.holistic_model:
                        # Convert BGR to RGB for MediaPipe
                        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        results = self.holistic_model.process(rgb_frame)

                        # Apply smoothing to landmarks
                        if results.pose_landmarks:
                            results.pose_landmarks = self.smoother.smooth_landmarks(
                                results.pose_landmarks, "pose")
                        if results.left_hand_landmarks:
                            results.left_hand_landmarks = self.smoother.smooth_landmarks(
                                results.left_hand_landmarks, "left_hand")
                        if results.right_hand_landmarks:
                            results.right_hand_landmarks = self.smoother.smooth_landmarks(
                                results.right_hand_landmarks, "right_hand")

                        processed_frame = self.spiderman_filter.render(
                            frame, results)

                    elif self.current_filter == "disco" and self.segmentation_model:
                        processed_frame = self.disco_filter.render(
                            frame, self.segmentation_model, self.pose_model)

                    # Convert to Pygame surface and display
                    if processed_frame is not None:
                        pygame_surface = self._convert_cv2_to_pygame(
                            processed_frame)
                        self.screen.blit(pygame_surface, (0, 0))

                        # Write to video if recording
                        if self.recording and self.video_writer:
                            self.video_writer.write(processed_frame)
                    else:
                        # Show error message
                        error_text = self.font.render(
                            "Processing error", True, (255, 0, 0))
                        text_rect = error_text.get_rect(
                            center=(self.MAIN_FEED_WIDTH // 2, self.MAIN_FEED_HEIGHT // 2))
                        self.screen.blit(error_text, text_rect)
                else:
                    # Show camera error message
                    error_text = self.font.render(
                        "Camera error", True, (255, 0, 0))
                    text_rect = error_text.get_rect(
                        center=(self.MAIN_FEED_WIDTH // 2, self.MAIN_FEED_HEIGHT // 2))
                    self.screen.blit(error_text, text_rect)
            else:
                # Show "Camera not started" message
                message_text = self.font.render(
                    "Click 'Start Camera' to begin", True, (100, 100, 100))
                text_rect = message_text.get_rect(
                    center=(self.MAIN_FEED_WIDTH // 2, self.MAIN_FEED_HEIGHT // 2))
                self.screen.blit(message_text, text_rect)

            # Draw UI panel
            self._draw_ui_panel()

            # Update display
            pygame.display.flip()
            self.clock.tick(30)  # Cap at 30 FPS

        # Cleanup
        self._stop_recording()
        self.camera.stop_camera()
        self._unload_models()
        pygame.quit()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    app = PoseMirrorApp()
    app.run()
