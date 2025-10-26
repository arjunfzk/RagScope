#!/usr/bin/env python3
"""
RAGScope Setup Verification Script

Run this script to verify your installation is correct before starting the server.
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.11.x"""
    version = sys.version_info
    if version.major == 3 and version.minor == 11:
        print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"⚠️  Python version: {version.major}.{version.minor}.{version.micro}")
        print("   Recommended: Python 3.11.x")
        return False

def check_env_file():
    """Check if .env file exists and has OPENAI_API_KEY"""
    if not Path(".env").exists():
        print("❌ .env file not found")
        print("   Create it with: cp .env.example .env")
        return False
    
    with open(".env") as f:
        content = f.read()
        if "OPENAI_API_KEY" in content and "your_openai_api_key_here" not in content:
            print("✅ .env file exists with OPENAI_API_KEY")
            return True
        else:
            print("❌ OPENAI_API_KEY not configured in .env")
            print("   Edit .env and add your OpenAI API key")
            return False

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        "langchain",
        "langchain_community",
        "langchain_openai",
        "chromadb",
        "openai",
        "fastapi",
        "uvicorn",
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
            missing.append(package)
    
    if missing:
        print("\n   Install with: pip install -r requirements.txt")
        return False
    return True

def check_pdf():
    """Check if Nvidia PDF exists"""
    pdf_path = Path("data/raw/NVIDIA-2025-Annual-Report.pdf")
    if pdf_path.exists():
        size_mb = pdf_path.stat().st_size / (1024 * 1024)
        print(f"✅ Nvidia PDF found ({size_mb:.1f} MB)")
        return True
    else:
        print("❌ Nvidia PDF not found")
        print(f"   Expected location: {pdf_path}")
        return False

def check_directories():
    """Check if required directories exist"""
    required_dirs = ["data", "data/raw", "data/processed", "data/golden", "frontend", "src", "docs"]
    
    all_exist = True
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"✅ {dir_path}/ directory exists")
        else:
            print(f"❌ {dir_path}/ directory missing")
            all_exist = False
    
    return all_exist

def main():
    """Run all verification checks"""
    print("=" * 60)
    print("RAGScope Setup Verification")
    print("=" * 60)
    print()
    
    print("Checking Python version...")
    python_ok = check_python_version()
    print()
    
    print("Checking directories...")
    dirs_ok = check_directories()
    print()
    
    print("Checking environment configuration...")
    env_ok = check_env_file()
    print()
    
    print("Checking dependencies...")
    deps_ok = check_dependencies()
    print()
    
    print("Checking dataset...")
    pdf_ok = check_pdf()
    print()
    
    print("=" * 60)
    if all([python_ok, dirs_ok, env_ok, deps_ok, pdf_ok]):
        print("✅ All checks passed! You're ready to start RAGScope.")
        print()
        print("Start the server with:")
        print("  python api.py")
        print()
        print("Or use the convenience script:")
        print("  ./run.sh")
        return 0
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print()
        print("Quick troubleshooting:")
        print("  1. Activate virtual environment: source venv/bin/activate")
        print("  2. Install dependencies: pip install -r requirements.txt")
        print("  3. Configure API key: cp .env.example .env && edit .env")
        print()
        print("See QUICKSTART.md for detailed instructions.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

