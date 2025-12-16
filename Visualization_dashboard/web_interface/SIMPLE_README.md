# Simple Cricket Trajectory Analysis Web Dashboard

A simplified web-based dashboard for analyzing cricket ball trajectories, designed to work like the old dashboard but through a web interface.

## Features

- Web interface similar to the old Kivy dashboard
- File selection for different coordinate datasets
- Real-time delivery metrics (speed, length, line)
- Umpiring decision support
- Automatic 2D trajectory graph generation
- 3D visualization launcher
- Simple and clean design

## Installation

1. Navigate to the web_app directory:
   ```
   cd web_app
   ```

2. Install required packages:
   ```
   pip install -r requirements.txt
   ```

## Usage

1. Start the Flask server:
   ```
   python simple_app.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

## Project Structure

```
web_app/
├── simple_app.py           # Simplified Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   └── simple_dashboard.html  # Main dashboard template
└── README.md              # This file
```

## API Endpoints

- `GET /` - Serve the main dashboard
- `GET /api/files` - Get list of available coordinate files
- `GET /api/analyze/<filename>` - Analyze a specific coordinate file
- `GET /api/visualize/<filename>` - Generate 2D trajectory graph for a file
- `GET /launch-3d/<filename>` - Launch 3D visualization for a file
- `GET /visualizations/<filename>` - Serve generated visualization images

## Integration

The web dashboard integrates with the existing cricket analysis system through the data_integration module, providing access to:

- Coordinate data files
- Trajectory analysis
- 2D graph generation
- 3D visualization launcher

## Requirements

- Python 3.7+
- Flask
- Access to the cricket-umpire-assistance project structure
- Kivy (for 3D visualization)
- Matplotlib (for data visualization)