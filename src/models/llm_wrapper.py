"""
LLM Wrapper - Abstraction layer for LLM calls
Supports both stub mode (default) and API mode
"""
from typing import Dict, Any
import random


class LLMWrapper:
    """Abstract LLM interface with swappable backends"""
    
    def __init__(self, mode: str = "stub", provider: str = "openai", 
                 temperature: float = 0.0, **kwargs):
        """
        Initialize LLM wrapper
        
        Args:
            mode: "stub" (default, no API) or "api" (real API calls)
            provider: API provider when mode="api" (e.g., "openai")
            temperature: Generation temperature (0.0 for deterministic)
            **kwargs: Additional provider-specific config
        """
        self.mode = mode.lower()
        self.provider = provider.lower()
        self.temperature = temperature
        self.config = kwargs
        
        # Validate mode
        if self.mode not in ["stub", "api"]:
            raise ValueError(f"Invalid mode: {self.mode}. Must be 'stub' or 'api'")
        
        # Initialize backend
        if self.mode == "api":
            self._init_api_backend()
        else:
            self._init_stub_backend()
    
    def _init_stub_backend(self):
        """Initialize deterministic stub backend (no API calls)"""
        self.backend_type = "stub"
        # Stub responses are deterministic and rule-based
    
    def _init_api_backend(self):
        """Initialize API backend (requires API keys)"""
        self.backend_type = "api"
        
        if self.provider == "openai":
            # Import only if API mode is enabled
            try:
                import openai  # type: ignore
                self.api_client = openai
                # API key should be in environment or config
            except ImportError:
                raise ImportError(
                    "OpenAI package not installed. Run: pip install openai"
                )
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def generate(self, prompt: str, max_tokens: int = 500) -> str:
        """
        Generate text from prompt
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        if self.mode == "stub":
            return self._generate_stub(prompt, max_tokens)
        else:
            return self._generate_api(prompt, max_tokens)
    
    def _generate_stub(self, prompt: str, max_tokens: int) -> str:
        """
        Deterministic stub generation (no API calls)
        Returns rule-based responses for testing
        """
        prompt_lower = prompt.lower()
        
        # Deterministic responses based on prompt patterns
        if "summarize" in prompt_lower:
            return "STUB: This is a deterministic summary of the input text. Key points extracted."
        
        elif "classify" in prompt_lower or "sentiment" in prompt_lower:
            return "STUB: Sentiment classification - Neutral (confidence: 0.75)"
        
        elif "extract" in prompt_lower and "entities" in prompt_lower:
            return "STUB: Extracted entities - [Entity1, Entity2, Entity3]"
        
        elif "question" in prompt_lower:
            return "STUB: This is a deterministic answer to your question."
        
        else:
            return f"STUB: Deterministic response to prompt (length: {len(prompt)} chars)"
    
    def _generate_api(self, prompt: str, max_tokens: int) -> str:
        """
        Real API generation (requires API key)
        """
        if self.provider == "openai":
            try:
                response = self.api_client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=self.temperature
                )
                return response.choices[0].message.content
            except Exception as e:
                raise RuntimeError(f"OpenAI API call failed: {str(e)}")
        else:
            raise NotImplementedError(f"Provider {self.provider} not implemented")
    
    def embed(self, text: str) -> list[float]:
        """
        Generate embeddings (stub returns random vector)
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        if self.mode == "stub":
            # Return deterministic fake embedding
            random.seed(len(text))  # Deterministic based on input
            return [random.random() for _ in range(128)]
        
        # Real API embedding
        if self.provider == "openai":
            try:
                response = self.api_client.Embedding.create(  # type: ignore
                    model="text-embedding-ada-002",
                    input=text
                )
                return response.data[0].embedding  # type: ignore
            except Exception as e:
                raise RuntimeError(f"OpenAI embedding failed: {str(e)}")
        
        raise NotImplementedError(f"Embedding not supported for provider: {self.provider}")
    
    def get_config(self) -> Dict[str, Any]:
        """Return current configuration"""
        return {
            'mode': self.mode,
            'provider': self.provider,
            'temperature': self.temperature,
            'backend_type': self.backend_type
        }
    
    def is_deterministic(self) -> bool:
        """Check if current config is deterministic"""
        return self.mode == "stub" or self.temperature == 0.0
