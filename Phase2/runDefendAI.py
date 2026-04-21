import subprocess
import os

scripts = [
    "IPdetector.py",
    "nmapScan.py",
    "liveFeatureExtraction.py",
    "livePredictor.py",
    "autoDefender.py"
]

print("Starting Phase2: Live Network Scanning and Prediction\n")

for script in scripts:
    print(f"Running: {script}")
    try:
        result = subprocess.run(["python", script], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error while running {script}. Exiting.")
        break
    print(f"Finished: {script}\n")

print("All steps completed.")