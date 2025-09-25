import json
from typing import Optional, List
from mcp.types import CallToolResult, TextContent
from mcp_client import MCPClient
from google.generativeai.types import FunctionDeclaration, Tool as GeminiTool

def _remove_unsupported_fields(schema: dict) -> dict:
    """Recursively removes unsupported 'title' fields from a JSON schema."""
    if isinstance(schema, dict):
        schema.pop('title', None)
        if 'properties' in schema and isinstance(schema['properties'], dict):
            for key in schema['properties']:
                _remove_unsupported_fields(schema['properties'][key])
    return schema

class ToolManager:
    @classmethod
    async def get_all_tools(cls, clients: dict[str, MCPClient]) -> list[GeminiTool] | None:
        """Gets all tools from the provided clients and formats them for Gemini."""
        tools = []
        for client in clients.values():
            tool_models = await client.list_tools()
            for t in tool_models:
                parameters = t.inputSchema if t.inputSchema is not None else {}
                # Clean the schema before passing it to the Gemini library
                cleaned_parameters = _remove_unsupported_fields(parameters)
                
                tools.append(
                    FunctionDeclaration(
                        name=t.name,
                        description=t.description,
                        parameters=cleaned_parameters,
                    )
                )
        return [GeminiTool(function_declarations=tools)] if tools else None

    @classmethod
    async def _find_client_with_tool(
        cls, clients: list[MCPClient], tool_name: str
    ) -> Optional[MCPClient]:
        """Finds the first client that has the specified tool."""
        for client in clients:
            tools = await client.list_tools()
            tool = next((t for t in tools if t.name == tool_name), None)
            if tool:
                return client
        return None

    @classmethod
    async def execute_tool_requests(
        cls, clients: dict[str, MCPClient], function_call
    ) -> dict:
        """Executes a tool request from Gemini and returns the result as a dictionary."""
        tool_name = function_call.name
        tool_args = {key: value for key, value in function_call.args.items()}

        client = await cls._find_client_with_tool(list(clients.values()), tool_name)

        if not client:
            return {
                "function_response": {
                    "name": tool_name,
                    "response": {"error": "Could not find that tool"},
                }
            }

        try:
            tool_output: CallToolResult | None = await client.call_tool(
                tool_name, tool_args
            )

            response_content = {}
            if tool_output and tool_output.content:
                items = [item.text for item in tool_output.content if isinstance(item, TextContent)]
                response_content = {"content": json.dumps(items)}
            
            if tool_output and tool_output.isError:
                 response_content["error"] = "Tool execution resulted in an error."

            return {
                "function_response": {
                    "name": tool_name,
                    "response": response_content,
                }
            }

        except Exception as e:
            error_message = f"Error executing tool '{tool_name}': {e}"
            print(error_message)
            return {
                 "function_response": {
                    "name": tool_name,
                    "response": {"error": error_message},
                }
            }