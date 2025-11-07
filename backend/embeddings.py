import requests
from typing import List
from langchain_core.embeddings import Embeddings
from config import get_settings
import logging
import time
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)
settings = get_settings()


class RateLimitError(Exception):
    """Exception raised when API rate limit is hit."""
    pass


class TestLeafEmbeddings(Embeddings):
    """Custom embeddings class for TestLeaf API."""
    
    def __init__(
        self,
        api_base: str,
        email: str,
        token: str,
        model: str
    ):
        self.api_base = api_base.rstrip('/')
        self.email = email
        self.token = token
        self.model = model
    
    def _call_api(self, text: str) -> List[float]:
        """Call TestLeaf embedding API."""
        headers = {
            "Content-Type": "application/json",
            "x-user-email": self.email,
            "Authorization": f"Bearer {self.token}",
        }
        payload = {
            "input": text,
            "model": self.model
        }
        
        try:
            response = requests.post(
                f"{self.api_base}/embedding/text/{self.email}",
                headers=headers,
                json=payload,
                timeout=360,
            )
            response.raise_for_status()
            result = response.json()
            
            if (
                isinstance(result, dict)
                and "data" in result
                and len(result["data"]) > 0
                and "embedding" in result["data"][0]
            ):
                return result["data"][0]["embedding"]
            else:
                logger.error("No embedding found in TestLeaf API response")
                return []
                
        except Exception as e:
            logger.error(f"TestLeaf API Error: {e}")
            raise
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents."""
        return [self._call_api(text.strip()) for text in texts if text.strip()]
    
    def embed_query(self, text: str) -> List[float]:
        """Embed a single query."""
        return self._call_api(text.strip())


class EmbeddingService:
    """Service for generating embeddings."""
    
    def __init__(self):
        self.settings = settings
        self.embeddings = self._initialize_embeddings()
    
    def _initialize_embeddings(self) -> Embeddings:
        """Initialize the appropriate embedding model."""
        provider = self.settings.embedding_provider.lower()
        
        if provider == "testleaf":
            logger.info("Initializing TestLeaf embeddings")
            return TestLeafEmbeddings(
                api_base=self.settings.testleaf_api_base,
                email=self.settings.testleaf_user_email,
                token=self.settings.testleaf_auth_token,
                model=self.settings.embedding_model
            )
        
        elif provider == "mistral":
            logger.info("Initializing Mistral embeddings")
            try:
                from langchain_mistralai import MistralAIEmbeddings
                return MistralAIEmbeddings(
                    api_key=self.settings.mistral_api_key,
                    model="mistral-embed"
                )
            except ImportError:
                raise ImportError("langchain-mistralai is required for Mistral embeddings")
        
        else:
            raise ValueError(f"Unsupported embedding provider: {provider}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(RateLimitError)
    )
    async def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text with retry logic."""
        try:
            return self.embeddings.embed_query(text)
        except Exception as e:
            error_msg = str(e)
            # Check if it's a rate limit error
            if "429" in error_msg or "Too Many Requests" in error_msg or "'data'" in error_msg:
                logger.warning(f"Rate limit hit, will retry: {error_msg}")
                raise RateLimitError(f"Mistral API rate limit exceeded. Please wait a moment and try again.")
            logger.error(f"Error generating embedding: {e}")
            raise ValueError(f"Failed to generate embedding: {error_msg}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(RateLimitError)
    )
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts with retry logic."""
        try:
            return self.embeddings.embed_documents(texts)
        except Exception as e:
            error_msg = str(e)
            # Check if it's a rate limit error
            if "429" in error_msg or "Too Many Requests" in error_msg or "'data'" in error_msg:
                logger.warning(f"Rate limit hit, will retry: {error_msg}")
                raise RateLimitError(f"Mistral API rate limit exceeded. Please wait a moment and try again.")
            logger.error(f"Error generating embeddings: {e}")
            raise ValueError(f"Failed to generate embeddings: {error_msg}")


# Global embedding service instance
embedding_service = EmbeddingService()
