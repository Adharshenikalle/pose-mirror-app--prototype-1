import cv2
import numpy as np
import math
import random


def create_retro_sunset(width=860, height=620):
    """Create retrofuturistic sunset background"""
    frame = np.zeros((height, width, 3), dtype=np.uint8)

    # Sky gradient using stacked rectangles
    sky_colors = [
        (20, 10, 80),    # deep blue
        (40, 15, 100),   # blue-purple
        (60, 18, 110),   # purple-blue
        (80, 25, 115),   # purple
        (100, 30, 118),  # purple
        (120, 35, 110),  # purple-magenta
        (140, 38, 105),  # magenta-purple
        (160, 39, 102),  # magenta
        (180, 40, 100),  # magenta
        (200, 50, 90),   # magenta-orange
        (210, 60, 80),   # orange-magenta
        (220, 70, 70),   # orange
        (225, 80, 60),   # orange
        (230, 90, 50),   # orange
        (235, 100, 45),  # orange
        (240, 110, 40),  # orange
        (245, 120, 35),  # orange
        (250, 130, 32),  # orange-yellow
        (252, 140, 30),  # orange-yellow
        (254, 150, 28),  # orange-yellow
        (255, 160, 26),  # yellow-orange
        (255, 170, 24),  # yellow-orange
        (255, 180, 22),  # yellow-orange
        (255, 190, 20),  # yellow-orange
        (255, 200, 18),  # yellow
        (255, 210, 16),  # yellow
        (255, 215, 15),  # yellow
        (255, 218, 14),  # yellow
        (255, 220, 13),  # yellow
        (255, 222, 12),  # yellow
        (255, 224, 11),  # yellow-white
    ]

    # Draw sky gradient
    rect_height = 20
    for i, color in enumerate(sky_colors):
        y_start = i * rect_height
        y_end = min((i + 1) * rect_height, height // 3)
        cv2.rectangle(frame, (0, y_start), (width, y_end), color, -1)

    # Horizon glow
    horizon_y = height // 3
    glow_overlay = np.zeros_like(frame)
    cv2.ellipse(glow_overlay, (width // 2, horizon_y),
                (width // 3, 100), 0, 0, 360, (255, 200, 80), -1)

    # Blend glow with 40% alpha
    frame = cv2.addWeighted(frame, 1.0, glow_overlay, 0.4, 0)

    # Ground/road
    ground_y = horizon_y
    cv2.rectangle(frame, (0, ground_y), (width, height), (15, 10, 30), -1)

    # Perspective road lines
    vanishing_x = width // 2
    vanishing_y = horizon_y

    # Left road line
    road_left_start = (width // 3, height)
    cv2.line(frame, road_left_start,
             (vanishing_x, vanishing_y), (255, 255, 255), 2)

    # Right road line
    road_right_start = (2 * width // 3, height)
    cv2.line(frame, road_right_start,
             (vanishing_x, vanishing_y), (255, 255, 255), 2)

    # Retro perspective grid on ground
    grid_color = (80, 0, 120)

    # Horizontal grid lines with perspective
    for i in range(10):
        y = ground_y + i * 30
        if y < height:
            # Calculate perspective width
            perspective_factor = 1 - (i / 15)
            grid_width = int(width * perspective_factor)
            grid_x_start = (width - grid_width) // 2
            grid_x_end = grid_x_start + grid_width

            cv2.line(frame, (grid_x_start, y), (grid_x_end, y), grid_color, 1)

    # Vertical grid lines converging to vanishing point
    for i in range(-5, 6):
        if i == 0:
            continue
        x_offset = i * 60
        start_x = vanishing_x + x_offset

        if 0 <= start_x <= width:
            cv2.line(frame, (start_x, height),
                     (vanishing_x, vanishing_y), grid_color, 1)

    # City silhouette at horizon
    buildings = [
        (50, 200, 120, horizon_y),
        (120, 180, 200, horizon_y),
        (200, 220, 280, horizon_y),
        (280, 160, 350, horizon_y),
        (350, 190, 420, horizon_y),
        (420, 210, 500, horizon_y),
        (500, 170, 580, horizon_y),
        (580, 200, 660, horizon_y),
        (660, 180, 740, horizon_y),
        (740, 190, 820, horizon_y),
    ]

    for x1, y1, x2, y2 in buildings:
        # Create irregular skyline
        y1 = horizon_y - random.randint(40, 100)
        points = np.array([
            [x1, horizon_y],
            [x1, y1],
            [x2, y1],
            [x2, horizon_y]
        ], dtype=np.int32)
        cv2.fillPoly(frame, [points], (0, 0, 0))

    # Add some geometric details to buildings
    for _ in range(15):
        x = random.randint(50, width - 50)
        y = random.randint(horizon_y - 80, horizon_y - 20)
        size = random.randint(5, 15)
        cv2.rectangle(frame, (x, y), (x + size, y + size), (0, 0, 0), -1)

    return frame


# Create the background at module import
retro_sunset_background = create_retro_sunset()
