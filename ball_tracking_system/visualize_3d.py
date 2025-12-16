#!/usr/bin/env python3
"""
3D Visualization Script for Ball Trajectory Coordinates
Visualizes the trajectory coordinates in 3D space
Also saves trajectory graphs and 3D visualization videos
"""

import os
import sys
import argparse
import shutil
import subprocess
import datetime

# Add the core_modules path to system path
sys.path.append(os.path.join(os.path.dirname(__file__), 'core_modules'))

def convert_coordinate_format(input_file, output_file):
    """
    Convert our coordinate format to the format expected by 3d.py
    Our format: x y radius frame_number 0 radius y x 500 400 (10 values)
    Expected format: x.000 y.000 radius.000 frame_number is_bouncing_pt r_new y_new batsman_xmid batsman_ymid (9 values)
    """
    with open(input_file, 'r') as infile, open(output_file, 'w') as outfile:
        for line_num, line in enumerate(infile, 1):
            # Remove arrow and whitespace
            line = line.strip().replace('→', ' ')
            parts = line.split()
            
            if len(parts) >= 9:
                # Extract the values we need
                x = float(parts[0])       # Handle floating point values
                y = float(parts[1])
                radius = float(parts[2])
                frame_number = int(parts[3])
                is_bouncing_pt = int(parts[4])  # This is the bouncing point indicator
                radius2 = float(parts[5]) # This becomes r_new
                y2 = float(parts[6])      # This becomes y_new
                x2 = float(parts[7])      # This becomes batsman_xmid
                # parts[8] should be 500 (will become batsman_ymid)
                # We'll use a fixed value for batsman_ymid as in the working examples
                
                # Convert to expected format with decimals (9 values total)
                formatted_line = f"{x:.3f} {y:.3f} {radius:.3f} {frame_number} {is_bouncing_pt} {radius2:.3f} {y2:.3f} {x2:.3f} 400.0"
                outfile.write(formatted_line + '\n')
            else:
                print(f"Warning: Line {line_num} has insufficient data: {line}")
def visualize_coordinates(coordinate_file, output_dir=None):
    """
    Visualize coordinates in 3D using the existing 3d.py module
    Also saves trajectory graphs
    """
    print(f"Visualizing coordinates from: {coordinate_file}")
    
    # Copy the coordinate file to the expected location for 3d.py
    core_dir = os.path.join(os.path.dirname(__file__), 'core_modules')
    target_file = os.path.join(core_dir, 'coordinates_171124.txt')
    temp_converted_file = os.path.join(core_dir, 'temp_converted_coordinates.txt')
    
    try:
        # Make backup of existing file if it exists
        if os.path.exists(target_file):
            backup_file = os.path.join(core_dir, 'coordinates_171124_backup.txt')
            shutil.copy2(target_file, backup_file)
            print("Created backup of existing coordinates file")
        
        # Convert our coordinate format to the expected format
        print("Converting coordinate format...")
        convert_coordinate_format(coordinate_file, temp_converted_file)
        
        # Debug: Check if the conversion worked
        if os.path.exists(temp_converted_file):
            print(f"Temporary converted file created: {temp_converted_file}")
            # Show first few lines of converted file
            with open(temp_converted_file, 'r') as f:
                lines = f.readlines()
                print("First 3 lines of converted file:")
                for i, line in enumerate(lines[:3]):
                    print(f"  {i+1}: {line.strip()}")
        else:
            print("ERROR: Temporary converted file was not created!")
        
        # Copy the converted file
        shutil.copy2(temp_converted_file, target_file)
        print(f"Copied converted coordinates to {target_file}")
        
        # Debug: Check the final file
        if os.path.exists(target_file):
            print(f"Target file exists: {target_file}")
            # Show first few lines of target file
            with open(target_file, 'r') as f:
                lines = f.readlines()
                print("First 3 lines of target file:")
                for i, line in enumerate(lines[:3]):
                    print(f"  {i+1}: {line.strip()}")
        else:
            print("ERROR: Target file was not created!")
        
        # Clean up temp file
        if os.path.exists(temp_converted_file):
            os.remove(temp_converted_file)
        
        # Run the 3D visualization script
        script_path = os.path.join(core_dir, '3d.py')
        print(f"Launching 3D visualization: {script_path}")
        
        # Run 3d.py in the core_modules directory
        result = subprocess.run([sys.executable, '3d.py'], cwd=core_dir)
        
        if result.returncode == 0:
            print("3D visualization completed successfully")
        else:
            print("3D visualization exited with error")
            
    except Exception as e:
        print(f"Error during visualization: {e}")
    finally:
        # Restore backup if it exists
        backup_file = os.path.join(core_dir, 'coordinates_171124_backup.txt')
        if os.path.exists(backup_file):
            shutil.move(backup_file, target_file)
            print("Restored original coordinates file")
        
        # Clean up temp file if it still exists
        if os.path.exists(temp_converted_file):
            os.remove(temp_converted_file)
        
        # Check if trajectory graph was saved
        vis_dir = os.path.join(os.path.dirname(__file__), 'output_visualizations')
        if os.path.exists(vis_dir):
            files = os.listdir(vis_dir)
            graph_files = [f for f in files if f.startswith('trajectory_graph_') and f.endswith('.png')]
            if graph_files:
                latest_graph = sorted(graph_files)[-1]
                print(f"Trajectory graph saved: {latest_graph}")
            else:
                print("No trajectory graph found")
        else:
            print("Output visualizations directory not found")

def main():
    parser = argparse.ArgumentParser(description='3D Visualization of Ball Trajectory')
    parser.add_argument('coordinate_file', 
                       help='Path to coordinate file to visualize')
    parser.add_argument('--output', '-o',
                       help='Output directory for visualization results')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.coordinate_file):
        print(f"Coordinate file not found: {args.coordinate_file}")
        return
        
    visualize_coordinates(args.coordinate_file, args.output)

if __name__ == "__main__":
    main()