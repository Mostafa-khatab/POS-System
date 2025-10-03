"""
Script to create standalone EXE file for POS System
"""
import os
import subprocess
import sys

def install_pyinstaller():
    """Install PyInstaller if not already installed"""
    try:
        import PyInstaller
        print("PyInstaller already installed")
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def create_exe():
    """Create standalone EXE file"""
    
    # Install PyInstaller first
    install_pyinstaller()
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--clean",
        "--onefile",  # Create single EXE file
        "--windowed",  # No console window
        "--name=SparePartsPOS",  # EXE name
        "--icon=assets/icons/mechanical_key.ico",  # Mechanical key icon
        "--add-data=assets;assets",  # Include assets folder
        "--collect-all",
        "PySide6",  # include PySide6 resources
        "--hidden-import=pymongo",
        "--hidden-import=openpyxl",
        "src/main.py"  # Main file
    ]
    
    print("Creating EXE file...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        subprocess.run(cmd, check=True)
        print("\n✅ EXE file created successfully!")
        print("📁 Location: dist/SparePartsPOS.exe")
        print("\n📋 Next steps:")
        print("1. Test the EXE file")
        print("2. Copy it to the client's computer")
        print("3. Run it once to create database schema")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating EXE: {e}")
        return False
    
    return True

if __name__ == "__main__":
    create_exe()
