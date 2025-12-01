import sys
import os

print("--- DEBUGGING PATHS ---")
# Force current directory to be first in path
sys.path.insert(0, os.getcwd())
print(f"Current Working Directory: {os.getcwd()}")

try:
    import main
    print(f"\n✅ IMPORT SUCCESSFUL")
    print(f"📂 File loaded from: {getattr(main, '__file__', 'Unknown')}")
    print(f"📋 Contents of 'main' module: {dir(main)}")
    
    if hasattr(main, 'app'):
        print("✅ 'app' found!")
    else:
        print("❌ 'app' NOT found.")
        
except ImportError as e:
    print(f"❌ Import Error: {e}")
except Exception as e:
    print(f"❌ Runtime Error: {e}")