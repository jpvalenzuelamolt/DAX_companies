import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Phase 1 scripts
PHASE1_SCRIPTS = [
    "1_1_scrape_dax.py",
    "1_2_scrape_finance.py",
    "1_3_nlp_entities.py",
    "1_4_download_logos.py"
]

# Phase 2 scripts
PHASE2_SCRIPTS = [
    "2_1_cap_by_sector.py",
    "2_2_visuals.py"
]

def run_script(script_name):
    script_path = os.path.join(BASE_DIR, script_name)
    print(f"\n=== Running {script_name} ===")
    result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(f"Error running {script_name}")
        print(result.stderr)
        sys.exit(result.returncode)
    print(f"{script_name} finished successfully")

def main():
    print("Starting DAX Project Workflow:")

    print("\n--- Phase 1: Data Collection ---")
    for script in PHASE1_SCRIPTS:
        run_script(script)

    print("\n--- Phase 2: Data Analysis ---")
    for script in PHASE2_SCRIPTS:
        run_script(script)

    print("\nAll phases completed successfully! Check /plots for visuals and /logos for company logos.")

if __name__ == "__main__":
    main()
