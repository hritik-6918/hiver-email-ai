import subprocess
import sys
import os

def run_command(cmd, description):
    print(f"\n>>> {description}...")
    try:
        subprocess.run(cmd, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error during {description}: {e}")
        sys.exit(1)

def main():
    # Ensure we are in the project root
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)

    # 1. Generate Dataset (if not exists)
    if not os.path.exists("data/dataset.json"):
        run_command("python3 data/generate_dataset.py", "Generating Dataset")
    else:
        print("\n>>> Dataset already exists, skipping generation.")

    # 2. Generate AI Replies
    run_command("python3 generator/reply_generator.py --dataset data/dataset.json", "Generating AI Replies")

    # 3. Evaluate Replies
    run_command("python3 evaluator/evaluator.py", "Evaluating Replies")

    print("\n" + "="*40)
    print("Pipeline completed successfully!")
    print("Results available in results/evaluation_report.json")
    print("="*40)

if __name__ == "__main__":
    main()
