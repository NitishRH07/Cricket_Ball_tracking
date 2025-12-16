# Integration module for Cricket Analysis Dashboard
# Connects dashboard with existing cricket analysis system

import os
import json
from typing import Dict, List, Tuple, Any

# Define paths to existing system components
OBJECT_DETECTOR_PATH = "../core"
COORDINATES_PATH = "../data"

class CricketDataIntegration:
    def __init__(self):
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.object_detector_path = os.path.join(self.base_path, OBJECT_DETECTOR_PATH)
        self.coordinates_path = os.path.join(self.base_path, COORDINATES_PATH)
    
    def get_available_coordinate_files(self) -> List[str]:
        """Get list of available coordinate files"""
        try:
            files = os.listdir(self.coordinates_path)
            # Include all txt files that contain 'coordinate' in their name
            coord_files = [f for f in files if 'coordinate' in f.lower() and f.endswith('.txt')]
            return sorted(coord_files)  # Sort for consistent ordering
        except Exception as e:
            print(f"Error reading coordinate files: {e}")
            return []
    
    def load_coordinates(self, filename: str) -> List[Dict[str, Any]]:
        """Load coordinate data from file"""
        filepath = os.path.join(self.coordinates_path, filename)
        coordinates = []
        
        try:
            with open(filepath, 'r') as f:
                for line_num, line in enumerate(f):
                    parts = line.strip().split()
                    if len(parts) >= 9:
                        coord_data = {
                            "x": float(parts[0]),
                            "y": float(parts[1]),
                            "r": float(parts[2]),
                            "frame_no": int(parts[3]),
                            "is_bouncing_pt": int(parts[4]),
                            "r_new": float(parts[5]),
                            "y_new": float(parts[6]),
                            "batsman_xmid": float(parts[7]),
                            "batsman_ymid": float(parts[8])
                        }
                        coordinates.append(coord_data)
            return coordinates
        except Exception as e:
            print(f"Error loading coordinates from {filename}: {e}")
            return []
    
    def analyze_trajectory(self, coordinates: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze trajectory data to extract metrics"""
        if not coordinates:
            return {}
        
        # Extract key points
        release_point = coordinates[0]
        bounce_points = [c for c in coordinates if c["is_bouncing_pt"] == 1]
        bounce_point = bounce_points[0] if bounce_points else coordinates[len(coordinates)//2]
        impact_point = coordinates[-1]
        
        # Calculate basic metrics
        speed_estimate = self.calculate_speed(coordinates)
        length_classification = self.classify_length(bounce_point["y_new"])
        line_classification = self.classify_line(bounce_point["x"])
        
        # Return analysis results
        analysis = {
            "speed": f"{speed_estimate:.1f} km/h",
            "length": length_classification,
            "line": line_classification,
            "release_x": release_point["x"],
            "release_y": release_point["y"],
            "bounce_x": bounce_point["x"],
            "bounce_y": bounce_point["y"],
            "impact_x": impact_point["x"],
            "impact_y": impact_point["y"]
        }
        
        return analysis
    
    def calculate_speed(self, coordinates: List[Dict[str, Any]]) -> float:
        """Calculate approximate speed from coordinates"""
        # Simple estimation based on distance and frame count
        if len(coordinates) < 2:
            return 0.0
        
        # Distance estimation (simplified)
        start = coordinates[0]
        end = coordinates[-1]
        distance_pixels = ((end["x"] - start["x"])**2 + (end["y"] - start["y"])**2)**0.5
        
        # Convert to approximate km/h (this is a simplified estimation)
        # In a real system, this would use camera calibration and actual distances
        speed_kmh = min(distance_pixels / len(coordinates) * 50, 200)  # Cap at 200 km/h
        return speed_kmh
    
    def classify_length(self, y_position: float) -> str:
        """Classify delivery length based on y-position (pitch coordinates)"""
        # Based on the coordinate data, y positions typically range from ~200-600
        # Lower values mean closer to bowler's end, higher values closer to batsman's end
        if y_position < 250:
            return "Yorker"
        elif y_position < 300:
            return "Full Length"
        elif y_position < 400:
            return "Good Length"
        elif y_position < 500:
            return "Short Length"
        else:
            return "Bouncer"
    
    def classify_line(self, x_position: float) -> str:
        """Classify delivery line based on x-position (pitch coordinates)"""
        # Based on the coordinate data, x positions typically range from ~400-650
        # Lower values are towards off side, higher values towards leg side
        if x_position < 450:
            return "Off Stump"
        elif x_position < 500:
            return "Middle Stump"
        elif x_position < 550:
            return "Leg Stump"
        elif x_position < 600:
            return "Wide (Leg Side)"
        else:
            return "Wide (Off Side)"

# Example usage
if __name__ == "__main__":
    # Test the integration
    integration = CricketDataIntegration()
    
    # Get available files
    files = integration.get_available_coordinate_files()
    print(f"Available coordinate files: {files}")
    
    # Load and analyze first file if available
    if files:
        coords = integration.load_coordinates(files[0])
        print(f"Loaded {len(coords)} coordinate points")
        
        if coords:
            analysis = integration.analyze_trajectory(coords)
            print("Trajectory Analysis:")
            for key, value in analysis.items():
                print(f"  {key}: {value}")