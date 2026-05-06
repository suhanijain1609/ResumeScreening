"""
Setup Script
Installs dependencies and generates synthetic resumes.
"""

import subprocess
import sys
import os


def install_dependencies():
    """Install required packages."""
    print("Installing dependencies...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"])
    print("Dependencies installed successfully!")


def generate_resumes():
    """Generate synthetic resumes."""
    print("\nGenerating 100 synthetic resumes...")
    from src.resume_generator import generate_all_resumes
    
    output_dir = os.path.join(os.path.dirname(__file__), "data", "resumes")
    generate_all_resumes(output_dir, count=100)
    print("Resume generation complete!")


def create_env_file():
    """Create .env file if it doesn't exist."""
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        with open(env_path, 'w') as f:
            f.write("OPENAI_API_KEY=your_api_key_here\n")
        print("\n.env file created. Please add your OpenAI API key.")
    else:
        print("\n.env file already exists.")


if __name__ == "__main__":
    print("=" * 60)
    print("AI Resume Screening System - Setup")
    print("=" * 60)
    
    install_dependencies()
    create_env_file()
    generate_resumes()
    
    print("\n" + "=" * 60)
    print("Setup complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Add your OpenAI API key to .env file")
    print("2. Run the app: streamlit run app.py")
    print("=" * 60)
