# Enhanced Cricket Analysis Dashboard

This is an enhanced standalone dashboard application for cricket analysis that integrates with the existing Cricket Ball Trajectory Prediction system.

## Features

- Interactive file selection for coordinate data
- Real-time ball trajectory visualization
- 3D visualization using the existing 3d.py system
- Delivery metrics (speed, line, length)
- Umpiring decision support (LBW, Wide, No-ball, Bouncer)
- User-friendly interface with intuitive controls
- Live data updates

## Installation

1. Ensure you have Python, Kivy, and VPython installed:
   ```
   pip install kivy vpython
   ```

2. No additional setup is required as this dashboard works with the existing system files.

## Usage

### Running the Enhanced Dashboard

On Windows:
```
run_enhanced_dashboard.bat
```

On macOS/Linux:
```
./run_enhanced_dashboard.sh
```

Or directly with Python:
```
python enhanced_dashboard.py
```

## Integration with Existing System

This dashboard is designed to work alongside the existing GUI without modifying any files. It can access data from:

- Ball tracking results
- 3D trajectory analysis
- Umpiring decision algorithms
- Coordinate data files

The integration is handled through the `data_integration.py` module which connects to the existing system components.

## File Structure

```
dashboard/
├── enhanced_dashboard.py          # Main application file
├── enhanced_dashboard_layout.kv   # UI layout definition
├── data_integration.py            # Data integration module
├── run_enhanced_dashboard.bat     # Windows launcher
├── run_enhanced_dashboard.sh      # Unix/Linux launcher
└── README.md                      # This file
```

## How It Works

1. **File Selection**: Choose from available coordinate files in the dropdown
2. **Data Analysis**: Automatically analyzes the selected file and displays metrics
3. **3D Visualization**: Click "Show 3D Visualization" to launch the interactive 3D view
4. **Real-time Updates**: Refresh data at any time with the "Refresh Data" button

## Data Sources

The dashboard can display information from:
- `coordinates.txt` and other coordinate files in the object-detector directory
- 3D trajectory analysis results
- Ball tracking data
- Umpiring decision outputs

## Testing

To test the data integration:
```
python test_integration.py
```

This will verify that the dashboard can successfully connect to the existing system and load coordinate data.

## Troubleshooting

If the dashboard doesn't start:
1. Ensure Kivy and VPython are installed: `pip install kivy vpython`
2. Check that Python is in your PATH
3. Verify no other Kivy applications are running

For issues with data integration, ensure the coordinate files are accessible from the dashboard directory.

For 3D visualization issues:
1. Make sure VPython is properly installed
2. Check that your system supports OpenGL
3. Ensure no other VPython windows are running