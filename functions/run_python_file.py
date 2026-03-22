import os
import subprocess
from google.genai import types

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

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file at the specified path relative to the working directory, optionally with any additional arguments, providing the STDOUT and STDERR output if any or the exit code for anything other than success",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to be executed, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="The arguments that should be passed to the Python file",
                items=types.Schema(
                    type=types.Type.STRING,
                ),
            ),
        },
        required=["file_path"],
    ),
)