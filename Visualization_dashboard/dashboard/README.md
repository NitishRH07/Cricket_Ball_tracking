# Cricket Analysis Dashboard

This is a standalone dashboard application for cricket analysis that integrates with the existing Cricket Ball Trajectory Prediction system.

## Features

- Real-time ball trajectory visualization
- Delivery metrics (speed, line, length)
- Umpiring decision support (LBW, Wide, No-ball)
- Interactive pitch visualization
- Export capabilities for reports

## Installation

1. Ensure you have Python and Kivy installed:
   ```
   pip install kivy
   ```

2. No additional setup is required as this dashboard works with the existing system files.

## Usage

### Running the Dashboard

On Windows:
```
run_dashboard.bat
```

On macOS/Linux:
```
./run_dashboard.sh
```

Or directly with Python:
```
python dashboard.py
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
├── dashboard.py          # Main application file
├── dashboard/
│   └── dashboard_layout.kv   # UI layout definition
├── run_dashboard.bat     # Windows launcher
├── run_dashboard.sh      # Unix/Linux launcher
└── README.md            # This file
```

## Customization

To customize the dashboard:

1. Modify `dashboard_layout.kv` to change the UI appearance
2. Update `dashboard.py` to add new features or data sources
3. The dashboard maintains compatibility with existing coordinate and analysis files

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
1. Ensure Kivy is installed: `pip install kivy`
2. Check that Python is in your PATH
3. Verify no other Kivy applications are running

For issues with data integration, ensure the coordinate files are accessible from the dashboard directory.