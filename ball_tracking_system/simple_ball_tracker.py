#!/usr/bin/env python3
"""
Simple Ball Tracking Script
Processes input videos and extracts ball trajectory coordinates for 3D visualization
"""

import os
import cv2
import argparse
from datetime import datetime

class SimpleBallTracker:
    def __init__(self):
        pass        
    def detect_ball_in_frame(self, frame):
        """
        Simple ball detection using color thresholding
        This is a placeholder implementation - in a real system, 
        you would use more sophisticated detection algorithms
        """
        # Convert to HSV color space for better color detection
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Define range for red color (cricket ball)
        # Note: Red wraps around in HSV, so we need two ranges
        lower_red1 = (0, 50, 50)
        upper_red1 = (10, 255, 255)
        lower_red2 = (170, 50, 50)
        upper_red2 = (180, 255, 255)
        
        # Create masks for red color
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = cv2.bitwise_or(mask1, mask2)
        
        # Apply some morphological operations to clean up the mask
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Find the largest contour (assuming it's the ball)
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            if cv2.contourArea(largest_contour) > 100:  # Minimum area threshold
                # Get bounding circle
                (x, y), radius = cv2.minEnclosingCircle(largest_contour)
                center = (int(x), int(y))
                radius = int(radius)
                return (center[0], center[1], radius)
        
        return None

    def process_video(self, video_path, output_dir):
        """
        Process a single video file and extract ball coordinates
        """
        print(f"Processing video: {video_path}")
        
        # Extract video name without extension
        video_name = os.path.splitext(os.path.basename(video_path))[0]
        
        # Open video file
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"Error: Could not open video {video_path}")
            return None
            
        frame_count = 0
        coordinates = []
        
        # Process each frame
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Detect ball in frame
            ball_position = self.detect_ball_in_frame(frame)
            if ball_position:
                x, y, radius = ball_position
                
                # For simplicity, we're using dummy values for other parameters
                # In a real implementation, these would be calculated
                frame_no = frame_count
                is_bouncing_pt = 0  # Will be determined by tracking logic
                r_new = radius
                y_new = y
                batsman_xmid = 500  # Dummy value
                batsman_ymid = 400  # Dummy value
                
                coord_data = {
                    'x': x,
                    'y': y,
                    'r': radius,
                    'frame_no': frame_no,
                    'is_bouncing_pt': is_bouncing_pt,
                    'r_new': r_new,
                    'y_new': y_new,
                    'batsman_xmid': batsman_xmid,
                    'batsman_ymid': batsman_ymid
                }
                coordinates.append(coord_data)
                
            frame_count += 1
            
            # Print progress
            if frame_count % 30 == 0:
                print(f"Processed {frame_count} frames...")
        
        cap.release()
        
        if not coordinates:
            print("No ball coordinates detected in video")
            return None
            
        # Save coordinates to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"coordinates_{video_name}_{timestamp}.txt"
        output_path = os.path.join(output_dir, output_filename)
        
        # Save coordinates in the required format
        try:
            with open(output_path, 'w') as f:
                for coord in coordinates:
                    f.write(f"{coord['x']} {coord['y']} {coord['r']} {coord['frame_no']} "
                           f"{coord['is_bouncing_pt']} {coord['r_new']} {coord['y_new']} "
                           f"{coord['batsman_xmid']} {coord['batsman_ymid']}\n")
            print(f"Coordinates saved to: {output_path}")
            return output_path
        except Exception as e:
            print(f"Error saving coordinates: {e}")
            return None

    def process_video_with_overlay(self, video_path, output_dir, output_video_dir=None):
        """
        Process a single video file, extract ball coordinates, and optionally generate 
        output video with overlaid trajectory data
        
        Args:
            video_path (str): Path to input video file
            output_dir (str): Directory to save coordinate files
            output_video_dir (str, optional): Directory to save output video with overlay
            
        Returns:
            tuple: (coordinate_file_path, output_video_path or None)
        """
        print(f"Processing video with overlay: {video_path}")
        
        # Extract video name without extension
        video_name = os.path.splitext(os.path.basename(video_path))[0]
        
        # Open video file
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"Error: Could not open video {video_path}")
            return None, None
            
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Setup video writer if output directory is provided
        video_writer = None
        output_video_path = None
        if output_video_dir:
            os.makedirs(output_video_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_video_filename = f"tracked_{video_name}_{timestamp}.mp4"
            output_video_path = os.path.join(output_video_dir, output_video_filename)
            
            # Initialize video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video_writer = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))
            
            if not video_writer.isOpened():
                print(f"Warning: Could not initialize video writer for {output_video_path}")
                video_writer = None
                output_video_path = None
        
        frame_count = 0
        coordinates = []
        previous_positions = []  # Store previous ball positions for trail effect
        
        # Process each frame
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Create a copy of the frame for overlay
            display_frame = frame.copy()
            
            # Detect ball in frame
            ball_position = self.detect_ball_in_frame(frame)
            if ball_position:
                x, y, radius = ball_position
                
                # For simplicity, we're using dummy values for other parameters
                # In a real implementation, these would be calculated
                frame_no = frame_count
                is_bouncing_pt = 0  # Will be determined by tracking logic
                r_new = radius
                y_new = y
                batsman_xmid = 500  # Dummy value
                batsman_ymid = 400  # Dummy value
                
                coord_data = {
                    'x': x,
                    'y': y,
                    'r': radius,
                    'frame_no': frame_no,
                    'is_bouncing_pt': is_bouncing_pt,
                    'r_new': r_new,
                    'y_new': y_new,
                    'batsman_xmid': batsman_xmid,
                    'batsman_ymid': batsman_ymid
                }
                coordinates.append(coord_data)
                
                # Store position for trail effect (limit to last 10 positions)
                previous_positions.append((x, y))
                if len(previous_positions) > 10:
                    previous_positions.pop(0)
                
                # Draw circle around detected ball
                cv2.circle(display_frame, (x, y), radius, (0, 0, 255), 2)  # Red circle
                cv2.circle(display_frame, (x, y), 2, (0, 255, 0), -1)     # Green center point
                
                # Draw crosshair at ball center
                cv2.line(display_frame, (x-10, y), (x+10, y), (0, 255, 0), 1)
                cv2.line(display_frame, (x, y-10), (x, y+10), (0, 255, 0), 1)
                
                # Draw trail of previous positions
                for i, pos in enumerate(previous_positions[:-1]):  # Skip the current position
                    alpha = 0.3 + 0.7 * (i / len(previous_positions))  # Fade effect
                    cv2.circle(display_frame, pos, max(1, radius//3), (255, 255, 0), -1)  # Yellow trail
                    
                # Add text annotation
                cv2.putText(display_frame, f"Ball: ({x},{y})", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                cv2.putText(display_frame, f"Radius: {radius}", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Add frame counter
            cv2.putText(display_frame, f"Frame: {frame_count}", (width-150, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Write frame to output video if writer is available
            if video_writer:
                video_writer.write(display_frame)
                
            frame_count += 1
            
            # Print progress
            if frame_count % 30 == 0:
                print(f"Processed {frame_count} frames...")
        
        # Cleanup
        cap.release()
        if video_writer:
            video_writer.release()
        
        if not coordinates:
            print("No ball coordinates detected in video")
            return None, output_video_path
            
        # Save coordinates to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"coordinates_{video_name}_{timestamp}.txt"
        output_path = os.path.join(output_dir, output_filename)
        
        # Save coordinates in the required format
        try:
            with open(output_path, 'w') as f:
                for coord in coordinates:
                    f.write(f"{coord['x']} {coord['y']} {coord['r']} {coord['frame_no']} "
                           f"{coord['is_bouncing_pt']} {coord['r_new']} {coord['y_new']} "
                           f"{coord['batsman_xmid']} {coord['batsman_ymid']}\n")
            print(f"Coordinates saved to: {output_path}")
        except Exception as e:
            print(f"Error saving coordinates: {e}")
            return None, output_video_path
            
        return output_path, output_video_path
def main():
    parser = argparse.ArgumentParser(description='Simple Ball Tracking System')
    parser.add_argument('--input', '-i', 
                       default='input_videos',
                       help='Input directory containing videos (default: input_videos)')
    parser.add_argument('--output', '-o',
                       default='output_coordinates',
                       help='Output directory for coordinates (default: output_coordinates)')
    parser.add_argument('--output-videos', '-ov',
                       help='Output directory for videos with overlays (optional)')
    parser.add_argument('--video', '-v',
                       help='Process a specific video file')
    
    args = parser.parse_args()
    
    # Resolve paths
    input_dir = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output)
    output_video_dir = os.path.abspath(args.output_videos) if args.output_videos else None
    
    # Create output directories if they don't exist
    os.makedirs(output_dir, exist_ok=True)
    if output_video_dir:
        os.makedirs(output_video_dir, exist_ok=True)
    
    # Initialize tracker
    tracker = SimpleBallTracker()
    
    if args.video:
        # Process specific video
        video_path = os.path.abspath(args.video)
        if os.path.exists(video_path):
            if output_video_dir:
                coord_file, video_file = tracker.process_video_with_overlay(video_path, output_dir, output_video_dir)
                if video_file:
                    print(f"Output video saved to: {video_file}")
            else:
                tracker.process_video(video_path, output_dir)
        else:
            print(f"Video file not found: {video_path}")
    else:
        # Process all videos in input directory
        if not os.path.exists(input_dir):
            print(f"Input directory does not exist: {input_dir}")
            return
            
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv']
        video_files = [f for f in os.listdir(input_dir) 
                      if os.path.splitext(f)[1].lower() in video_extensions]
        
        if not video_files:
            print("No video files found in input directory")
            return
            
        print(f"Found {len(video_files)} video files to process")
        
        for video_file in video_files:
            video_path = os.path.join(input_dir, video_file)
            try:
                if output_video_dir:
                    coord_file, video_file_out = tracker.process_video_with_overlay(video_path, output_dir, output_video_dir)
                    if video_file_out:
                        print(f"Output video saved to: {video_file_out}")
                    if coord_file:
                        print(f"Successfully processed: {video_file}")
                else:
                    output_file = tracker.process_video(video_path, output_dir)
                    if output_file:
                        print(f"Successfully processed: {video_file}")
            except Exception as e:
                print(f"Error processing {video_file}: {e}")
if __name__ == "__main__":
    main()