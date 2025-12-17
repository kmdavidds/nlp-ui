"""
LLM client module for interacting with OpenRouter API.

This module handles communication with the OpenRouter API to analyze
thesis text for discourse and coherence errors.
"""

import requests
import json
import time
import logging
from typing import List, Dict, Optional
from .prompts import SYSTEM_PROMPT, get_user_prompt

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API Configuration
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "tngtech/deepseek-r1t2-chimera:free"
DEFAULT_DELAY = 2.5  # seconds between API calls


class LLMError(Exception):
    """Base exception for LLM-related errors."""
    pass


class InvalidAPIKeyError(LLMError):
    """Raised when API key is invalid."""
    pass


class NetworkError(LLMError):
    """Raised when network request fails."""
    pass


class RateLimitError(LLMError):
    """Raised when rate limit is exceeded."""
    pass


class ResponseParsingError(LLMError):
    """Raised when LLM response cannot be parsed."""
    pass


class OpenRouterClient:
    """Client for interacting with OpenRouter API."""
    def __init__(self, api_key: str, model: str = DEFAULT_MODEL, delay: float = DEFAULT_DELAY):
        """
        Initialize OpenRouter client.
        
        Args:
            api_key: OpenRouter API key
            model: Model name (default: tngtech/deepseek-r1t2-chimera:free)
            delay: Delay in seconds between API calls (default: 2.5)
        
        Example:
            >>> client = OpenRouterClient(api_key="sk-or-...")
            >>> errors = client.analyze_text("Sample thesis text...", 1, 5)
        """
        if not api_key or not api_key.strip():
            raise InvalidAPIKeyError("API key cannot be empty")
        
        self.api_key = api_key.strip()
        self.model = model
        self.delay = delay
        self.last_request_time = 0
        
        logger.info(f"Initialized OpenRouter client with model: {model}")
    
    def _wait_for_rate_limit(self):
        """Enforce rate limiting by waiting if necessary."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.delay:
            wait_time = self.delay - elapsed
            logger.debug(f"Rate limiting: waiting {wait_time:.2f} seconds")
            time.sleep(wait_time)
    
    def _make_request(self, messages: List[Dict[str, str]], temperature: float = 0.3, max_tokens: int = 4096) -> str:
        """
        Make a request to OpenRouter API.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature (default: 0.3 for consistency)
            max_tokens: Maximum tokens in response (default: 4096)
        
        Returns:
            Response text from the model
        
        Raises:
            InvalidAPIKeyError: If API key is invalid
            NetworkError: If network request fails
            RateLimitError: If rate limit is exceeded
        """
        # Wait for rate limiting
        self._wait_for_rate_limit()
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            logger.debug(f"Making API request to OpenRouter")
            response = requests.post(
                OPENROUTER_API_URL,
                headers=headers,
                json=payload,
                timeout=120  # 2 minute timeout
            )
            
            # Update last request time
            self.last_request_time = time.time()
            
            # Check for errors
            if response.status_code == 401:
                raise InvalidAPIKeyError("Invalid API key. Please check your OpenRouter API key.")
            elif response.status_code == 429:
                raise RateLimitError("Rate limit exceeded. Please wait a moment and try again.")
            elif response.status_code >= 500:
                raise NetworkError(f"OpenRouter server error (status {response.status_code}). Please try again later.")
            elif response.status_code != 200:
                raise NetworkError(f"API request failed with status {response.status_code}: {response.text}")
            
            # Parse response
            response_data = response.json()
            
            if 'choices' not in response_data or not response_data['choices']:
                raise NetworkError("Invalid response format from API")
            
            content = response_data['choices'][0]['message']['content']
            logger.debug(f"Received response with {len(content)} characters")
            
            return content
        
        except requests.exceptions.Timeout:
            raise NetworkError("Request timed out. Please check your internet connection and try again.")
        except requests.exceptions.ConnectionError:
            raise NetworkError("Connection failed. Please check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Network error: {str(e)}")
        except json.JSONDecodeError:
            raise NetworkError("Failed to parse API response")
        except KeyError as e:
            raise NetworkError(f"Unexpected response format: missing {str(e)}")
    
    def analyze_text(self, text: str, page_start: int, page_end: int) -> List[Dict[str, any]]:
        """
        Analyze text for discourse and coherence errors.
        
        Args:
            text: Text to analyze
            page_start: Starting page number
            page_end: Ending page number
        
        Returns:
            List of error dictionaries with format:
            [
                {
                    'page': int,
                    'context': str,
                    'mistake': str,
                    'correction': str,
                    'error_type': str
                },
                ...
            ]
        
        Raises:
            ResponseParsingError: If response cannot be parsed as JSON
            LLMError: For other API/processing errors
        
        Example:
            >>> client = OpenRouterClient(api_key="sk-or-...")
            >>> errors = client.analyze_text("Teks tesis...", 1, 5)
            >>> print(f"Found {len(errors)} errors")
        """
        # Prepare messages
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": get_user_prompt(text, page_start, page_end)}
        ]
        
        logger.info(f"Analyzing text from pages {page_start} to {page_end}")
        
        try:
            # Make API request
            response_text = self._make_request(messages)
            
            # Try to parse as JSON
            errors = self._parse_response(response_text)
            
            logger.info(f"Found {len(errors)} errors in pages {page_start}-{page_end}")
            return errors
        
        except (InvalidAPIKeyError, NetworkError, RateLimitError):
            # Re-raise these as-is
            raise
        except Exception as e:
            logger.error(f"Unexpected error during analysis: {str(e)}")
            raise LLMError(f"Unexpected error: {str(e)}")
    
    def _parse_response(self, response_text: str) -> List[Dict[str, any]]:
        """
        Parse LLM response into structured error list.
        
        Args:
            response_text: Raw response text from LLM
        
        Returns:
            List of error dictionaries
        
        Raises:
            ResponseParsingError: If response cannot be parsed
        """
        # Clean response text
        response_text = response_text.strip()
        
        # Try to extract JSON if it's wrapped in markdown code blocks
        if '```json' in response_text:
            start = response_text.find('```json') + 7
            end = response_text.find('```', start)
            response_text = response_text[start:end].strip()
        elif '```' in response_text:
            start = response_text.find('```') + 3
            end = response_text.find('```', start)
            response_text = response_text[start:end].strip()
        
        try:
            # Parse JSON
            errors = json.loads(response_text)
            
            # Validate format
            if not isinstance(errors, list):
                raise ResponseParsingError("Response is not a JSON array")
            
            # Validate each error object
            validated_errors = []
            for error in errors:
                if not isinstance(error, dict):
                    logger.warning(f"Skipping non-dict error: {error}")
                    continue
                
                # Check required fields
                required_fields = ['page', 'context', 'mistake', 'correction', 'error_type']
                if not all(field in error for field in required_fields):
                    logger.warning(f"Skipping error with missing fields: {error}")
                    continue
                
                validated_errors.append(error)
            
            return validated_errors
        
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {str(e)}")
            logger.error(f"Response text: {response_text[:500]}")
            raise ResponseParsingError(
                "LLM returned invalid JSON format. Please try again. "
                "If the problem persists, the document may be too complex."
            )
        except Exception as e:
            logger.error(f"Response validation error: {str(e)}")
            raise ResponseParsingError(f"Failed to validate response: {str(e)}")


def analyze_document(
    api_key: str,
    pages_data: List[Dict[str, any]],
    processing_mode: str = "chunked",
    chunk_size: int = 5,
    progress_callback: Optional[callable] = None
) -> List[Dict[str, any]]:
    """
    Analyze an entire document for errors.
    
    This is a high-level convenience function that handles both full and chunked processing.
    
    Args:
        api_key: OpenRouter API key
        pages_data: List of page dictionaries from document_parser
        processing_mode: "full" or "chunked" (default: "chunked")
        chunk_size: Pages per chunk when using chunked mode (default: 5)
        progress_callback: Optional callback function(current, total) for progress updates
    
    Returns:
        List of all errors found across the document
    
    Raises:
        LLMError: For API or processing errors
    
    Example:
        >>> from utils.document_parser import parse_document
        >>> pages = parse_document(file_path='thesis.pdf')
        >>> 
        >>> def update_progress(current, total):
        ...     print(f"Processing {current}/{total}...")
        >>> 
        >>> errors = analyze_document(
        ...     api_key="sk-or-...",
        ...     pages_data=pages,
        ...     processing_mode="chunked",
        ...     progress_callback=update_progress
        ... )
        >>> print(f"Total errors: {len(errors)}")
    """
    from .document_parser import chunk_pages, get_chunk_text
    
    client = OpenRouterClient(api_key=api_key)
    all_errors = []
    
    if processing_mode == "full":
        # Process entire document at once
        logger.info("Processing document in full mode")
        
        # Combine all pages
        full_text = "\n\n".join([
            f"--- Halaman {page['page']} ---\n{page['text']}"
            for page in pages_data
        ])
        
        if progress_callback:
            progress_callback(0, 1)
        
        errors = client.analyze_text(
            text=full_text,
            page_start=1,
            page_end=len(pages_data)
        )
        all_errors.extend(errors)
        
        if progress_callback:
            progress_callback(1, 1)
    
    else:  # chunked mode
        logger.info(f"Processing document in chunked mode ({chunk_size} pages per chunk)")
        
        # Split into chunks
        chunks = chunk_pages(pages_data, chunk_size=chunk_size)
        total_chunks = len(chunks)
        
        for i, chunk in enumerate(chunks):
            chunk_num = i + 1
            page_start = chunk[0]['page']
            page_end = chunk[-1]['page']
            
            logger.info(f"Processing chunk {chunk_num}/{total_chunks} (pages {page_start}-{page_end})")
            
            if progress_callback:
                progress_callback(chunk_num - 1, total_chunks)
            
            # Get chunk text
            chunk_text = get_chunk_text(chunk)
            
            # Analyze chunk
            errors = client.analyze_text(
                text=chunk_text,
                page_start=page_start,
                page_end=page_end
            )
            all_errors.extend(errors)
            
            logger.info(f"Found {len(errors)} errors in chunk {chunk_num}")
        
        if progress_callback:
            progress_callback(total_chunks, total_chunks)
    
    logger.info(f"Analysis complete. Total errors found: {len(all_errors)}")
    return all_errors
