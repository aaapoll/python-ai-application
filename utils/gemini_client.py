import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = "gemini-3.1-flash-lite"


def _client(api_key: str = None) -> genai.Client:
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY が設定されていません。サイドバーまたは .env ファイルに API キーを設定してください。")
    return genai.Client(api_key=key)


def generate(prompt: str, system_instruction: str = None, model_name: str = DEFAULT_MODEL, api_key: str = None) -> str:
    client = _client(api_key)
    config = None
    if system_instruction:
        config = types.GenerateContentConfig(system_instruction=system_instruction)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=config,
    )
    return response.text


def stream_generate(prompt: str, system_instruction: str = None, model_name: str = DEFAULT_MODEL, api_key: str = None):
    client = _client(api_key)
    config = None
    if system_instruction:
        config = types.GenerateContentConfig(system_instruction=system_instruction)
    for chunk in client.models.generate_content_stream(
        model=model_name,
        contents=prompt,
        config=config,
    ):
        if chunk.text:
            yield chunk.text
