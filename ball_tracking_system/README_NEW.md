# Ball Tracking System

A complete system for processing cricket videos, extracting ball trajectory coordinates, and visualizing them in 3D.

## Directory Structure

```
ball_tracking_system/
├── input_videos/              # Place your cricket videos here
├── output_coordinates/        # Extracted trajectory coordinates saved here
├── output_videos/             # Processed output videos will be saved here
├── core_modules/             # Core processing modules from cricket-umpire-assistance
├── simple_ball_tracker.py    # Basic color-based ball tracking script
├── advanced_ball_tracker.py   # Advanced YOLO-based ball tracking script
├── visualize_3d.py           # 3D visualization script
├── run_system.py             # Unified system runner
├── run_system.bat            # Windows batch script to run the system
└── README.md                 # This file
```

## How to Use

### 1. Setup
1. Place your cricket videos in the `input_videos` folder
2. Supported video formats: MP4, AVI, MOV, MKV, WMV

### 2. Process Videos
Run the ball tracking system in one of these ways:

**Option A: Process all videos and visualize results**
```
python run_system.py
```

**Option B: Process all videos only**
```
python run_system.py --mode process
```

**Option C: Visualize trajectories only**
```
python run_system.py --mode visualize
```

**Option D: Process a specific video**
```
python run_system.py --mode process --video path/to/your/video.mp4
```

**Option E: Process videos with overlay output**
```
python simple_ball_tracker.py --output-videos output_videos
```

**Option F: Process videos with advanced YOLO tracking**
```
python advanced_ball_tracker.py --output-videos output_videos
```

**Option G: Visualize a specific coordinate file**
```
python run_system.py --mode visualize --coordinates path/to/coordinate_file.txt
```

**Option H: Windows users can double-click**
```
run_system.bat
```

### 3. View Results
1. Check the `output_coordinates` folder for extracted trajectory data
2. Each processed video creates a timestamped coordinate file
3. Coordinate files are in the format: `coordinates_video_name_timestamp.txt`

### 4. Output Videos with Overlays (Optional)
To generate videos with overlaid ball tracking data:
```
python simple_ball_tracker.py --output-videos output_videos
```

This will create processed videos in the `output_videos` directory with:
- Red circles marking detected ball positions
- Green crosshairs at ball centers
- Yellow trail showing recent ball positions
- Frame counter and ball position annotations

### 5. Advanced YOLO-Based Tracking
For more accurate ball detection, use the advanced tracker:
```
python advanced_ball_tracker.py --output-videos output_videos
```

This uses a trained YOLO model for superior ball detection accuracy with:
- Deep learning-based object detection
- Better handling of varying lighting conditions
- More robust tracking across frames
- Automatic bounce detection

### 6. 3D Visualization
The system automatically generates 3D visualizations when running in "both" mode (default). To manually visualize a trajectory:

```
python visualize_3d.py path/to/coordinate_file.txt
```

Or use the unified system runner:
```
python run_system.py --mode visualize --coordinates path/to/coordinate_file.txt
```

The 3D visualization will show:
- Red spheres: Detected ball positions
- Blue spheres: Predicted ball positions
- Umpiring decisions (LBW, Wide, No-ball, Bouncer)
- Ball speed estimation

## Output Format
Each coordinate file contains rows with the following data:
```
x y r frame_no is_bouncing_pt r_new y_new batsman_xmid batsman_ymid
```

Where:
- `x`, `y`: Ball position coordinates
- `r`: Ball radius
- `frame_no`: Frame number
- `is_bouncing_pt`: 1 if this is a bounce point, 0 otherwise
- `r_new`: Adjusted radius
- `y_new`: Adjusted Y coordinate
- `batsman_xmid`, `batsman_ymid`: Batsman position (dummy values in current implementation)

## Requirements
- Python 3.7+
- OpenCV (cv2)
- NumPy
- Ultralytics YOLO
- The core modules from cricket-umpire-assistance project

## Notes
- The current implementation uses simplified ball detection
- For production use, you may need to enhance the ball detection algorithm
- 3D visualization uses the existing 3d.py module from the original project
- Coordinate files are compatible with the existing visualization tools