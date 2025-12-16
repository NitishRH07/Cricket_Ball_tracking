import sys
import os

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
                x = int(parts[0])
                y = int(parts[1])
                radius = int(parts[2])
                frame_number = int(parts[3])
                is_bouncing_pt = int(parts[4])  # This is the bouncing point indicator
                radius2 = int(parts[5])  # This becomes r_new
                y2 = int(parts[6])       # This becomes y_new
                x2 = int(parts[7])       # This becomes batsman_xmid
                # parts[8] should be 500 (will become batsman_ymid)
                # We'll use a fixed value for batsman_ymid as in the working examples
                
                # Convert to expected format with decimals (9 values total)
                formatted_line = f"{x}.000 {y}.000 {radius}.000 {frame_number} {is_bouncing_pt} {radius2}.000 {y2}.000 {x2}.000 400.0"
                outfile.write(formatted_line + '\n')
            else:
                print(f"Warning: Line {line_num} has insufficient data: {line}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python convert_coordinates.py <input_file> <output_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    if not os.path.exists(input_file):
        print(f"Error: Input file {input_file} does not exist")
        sys.exit(1)
    
    convert_coordinate_format(input_file, output_file)
    print(f"Converted {input_file} to {output_file}")