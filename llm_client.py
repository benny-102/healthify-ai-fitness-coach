# llm_client.py

import os
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from groq import Groq


# --------------------------------------------------
# Abstract Base Client
# --------------------------------------------------

class BaseLLMClient(ABC):
    @abstractmethod
    def generate(
        self,
        messages: Optional[List[Dict[str, str]]] = None,
        system_instruction: Optional[str] = None,
        user_prompt: Optional[str] = None
    ) -> str:
        pass


# --------------------------------------------------
# Groq LLaMA Client
# --------------------------------------------------

class GroqLLaMAClient(BaseLLMClient):
    """
    Groq-powered LLaMA client (provider-agnostic agent interface).
    Designed for WhatsApp-safe responses.
    """

    def __init__(self, model_name: Optional[str] = None):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))

        # Use env var if provided, otherwise default safely
        self.model_name = model_name or os.getenv(
            "GROQ_MODEL",
            "llama-3.1-8b-instant"
        )

    def generate(
        self,
        messages: Optional[List[Dict[str, str]]] = None,
        system_instruction: Optional[str] = None,
        user_prompt: Optional[str] = None
    ) -> str:
        """
        Generates a response using Groq's chat completion API.
        Hard-limited for WhatsApp delivery.
        """

        if messages is None:
            messages = []

            if system_instruction:
                messages.append({
                    "role": "system",
                    "content": system_instruction
                })

            if user_prompt:
                messages.append({
                    "role": "user",
                    "content": user_prompt
                })

        completion = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=0.4,
            max_tokens=220  # ✅ WhatsApp-safe hard limit
        )

        return completion.choices[0].message.content.strip()