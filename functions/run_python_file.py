import os
import subprocess

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]
        if args:
            command.extend(args)
        process_result = subprocess.run(command, cwd=working_directory, capture_output=True, timeout=30, text=True)

        output = []
        if process_result.returncode != 0:
            output.append(f"Process exited with code {process_result.returncode}")
        if len(process_result.stdout) == 0 and len(process_result.stderr) == 0:
            output.append(f"No output produced")
        else:
            if len(process_result.stdout) > 0:
                output.append(f"STDOUT:{process_result.stdout}")
            if len(process_result.stderr) > 0:
                output.append(f"STDERR:{process_result.stderr}")

        return "\n".join(output)

    except Exception as e:
        return f'Error: executing Python file: {e}'