import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from functions.call_functions import available_functions, call_function
import sys

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key == None:
    raise RuntimeError("api_key not found")
client = genai.Client(api_key=api_key)
parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

for i in range(0,20):
    response = client.models.generate_content(
        model='gemini-2.5-flash', contents =messages, config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt),)
    '''metadata = response.usage_metadata
    if args.verbose is True:    
    if metadata is not None:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {metadata.prompt_token_count}")
        print(f"Response tokens: {metadata.candidates_token_count}")
    else:
        raise RuntimeError("Failed API request")'''

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)


    if response.function_calls:
        function_results = []
        for item in response.function_calls:
            print(f"Calling function: {item.name}({item.args})")
            function_call_result = call_function(item, args.verbose)
            if not function_call_result.parts:
                raise Exception("Function call failed: The result contains no parts")
            if function_call_result.parts[0].function_response is None:
                raise Exception(f"Function {item.name} part[0] is missing a FunctionResponse object.")
            func_resp = function_call_result.parts[0].function_response
            if func_resp.response is None:
                raise Exception(f"Empty data: The response is empty")
            function_results.append(function_call_result.parts[0])
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))
            continue
    if response.text:
        print("\nFinal response:")
        print(response.text)
        sys.exit(0)

print("Error: Reached maximum iteration limit (20) without a final answer.")
sys.exit(1) # Failure: Exit the program

