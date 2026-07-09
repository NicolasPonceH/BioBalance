import subprocess
import sys

print("Installing torch...")
try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "torch", "torchvision", "--no-input"])
    print("DONE installing torch.")
except subprocess.CalledProcessError as e:
    print(f"Error: {e}")
