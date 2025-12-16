# Organized Cricket Trajectory Analysis System

This is an organized version of the cricket trajectory analysis system with all useful files in a structured directory layout.

## Directory Structure

```
organized_cricket_system/
├── core/                 # Core analysis modules and 3D visualization engine
├── dashboard/            # Desktop dashboard application (Kivy)
├── web_interface/        # Web-based dashboard (Flask)
├── data/                 # Coordinate data files
└── README.md            # This file
```

## Components

### Core Analysis Engine (/core)
- Contains all the mathematical and analytical modules
- 3D visualization engine ([3d.py](file:///d:/MAJOR_PROJECT/Trajectory_321_TRACK/organized_cricket_system/core/3d.py))
- Ball tracking and detection algorithms
- Mathematical modeling modules (quadFit.py, linReg.py, etc.)

### Desktop Dashboard (/dashboard)
- Kivy-based desktop application
- Data integration module
- 2D visualization components
- Launch scripts

### Web Interface (/web_interface)
- Flask-based web application
- HTML templates
- REST API endpoints
- Launch scripts

### Data (/data)
- All coordinate data files
- Sample datasets for different delivery types
- Your custom coordinate files (GDcoordinates.txt, Shortcoordinates.txt)

## Usage

### Desktop Dashboard
1. Navigate to the dashboard directory
2. Run `python fixed_enhanced_dashboard.py` or use the batch scripts

### Web Interface
1. Navigate to the web_interface directory
2. Run `python simple_app.py`
3. Open browser to http://localhost:5000

## Features
- 2D trajectory visualization
- 3D ball path visualization
- Delivery metrics (speed, length, line)
- Umpiring decision support
- Support for multiple coordinate files
- Both desktop and web interfaces

## File Integration
The system maintains proper integration between components:
- Data files in /data are accessed by modules in /core through /dashboard integration
- Web interface communicates with core modules through REST APIs
- 3D visualization works with any coordinate file by dynamically copying to the expected filename