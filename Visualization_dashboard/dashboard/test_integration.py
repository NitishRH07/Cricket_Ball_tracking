# Test script to verify dashboard integration

from data_integration import CricketDataIntegration

def test_integration():
    print("Testing Cricket Data Integration...")
    
    # Initialize integration
    integration = CricketDataIntegration()
    
    # Test getting available files
    files = integration.get_available_coordinate_files()
    print(f"Available files: {len(files)}")
    
    if files:
        # Test loading first file
        first_file = files[0]
        print(f"Loading {first_file}...")
        
        coordinates = integration.load_coordinates(first_file)
        print(f"Loaded {len(coordinates)} coordinate points")
        
        if coordinates:
            # Test trajectory analysis
            analysis = integration.analyze_trajectory(coordinates)
            print("Analysis results:")
            for key, value in analysis.items():
                print(f"  {key}: {value}")
        else:
            print("Failed to load coordinates")
    else:
        print("No coordinate files found")

if __name__ == "__main__":
    test_integration()