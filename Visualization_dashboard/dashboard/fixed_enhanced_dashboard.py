# Fixed Enhanced Cricket Analysis Dashboard
# Addresses automatic closing and improves ball length calculation

import kivy
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.dropdown import DropDown
from kivy.uix.widget import Widget
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.properties import ObjectProperty, NumericProperty, StringProperty
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Line
import os
import json
import sys
import threading
import subprocess
import time

# Import data integration module
from data_integration import CricketDataIntegration
from pitch_visualization import PitchVisualization

# Set window size
Window.size = (1400, 800)

# Load the KV file
Builder.load_file('user_friendly_layout.kv')

class EnhancedDashboardScreen(Screen):
    def __init__(self, **kwargs):
        super(EnhancedDashboardScreen, self).__init__(**kwargs)
        self.trajectory_data = {}
        self.decision_data = {}
        self.data_integration = CricketDataIntegration()
        self.pitch_viz = PitchVisualization()
        self.available_files = []
        self.current_file = None
        self.vpython_process = None
        
        # Load available files
        self.load_available_files()
    
    def load_available_files(self):
        """Load list of available coordinate files"""
        self.available_files = self.data_integration.get_available_coordinate_files()
        if self.available_files:
            # Update spinner with available files
            spinner = self.ids.file_selector
            spinner.values = self.available_files
            spinner.text = self.available_files[0]
            self.current_file = self.available_files[0]
            # Load data for the first file
            self.load_and_analyze_data(self.available_files[0])
        else:
            # Show error if no files found
            popup = Popup(title='⚠️ No Data Files',
                         content=Label(text='No coordinate files found.\nPlease ensure the system has processed videos.'),
                         size_hint=(0.6, 0.4))
            popup.open()
    
    def on_file_selected(self, spinner, text):
        """Handle file selection"""
        self.current_file = text
        self.load_and_analyze_data(text)
        self.generate_and_display_graph()
    
    def load_and_analyze_data(self, filename):
        """Load and analyze selected data file"""
        try:
            # Load coordinates
            coordinates = self.data_integration.load_coordinates(filename)
            
            if coordinates:
                # Analyze trajectory
                self.trajectory_data = self.data_integration.analyze_trajectory(coordinates)
                
                # Add sample decision data
                self.decision_data = {
                    "lbw": "NOT OUT",
                    "wide": "NOT WIDE",
                    "noball": "NOT A NO BALL",
                    "bouncer": "NOT A BOUNCER",
                    "wickets": "NOT HITTING"
                }
                
                # Update dashboard
                self.update_dashboard()
            else:
                # Show error if no data loaded
                popup = Popup(title='⚠️ Data Error',
                             content=Label(text=f'Could not load data from {filename}'),
                             size_hint=(0.6, 0.4))
                popup.open()
        except Exception as e:
            popup = Popup(title='⚠️ Error',
                         content=Label(text=f'Error loading data: {str(e)}'),
                         size_hint=(0.6, 0.4))
            popup.open()
    
    def generate_and_display_graph(self):
        """Generate and display pitch graph for current file"""
        if not self.current_file:
            return
        
        try:
            # Load coordinates
            coordinates = self.data_integration.load_coordinates(self.current_file)
            
            if not coordinates:
                return
            
            # Generate visualization
            image_path = self.pitch_viz.generate_pitch_graph(coordinates, self.current_file)
            
            # Display the image in the dashboard if the widget exists
            if hasattr(self.ids, 'pitch_visualization'):
                self.ids.pitch_visualization.source = image_path
                self.ids.pitch_visualization.reload()
            
        except Exception as e:
            print(f"Error generating visualization: {e}")
    
    def update_dashboard(self):
        """Update dashboard with current data"""
        # Update trajectory info
        self.ids.speed_value.text = self.trajectory_data.get("speed", "N/A")
        self.ids.length_value.text = self.trajectory_data.get("length", "N/A")
        self.ids.line_value.text = self.trajectory_data.get("line", "N/A")
        
        # Update decision info
        self.ids.lbw_value.text = self.decision_data.get("lbw", "N/A")
        self.ids.wide_value.text = self.decision_data.get("wide", "N/A")
        self.ids.noball_value.text = self.decision_data.get("noball", "N/A")
        self.ids.bouncer_value.text = self.decision_data.get("bouncer", "N/A")
        self.ids.wickets_value.text = self.decision_data.get("wickets", "N/A")
    
    def show_3d_visualization(self):
        """Show 3D visualization using the existing 3d.py script"""
        if not self.current_file:
            popup = Popup(title='⚠️ Error',
                         content=Label(text='Please select a coordinate file first'),
                         size_hint=(0.6, 0.4))
            popup.open()
            return
        
        try:
            # Show processing message
            processing_popup = Popup(title='🔄 Processing',
                                   content=Label(text='Preparing 3D visualization...\nPlease wait'),
                                   size_hint=(0.6, 0.4))
            processing_popup.open()
            
            # Give user time to see the processing message
            time.sleep(0.5)
            processing_popup.dismiss()
            
            # Copy the selected coordinate file to the object-detector directory as coordinates_171124.txt
            # This is a workaround to make the 3d.py script work with different files
            import shutil
            source_path = os.path.join(self.data_integration.coordinates_path, self.current_file)
            dest_path = os.path.join(self.data_integration.object_detector_path, "coordinates_171124.txt")
            
            # Make a backup of the original file if it exists
            backup_path = os.path.join(self.data_integration.object_detector_path, "coordinates_171124_backup.txt")
            if os.path.exists(dest_path) and not os.path.exists(backup_path):
                shutil.copy2(dest_path, backup_path)
            
            # Copy the selected file
            shutil.copy2(source_path, dest_path)
            
            # Run the 3d.py script in a separate thread to avoid blocking the UI
            def run_3d_script():
                try:
                    # Change to the object-detector directory and run the script
                    script_path = os.path.join(self.data_integration.object_detector_path, "3d.py")
                    subprocess.run([
                        sys.executable, 
                        script_path
                    ], cwd=self.data_integration.object_detector_path)
                except Exception as e:
                    print(f"Error running 3D script: {e}")
            
            # Start the 3D visualization in a separate thread
            thread = threading.Thread(target=run_3d_script)
            thread.daemon = True
            thread.start()
            
            # Show success message
            success_popup = Popup(title='✅ Success',
                                content=Label(text=f'3D Visualization started for\n{self.current_file}\n\nCheck the new window that opened'),
                                size_hint=(0.6, 0.4))
            success_popup.open()
            
        except Exception as e:
            popup = Popup(title='❌ Error',
                         content=Label(text=f'Failed to start 3D visualization:\n{str(e)}'),
                         size_hint=(0.6, 0.4))
            popup.open()
    
    def load_sample_data(self):
        """Load sample data for demonstration"""
        # Sample trajectory data
        self.trajectory_data = {
            "speed": "145.2 km/h",
            "length": "Good Length",
            "line": "Middle Stump",
            "bounce_x": 450,
            "bounce_y": 320,
            "release_x": 150,
            "release_y": 200,
            "impact_x": 600,
            "impact_y": 300
        }
        
        # Sample decision data
        self.decision_data = {
            "lbw": "NOT OUT",
            "wide": "NOT WIDE",
            "noball": "NOT A NO BALL",
            "bouncer": "NOT A BOUNCER",
            "wickets": "NOT HITTING"
        }
        
        # Update dashboard
        self.update_dashboard()

class EnhancedCricketDashboardApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(EnhancedDashboardScreen(name='enhanced_dashboard'))
        return sm

if __name__ == '__main__':
    EnhancedCricketDashboardApp().run()