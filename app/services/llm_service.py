import logging
from typing import Optional, AsyncGenerator
import asyncio

from ..config import settings

try:
    from openai import AsyncOpenAI
    import httpx
except ImportError:
    AsyncOpenAI = None
    httpx = None

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.default_llm = settings.default_llm
        self.gemini_client = None
        self.openai_client = None
        self._initialize_clients()
    
    def _initialize_clients(self):
        """Initialize LLM clients based on available API keys"""
        if settings.gemini_api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=settings.gemini_api_key)
                self.gemini_client = genai.GenerativeModel('gemini-pro')
                logger.info("Gemini client initialized")
            except ImportError:
                logger.warning("google-generativeai not installed, Gemini unavailable")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini: {e}")
        
        # Initialize OpenAI client if API key is provided
        if settings.openai_api_key and settings.openai_api_key != "your_openai_api_key_here":
            try:
                if AsyncOpenAI and httpx:
                    self.openai_client = AsyncOpenAI(
                        api_key=settings.openai_api_key,
                        timeout=httpx.Timeout(60.0),
                        max_retries=3
                    )
                    logger.info("OpenAI client initialized")
                else:
                    logger.warning("OpenAI package not available")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI: {e}")
    
    async def generate_response(self, question: str, context: str) -> str:
        """Generate a response using the configured LLM"""
        prompt = self._build_prompt(question, context)
        
        if self.default_llm == "gemini" and self.gemini_client:
            return await self._generate_gemini_response(prompt)
        elif self.default_llm == "openai" and self.openai_client:
            return await self._generate_openai_response(prompt)
        else:
            # Fallback to simple response if no LLM available
            return self._generate_fallback_response(question, context)
    
    async def generate_response_stream(self, question: str, context: str) -> AsyncGenerator[str, None]:
        """Generate a streaming response using the configured LLM"""
        prompt = self._build_prompt(question, context)
        
        if self.default_llm == "gemini" and self.gemini_client:
            async for chunk in self._generate_gemini_stream(prompt):
                yield chunk
        elif self.default_llm == "openai" and self.openai_client:
            async for chunk in self._generate_openai_stream(prompt):
                yield chunk
        else:
            # Fallback streaming response
            response = self._generate_fallback_response(question, context)
            # Simulate streaming by yielding words
            words = response.split()
            for word in words:
                yield word + " "
                await asyncio.sleep(0.05)  # Small delay to simulate streaming
    
    def _build_prompt(self, question: str, context: str) -> str:
        """Build the prompt for the LLM"""
        return f"""You are a helpful assistant that answers questions based on the provided context.

Context:
{context}

Question: {question}

Instructions:
- Answer the question based only on the provided context
- If the context doesn't contain relevant information, say so
- Be concise and helpful
- Cite sources when available

Answer:"""
    
    async def _generate_gemini_response(self, prompt: str) -> str:
        """Generate response using Gemini"""
        try:
            response = await asyncio.to_thread(
                self.gemini_client.generate_content,
                prompt,
                generation_config={
                    'max_output_tokens': settings.max_tokens,
                    'temperature': settings.temperature
                }
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            raise
    
    async def _generate_gemini_stream(self, prompt: str) -> AsyncGenerator[str, None]:
        """Generate streaming response using Gemini"""
        try:
            response = await asyncio.to_thread(
                self.gemini_client.generate_content,
                prompt,
                generation_config={
                    'max_output_tokens': settings.max_tokens,
                    'temperature': settings.temperature
                },
                stream=True
            )
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            logger.error(f"Gemini streaming failed: {e}")
            yield f"Error: {str(e)}"
    
    async def _generate_openai_response(self, prompt: str) -> str:
        """Generate response using OpenAI"""
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=settings.max_tokens,
                temperature=settings.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI generation failed: {e}")
            raise
    
    async def _generate_openai_stream(self, prompt: str) -> AsyncGenerator[str, None]:
        """Generate streaming response using OpenAI"""
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=settings.max_tokens,
                temperature=settings.temperature,
                stream=True
            )
            
            async for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error(f"OpenAI streaming failed: {e}")
            yield f"Error: {str(e)}"
    
    def _generate_fallback_response(self, question: str, context: str) -> str:
        """Generate a simple fallback response when no LLM is available"""
        if context.strip():
            return f"Based on the available context, I found the following information related to your question '{question}':\n\n{context[:500]}..."
        else:
            return f"I don't have enough information to answer the question: '{question}'. Please make sure you have uploaded relevant documents."