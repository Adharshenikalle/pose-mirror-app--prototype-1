import cv2
import numpy as np
import math
from utils.gestures import is_hand_raised
from utils.effects import apply_glow, ParticleSystem

DISCO_PALETTE = [
    (255, 50, 150),   # hot pink
    (255, 200, 50),    # gold
    (50, 220, 255),    # cyan
    (200, 50, 255),    # purple
    (255, 255, 255),   # white flash
    (255, 100, 50),    # orange
]


class DiscoBall:
    """Animated disco ball with rotating mirror tiles"""

    def __init__(self, center_x, center_y, radius=40):
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.rotation = 0
        self.rotation_speed = 3  # degrees per frame

    def update(self):
        """Update disco ball rotation"""
        self.rotation = (self.rotation + self.rotation_speed) % 360

    def draw(self, frame):
        """Draw the disco ball"""
        # Draw main ball
        cv2.circle(frame, (self.center_x, self.center_y),
                   self.radius, (60, 60, 60), -1)
        cv2.circle(frame, (self.center_x, self.center_y),
                   self.radius, (0, 0, 0), 2)

        # Draw mirror tiles
        tile_size = 6
        num_tiles = 8

        for i in range(num_tiles):
            for j in range(num_tiles):
                # Calculate tile position with rotation
                angle = math.radians(self.rotation + i * 45)

                # Distance from center
                r = self.radius * 0.8
                if j % 2 == 0:
                    r *= 0.6

                x = self.center_x + int(r * math.cos(angle))
                y = self.center_y + int(r * math.sin(angle))

                # Alternate colors for tiles
                color_idx = (i + j) % len(DISCO_PALETTE)
                color = DISCO_PALETTE[color_idx]

                # Draw tile
                cv2.rectangle(frame,
                              (x - tile_size//2, y - tile_size//2),
                              (x + tile_size//2, y + tile_size//2),
                              color, -1)


class LightRay:
    """Rotating light ray from disco ball"""

    def __init__(self, center_x, center_y, angle, color):
        self.center_x = center_x
        self.center_y = center_y
        self.angle = angle
        self.color = color
        self.length = 300
        self.thickness = 2

    def update(self, rotation_delta):
        """Update ray angle"""
        self.angle = (self.angle + rotation_delta) % 360

    def draw(self, frame):
        """Draw the light ray"""
        angle_rad = math.radians(self.angle)
        end_x = self.center_x + int(self.length * math.cos(angle_rad))
        end_y = self.center_y + int(self.length * math.sin(angle_rad))

        # Create semi-transparent overlay for the ray
        overlay = frame.copy()
        cv2.line(overlay, (self.center_x, self.center_y), (end_x, end_y),
                 self.color, self.thickness)

        # Blend with 60% alpha
        frame[:] = cv2.addWeighted(frame, 0.4, overlay, 0.6, 0)


class DiscoExplosion:
    """Manages the disco explosion effect"""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.disco_ball = DiscoBall(width // 2, 60)
        self.light_rays = []
        self.particles = ParticleSystem(max_particles=40)
        self.flash_timer = 0
        self.text_timer = 0
        self.text_color_index = 0
        self.is_active = False
        self.gesture_hold_counter = 0

        # Initialize light rays
        for i in range(12):
            angle = i * 30  # 30 degrees apart
            color = DISCO_PALETTE[i % len(DISCO_PALETTE)]
            self.light_rays.append(LightRay(width // 2, 60, angle, color))

    def trigger(self):
        """Trigger the disco explosion effect"""
        self.is_active = True
        self.flash_timer = 8
        self.text_timer = 45
        self.text_color_index = 0

        # Add explosion particles from body center
        body_center_x = self.width // 2
        body_center_y = self.height // 2
        self.particles.add_explosion(
            body_center_x, body_center_y, 40, DISCO_PALETTE)

    def update(self, hand_raised):
        """Update explosion effect state"""
        # Check for gesture trigger (20 frame debounce)
        if hand_raised:
            self.gesture_hold_counter += 1
            if self.gesture_hold_counter >= 20 and not self.is_active:
                self.trigger()
        else:
            self.gesture_hold_counter = 0

        if not self.is_active:
            return

        # Update components
        self.disco_ball.update()

        # Update light rays
        for ray in self.light_rays:
            ray.update(3)  # Rotate by 3 degrees

        # Update particles
        self.particles.update_and_draw(
            np.zeros((self.height, self.width, 3), dtype=np.uint8))

        # Update timers
        if self.flash_timer > 0:
            self.flash_timer -= 1

        if self.text_timer > 0:
            self.text_timer -= 1
            # Change text color every 8 frames
            if self.text_timer % 8 == 0:
                self.text_color_index = (
                    self.text_color_index + 1) % len(DISCO_PALETTE)

        # Check if effect should end
        if self.flash_timer <= 0 and self.text_timer <= 0:
            self.is_active = False

    def apply_flash(self, frame):
        """Apply background flash effect"""
        if self.flash_timer > 0:
            alpha = 0.3 - (8 - self.flash_timer) * 0.04
            if alpha > 0:
                white_overlay = np.ones_like(frame) * 255
                frame[:] = cv2.addWeighted(
                    frame, 1 - alpha, white_overlay, alpha, 0)

    def draw_text(self, frame):
        """Draw DISCO! text"""
        if self.text_timer > 0:
            text = "DISCO!"
            color = DISCO_PALETTE[self.text_color_index]

            # Text position
            text_x = self.width // 2
            text_y = self.height // 3

            font = cv2.FONT_HERSHEY_TRIPLEX
            scale = 3.0
            thickness = 4

            # Draw black outline
            cv2.putText(frame, text, (text_x, text_y), font,
                        scale, (0, 0, 0), 7, cv2.LINE_AA)
            # Draw colored text
            cv2.putText(frame, text, (text_x, text_y), font,
                        scale, color, thickness, cv2.LINE_AA)

    def draw(self, frame):
        """Draw all explosion effects on frame"""
        if not self.is_active:
            return

        # Apply flash effect
        self.apply_flash(frame)

        # Draw disco ball
        self.disco_ball.draw(frame)

        # Draw light rays
        for ray in self.light_rays:
            ray.draw(frame)

        # Draw particles
        self.particles.update_and_draw(frame)

        # Draw text
        self.draw_text(frame)


class DiscoFilter:
    def __init__(self, width=860, height=620):
        self.width = width
        self.height = height
        self.frame_counter = 0
        self.tile_size = 12
        self.explosion = DiscoExplosion(width, height)
        self.segmentation_counter = 0
        self.cached_mask = None

        # Load background
        from assets.backgrounds.retro_sunset import retro_sunset_background
        self.background = retro_sunset_background.copy()

    def _create_disco_tiles(self):
        """Create animated disco tile grid"""
        tiles = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        for y in range(0, self.height, self.tile_size):
            for x in range(0, self.width, self.tile_size):
                tile_x = x // self.tile_size
                tile_y = y // self.tile_size

                # Color cycling based on position and frame counter
                color_index = (tile_x + tile_y +
                               self.frame_counter) % len(DISCO_PALETTE)
                color = DISCO_PALETTE[color_index]

                # Fill tile
                end_x = min(x + self.tile_size, self.width)
                end_y = min(y + self.tile_size, self.height)
                tiles[y:end_y, x:end_x] = color

        return tiles

    def _apply_segmentation(self, frame, segmentation_model):
        """Apply selfie segmentation to extract body mask"""
        if frame is None:
            return None, None

        # Run segmentation every 2nd frame for performance
        self.segmentation_counter += 1
        if self.segmentation_counter % 2 == 0:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = segmentation_model.process(rgb_frame)

            if results.segmentation_mask is not None:
                mask = results.segmentation_mask
                # Threshold at 0.6 for binary mask
                binary_mask = (mask > 0.6).astype(np.uint8)
                # Apply Gaussian blur for smooth edges
                self.cached_mask = cv2.GaussianBlur(binary_mask, (5, 5), 0)
            else:
                self.cached_mask = np.zeros(
                    (frame.shape[0], frame.shape[1]), dtype=np.uint8)

        return self.cached_mask

    def _draw_body_outline(self, frame, mask):
        """Draw crisp outline around body mask"""
        if mask is None:
            return

        # Find contours
        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if contours:
            # Find the largest contour (should be the body)
            largest_contour = max(contours, key=cv2.contourArea)

            # Draw outline with 80% opacity
            overlay = frame.copy()
            cv2.drawContours(
                overlay, [largest_contour], -1, (255, 255, 255), 2)

            # Blend with main frame
            frame[:] = cv2.addWeighted(frame, 1.0, overlay, 0.8, 0)

    def render(self, frame, segmentation_model, pose_model=None):
        """Render disco filter"""
        if frame is None:
            return self.background.copy()

        # Resize frame to match background if needed
        if frame.shape[:2] != (self.height, self.width):
            frame = cv2.resize(frame, (self.width, self.height))

        # Start with background
        output = self.background.copy()

        # Apply segmentation
        mask = self._apply_segmentation(frame, segmentation_model)

        if mask is not None:
            # Create disco tiles
            tile_grid = self._create_disco_tiles()

            # Apply tiles to body mask only
            mask_3d = np.stack([mask] * 3, axis=-1)
            tiled_body = np.where(mask_3d > 0, tile_grid, 0)

            # Apply glow effect to tiled body
            glowed_body = apply_glow(tiled_body, kernel_size=21, intensity=0.6)

            # Composite glowed body over background
            body_mask_bool = mask.astype(bool)
            output[body_mask_bool] = glowed_body[body_mask_bool]

            # Draw body outline
            self._draw_body_outline(output, mask)

        # Check for raised hand gesture (if pose model is available)
        hand_raised = False
        if pose_model is not None:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pose_results = pose_model.process(rgb_frame)
            if pose_results.pose_landmarks:
                hand_raised = is_hand_raised(pose_results.pose_landmarks)

        # Update and draw explosion effects
        self.explosion.update(hand_raised)
        self.explosion.draw(output)

        # Update frame counter for tile animation
        if self.frame_counter % 3 == 0:  # Update every 3 frames
            self.frame_counter += 1

        return output
