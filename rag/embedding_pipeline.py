"""Embedding pipeline for generating vector representations of text."""

import logging
from typing import List, Dict, Optional, Union
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class EmbeddingPipeline:
    """
    Responsible for generating embeddings using sentence-transformers.
    
    This class handles:
    - Loading pre-trained embedding models
    - Generating embeddings for news articles
    - Batch processing for efficiency
    - Caching embeddings to avoid recomputation
    - Normalization and preprocessing of text
    
    Attributes:
        model_name (str): Name of the sentence-transformer model
        model (SentenceTransformer): Loaded embedding model
        embedding_dim (int): Dimension of embedding vectors
        cache (Dict): Cache for computed embeddings
    
    Supported Models:
        - 'all-MiniLM-L6-v2': Fast, 384 dimensions (default)
        - 'all-mpnet-base-v2': High quality, 768 dimensions
        - 'paraphrase-multilingual-MiniLM-L12-v2': Multilingual support
    
    Example:
        >>> pipeline = EmbeddingPipeline(model_name='all-MiniLM-L6-v2')
        >>> text = "Reliance Industries reports strong Q4 earnings"
        >>> embedding = pipeline.generate_embedding(text)
        >>> print(f"Embedding shape: {embedding.shape}")
    """
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2', device: str = 'cpu'):
        """
        Initialize the EmbeddingPipeline with a specific model.
        
        Args:
            model_name: Name of the sentence-transformer model to use
            device: Device to run model on ('cpu' or 'cuda')
        """
        self.model_name = model_name
        self.device = device
        self.model = None
        self.embedding_dim = None
        self.cache = {}
        
        logger.info(f"Initializing EmbeddingPipeline with model: {model_name}")
        self._load_model()
    
    def _load_model(self):
        """
        Load the sentence-transformer model.
        
        Raises:
            RuntimeError: If model fails to load
        """
        try:
            self.model = SentenceTransformer(self.model_name, device=self.device)
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
            logger.info(f"Model loaded successfully. Embedding dimension: {self.embedding_dim}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise RuntimeError(f"Model loading failed: {e}")
    
    def generate_embedding(self, text: str, normalize: bool = True) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Input text to embed
            normalize: Whether to L2-normalize the embedding
        
        Returns:
            Numpy array of shape (embedding_dim,)
        
        Example:
            >>> embedding = pipeline.generate_embedding("Stock market news")
            >>> print(embedding.shape)  # (384,)
        """
        if not text or not text.strip():
            logger.warning("Empty text provided, returning zero vector")
            return np.zeros(self.embedding_dim)
        
        # Check cache
        cache_key = hash(text)
        if cache_key in self.cache:
            logger.debug("Returning cached embedding")
            return self.cache[cache_key]
        
        # Generate embedding
        try:
            embedding = self.model.encode(
                text,
                normalize_embeddings=normalize,
                show_progress_bar=False
            )
            
            # Cache the result
            self.cache[cache_key] = embedding
            
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return np.zeros(self.embedding_dim)
    
    def generate_batch_embeddings(
        self, 
        texts: List[str], 
        batch_size: int = 32,
        normalize: bool = True
    ) -> np.ndarray:
        """
        Generate embeddings for multiple texts in batch.
        
        Args:
            texts: List of input texts
            batch_size: Batch size for processing
            normalize: Whether to L2-normalize embeddings
        
        Returns:
            Numpy array of shape (len(texts), embedding_dim)
        
        Example:
            >>> texts = ["News 1", "News 2", "News 3"]
            >>> embeddings = pipeline.generate_batch_embeddings(texts)
            >>> print(embeddings.shape)  # (3, 384)
        """
        if not texts:
            logger.warning("Empty text list provided")
            return np.array([])
        
        logger.info(f"Generating embeddings for {len(texts)} texts")
        
        try:
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                normalize_embeddings=normalize,
                show_progress_bar=len(texts) > 100
            )
            
            return embeddings
        except Exception as e:
            logger.error(f"Error in batch embedding generation: {e}")
            return np.zeros((len(texts), self.embedding_dim))
    
    def embed_articles(self, articles: List[Dict], text_field: str = 'content') -> List[Dict]:
        """
        Generate embeddings for a list of articles.
        
        Args:
            articles: List of article dictionaries
            text_field: Field name containing text to embed
        
        Returns:
            Articles with 'embedding' field added
        
        Example:
            >>> articles = [
            ...     {'title': 'News 1', 'content': 'Content 1'},
            ...     {'title': 'News 2', 'content': 'Content 2'}
            ... ]
            >>> embedded = pipeline.embed_articles(articles)
        """
        if not articles:
            return []
        
        # Extract texts
        texts = []
        for article in articles:
            # Combine title and content for richer embeddings
            title = article.get('title', '')
            content = article.get(text_field, '')
            combined_text = f"{title}. {content}"
            texts.append(combined_text)
        
        # Generate embeddings
        embeddings = self.generate_batch_embeddings(texts)
        
        # Add embeddings to articles
        for article, embedding in zip(articles, embeddings):
            article['embedding'] = embedding.tolist()
            article['embedding_model'] = self.model_name
        
        logger.info(f"Generated embeddings for {len(articles)} articles")
        return articles
    
    def compute_similarity(self, text1: str, text2: str) -> float:
        """
        Compute cosine similarity between two texts.
        
        Args:
            text1: First text
            text2: Second text
        
        Returns:
            Similarity score between -1 and 1
        
        Example:
            >>> sim = pipeline.compute_similarity("Stock rises", "Market gains")
            >>> print(f"Similarity: {sim:.3f}")
        """
        emb1 = self.generate_embedding(text1, normalize=True)
        emb2 = self.generate_embedding(text2, normalize=True)
        
        similarity = np.dot(emb1, emb2)
        return float(similarity)
    
    def clear_cache(self):
        """Clear the embedding cache to free memory."""
        self.cache.clear()
        logger.info("Embedding cache cleared")
    
    def get_cache_size(self) -> int:
        """
        Get the number of cached embeddings.
        
        Returns:
            Number of cached embeddings
        """
        return len(self.cache)
