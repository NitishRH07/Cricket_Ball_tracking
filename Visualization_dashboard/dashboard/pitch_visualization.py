# Visualization Module for Cricket Analysis Dashboard
# Generates pitch length graphs for coordinate files

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os
import sys
from typing import List, Dict, Any

# Add the project root to the path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

from data_integration import CricketDataIntegration

class PitchVisualization:
    def __init__(self):
        self.integration = CricketDataIntegration()
    
    def generate_pitch_graph(self, coordinates: List[Dict[str, Any]], filename: str) -> str:
        """
        Generate a pitch visualization graph for the given coordinates
        Returns the path to the saved image
        """
        # Create figure and axis
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Draw cricket pitch
        self._draw_pitch(ax)
        
        # Plot ball trajectory
        self._plot_trajectory(ax, coordinates)
        
        # Highlight key points
        self._highlight_key_points(ax, coordinates)
        
        # Add title and labels
        ax.set_title(f'Ball Trajectory - {filename}', fontsize=16, pad=20)
        ax.set_xlabel('Width (pixels)', fontsize=12)
        ax.set_ylabel('Length (pixels)', fontsize=12)
        
        # Save the plot
        output_path = os.path.join(self.integration.base_path, 'pitch_visualizations')
        if not os.path.exists(output_path):
            os.makedirs(output_path)
        
        image_filename = f"{os.path.splitext(filename)[0]}_pitch.png"
        full_path = os.path.join(output_path, image_filename)
        plt.savefig(full_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return full_path
    
    def _draw_pitch(self, ax):
        """Draw the cricket pitch with stumps and creases"""
        # Pitch dimensions (based on coordinate data range)
        pitch_width = 800
        pitch_length = 700
        
        # Draw pitch surface
        ax.add_patch(patches.Rectangle((300, 100), pitch_width, pitch_length, 
                                     linewidth=2, edgecolor='brown', facecolor='#f0e68c'))
        
        # Draw crease lines
        # Bowling crease
        ax.plot([300, 1100], [150, 150], 'white', linewidth=3)
        # Batting crease
        ax.plot([300, 1100], [750, 750], 'white', linewidth=3)
        
        # Draw stumps at bowling end
        stump_positions = [680, 700, 720]  # X positions for 3 stumps
        for x_pos in stump_positions:
            ax.plot([x_pos, x_pos], [150, 220], 'white', linewidth=4)
        
        # Draw stumps at batting end
        for x_pos in stump_positions:
            ax.plot([x_pos, x_pos], [750, 820], 'white', linewidth=4)
        
        # Set axis limits
        ax.set_xlim(250, 1150)
        ax.set_ylim(100, 850)
        ax.invert_yaxis()  # Invert y-axis to match coordinate system
    
    def _plot_trajectory(self, ax, coordinates: List[Dict[str, Any]]):
        """Plot the ball trajectory on the pitch"""
        x_coords = [point['x'] for point in coordinates]
        y_coords = [point['y'] for point in coordinates]
        
        # Plot trajectory line
        ax.plot(x_coords, y_coords, 'red', linewidth=2, alpha=0.7)
        
        # Plot trajectory points
        ax.scatter(x_coords, y_coords, c='red', s=20, alpha=0.8)
    
    def _highlight_key_points(self, ax, coordinates: List[Dict[str, Any]]):
        """Highlight key points in the trajectory"""
        # Release point (first point)
        release_point = coordinates[0]
        ax.scatter(release_point['x'], release_point['y'], c='blue', s=100, 
                  marker='o', edgecolors='black', linewidth=1, label='Release Point')
        
        # Bounce point (if exists)
        bounce_points = [c for c in coordinates if c["is_bouncing_pt"] == 1]
        if bounce_points:
            bounce_point = bounce_points[0]
            ax.scatter(bounce_point['x'], bounce_point['y'], c='green', s=100, 
                      marker='s', edgecolors='black', linewidth=1, label='Bounce Point')
        
        # Impact point (last point)
        impact_point = coordinates[-1]
        ax.scatter(impact_point['x'], impact_point['y'], c='orange', s=100, 
                  marker='^', edgecolors='black', linewidth=1, label='Impact Point')
        
        # Add legend
        ax.legend(loc='upper right')
    
    def generate_all_visualizations(self):
        """Generate visualizations for all available coordinate files"""
        files = self.integration.get_available_coordinate_files()
        visualization_paths = []
        
        for filename in files:
            try:
                coordinates = self.integration.load_coordinates(filename)
                if coordinates:
                    image_path = self.generate_pitch_graph(coordinates, filename)
                    visualization_paths.append({
                        'filename': filename,
                        'image_path': image_path
                    })
            except Exception as e:
                print(f"Error generating visualization for {filename}: {e}")
        
        return visualization_paths

# Example usage
if __name__ == "__main__":
    viz = PitchVisualization()
    paths = viz.generate_all_visualizations()
    print("Generated visualizations:")
    for item in paths:
        print(f"  {item['filename']} -> {item['image_path']}")