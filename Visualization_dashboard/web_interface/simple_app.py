# Simplified Flask Web Application for Cricket Analysis Dashboard
# Works like the old dashboard but through web interface

from flask import Flask, render_template, jsonify, send_from_directory
import os
import sys
import threading
import subprocess
import json
import shutil

# Add the project root to the path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
sys.path.append(os.path.join(project_root, 'dashboard'))

from data_integration import CricketDataIntegration
from pitch_visualization import PitchVisualization

app = Flask(__name__)
integration = CricketDataIntegration()
pitch_viz = PitchVisualization()

@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('simple_dashboard.html')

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

@app.route('/visualizations/<path:filename>')
def serve_visualization_files(filename):
    """Serve visualization files"""
    visualizations_dir = os.path.join(os.path.dirname(project_root), 'organized_cricket_system', 'dashboard', 'pitch_visualizations')
    # Fallback to the correct path if the above doesn't work
    if not os.path.exists(visualizations_dir):
        visualizations_dir = os.path.join(project_root, 'dashboard', 'pitch_visualizations')
    return send_from_directory(visualizations_dir, filename)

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
            try:
                shutil.copy2(dest_path, backup_path)
            except PermissionError:
                # File is in use, that's OK
                pass
        
        # Copy the selected file with retry mechanism
        retries = 3
        while retries > 0:
            try:
                shutil.copy2(source_path, dest_path)
                break
            except PermissionError:
                if retries == 1:
                    raise
                retries -= 1
                import time
                time.sleep(0.5)  # Wait half a second before retry
        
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