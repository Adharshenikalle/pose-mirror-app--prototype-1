import cv2
import numpy as np
import random


def create_cityscape(width=860, height=620):
    """Create Spider-Verse styled cityscape background"""
    frame = np.zeros((height, width, 3), dtype=np.uint8)

    # Sky
    frame[:, :] = (255, 210, 220)  # Soft pink sky

    # Far buildings (background layer)
    far_buildings = [
        (50, 200, 150, 420, (180, 160, 210)),   # lavender
        (200, 150, 280, 420, (160, 190, 220)),  # powder blue
        (300, 180, 380, 420, (180, 160, 210)),  # lavender
        (450, 120, 520, 420, (160, 190, 220)),  # powder blue
        (600, 160, 680, 420, (180, 160, 210)),  # lavender
    ]

    for x1, y1, x2, y2, color in far_buildings:
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, -1)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 2)

    # Mid buildings
    mid_buildings = [
        (80, 250, 180, 450, (220, 80, 140)),    # magenta
        (220, 200, 320, 450, (230, 120, 80)),   # coral
        (360, 220, 460, 450, (240, 210, 80)),   # yellow
        (500, 180, 580, 450, (220, 80, 140)),   # magenta
        (640, 240, 720, 450, (230, 120, 80)),   # coral
    ]

    for x1, y1, x2, y2, color in mid_buildings:
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, -1)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 2)

    # Near buildings (foreground)
    near_buildings = [
        (0, 350, 120, 620, (180, 40, 100)),     # deep magenta
        (140, 320, 260, 620, (80, 40, 100)),     # dark purple
        (300, 380, 420, 620, (180, 40, 100)),    # deep magenta
        (460, 340, 580, 620, (80, 40, 100)),     # dark purple
        (620, 360, 740, 620, (180, 40, 100)),    # deep magenta
        (780, 330, 860, 620, (80, 40, 100)),     # dark purple
    ]

    for x1, y1, x2, y2, color in near_buildings:
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, -1)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 3)

    # Street
    cv2.rectangle(frame, (0, 500), (width, height), (60, 40, 80), -1)

    # Glowing center (vanishing point)
    center_x, center_y = width // 2, 300
    cv2.circle(frame, (center_x, center_y), 80, (255, 240, 180), -1)
    cv2.circle(frame, (center_x, center_y), 80, (0, 0, 0), 2)

    # Street lamps
    lamp_positions = [(150, 480), (350, 480), (550, 480), (750, 480)]
    for x, y in lamp_positions:
        # Pole
        cv2.line(frame, (x, y), (x, y - 100), (40, 40, 40), 3)
        # Lamp
        cv2.circle(frame, (x, y - 100), 8, (255, 240, 180), -1)
        cv2.circle(frame, (x, y - 100), 8, (0, 0, 0), 1)

    # Cars (simplified rectangles)
    cars = [
        (100, 520, 180, 550, (40, 30, 50)),
        (400, 530, 480, 560, (50, 40, 60)),
        (700, 515, 780, 545, (45, 35, 55)),
    ]

    for x1, y1, x2, y2, color in cars:
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, -1)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 1)
        # Headlights
        cv2.circle(frame, (x2 - 10, y1 + 10), 3, (255, 240, 180), -1)

    # Halftone dots on buildings
    for building in mid_buildings + near_buildings:
        x1, y1, x2, y2, _ = building
        for x in range(x1 + 10, x2 - 10, 6):
            for y in range(y1 + 10, y2 - 10, 6):
                if random.random() < 0.4:  # 40% density
                    cv2.circle(frame, (x, y), 2, (0, 0, 0), -1)

    # Accent dots and circles
    for _ in range(30):
        x = random.randint(0, width)
        y = random.randint(0, 450)
        radius = random.randint(3, 8)
        color = random.choice(
            [(255, 100, 150), (100, 255, 150), (150, 100, 255)])
        cv2.circle(frame, (x, y), radius, color, -1)

    return frame


# Create the background at module import
cityscape_background = create_cityscape()
