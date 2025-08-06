# This script will help you install the required dependencies
import subprocess
import sys

def install_pygame():
    """Install pygame if not already installed"""
    try:
        import pygame
        print("pygame is already installed!")
        return True
    except ImportError:
        print("pygame not found. Installing...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame"])
            print("pygame installed successfully!")
            return True
        except subprocess.CalledProcessError:
            print("Failed to install pygame. Please install it manually:")
            print("pip install pygame")
            return False

if __name__ == "__main__":
    print("Checking and installing dependencies for Car Race Game...")
    
    if install_pygame():
        print("\nAll dependencies are ready!")
        print("You can now run the car race game with:")
        print("python car_race_game.py")
    else:
        print("\nPlease install pygame manually and try again.")
