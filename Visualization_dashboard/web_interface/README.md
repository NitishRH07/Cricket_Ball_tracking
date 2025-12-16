# Cricket Trajectory Analysis Web Dashboard

A web-based dashboard for analyzing cricket ball trajectories and providing umpiring assistance.

## Features

- Web interface for accessing cricket analysis data
- File selection for different coordinate datasets
- Real-time delivery metrics (speed, length, line)
- Umpiring decision support
- 3D visualization launcher
- Automatic 2D trajectory graph generation
- Interactive and responsive design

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
   python app.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

## Project Structure

```
web_app/
├── app.py              # Flask application
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html     # Main dashboard template
└── README.md          # This file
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