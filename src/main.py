"""
Main Entry Point - Launch the agent dashboard
"""
import sys
from pathlib import Path
import subprocess

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent))


def main():
    """Launch Streamlit dashboard"""
    dashboard_path = Path(__file__).parent / "api" / "dashboard.py"
    
    print("=" * 60)
    print("🤖 AI Agent Dashboard - Starting...")
    print("=" * 60)
    print("\nLaunching Streamlit dashboard...")
    print(f"Dashboard will open at: http://localhost:8501")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Launch Streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            str(dashboard_path),
            "--server.port=8501",
            "--server.headless=true"
        ])
    except KeyboardInterrupt:
        print("\n\n🛑 Dashboard stopped by user")
    except Exception as e:
        print(f"\n❌ Error launching dashboard: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure Streamlit is installed: pip install streamlit")
        print("2. Check if port 8501 is already in use")
        print("3. Verify all dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)


if __name__ == "__main__":
    main()
