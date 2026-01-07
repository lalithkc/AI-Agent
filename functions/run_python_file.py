import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_file_path = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
        if not valid_file_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        valid_file = os.path.isfile(target_path)
        if not valid_file:
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", target_path]
        if args:
            command.extend(args)
        result = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30
        )
        output_parts = []
        if result.returncode != 0:
            output_parts.append(f"Process exited with code {result.returncode}")
            
        if result.stdout:
            output_parts.append(f"STDOUT:\n{result.stdout}")
            
        if result.stderr:
            output_parts.append(f"STDERR:\n{result.stderr}")
            
        if not result.stdout and not result.stderr:
            output_parts.append("No output produced")

        return "\n".join(output_parts)
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
        name = "run_python_file",
        description = "Run the python file pointed out by the file path relative to the working directory and returns the output",
        parameters = types.Schema(
            type = types.Type.OBJECT,
            properties = {
                "file_path" : types.Schema(type = types.Type.STRING,
                                           description = "The relative path to the .py file to be executed"),
                "args" : types.Schema(type = types.Type.ARRAY,
                                      items = types.Schema(type = types.Type.STRING),
                                      description = "Optional list of command line arguments to be passed to the script"),
                },
                required = ["file_path"],),
        )
