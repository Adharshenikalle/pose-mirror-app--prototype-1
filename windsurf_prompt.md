# Windsurf Cascade Prompt — Pose Mirror App (Spiderman + Disco Filters)

---

## IMPORTANT INSTRUCTIONS FOR CASCADE

Read this entire prompt before writing a single line of code. Every section is required. Do not skip or simplify any feature. Build the complete app in one go across multiple files with clean separation of concerns.

---

## TECH STACK

- **Language**: Python 3.11.9 — no other version
- **Webcam + drawing**: OpenCV (`opencv-python`)
- **Pose + hands tracking**: MediaPipe (`mediapipe`) — `mp.solutions.holistic`
- **Body segmentation**: MediaPipe — `mp.solutions.selfie_segmentation`
- **App window + UI**: Pygame
- **Math**: Python built-in `math` module + NumPy (`numpy`)
- **Recording**: `cv2.VideoWriter`

Install command to include in README:
```
pip install opencv-python mediapipe pygame numpy
```

---

## PROJECT STRUCTURE

```
pose_mirror_app/
├── main.py                  # entry point, Pygame window, UI panel, main loop
├── filters/
│   ├── __init__.py
│   ├── spiderman.py         # all Spiderman filter logic
│   └── disco.py             # all Disco filter logic
├── utils/
│   ├── __init__.py
│   ├── camera.py            # webcam init and frame capture
│   ├── gestures.py          # gesture detection logic (web-shoot, raised hand)
│   └── effects.py           # chromatic aberration, glow, halftone, particles
├── assets/
│   └── backgrounds/
│       ├── cityscape.py     # procedurally drawn Spider-Verse cityscape
│       └── retro_sunset.py  # procedurally drawn retrofuturistic sunset scene
└── README.md
```

---

## CRITICAL PERFORMANCE RULES — DO NOT IGNORE

These are mandatory for the app to run smoothly on an **Intel i3-1125G4 (4 cores, 2.0GHz, no dedicated GPU)**:

1. **Camera must start instantly** — no lag when the Start Camera button is clicked. Initialize `cv2.VideoCapture(0)` with these exact settings immediately on button press:
   ```python
   cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # CAP_DSHOW eliminates the 30-sec lag on Windows
   cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
   cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
   cap.set(cv2.CAP_PROP_FPS, 30)
   cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)       # prevents frame buffering lag
   ```
   On non-Windows systems fall back to `cv2.VideoCapture(0)` with the same settings.

2. **Models load on demand, never simultaneously**:
   - When Spiderman filter is active → only `mp.solutions.holistic.Holistic` is loaded
   - When Disco filter is active → only `mp.solutions.selfie_segmentation.SelfieSegmentation` is loaded
   - When switching filters → call `.close()` on the current model before initializing the new one
   - Never have both models in memory at the same time

3. **All MediaPipe models must use**:
   ```python
   model_complexity=0        # lightest model
   smooth_landmarks=True     # reduces jitter
   min_detection_confidence=0.6
   min_tracking_confidence=0.6
   ```

4. **Resolution cap**: All processing at 640×480. Pygame display window at 1100×620.

5. **Frame skipping for segmentation only**: In the Disco filter, run MediaPipe segmentation every 2nd frame. Cache the previous mask and reuse it on skipped frames. This halves segmentation CPU cost with no visible quality drop.

6. **Particle cap**: Maximum 40 particles on screen at any time for the disco explosion effect.

7. **Cap Pygame loop at 30 FPS** using `clock.tick(30)`.

8. **Anti-jitter for landmarks**: Apply exponential smoothing to all landmark coordinates before using them:
   ```python
   smoothed = alpha * new_value + (1 - alpha) * previous_value  # alpha = 0.7
   ```
   Maintain a smoothing buffer for every landmark across frames.

---

## APP WINDOW LAYOUT

```
┌─────────────────────────────────────────────────────┐
│  MAIN FEED (860 x 620)    │  UI PANEL (240 x 620)   │
│                           │                          │
│  Live filtered video      │  [App title]             │
│  output renders here      │                          │
│                           │  [Start Camera]          │
│                           │  [Stop Camera]           │
│                           │                          │
│                           │  [Start Recording]       │
│                           │  [Stop Recording]        │
│                           │                          │
│                           │  FILTER:                 │
│                           │  ┌──────────────────┐   │
│                           │  │ ▼ Spiderman      │   │
│                           │  └──────────────────┘   │
│                           │   > Spiderman            │
│                           │   > Disco                │
│                           │                          │
│                           │  FPS: 00                 │
│                           │  REC ● (when recording)  │
└─────────────────────────────────────────────────────┘
```

### UI Panel styling:
- Dark background: `(10, 10, 20)` RGB
- Buttons: rounded rectangles, flat design
- Start Camera button: `(30, 180, 100)` green
- Stop Camera button: `(180, 40, 40)` red
- Start Recording button: `(180, 40, 40)` red with ● icon
- Stop Recording button: `(100, 100, 110)` gray
- Filter dropdown: dark styled dropdown, opens inline in the panel
- Active filter highlighted in the dropdown
- Font: use `pygame.font.SysFont("Arial", 16)`
- Divider line between main feed and UI panel: `(30, 30, 50)`

---

## FILTER 1 — SPIDERMAN FILTER

### Overview
The Spiderman filter uses **MediaPipe Holistic** to track the user's full body and both hands. It renders a Spider-Verse styled Spiderman avatar over a comic-book cityscape background. The user can shoot webs from both wrists simultaneously using a specific hand gesture.

---

### Background — Spider-Verse Cityscape

Draw a **procedural cityscape** in `assets/backgrounds/cityscape.py` inspired by the reference image provided (Spider-Man: Into the Spider-Verse NYC street scene). This is a static pre-rendered surface created once at startup using OpenCV drawing functions. Style rules:

- **Color palette** (flat, graphic, no gradients):
  - Sky: soft pink `(255, 210, 220)`
  - Far buildings: lavender `(180, 160, 210)` and powder blue `(160, 190, 220)`
  - Mid buildings: magenta `(220, 80, 140)`, coral `(230, 120, 80)`, yellow `(240, 210, 80)`
  - Near buildings: deep magenta `(180, 40, 100)`, dark purple `(80, 40, 100)`
  - Street: dark purple-gray `(60, 40, 80)`
  - Accent dots and circles scattered on buildings

- **Composition**: Looking down a NYC street canyon. Buildings on left and right, receding to a glowing warm center (yellow-white `(255, 240, 180)`). Cars and street elements in the foreground. Use `cv2.rectangle`, `cv2.circle`, `cv2.line` only — no image files.

- **Comic details to add**:
  - Small halftone dot clusters on building faces (draw grids of tiny filled circles, radius 2px, spaced 6px apart, with 40% opacity blend)
  - Thick black outlines on building edges: `cv2.rectangle` with black border 2px thick drawn on top
  - Street lamp poles: thin vertical lines with circle tops
  - Suggestion of cars: flat rectangles in dark purple/gray

- Render this background at **860×620** resolution. Cache it as a NumPy array. Composite it as the bottom layer every frame before drawing the avatar.

---

### Avatar — Spider-Verse Style

The avatar is drawn on top of the cityscape using Holistic body landmarks. Style inspired by the Spider-Verse reference images: bold black outline, high-contrast red and black suit, chromatic aberration on the avatar only, halftone dot texture on limbs.

**Skeleton connections to draw** (use these exact landmark index pairs):
```python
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
```

**Drawing style per body part**:
- **Torso** (shoulders + hip box): filled polygon in deep red `(180, 20, 20)` with black outline 3px. Draw a small black spider logo shape at the chest center using `cv2.drawContours`.
- **Arms**: thick lines, width 14px, color red `(200, 30, 30)`, with a 3px black outline drawn slightly offset (draw black line first at width+6, then red on top)
- **Legs**: thick lines, width 16px, color dark navy blue `(20, 20, 120)`, same black outline technique
- **Head**: circle at nose landmark, radius 28px. Fill: black `(15, 15, 15)`. White eye shapes drawn as two ellipses side by side (like the Spiderman mask eyes) — white fill, black outline.
- **Hands/feet**: slightly larger circles at wrist/ankle landmarks, red color
- **Web pattern**: draw thin white lines (`(220, 220, 220)`, 1px) radiating from joint centers across the limb surfaces to suggest the web texture of the suit

**Chromatic aberration effect — avatar only**:
Apply this ONLY to the bounding box region containing the avatar, not the whole frame:
```python
def chromatic_aberration(region, shift=3):
    b, g, r = cv2.split(region)
    rows, cols = region.shape[:2]
    M_r = np.float32([[1, 0, shift],  [0, 1, 0]])
    M_b = np.float32([[1, 0, -shift], [0, 1, 0]])
    r_shifted = cv2.warpAffine(r, M_r, (cols, rows))
    b_shifted = cv2.warpAffine(b, M_b, (cols, rows))
    return cv2.merge([b_shifted, g, r_shifted])
```
Apply on every frame where the avatar is visible. Shift value = 3px.

**Halftone dots on limbs**:
Along each limb line segment, sample points every 12px and draw a small circle (radius 3px) in a slightly lighter red `(230, 80, 80)` to suggest the comic-book halftone texture on the suit.

**Ink splatter accents**:
When the web-shoot gesture is first triggered, draw 5–8 random irregular blob shapes (using `cv2.fillPoly` with randomized polygon points) near the wrist in magenta/pink `(220, 60, 140)` for 8 frames then fade them out. This matches the Spider-Verse ink splatter style.

---

### Web-Shoot Gesture Detection

Detect the **Spiderman web-shoot hand pose** using Holistic hand landmarks. Logic in `utils/gestures.py`:

**Gesture definition** — web-shoot pose is active when ALL of these are true simultaneously:
- Index finger UP: tip (landmark 8) y < PIP (landmark 6) y
- Middle finger DOWN: tip (landmark 12) y > PIP (landmark 10) y
- Ring finger DOWN: tip (landmark 16) y > PIP (landmark 14) y
- Pinky finger UP: tip (landmark 20) y > PIP (landmark 18) y — **wait, pinky is UP**: tip (landmark 20) y < PIP (landmark 18) y
- Thumb: relaxed/ignored (do not check thumb state)

Check this independently for LEFT hand and RIGHT hand. Both can be active simultaneously.

```python
def is_web_shoot_gesture(hand_landmarks):
    lm = hand_landmarks.landmark
    index_up  = lm[8].y  < lm[6].y
    middle_dn = lm[12].y > lm[10].y
    ring_dn   = lm[16].y > lm[14].y
    pinky_up  = lm[20].y < lm[18].y
    return index_up and middle_dn and ring_dn and pinky_up
```

---

### Web Animation

When web-shoot gesture is detected on a hand:

1. **Origin point**: wrist landmark of that hand (converted to pixel coords)
2. **Direction vector**: compute from wrist → middle fingertip (landmark 12):
   ```python
   import math
   dx = lm[12].x - lm[0].x
   dy = lm[12].y - lm[0].y
   angle = math.atan2(dy, dx)
   ```
3. **Web persistence**: the web LINE stays on screen as long as the gesture is held. When gesture is released (hand lowered or fingers change), the web fades out over 10 frames (reduce alpha by 25 each frame).
4. **Web growth**: when gesture is first made, the web endpoint starts at the wrist and extends outward by 18px per frame along the angle direction until it hits the screen edge.
5. **Web drawing style**:
   - Main line: white `(240, 240, 240)`, thickness 2px
   - Secondary lines: 2 thinner lines (1px) offset ±4px perpendicular to the main line, color `(180, 180, 180)` — gives the web a 3-strand rope look
   - Small cross-thread lines: every 20px along the web, draw a short perpendicular line (8px wide, 1px thick, white) to suggest web segments
   - Web tip: small filled circle radius 4px, white
6. **Both hands simultaneously**: maintain separate web state objects for left and right hand. Both can shoot and persist at the same time.
7. **Ink splatter**: trigger the ink splatter accent at web origin point (described above) when gesture first activates.

---

## FILTER 2 — DISCO FILTER

### Overview
The Disco filter uses **MediaPipe SelfieSegmentation** to extract a precise pixel-perfect mask of the user's body. The body is replaced entirely with an animated disco tile effect (glowing colored squares). The background is a procedurally drawn retrofuturistic sunset scene. When the user raises one hand (wrist above shoulder), a disco explosion effect triggers.

---

### Background — Retrofuturistic Sunset Scene

Draw in `assets/backgrounds/retro_sunset.py` using OpenCV drawing only. Style inspired by the reference disco image: vivid orange/pink sunset sky, flat horizon, cinematic retrofuturistic mood.

- **Sky**: horizontal gradient suggestion using stacked thin rectangles from deep blue `(20, 10, 80)` at top transitioning through purple `(100, 20, 120)` → magenta `(180, 40, 100)` → orange `(220, 100, 30)` → yellow-white `(255, 220, 120)` at the horizon. Draw 30 stacked rectangles each 20px tall with incrementally blended colors.
- **Horizon glow**: a wide soft ellipse at horizon center, color `(255, 200, 80)`, filled, blended at 40% alpha
- **Ground/road**: flat dark rectangle bottom third, color `(15, 10, 30)`. Two converging white lines (perspective road lines) meeting at horizon center.
- **Retro grid**: on the ground section, draw a perspective grid — horizontal lines spaced with perspective foreshortening, vertical lines converging to horizon vanishing point. Color: `(80, 0, 120)` purple, 1px thick.
- **Silhouette cityscape**: at the horizon line, draw flat black building silhouettes using `cv2.rectangle` and `cv2.fillPoly` — simple blocky shapes, black fill, no detail.
- Pre-render at **860×620**, cache as NumPy array.

---

### Body Segmentation + Disco Tile Effect

In `filters/disco.py`:

1. **Segmentation**: Run `mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0)` every 2nd frame. Threshold the mask at 0.6 to get a binary body mask. Apply `cv2.GaussianBlur` (kernel 5×5) to the mask edges to get a smooth, crisp anti-aliased outline (not jagged pixels).

2. **Disco tile grid**: Generate a tile grid surface that cycles colors. Each tile is **12×12 pixels**. Tile colors cycle through a palette every few frames:
   ```python
   DISCO_PALETTE = [
       (255, 50,  150),   # hot pink
       (255, 200, 50),    # gold
       (50,  220, 255),   # cyan
       (200, 50,  255),   # purple
       (255, 255, 255),   # white flash
       (255, 100, 50),    # orange
   ]
   ```
   Each tile picks its color based on `(tile_x + tile_y + frame_counter) % len(DISCO_PALETTE)` — this creates a traveling wave of color across the body. Update `frame_counter` every 3 frames to control speed.

3. **Apply tiles to body mask only**:
   - Create the full tile grid as a NumPy array covering the full 640×480 frame
   - Apply the segmentation mask: `tiled_body = np.where(mask[:,:,None] > 0.6, tile_grid, 0)`
   - Composite over the background: background where mask=0, tiled body where mask=1

4. **Glow effect**: After compositing the tiled body, apply a bloom/glow:
   ```python
   blurred = cv2.GaussianBlur(tiled_body_layer, (21, 21), 0)
   glowed  = cv2.addWeighted(tiled_body_layer, 1.0, blurred, 0.6, 0)
   ```
   This makes the disco body appear to emit light.

5. **Body outline**: Draw a crisp 2px outline around the segmentation mask contour using `cv2.findContours` + `cv2.drawContours` in bright white `(255, 255, 255)` at 80% opacity.

---

### Raised Hand Gesture Detection (Disco Trigger)

In `utils/gestures.py`, add:

```python
def is_hand_raised(pose_landmarks):
    """Returns True if either wrist is above the corresponding shoulder."""
    lm = pose_landmarks.landmark
    left_raised  = lm[15].y < lm[11].y   # left wrist above left shoulder
    right_raised = lm[16].y < lm[12].y   # right wrist above right shoulder
    return left_raised or right_raised
```

**Important**: For the disco filter, run a minimal pose detection pass (`mp.solutions.pose.Pose(model_complexity=0)`) alongside segmentation just for gesture detection. This is acceptable because Pose alone is very lightweight. Do NOT use Holistic for the disco filter — only Pose (for gesture) + SelfieSegmentation (for body mask).

**Trigger condition**: gesture must be held for **20 consecutive frames** before triggering the effect (debounce to avoid accidental triggers).

---

### Disco Explosion Effect

Triggered when raised hand gesture is held for 20 frames. All effects drawn on top of the composited frame in `utils/effects.py`:

1. **Disco ball**: 
   - Draw a circle at screen top-center `(430, 60)`, radius 40px
   - Fill with dark gray `(60, 60, 60)`
   - Draw a grid of small colored rectangles (6×6px) across its surface to simulate mirror tiles
   - Each tile color alternates between white, light gray, and a palette color
   - Rotate the tile pattern by incrementing an offset each frame to simulate spinning
   - Draw a thin black circle outline around the ball

2. **Light rays from disco ball**:
   - Draw 12 lines radiating outward from ball center
   - Each line extends 300px from center
   - Colors cycle through hot pink, gold, cyan, white per ray
   - Rotate all rays by 3° per frame
   - Line thickness: 2px, drawn at 60% alpha using `cv2.addWeighted`

3. **Sparkle particles**:
   - On trigger: spawn 40 particles from the user's body center
   - Each particle: small 4-pointed star shape drawn with `cv2.line` (two crossed lines), size 6px
   - Colors: random from DISCO_PALETTE
   - Each particle has random velocity (dx, dy) and drifts upward over time (`dy -= 0.5` per frame)
   - Fade out over 60 frames (reduce alpha over lifetime)
   - Cap at 40 particles total at any time

4. **Background pulse**:
   - For 8 frames after trigger: blend the background with a white overlay at decreasing alpha (start 0.3, decrease by 0.04 per frame) using `cv2.addWeighted`
   - This creates a strobe flash effect on the sunset background

5. **"DISCO!" text flash**:
   - Display the word "DISCO!" for 45 frames after trigger
   - Font: `cv2.putText` with `cv2.FONT_HERSHEY_TRIPLEX`, scale 3.0, thickness 4
   - Color: cycles through DISCO_PALETTE each 8 frames
   - Position: centered horizontally, 1/3 from top of screen
   - Outline: draw same text in black, thickness 7, behind the colored text

6. **Effect duration**: entire effect runs for 120 frames (~4 seconds at 30fps) then fades. If gesture is still held, loop continuously.

---

## RECORDING FEATURE

In `main.py`:

```python
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
writer = cv2.VideoWriter('recording.mp4', fourcc, 30, (860, 620))
```

- Write the final composited frame (what is shown in the main feed) to the writer each frame when recording is active
- Show a red ● REC indicator in the UI panel when recording
- On Stop Recording: call `writer.release()` and print the save path to console
- Save file as `recording_YYYYMMDD_HHMMSS.mp4` using `datetime.now()` for the timestamp

---

## MAIN LOOP STRUCTURE (`main.py`)

```python
while running:
    # 1. Handle Pygame events (button clicks, keyboard, quit)
    # 2. Read frame from OpenCV cap (if camera is on)
    # 3. Flip frame horizontally (mirror mode)
    # 4. Convert BGR to RGB for MediaPipe
    # 5. Run active MediaPipe model on frame
    # 6. Apply exponential smoothing to landmarks
    # 7. Call active filter's render function → returns composited frame (NumPy array)
    # 8. Convert composited frame back to Pygame surface
    # 9. Blit to main feed area of Pygame window
    # 10. Draw UI panel on top
    # 11. If recording: write frame to VideoWriter
    # 12. pygame.display.flip()
    # 13. clock.tick(30)
```

---

## ERROR HANDLING

- If webcam fails to open: show "Camera not found" message in the main feed area, do not crash
- If MediaPipe fails on a frame: skip that frame silently, use cached landmarks from previous frame
- If no person is detected: show a subtle centered text "Step into frame" in the main feed area
- Wrap main loop in try/except, always call `cap.release()` and `pygame.quit()` in finally block

---

## README.md

Include:
- Project description
- Requirements: Python 3.11.9, pip install command
- How to run: `python main.py`
- Controls: keyboard shortcuts (Q to quit, S to start/stop camera, R to start/stop recording, 1 for Spiderman filter, 2 for Disco filter)
- Known limitations on low-end hardware

---

## FINAL CHECKLIST FOR CASCADE

Before finishing, verify:
- [ ] Camera starts instantly on button click (CAP_DSHOW on Windows)
- [ ] No 30-second camera initialization lag
- [ ] Models never load simultaneously
- [ ] Exponential smoothing applied to all landmarks (no jitter)
- [ ] Web persists while gesture held, fades when released
- [ ] Both hands shoot webs independently
- [ ] Disco tiles animate (color wave travels across body)
- [ ] Disco explosion triggers on single raised hand after 20-frame debounce
- [ ] Recording saves with timestamp filename
- [ ] App does not crash if no person is in frame
- [ ] FPS counter visible in UI panel
- [ ] Filter switcher dropdown works correctly
- [ ] All assets drawn procedurally — zero external image files required
