from core.gemini import Gemini
from mcp_client import MCPClient
from core.tools import ToolManager


class Chat:
    def __init__(self, gemini_service: Gemini, clients: dict[str, MCPClient]):
        self.gemini_service: Gemini = gemini_service
        self.clients: dict[str, MCPClient] = clients
        self.messages: list = []

    async def _process_query(self, query: str):
        self.gemini_service.add_user_message(self.messages, query)

    async def run(
        self,
        query: str,
    ) -> str:
        final_text_response = ""

        await self._process_query(query)
        self.gemini_service.start_chat(history=self.messages)
        while True:
            tools= await ToolManager.get_all_tools(self.clients)
            response = self.gemini_service.send_message(
                self.messages[-1]["parts"][0],
                tools=tools
            )
            if response.candidates[0].content.parts[0].function_call:
                function_call = response.candidates[0].content.parts[0].function_call
                tool_result_parts = await ToolManager.execute_tool_requests(
                    self.clients, function_call
                )
            
                response=self.gemini_service.send_message(tool_result_parts)
                final_text_response = self.gemini_service.text_from_message(response)
                break
            else:
                final_text_response = self.gemini_service.text_from_message(
                    response
                )
                break

        return final_text_response
