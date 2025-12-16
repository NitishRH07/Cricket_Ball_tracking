# Test Script for Organized Cricket System

import os
import sys

def test_organization():
    """Test that all components are properly organized"""
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    # Check core directory
    core_path = os.path.join(base_path, "core")
    if not os.path.exists(core_path):
        print("❌ Core directory not found")
        return False
    
    required_core_files = ["3d.py", "ballTracking.py", "detector.py", "quadFit.py", "linReg.py"]
    for file in required_core_files:
        if not os.path.exists(os.path.join(core_path, file)):
            print(f"❌ Required core file {file} not found")
            return False
    
    print("✅ Core directory and files present")
    
    # Check data directory
    data_path = os.path.join(base_path, "data")
    if not os.path.exists(data_path):
        print("❌ Data directory not found")
        return False
    
    coord_files = [f for f in os.listdir(data_path) if f.endswith(".txt")]
    if len(coord_files) == 0:
        print("❌ No coordinate files found in data directory")
        return False
    
    print(f"✅ Data directory with {len(coord_files)} coordinate files")
    
    # Check dashboard directory
    dashboard_path = os.path.join(base_path, "dashboard")
    if not os.path.exists(dashboard_path):
        print("❌ Dashboard directory not found")
        return False
    
    required_dashboard_files = ["data_integration.py", "pitch_visualization.py"]
    for file in required_dashboard_files:
        if not os.path.exists(os.path.join(dashboard_path, file)):
            print(f"❌ Required dashboard file {file} not found")
            return False
    
    print("✅ Dashboard directory and files present")
    
    # Check web_interface directory
    web_path = os.path.join(base_path, "web_interface")
    if not os.path.exists(web_path):
        print("❌ Web interface directory not found")
        return False
    
    required_web_files = ["simple_app.py"]
    for file in required_web_files:
        if not os.path.exists(os.path.join(web_path, file)):
            print(f"❌ Required web file {file} not found")
            return False
    
    print("✅ Web interface directory and files present")
    
    print("\n🎉 All components are properly organized!")
    print("\nTo run the system:")
    print("1. Desktop Dashboard: Navigate to dashboard/ and run fixed_enhanced_dashboard.py")
    print("2. Web Interface: Navigate to web_interface/ and run simple_app.py")
    
    return True

if __name__ == "__main__":
    test_organization()