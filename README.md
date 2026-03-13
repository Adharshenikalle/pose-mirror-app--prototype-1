# Pose Mirror App - Spiderman + Disco Filters

A real-time pose tracking application with Spiderman and Disco themed filters, built with Python, OpenCV, MediaPipe, and Pygame.

## Features

### Spiderman Filter
- **Spider-Verse styled avatar**: Comic-book style Spiderman costume with chromatic aberration
- **Web shooting**: Shoot webs from both wrists simultaneously using specific hand gestures
- **Dynamic backgrounds**: Procedurally generated Spider-Verse cityscape
- **Visual effects**: Ink splatter effects, halftone textures, and web animations

### Disco Filter
- **Body segmentation**: Pixel-perfect body extraction using MediaPipe SelfieSegmentation
- **Disco tile effect**: Animated colored tiles that travel across your body
- **Disco explosion**: Trigger spectacular effects by raising your hand
- **Retro aesthetics**: Procedurally drawn retrofuturistic sunset background

### General Features
- **Real-time performance**: Optimized for Intel i3-1125G4 (4 cores, 2.0GHz)
- **Instant camera startup**: No 30-second initialization lag
- **Recording capability**: Save your filtered videos with timestamps
- **Smooth tracking**: Exponential smoothing eliminates landmark jitter

## Requirements

- **Python**: 3.11.9 (exact version required)
- **Operating System**: Windows, macOS, or Linux

## Installation

1. Clone or download the project
2. Navigate to the project directory
3. Install dependencies:

```bash
pip install opencv-python mediapipe pygame numpy
```

## Usage

1. Run the application:
```bash
python main.py
```

2. **Camera Controls**:
   - Click "Start Camera" or press `S` to start the webcam
   - Click "Stop Camera" or press `S` again to stop

3. **Filter Selection**:
   - Use the dropdown menu or press `1` for Spiderman filter
   - Use the dropdown menu or press `2` for Disco filter

4. **Recording**:
   - Click "Start Recording" or press `R` to start recording
   - Click "Stop Recording" or press `R` again to stop
   - Videos are saved as `recording_YYYYMMDD_HHMMSS.mp4`

5. **Quit**: Press `Q` or close the window

## Controls

### Keyboard Shortcuts
- `Q`: Quit application
- `S`: Start/Stop camera
- `R`: Start/Stop recording (when camera is active)
- `1`: Switch to Spiderman filter
- `2`: Switch to Disco filter

### Mouse Controls
- Click buttons in the UI panel for all functions
- Use the filter dropdown to switch between filters

## Gesture Controls

### Spiderman Filter - Web Shooting
Make the web-shoot gesture with either hand:
- **Index finger**: UP
- **Middle finger**: DOWN
- **Ring finger**: DOWN
- **Pinky**: UP
- **Thumb**: Relaxed (ignored)

Both hands can shoot webs simultaneously!

### Disco Filter - Explosion Trigger
Raise either hand above your shoulder and hold for ~20 frames to trigger the disco explosion effect.

## Performance Notes

This application is optimized for low-end hardware:

- **Camera optimization**: Uses CAP_DSHOW on Windows to eliminate initialization lag
- **Model management**: Only one MediaPipe model loads at a time
- **Frame skipping**: Segmentation runs every 2nd frame in Disco filter
- **Resolution limits**: Processing at 640×480 for smooth performance
- **FPS capping**: Maintains 30 FPS for consistent experience

## Project Structure

```
pose_mirror_app/
├── main.py                  # Entry point, Pygame window, UI panel, main loop
├── filters/
│   ├── __init__.py
│   ├── spiderman.py         # Spiderman filter logic
│   └── disco.py             # Disco filter logic
├── utils/
│   ├── __init__.py
│   ├── camera.py            # Webcam initialization and frame capture
│   ├── gestures.py          # Gesture detection logic
│   └── effects.py           # Visual effects (chromatic aberration, particles, etc.)
├── assets/
│   └── backgrounds/
│       ├── cityscape.py     # Spider-Verse cityscape background
│       └── retro_sunset.py  # Retro sunset background
└── README.md
```

## Known Limitations

- Requires a working webcam
- Performance may vary based on hardware capabilities
- MediaPipe models may take a moment to initialize when switching filters
- Best performance achieved in well-lit environments

## Troubleshooting

**Camera not found**: 
- Ensure your webcam is properly connected
- Check if other applications are using the camera
- Try restarting the application

**Poor performance**:
- Close other applications to free up CPU resources
- Ensure good lighting for better pose detection
- Try lowering the resolution in camera settings

**Gestures not detected**:
- Ensure you're well-lit and visible to the camera
- Make clear, distinct hand positions
- Stand at an appropriate distance (3-6 feet from camera)

## License

This project is for educational and personal use.
