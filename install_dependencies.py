"""
Dependency installer for Advanced Car Racing Game
=================================================

This script checks for and installs the required dependencies for the game.
"""

import subprocess
import sys
import importlib

def check_and_install_package(package_name, import_name=None):
    """Check if a package is installed, and install it if not."""
    if import_name is None:
        import_name = package_name
    
    try:
        importlib.import_module(import_name)
        print(f"✓ {package_name} is already installed")
        return True
    except ImportError:
        print(f"✗ {package_name} not found. Installing...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
            print(f"✓ {package_name} installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install {package_name}: {e}")
            return False

def main():
    """Main function to check and install dependencies."""
    print("Advanced Car Racing Game - Dependency Checker")
    print("=" * 50)
    
    required_packages = [
        ("pygame", "pygame"),
    ]
    
    all_installed = True
    
    for package_name, import_name in required_packages:
        if not check_and_install_package(package_name, import_name):
            all_installed = False
    
    print("\n" + "=" * 50)
    
    if all_installed:
        print("✓ All dependencies are installed!")
        print("\nYou can now run the game with:")
        print("python advanced_car_race.py")
        
        # Test pygame installation
        try:
            import pygame
            pygame.init()
            print(f"\n✓ Pygame version: {pygame.version.ver}")
            print(f"✓ SDL version: {pygame.version.SDL}")
            pygame.quit()
        except Exception as e:
            print(f"\n⚠ Warning: Pygame test failed: {e}")
    else:
        print("✗ Some dependencies failed to install.")
        print("Please install them manually:")
        print("pip install pygame")
    
    print("\nGame Features:")
    print("- Realistic car graphics with shadows and details")
    print("- Dynamic sound effects (engine, collision, braking)")
    print("- Particle effects and explosions")
    print("- Advanced AI for enemy cars")
    print("- Progressive difficulty system")
    print("- Professional game state management")
    print("- Screen shake and visual effects")

if __name__ == "__main__":
    main()
