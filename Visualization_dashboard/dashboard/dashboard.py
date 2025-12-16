# Cricket Analysis Dashboard
# Using Kivy for GUI consistency with existing application

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel
from kivy.uix.popup import Popup
from kivy.properties import ObjectProperty, NumericProperty, StringProperty
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Line
import os
import json
import sys

# Import data integration module
from data_integration import CricketDataIntegration

# Set window size
Window.size = (1280, 720)

# Load the KV file
Builder.load_file('dashboard/dashboard_layout.kv')

class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super(DashboardScreen, self).__init__(**kwargs)
        self.trajectory_data = {}
        self.decision_data = {}
        self.data_integration = CricketDataIntegration()
        self.load_sample_data()
    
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
    
    def load_real_data(self, filename=None):
        """Load real data from the existing system"""
        try:
            # Get available coordinate files
            available_files = self.data_integration.get_available_coordinate_files()
            
            # Use specified file or first available file
            if not filename and available_files:
                filename = available_files[0]
            
            if filename:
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
                    return True
            
            return False
        except Exception as e:
            print(f"Error loading real data: {e}")
            return False
    
    def update_dashboard(self):
        """Update dashboard with current data"""
        # Update trajectory info
        self.ids.speed_value.text = self.trajectory_data.get("speed", "N/A")
        self.ids.length_value.text = self.trajectory_data.get("length", "N/A")
        self.ids.line_value.text = self.trajectory_data.get("line", "N/A")
        
        # Update decision info
        self.ids.lbw_value.text = self.trajectory_data.get("lbw", "N/A")
        self.ids.wide_value.text = self.trajectory_data.get("wide", "N/A")
        self.ids.noball_value.text = self.trajectory_data.get("noball", "N/A")
        
        # Update visualization
        self.update_visualization()
    
    def update_visualization(self):
        """Update the pitch visualization"""
        with self.ids.pitch_view.canvas:
            # Clear previous drawings
            self.ids.pitch_view.canvas.clear()
            
            # Draw pitch
            Color(0.9, 0.8, 0.6, 1)  # Brown color for pitch
            Rectangle(pos=(50, 100), size=(700, 300))
            
            # Draw stumps
            Color(1, 1, 1, 1)  # White for stumps
            Rectangle(pos=(700, 100), size=(5, 150))
            Rectangle(pos=(710, 100), size=(5, 150))
            Rectangle(pos=(720, 100), size=(5, 150))
            
            # Draw ball trajectory points if available
            if self.trajectory_data:
                Color(1, 0, 0, 1)  # Red for ball
                # Release point
                if "release_x" in self.trajectory_data and "release_y" in self.trajectory_data:
                    Rectangle(pos=(self.trajectory_data["release_x"], self.trajectory_data["release_y"]), size=(10, 10))
                
                # Bounce point
                if "bounce_x" in self.trajectory_data and "bounce_y" in self.trajectory_data:
                    Rectangle(pos=(self.trajectory_data["bounce_x"], self.trajectory_data["bounce_y"]), size=(10, 10))
                
                # Impact point
                if "impact_x" in self.trajectory_data and "impact_y" in self.trajectory_data:
                    Rectangle(pos=(self.trajectory_data["impact_x"], self.trajectory_data["impact_y"]), size=(10, 10))

class CricketDashboardApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(DashboardScreen(name='dashboard'))
        return sm

if __name__ == '__main__':
    CricketDashboardApp().run()