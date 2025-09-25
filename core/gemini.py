import google.generativeai as genai
from google.generativeai.types import GenerationConfig, ContentType, FunctionLibrary
import os

class Gemini:
    def __init__(self,api_key:str ,model:str):
        genai.configure(api_key=api_key)
        self.model=genai.GenerativeModel(model)
        self.chat=None

    def start_chat(self, history:list[ContentType]):
        self.chat=self.model.start_chat(history=history)

    def send_message(self, message:str, tools:list[ContentType]| FunctionLibrary | None=None)-> str:
        if not self.chat:
            raise Exception("Chat session not started")
        
        response = self.chat.send_message(message, tools=tools)
        return response
    
    def add_user_message(self, messages:list, message):
        messages.append({"role":"user", "parts":[message]})

    def add_assistant_message(self, messages:list, message):
        messages.append({"role":"model", "parts":[message]})

    def text_from_message(self, response)-> str:
        return response.text