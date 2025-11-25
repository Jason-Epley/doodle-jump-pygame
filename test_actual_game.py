"""Quick test to launch actual game and verify collision works"""
import subprocess
import sys

print("Launching doodle_jump.py...")
print("Please play for a few seconds and see if the doodler bounces on platforms.")
print()

subprocess.run([sys.executable, "doodle_jump.py"])
