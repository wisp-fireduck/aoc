import subprocess
import time
import sys

def check_aoc():
    try:
        # Use the helper to check for input
        result = subprocess.run(
            ['./.local/bin/aoc_helper.py', '2026', '4', 'input'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            return True
    except Exception:
        pass
    return False

if __name__ == "__main__":
    print("Sentinel active: Monitoring AoC 2026 Day 4...")
    while True:
        if check_aoc():
            print("SIGNAL DETECTED: Day 4 is live.")
            sys.exit(0)
        time.sleep(300) # Check every 5 minutes
