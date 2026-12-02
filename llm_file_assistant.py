
"""
LLM-powered File System Assistant.
Supports OpenAI and OpenRouter function calling.
"""

from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI

import fs_tools


# --------------------------------------------------
# TOOL FUNCTION MAPPING
# --------------------------------------------------

TOOL_FUNCTIONS = {
    "read_file": fs_tools.read_file,
    "list_files": fs_tools.list_files,
    "write_file": fs_tools.write_file,
    "search_in_file": fs_tools.search_in_file,
}


# --------------------------------------------------
# TOOL SCHEMAS
# --------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read PDF, TXT or DOCX files.",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string"}
                },
                "required": ["filepath"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files in a directory.",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string"},
                    "extension": {
                        "type": ["string", "null"]
                    },
                },
                "required": ["directory", "extension"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a workspace file.",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["filepath", "content"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Search a file for a keyword and return context.",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string"},
                    "keyword": {"type": "string"},
                },
                "required": ["filepath", "keyword"],
                "additionalProperties": False,
            },
        },
    },
]


# --------------------------------------------------
# SYSTEM PROMPT
# --------------------------------------------------

SYSTEM_PROMPT = """
You are a reliable Resume File Assistant.

Use the available Python tools for all file operations.

IMPORTANT RULES:

1. Read actual resume contents before making conclusions.
2. Never invent candidate information.
3. Never assume a skill that is not explicitly mentioned.
4. When multiple files must be analyzed, process all of them.
5. Use multiple tool calls when necessary.
6. Do not stop after reading only one resume.
7. Verify the information before generating reports.
8. Use write_file to save requested reports.
9. Confirm success only after the write_file result confirms it.
10. Never execute arbitrary Python code or system commands.

All paths must be relative to the project workspace.

For resume filtering:
- Evaluate each candidate independently.
- Apply all requested conditions to the same candidate.
- Include only candidates satisfying every condition.
- Do not include candidates based on partial matches.

Save generated reports inside output/.
"""


# --------------------------------------------------
# LLM FILE ASSISTANT
# --------------------------------------------------

class LLMFileAssistant:
    """
    LLM assistant with bounded, multi-round tool execution.
    Supports OpenAI and OpenRouter-compatible APIs.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        max_tool_rounds: int = 20,
    ):

        key = api_key or os.getenv("OPENAI_API_KEY")

        if not key:
            raise ValueError(
                "API key missing. Configure OPENAI_API_KEY in .env."
            )

        base_url = os.getenv("OPENAI_BASE_URL")

        client_options = {"api_key": key}

        if base_url:
            client_options["base_url"] = base_url

        self.client = OpenAI(**client_options)

        self.model = model or os.getenv(
            "OPENAI_MODEL",
            "gpt-4o-mini",
        )

        self.max_tool_rounds = max_tool_rounds

    # --------------------------------------------------
    # PROCESS USER QUERY
    # --------------------------------------------------

    def ask(self, user_query: str) -> str:

        if not user_query.strip():
            return "Please enter a valid question."

        messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": user_query,
            },
        ]

        for round_number in range(self.max_tool_rounds):

            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=TOOLS,
                    tool_choice="auto",
                    temperature=0.2,
                )

            except Exception as exc:
                return (
                    "LLM API request failed. "
                    f"Please check your API configuration. Error: {exc}"
                )

            message = response.choices[0].message

            # Return the final response when no tools are requested.
            if not message.tool_calls:
                return (
                    message.content
                    or "The assistant returned an empty response."
                )

            # Preserve the assistant's tool-call message.
            messages.append(
                message.model_dump(exclude_none=True)
            )

            # Execute requested tools.
            for call in message.tool_calls:

                tool_name = call.function.name

                try:
                    arguments = json.loads(
                        call.function.arguments
                    )

                    function = TOOL_FUNCTIONS.get(tool_name)

                    if function is None:
                        result = {
                            "success": False,
                            "error": f"Unknown tool: {tool_name}",
                        }

                    else:
                        result = function(**arguments)

                except (
                    TypeError,
                    ValueError,
                    json.JSONDecodeError,
                ) as exc:

                    result = {
                        "success": False,
                        "error": f"Invalid tool arguments: {exc}",
                    }

                except Exception as exc:

                    result = {
                        "success": False,
                        "error": f"Tool execution failed: {exc}",
                    }

                # Send execution result back to the LLM.
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(
                            result,
                            ensure_ascii=False,
                            default=str,
                        ),
                    }
                )

        return (
            "Maximum tool execution rounds reached. "
            "The requested operation may be incomplete. "
            "Please simplify the request or increase the "
            "tool execution limit."
        )
