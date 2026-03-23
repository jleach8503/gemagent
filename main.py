import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import SYSTEM_PROMPT
from config import MAX_MODEL_ITERATIONS
from call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("Error: GEMINI_API_KEY not found in environment variables")

    # Set up command-line argument parsing
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()    
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    # Initialize the GenAI client and generate content
    client = genai.Client(api_key=api_key)
    final_response = None

    for _ in range(MAX_MODEL_ITERATIONS):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0,
                tools=[available_functions]
            ),
        )

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if response.usage_metadata is None:
            raise RuntimeError("Error: usage_metadata is None in the response")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        if response.function_calls:
            function_responses = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if len(function_call_result.parts) == 0:
                    raise Exception("Error: .parts list was empty")
                if not function_call_result.parts[0].function_response:
                    raise Exception("Error: FunctionResponse object was not returned")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("Error: FunctionResponse object did not have a response property")
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                function_responses.append(function_call_result.parts[0])
            messages.append(types.Content(role="user", parts=function_responses))
        else:
            final_response = response.text
            break
    
    if not final_response:
        print(f"Maximum model calls ({MAX_MODEL_ITERATIONS}) reached with no final response")
        exit(1)

    print(f"Final response:\n{final_response}")
    

if __name__ == "__main__":
    main()
