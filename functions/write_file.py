import os
from google.genai import types

def write_file(working_directory, file_path, content):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_dir_path = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_dir_path:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        valid_dir = os.path.isdir(target_dir)
        if valid_dir:
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        parent_dir = os.path.dirname(target_dir)
        os.makedirs(parent_dir, exist_ok=True)
        with open(target_dir, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    
    except Exception as e:
        return f"Error: {str(e)}"

schema_write_file = types.FunctionDeclaration(
        name = "write_file",
        description = "write the content into file pointed by the file path relative to the working directory",
        parameters = types.Schema(type = types.Type.OBJECT,
                                  properties = {"file_path" : types.Schema(
                                      type = types.Type.STRING,
                                      description = "the file path relative to the working directory into which th econtent has to be written",),
                                                "content" : types.Schema(
                                                    type = types.Type.STRING,
                                                    description = "The content to be written into the specified file",),
                                                },
                                  required = ["file_path"],),

        )
