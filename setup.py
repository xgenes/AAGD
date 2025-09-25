#!/usr/bin/env python
"""
Setup script for Asset Vantage QnA System
"""
import os
import subprocess
import sys

def run_command(command):
    """Run a command and return the result"""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists('.env'):
        print("Creating .env file...")
        env_content = """# Django Settings
SECRET_KEY=django-insecure-your-secret-key-here
DEBUG=True

# Google AI Studio Settings
GOOGLE_AI_API_KEY=your-google-ai-api-key-here
GOOGLE_AI_MODEL=gemini-1.5-flash
"""
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ .env file created. Please update it with your actual API keys.")
    else:
        print("✅ .env file already exists.")

def install_dependencies():
    """Install Python dependencies"""
    print("Installing dependencies...")
    success, output = run_command("pip install -r requirements.txt")
    if success:
        print("✅ Dependencies installed successfully.")
    else:
        print("❌ Error installing dependencies:")
        print(output)
        return False
    return True

def setup_database():
    """Setup Django database"""
    print("Setting up database...")
    
    # Make migrations
    success, output = run_command("python manage.py makemigrations")
    if not success:
        print("❌ Error creating migrations:")
        print(output)
        return False
    
    # Apply migrations
    success, output = run_command("python manage.py migrate")
    if not success:
        print("❌ Error applying migrations:")
        print(output)
        return False
    
    print("✅ Database setup completed.")
    return True

def main():
    """Main setup function"""
    print("🚀 Setting up Asset Vantage QnA System...")
    print("=" * 50)
    
    # Check if Python is available
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required.")
        return
    
    # Create .env file
    create_env_file()
    
    # Install dependencies
    if not install_dependencies():
        return
    
    # Setup database
    if not setup_database():
        return
    
    print("=" * 50)
    print("🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Update .env file with your Google AI API key")
    print("2. Run: python manage.py runserver")
    print("3. Visit: http://localhost:8000")
    print("4. Upload PDFs and screenshots via admin panel")
    print("\nFor help, see README.md")

if __name__ == "__main__":
    main()
