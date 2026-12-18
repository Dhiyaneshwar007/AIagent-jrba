import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types


class GeminiLLM:

    def __init__(self, model=None):

        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found in .env"
            )

        self.model = model or os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        self.client = genai.Client(api_key=api_key)

        # Preserve original Gemini responses,
        # including function-call metadata.
        self._model_history = {}

    def _convert_tools(self, tools):

        declarations = []

        for tool in tools or []:

            function = tool["function"]

            declaration = types.FunctionDeclaration(
                name=function["name"],
                description=function.get("description", ""),
                parameters_json_schema=function["parameters"]
            )

            declarations.append(declaration)

        if not declarations:
            return []

        return [
            types.Tool(
                function_declarations=declarations
            )
        ]

    def _convert_messages(self, messages):

        contents = []
        system_instructions = []

        for index, message in enumerate(messages):

            role = message["role"]
            content = message.get("content") or ""

            if role == "system":

                system_instructions.append(content)

            elif role == "user":

                contents.append(
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_text(
                                text=content
                            )
                        ]
                    )
                )

            elif role == "assistant":

                if message.get("tool_calls"):

                    original = self._model_history.get(index)

                    if original is None:
                        raise RuntimeError(
                            "Missing Gemini function-call history."
                        )

                    contents.append(original)

                elif content:

                    contents.append(
                        types.Content(
                            role="model",
                            parts=[
                                types.Part.from_text(
                                    text=content
                                )
                            ]
                        )
                    )

            elif role == "tool":

                try:
                    result = json.loads(content)
                except (json.JSONDecodeError, TypeError):
                    result = {"result": content}

                if not isinstance(result, dict):
                    result = {"result": result}

                part = types.Part.from_function_response(
                    name=message["name"],
                    response=result
                )

                # Group consecutive tool responses.
                if (
                    index > 0
                    and messages[index - 1]["role"] == "tool"
                ):
                    contents[-1].parts.append(part)

                else:
                    contents.append(
                        types.Content(
                            role="user",
                            parts=[part]
                        )
                    )

        return contents, "\n".join(system_instructions)

    def chat(self, messages, tools=None):

        if len(messages) <= 2:
            self._model_history.clear()

        contents, system_instruction = (
            self._convert_messages(messages)
        )

        config = types.GenerateContentConfig(
            system_instruction=system_instruction or None,
            tools=self._convert_tools(tools) or None,
            temperature=0,
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            )
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config=config
        )

        if not response.candidates:
            raise RuntimeError(
                "Gemini returned no candidates."
            )

        model_content = response.candidates[0].content

        if model_content is None:
            raise RuntimeError(
                "Gemini returned empty content."
            )

        self._model_history[len(messages)] = model_content

        tool_calls = []
        text_parts = []

        for part in model_content.parts or []:

            if part.function_call:

                tool_calls.append({
                    "name": part.function_call.name,
                    "arguments": dict(
                        part.function_call.args or {}
                    )
                })

            elif part.text and not part.thought:

                text_parts.append(part.text)

        return {
            "content": "\n".join(text_parts),
            "tool_calls": tool_calls
        }