#!/usr/bin/env python3
"""
Advanced Ball Tracking Script using YOLO
Processes input videos using YOLO object detection for more accurate ball tracking
"""

import os
import cv2
import math
import time
from collections import deque
from datetime import datetime
from ultralytics import YOLO
import argparse

def angle_between_lines(m1, m2=1):
    if m1 != -1/m2:
        angle = math.degrees(math.atan(abs((m2 - m1) / (1 + m1 * m2))))
        return angle
    else:
        return 90.0

class FixedSizeQueue:
    def __init__(self, max_size):
        self.queue = deque(maxlen=max_size)
    
    def add(self, item):
        self.queue.append(item)
    
    def pop(self):
        if len(self.queue) > 0:
            self.queue.popleft()
        
    def clear(self):
        self.queue.clear()

    def get_queue(self):
        return self.queue
    
    def __len__(self):
        return len(self.queue)

class AdvancedBallTracker:
    def __init__(self, model_path):
        """
        Initialize the advanced ball tracker with YOLO model
        
        Args:
            model_path (str): Path to the trained YOLO model file
        """
        self.model = YOLO(model_path)
        print(f"Loaded YOLO model from: {model_path}")
        
    def detect_ball_in_frame(self, frame):
        """
        Detect ball in frame using YOLO object detection
        
        Args:
            frame: Video frame to process
            
        Returns:
            tuple: (centroid_x, centroid_y, ball_size) or None if no ball detected
        """
        try:
            # Run object detection with tracking
            results = self.model.track(frame, persist=True, conf=0.35, verbose=False)
            
            # Extract bounding boxes
            boxes = results[0].boxes if results and len(results) > 0 else None
            if boxes is not None and hasattr(boxes, 'xyxy') and boxes.xyxy is not None:
                box = boxes.xyxy
                rows, _ = box.shape if box is not None else (0, 0)
                if len(box) != 0:
                    # Take the first detected object (assuming it's the ball)
                    x1, y1, x2, y2 = box[0]
                    x1, y1, x2, y2 = x1.item(), y1.item(), x2.item(), y2.item()
                    
                    # Calculate centroid
                    centroid_x = float((x1 + x2) / 2)
                    centroid_y = float((y1 + y2) / 2)
                    
                    # Calculate ball size (average of width and height)
                    ball_width = abs(x2 - x1)
                    ball_height = abs(y2 - y1)
                    ball_size = float((ball_width + ball_height) / 2)
                    
                    return (centroid_x, centroid_y, ball_size)
        except Exception as e:
            print(f"Error in ball detection: {e}")
            
        return None
    
    def process_video(self, video_path, output_dir, output_video_dir=None):
        """
        Process a single video file using YOLO ball detection
        
        Args:
            video_path (str): Path to input video file
            output_dir (str): Directory to save coordinate files
            output_video_dir (str, optional): Directory to save output video with overlay
            
        Returns:
            tuple: (coordinate_file_path, output_video_path or None)
        """
        print(f"Processing video with YOLO: {video_path}")
        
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
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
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
        
        # Initialize tracking variables
        frame_count = 0
        coordinates_data = []
        centroid_history = FixedSizeQueue(10)
        start_time = time.time()
        interval = 0.6
        prev_frame_time = 0
        new_frame_time = 0
        angle = 0
        prev_centroid = None
        
        # Process each frame
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            frame_count += 1
            current_time_seconds = frame_count / fps if fps > 0 else 0
            time_remaining = duration - current_time_seconds if duration > 0 else 0
            
            new_frame_time = time.time()
            fps_display = 1/(new_frame_time-prev_frame_time) if (new_frame_time-prev_frame_time) > 0 else 0
            prev_frame_time = new_frame_time
            fps_display = int(fps_display) if fps_display > 0 else 0
            
            current_time = time.time()
            if current_time - start_time >= interval and len(centroid_history) > 0:
                centroid_history.pop()
                start_time = current_time
                
            # Create a copy of the frame for overlay
            display_frame = frame.copy()
            
            # Detect ball in frame using YOLO
            ball_data = self.detect_ball_in_frame(frame)
            bounce_detected = 0
            distance = 0.0
            
            if ball_data:
                centroid_x, centroid_y, ball_size = ball_data
                
                # Calculate distance from previous position
                if prev_centroid is not None:
                    distance = math.sqrt((centroid_x - prev_centroid[0])**2 + (centroid_y - prev_centroid[1])**2)
                
                # Add to history
                centroid_history.add((int(centroid_x), int(centroid_y)))
                
                # Draw detection on frame
                cv2.circle(display_frame, (int(centroid_x), int(centroid_y)), radius=3, color=(0, 0, 255), thickness=-1)
                
                # Draw trail of previous positions
                if len(centroid_history) > 1:
                    centroid_list = list(centroid_history.get_queue())
                    for i in range(1, len(centroid_history)):
                        cv2.line(display_frame, centroid_history.get_queue()[i-1], centroid_history.get_queue()[i], (255, 0, 0), 4)
                
                # Calculate angle and future positions if we have enough history
                if len(centroid_history) > 1:
                    centroid_list = list(centroid_history.get_queue())
                    x_diff = centroid_list[-1][0] - centroid_list[-2][0]
                    y_diff = centroid_list[-1][1] - centroid_list[-2][1]
                    
                    if x_diff != 0:
                        m1 = y_diff / x_diff
                        if m1 == 1:
                            angle = 90
                        elif m1 != 0:
                            angle = 90 - angle_between_lines(m1)
                        
                        # Check for bounce
                        if angle >= 45:
                            bounce_detected = 1
                            print(f"Ball bounced at frame {frame_count}")
                    
                    # Predict future positions
                    future_positions = [centroid_list[-1]]
                    for i in range(1, 5):
                        future_positions.append(
                            (
                                centroid_list[-1][0] + x_diff * i,
                                centroid_list[-1][1] + y_diff * i
                            )
                        )
                    
                    # Draw future positions
                    for i in range(1, len(future_positions)):
                        cv2.line(display_frame, future_positions[i-1], future_positions[i], (0, 255, 0), 4)
                        cv2.circle(display_frame, future_positions[i], radius=3, color=(0, 0, 255), thickness=-1)
                
                # Save coordinates data
                coordinates_data.append({
                    'x': centroid_x,
                    'y': centroid_y,
                    'size': ball_size,
                    'frame': frame_count,
                    'bounce': bounce_detected,
                    'time': time_remaining,
                    'distance': distance
                })
                prev_centroid = (centroid_x, centroid_y)
            
            # Add text annotations
            text = "Angle: {:.2f} degrees".format(angle)
            cv2.putText(display_frame, text, (20, 20), cv2.FONT_HERSHEY_PLAIN, 1, (255, 0, 0), 2)
            cv2.putText(display_frame, f'FPS: {fps_display}', (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
            cv2.putText(display_frame, f'Frame: {frame_count}', (width-150, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Write frame to output video if writer is available
            if video_writer:
                video_writer.write(display_frame)
                
            # Print progress
            if frame_count % 30 == 0:
                print(f"Processed {frame_count} frames...")
        
        # Cleanup
        cap.release()
        if video_writer:
            video_writer.release()
        
        if not coordinates_data:
            print("No ball coordinates detected in video")
            return None, output_video_path
            
        # Save coordinates to file in the format compatible with 3D visualization
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"coordinates_{video_name}_{timestamp}.txt"
        output_path = os.path.join(output_dir, output_filename)
        
        # Save coordinates in the required format for 3D visualization
        try:
            with open(output_path, 'w') as f:
                for coord in coordinates_data:
                    # Format: x y r frame_no is_bouncing_pt r_new y_new batsman_xmid batsman_ymid
                    # Using dummy values for batsman position as in the original format
                    f.write(f"{coord['x']:.3f} {coord['y']:.3f} {coord['size']:.3f} {coord['frame']} "
                           f"{coord['bounce']} {coord['size']:.3f} {coord['y']:.3f} 500.0 400.0\n")
            print(f"Coordinates saved to: {output_path}")
        except Exception as e:
            print(f"Error saving coordinates: {e}")
            return None, output_video_path
            
        return output_path, output_video_path

def main():
    parser = argparse.ArgumentParser(description='Advanced Ball Tracking System using YOLO')
    parser.add_argument('--input', '-i', 
                       default='input_videos',
                       help='Input directory containing videos (default: input_videos)')
    parser.add_argument('--output', '-o',
                       default='output_coordinates',
                       help='Output directory for coordinates (default: output_coordinates)')
    parser.add_argument('--output-videos', '-ov',
                       help='Output directory for videos with overlays (optional)')
    parser.add_argument('--model', '-m',
                       default='runs/detect/train5/weights/best.pt',
                       help='Path to YOLO model file (default: runs/detect/train5/weights/best.pt)')
    parser.add_argument('--video', '-v',
                       help='Process a specific video file')
    
    args = parser.parse_args()
    
    # Resolve paths
    input_dir = os.path.abspath(args.input) if not args.video else os.path.dirname(args.video)
    output_dir = os.path.abspath(args.output)
    output_video_dir = os.path.abspath(args.output_videos) if args.output_videos else None
    model_path = os.path.abspath(args.model)
    
    # Create output directories if they don't exist
    os.makedirs(output_dir, exist_ok=True)
    if output_video_dir:
        os.makedirs(output_video_dir, exist_ok=True)
    
    # Check if model exists
    if not os.path.exists(model_path):
        print(f"Error: Model file not found at {model_path}")
        print("Please ensure the YOLO model is available.")
        return
    
    # Initialize tracker
    tracker = AdvancedBallTracker(model_path)
    
    if args.video:
        # Process specific video
        video_path = os.path.abspath(args.video)
        if os.path.exists(video_path):
            coord_file, video_file = tracker.process_video(video_path, output_dir, output_video_dir)
            if video_file:
                print(f"Output video saved to: {video_file}")
            if coord_file:
                print(f"Successfully processed: {os.path.basename(video_path)}")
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
                coord_file, video_file_out = tracker.process_video(video_path, output_dir, output_video_dir)
                if video_file_out:
                    print(f"Output video saved to: {video_file_out}")
                if coord_file:
                    print(f"Successfully processed: {video_file}")
            except Exception as e:
                print(f"Error processing {video_file}: {e}")

if __name__ == "__main__":
    main()