# Flask Web Application for Cricket Analysis Dashboard
# Serves the Kivy dashboard through a web interface

import sys
import os
import threading
import subprocess
import json
import shutil
from flask import Flask, render_template, jsonify, send_from_directory

# Add the project root to the path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

from dashboard.data_integration import CricketDataIntegration
from dashboard.pitch_visualization import PitchVisualization

app = Flask(__name__)
integration = CricketDataIntegration()
pitch_viz = PitchVisualization()

# Get the base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_DIR = os.path.join(BASE_DIR, 'dashboard')
VISUALIZATIONS_DIR = os.path.join(os.path.dirname(BASE_DIR), 'dashboard', 'pitch_visualizations')

@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('index.html')

@app.route('/api/files')
def get_files():
    """API endpoint to get available coordinate files"""
    try:
        files = integration.get_available_coordinate_files()
        return jsonify({'files': files})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze/<filename>')
def analyze_file(filename):
    """API endpoint to analyze a specific file"""
    try:
        coordinates = integration.load_coordinates(filename)
        if not coordinates:
            return jsonify({'error': 'Could not load coordinates'}), 404
            
        analysis = integration.analyze_trajectory(coordinates)
        return jsonify({'analysis': analysis})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/visualize/<filename>')
def visualize_file(filename):
    """API endpoint to generate visualization for a file"""
    try:
        # Load coordinates
        coordinates = integration.load_coordinates(filename)
        if not coordinates:
            return jsonify({'error': 'Could not load coordinates'}), 404
            
        # Generate visualization
        image_path = pitch_viz.generate_pitch_graph(coordinates, filename)
        
        # Return the relative path for web access
        # The image is served from /visualizations/ endpoint
        image_filename = os.path.basename(image_path)
        return jsonify({'image_path': f'/visualizations/{image_filename}'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/dashboard/<path:filename>')
def serve_dashboard_files(filename):
    """Serve static files from the dashboard directory"""
    return send_from_directory(DASHBOARD_DIR, filename)

@app.route('/visualizations/<path:filename>')
def serve_visualization_files(filename):
    """Serve visualization files"""
    return send_from_directory(VISUALIZATIONS_DIR, filename)

@app.route('/launch-3d/<filename>')
def launch_3d_visualization(filename):
    """Launch the 3D visualization for a specific file"""
    try:
        # Copy the selected file to the object-detector directory
        source_path = os.path.join(integration.coordinates_path, filename)
        dest_path = os.path.join(integration.object_detector_path, "coordinates_171124.txt")
        
        # Make backup if needed
        backup_path = os.path.join(integration.object_detector_path, "coordinates_171124_backup.txt")
        if os.path.exists(dest_path) and not os.path.exists(backup_path):
            shutil.copy2(dest_path, backup_path)
        
        # Copy the selected file
        shutil.copy2(source_path, dest_path)
        
        # Launch 3D visualization in a separate thread
        def run_3d():
            try:
                script_path = os.path.join(integration.object_detector_path, "3d.py")
                # Use the object-detector directory as the working directory
                subprocess.run([sys.executable, script_path], 
                             cwd=integration.object_detector_path)
            except Exception as e:
                print(f"Error running 3D visualization: {e}")
        
        thread = threading.Thread(target=run_3d)
        thread.daemon = True
        thread.start()
        
        return jsonify({'message': '3D visualization launched successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)