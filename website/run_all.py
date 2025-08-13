import os
import subprocess

def run_all_py_files(directory):
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                print(f"Running {file_path}...")
                result = subprocess.run(["python", file_path], capture_output=True, text=True)
                print(result.stdout)
                if result.stderr:
                    print(result.stderr)

if __name__ == "__main__":
    project_directory = os.path.dirname(os.path.abspath(__file__))
    run_all_py_files(project_directory)