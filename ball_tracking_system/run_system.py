#!/usr/bin/env python3
"""
Ball Tracking System Runner
Processes input videos, extracts ball trajectory coordinates, and generates 3D visualizations
"""

import os
import cv2
import argparse
from datetime import datetime
import subprocess
import sys

class BallTrackingSystem:
    def __init__(self, base_dir):
        self.base_dir = os.path.abspath(base_dir)
        self.input_dir = os.path.join(self.base_dir, 'input_videos')
        self.output_coordinates_dir = os.path.join(self.base_dir, 'output_coordinates')
        self.output_videos_dir = os.path.join(self.base_dir, 'output_videos')
        self.core_modules_dir = os.path.join(self.base_dir, 'core_modules')
        
        # Create directories if they don't exist
        for directory in [self.output_coordinates_dir, self.output_videos_dir]:
            os.makedirs(directory, exist_ok=True)
    
    def process_all_videos(self):
        """Process all videos in the input directory"""
        if not os.path.exists(self.input_dir):
            print(f"Input directory does not exist: {self.input_dir}")
            return
            
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv']
        video_files = [f for f in os.listdir(self.input_dir) 
                      if os.path.splitext(f)[1].lower() in video_extensions]
        
        if not video_files:
            print("No video files found in input directory")
            return
            
        print(f"Found {len(video_files)} video files to process")
        
        for video_file in video_files:
            video_path = os.path.join(self.input_dir, video_file)
            try:
                print(f"\nProcessing: {video_file}")
                self.process_single_video(video_path)
            except Exception as e:
                print(f"Error processing {video_file}: {e}")
                
    def process_single_video(self, video_path):
        """Process a single video file"""
        # Use the simple_ball_tracker.py script to process the video
        tracker_script = os.path.join(self.base_dir, 'simple_ball_tracker.py')
        
        # Run the tracker script with specific video
        cmd = [sys.executable, tracker_script, '--video', video_path, '--output', self.output_coordinates_dir]
        result = subprocess.run(cmd, cwd=self.base_dir)
        
        if result.returncode == 0:
            print(f"Successfully processed: {os.path.basename(video_path)}")
        else:
            print(f"Failed to process: {os.path.basename(video_path)}")
            
    def visualize_trajectory(self, coordinates_file=None):
        """Visualize ball trajectory in 3D"""
        visualize_script = os.path.join(self.base_dir, 'visualize_3d.py')
        
        if coordinates_file:
            # Visualize specific coordinates file
            if os.path.exists(coordinates_file):
                cmd = [sys.executable, visualize_script, coordinates_file]
                subprocess.run(cmd, cwd=self.base_dir)
            else:
                print(f"Coordinates file not found: {coordinates_file}")
        else:
            # Visualize all coordinates files
            if not os.path.exists(self.output_coordinates_dir):
                print("No output coordinates directory found")
                return
                
            coord_files = [f for f in os.listdir(self.output_coordinates_dir) if f.endswith('.txt')]
            if not coord_files:
                print("No coordinates files found for visualization")
                return
                
            for coord_file in coord_files:
                coord_path = os.path.join(self.output_coordinates_dir, coord_file)
                print(f"\nVisualizing: {coord_file}")
                cmd = [sys.executable, visualize_script, coord_path]
                subprocess.run(cmd, cwd=self.base_dir)
                
    def cleanup_temp_files(self):
        """Clean up temporary files"""
        temp_files = [
            os.path.join(self.core_modules_dir, 'temp_converted_coordinates.txt'),
            os.path.join(self.core_modules_dir, 'coordinates_171124_backup.txt')
        ]
        
        for temp_file in temp_files:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                    print(f"Removed temporary file: {temp_file}")
                except Exception as e:
                    print(f"Could not remove {temp_file}: {e}")

def main():
    parser = argparse.ArgumentParser(description='Ball Tracking System')
    parser.add_argument('--mode', '-m', 
                       choices=['process', 'visualize', 'both'],
                       default='both',
                       help='Operation mode: process videos, visualize trajectories, or both')
    parser.add_argument('--video', '-v',
                       help='Process a specific video file')
    parser.add_argument('--coordinates', '-c',
                       help='Visualize a specific coordinates file')
    
    args = parser.parse_args()
    
    # Initialize the system
    system = BallTrackingSystem('.')
    
    try:
        if args.mode in ['process', 'both']:
            if args.video:
                # Process specific video
                video_path = os.path.abspath(args.video)
                if os.path.exists(video_path):
                    system.process_single_video(video_path)
                else:
                    print(f"Video file not found: {video_path}")
            else:
                # Process all videos
                system.process_all_videos()
                
        if args.mode in ['visualize', 'both']:
            if args.coordinates:
                # Visualize specific coordinates
                system.visualize_trajectory(args.coordinates)
            else:
                # Visualize all coordinates
                system.visualize_trajectory()
                
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Clean up temporary files
        system.cleanup_temp_files()

if __name__ == "__main__":
    main()