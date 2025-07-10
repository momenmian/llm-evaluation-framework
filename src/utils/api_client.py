"""
API client for LLM services (OpenAI, Anthropic)
"""

import os
import json
import time
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime
import aiohttp
from dataclasses import dataclass

from .logger import get_logger


@dataclass
class APIResponse:
    """API response wrapper"""
    content: str
    model: str
    tokens_used: int
    response_time: float
    success: bool
    error_message: Optional[str] = None


class APIClient:
    """Client for interacting with LLM APIs"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
        self.session = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def call_openai(self, prompt: str, system_prompt: str = None, 
                         model: str = None, temperature: float = None,
                         max_tokens: int = None) -> APIResponse:
        """Call OpenAI API"""
        start_time = time.time()
        
        try:
            # Configuration
            api_key = self.config.get("api", {}).get("openai", {}).get("api_key", os.getenv("OPENAI_API_KEY"))
            model = model or self.config.get("api", {}).get("openai", {}).get("model", "gpt-4.1-mini")
            temperature = temperature or self.config.get("api", {}).get("openai", {}).get("temperature", 0.1)
            max_tokens = max_tokens or self.config.get("api", {}).get("openai", {}).get("max_tokens", 2000)
            
            if not api_key or api_key == "your-openai-api-key-here":
                return APIResponse(
                    content="Error: OpenAI API key not configured",
                    model=model,
                    tokens_used=0,
                    response_time=time.time() - start_time,
                    success=False,
                    error_message="API key not configured"
                )
            
            # Prepare messages
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            # API request
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            async with self.session.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    content = data["choices"][0]["message"]["content"]
                    tokens_used = data["usage"]["total_tokens"]
                    
                    return APIResponse(
                        content=content,
                        model=model,
                        tokens_used=tokens_used,
                        response_time=time.time() - start_time,
                        success=True
                    )
                else:
                    error_text = await response.text()
                    return APIResponse(
                        content=f"API Error: {error_text}",
                        model=model,
                        tokens_used=0,
                        response_time=time.time() - start_time,
                        success=False,
                        error_message=error_text
                    )
                    
        except Exception as e:
            self.logger.error(f"OpenAI API call failed: {str(e)}")
            return APIResponse(
                content=f"Exception: {str(e)}",
                model=model or "gpt-4.1-mini",
                tokens_used=0,
                response_time=time.time() - start_time,
                success=False,
                error_message=str(e)
            )
    
    async def call_anthropic(self, prompt: str, system_prompt: str = None,
                           model: str = None, temperature: float = None,
                           max_tokens: int = None) -> APIResponse:
        """Call Anthropic API"""
        start_time = time.time()
        
        try:
            # Configuration
            api_key = self.config.get("api", {}).get("anthropic", {}).get("api_key", os.getenv("ANTHROPIC_API_KEY"))
            model = model or self.config.get("api", {}).get("anthropic", {}).get("model", "claude-3-sonnet-20240229")
            temperature = temperature or self.config.get("api", {}).get("anthropic", {}).get("temperature", 0.1)
            max_tokens = max_tokens or self.config.get("api", {}).get("anthropic", {}).get("max_tokens", 2000)
            
            if not api_key or api_key == "your-anthropic-api-key-here":
                return APIResponse(
                    content="Error: Anthropic API key not configured",
                    model=model,
                    tokens_used=0,
                    response_time=time.time() - start_time,
                    success=False,
                    error_message="API key not configured"
                )
            
            # Prepare messages
            messages = [{"role": "user", "content": prompt}]
            
            # API request
            headers = {
                "x-api-key": api_key,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            if system_prompt:
                payload["system"] = system_prompt
            
            async with self.session.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=payload
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    content = data["content"][0]["text"]
                    tokens_used = data["usage"]["input_tokens"] + data["usage"]["output_tokens"]
                    
                    return APIResponse(
                        content=content,
                        model=model,
                        tokens_used=tokens_used,
                        response_time=time.time() - start_time,
                        success=True
                    )
                else:
                    error_text = await response.text()
                    return APIResponse(
                        content=f"API Error: {error_text}",
                        model=model,
                        tokens_used=0,
                        response_time=time.time() - start_time,
                        success=False,
                        error_message=error_text
                    )
                    
        except Exception as e:
            self.logger.error(f"Anthropic API call failed: {str(e)}")
            return APIResponse(
                content=f"Exception: {str(e)}",
                model=model or "claude-3-sonnet-20240229",
                tokens_used=0,
                response_time=time.time() - start_time,
                success=False,
                error_message=str(e)
            )
    
    async def call_llm(self, prompt: str, system_prompt: str = None,
                      provider: str = "openai", **kwargs) -> APIResponse:
        """Generic LLM call method"""
        if provider.lower() == "openai":
            return await self.call_openai(prompt, system_prompt, **kwargs)
        elif provider.lower() == "anthropic":
            return await self.call_anthropic(prompt, system_prompt, **kwargs)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def call_llm_sync(self, prompt: str, system_prompt: str = None,
                     provider: str = "openai", **kwargs) -> APIResponse:
        """Synchronous wrapper for LLM calls"""
        return asyncio.run(self.call_llm(prompt, system_prompt, provider, **kwargs)) 