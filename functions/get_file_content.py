import os
from google.genai import types


def get_file_content(working_directory, file_path):
    try:    
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_file_path = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_file_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        valid_file = os.path.isfile(target_file)
        if not valid_file:
            return f'Error: File not found or is not a regular file: "{file_path}":'
        MAX_CHARS = 10000
        with open(target_file, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return file_content_string
    except Exception as e:
        return f"Error: {str(e)}"

schema_get_file_content = types.FunctionDeclaration(name = "get_file_content", 
                                                    description="Returns a string of the first 10000 characters from the specified file pointed by the filepath relative to the working directory",
                                                    parameters = types.Schema(
                                                        type = types.Type.OBJECT,
                                                        properties = {
                                                            "file_path":types.Schema(
                                                                type = types.Type.STRING,
                                                                description = "Filepath relative to the working directory from which contents are to be read",),
                                                            }, 
                                                            required = ["file_path"],
                                                        ),)        
