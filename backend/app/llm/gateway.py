from abc import ABC, abstractmethod
from typing import AsyncGenerator, Any

class LLMGateway(ABC):
    """
    Abstract interface for LLM providers.
    Ensures the business logic doesn't care if we use Ollama, Groq, or OpenAI.
    """

    @abstractmethod
    async def stream_response(self, prompt: str, history: list[dict]) -> AsyncGenerator[str, None]:
        """
        Stream text response from the LLM.
        """
        pass

    @abstractmethod
    async def get_response(self, prompt: str, history: list[dict]) -> str:
        """
        Get full text response (non-streaming).
        """
        pass

import asyncio

from openai import AsyncOpenAI
import os

class MockLLMGateway(LLMGateway):
    """
    A hollow implementation for Phase 1 verification and testing without cost.
    """
    async def stream_response(self, prompt: str, history: list[dict]) -> AsyncGenerator[str, None]:
        mock_response = "This is a streamed response from the Mock LLM Gateway."
        for word in mock_response.split():
            yield word + " "
            await asyncio.sleep(0.05) # Simulate latency
    
    async def get_response(self, prompt: str, history: list[dict]) -> str:
        return "This is a static response from the Mock LLM Gateway."

class OllamaLLMGateway(LLMGateway):
    """
    Concrete implementation using OpenAI-compatible SDK for Ollama.
    """
    def __init__(self, base_url: str, api_key: str, model: str):
        self.client = AsyncOpenAI(base_url=base_url, api_key=api_key)
        self.model = model

    async def stream_response(self, prompt: str, history: list[dict]) -> AsyncGenerator[str, None]:
        # Construct messages: System + History + New Prompt
        messages = [{"role": "system", "content": "You are a helpful AI assistant."}]
        messages.extend(history)
        messages.append({"role": "user", "content": prompt})

        try:
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True
            )
            async for chunk in stream:
                content = chunk.choices[0].delta.content
                if content:
                    yield content
        except Exception as e:
            yield f"\n[LLM Connection Error: {str(e)}]"

    async def get_response(self, prompt: str, history: list[dict]) -> str:
        # Non-streaming fallback
        messages = [{"role": "system", "content": "You are a helpful AI assistant."}]
        messages.extend(history)
        messages.append({"role": "user", "content": prompt})
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages
        )
        return response.choices[0].message.content
