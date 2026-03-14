"""Vector store for storing and retrieving embeddings using ChromaDB."""

import logging
from typing import List, Dict, Optional, Union
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import numpy as np

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Responsible for storing and retrieving embeddings using ChromaDB.
    
    This class handles:
    - Initializing and managing ChromaDB collections
    - Storing document embeddings with metadata
    - Semantic search and similarity queries
    - Filtering by metadata (ticker, date, source)
    - Batch operations for efficiency
    - Collection management (create, delete, list)
    
    Attributes:
        client (chromadb.Client): ChromaDB client instance
        collection_name (str): Name of the active collection
        collection (chromadb.Collection): Active collection object
    
    ChromaDB Features:
        - Persistent storage on disk
        - Fast similarity search using HNSW index
        - Metadata filtering
        - Automatic embedding generation (optional)
    
    Example:
        >>> store = VectorStore(collection_name='news_embeddings')
        >>> store.add_documents(
        ...     documents=["News article 1", "News article 2"],
        ...     embeddings=[[0.1, 0.2, ...], [0.3, 0.4, ...]],
        ...     metadatas=[{'ticker': 'RELIANCE'}, {'ticker': 'TCS'}]
        ... )
        >>> results = store.search("latest earnings report", top_k=5)
    """
    
    def __init__(
        self, 
        collection_name: str = 'stock_news',
        persist_directory: str = './data/chromadb',
        embedding_function: Optional[str] = None
    ):
        """
        Initialize the VectorStore with ChromaDB.
        
        Args:
            collection_name: Name of the collection to use
            persist_directory: Directory to persist ChromaDB data
            embedding_function: Optional embedding function name
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        
        logger.info(f"Initializing VectorStore with collection: {collection_name}")
        self._initialize_client()
        self._get_or_create_collection()
    
    def _initialize_client(self):
        """
        Initialize ChromaDB client with persistent storage.
        
        Raises:
            RuntimeError: If client initialization fails
        """
        try:
            self.client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            logger.info(f"ChromaDB client initialized at {self.persist_directory}")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB client: {e}")
            raise RuntimeError(f"ChromaDB initialization failed: {e}")
    
    def _get_or_create_collection(self):
        """
        Get existing collection or create a new one.
        """
        try:
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Stock news embeddings for RAG"}
            )
            logger.info(f"Collection '{self.collection_name}' ready")
        except Exception as e:
            logger.error(f"Failed to get/create collection: {e}")
            raise
    
    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict]] = None,
        ids: Optional[List[str]] = None
    ) -> bool:
        """
        Add documents with embeddings to the vector store.
        
        Args:
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: Optional list of metadata dictionaries
            ids: Optional list of document IDs (auto-generated if None)
        
        Returns:
            True if successful, False otherwise
        
        Example:
            >>> success = store.add_documents(
            ...     documents=["Article 1", "Article 2"],
            ...     embeddings=[[0.1, 0.2], [0.3, 0.4]],
            ...     metadatas=[{'ticker': 'RELIANCE'}, {'ticker': 'TCS'}]
            ... )
        """
        if not documents or not embeddings:
            logger.warning("Empty documents or embeddings provided")
            return False
        
        if len(documents) != len(embeddings):
            logger.error("Documents and embeddings length mismatch")
            return False
        
        try:
            # Generate IDs if not provided
            if ids is None:
                ids = [f"doc_{i}_{hash(doc)}" for i, doc in enumerate(documents)]
            
            # Add to collection
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(documents)} documents to collection")
            return True
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            return False
    
    def add_articles(self, articles: List[Dict]) -> bool:
        """
        Add news articles with embeddings to the store.
        
        Args:
            articles: List of article dictionaries with 'embedding' field
        
        Returns:
            True if successful, False otherwise
        
        Example:
            >>> articles = [
            ...     {
            ...         'title': 'News 1',
            ...         'content': 'Content 1',
            ...         'embedding': [0.1, 0.2, ...],
            ...         'ticker': 'RELIANCE',
            ...         'published_at': '2026-03-11'
            ...     }
            ... ]
            >>> store.add_articles(articles)
        """
        if not articles:
            return False
        
        documents = []
        embeddings = []
        metadatas = []
        ids = []
        
        for article in articles:
            # Combine title and content
            doc_text = f"{article.get('title', '')}. {article.get('content', '')}"
            documents.append(doc_text)
            
            # Extract embedding
            embedding = article.get('embedding', [])
            if not embedding:
                logger.warning(f"Article missing embedding: {article.get('title', 'Unknown')}")
                continue
            embeddings.append(embedding)
            
            # Extract metadata
            metadata = {
                'ticker': article.get('ticker', ''),
                'source': article.get('source', ''),
                'published_at': article.get('published_at', ''),
                'url': article.get('url', ''),
                'title': article.get('title', '')
            }
            metadatas.append(metadata)
            
            # Generate ID
            article_id = article.get('id', f"article_{hash(doc_text)}")
            ids.append(article_id)
        
        return self.add_documents(documents, embeddings, metadatas, ids)
    
    def search(
        self,
        query_embedding: Union[List[float], np.ndarray],
        top_k: int = 10,
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Search for similar documents using embedding.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            filter_metadata: Optional metadata filters (e.g., {'ticker': 'RELIANCE'})
        
        Returns:
            List of result dictionaries with keys:
                - document: Document text
                - metadata: Document metadata
                - distance: Similarity distance
                - id: Document ID
        
        Example:
            >>> results = store.search(
            ...     query_embedding=[0.1, 0.2, ...],
            ...     top_k=5,
            ...     filter_metadata={'ticker': 'RELIANCE'}
            ... )
        """
        try:
            # Convert numpy array to list if needed
            if isinstance(query_embedding, np.ndarray):
                query_embedding = query_embedding.tolist()
            
            # Perform search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=filter_metadata
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'document': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else 0,
                        'id': results['ids'][0][i]
                    })
            
            logger.info(f"Search returned {len(formatted_results)} results")
            return formatted_results
        except Exception as e:
            logger.error(f"Error during search: {e}")
            return []
    
    def search_by_ticker(
        self,
        query_embedding: Union[List[float], np.ndarray],
        ticker: str,
        top_k: int = 10
    ) -> List[Dict]:
        """
        Search for documents related to a specific ticker.
        
        Args:
            query_embedding: Query embedding vector
            ticker: Stock ticker symbol
            top_k: Number of results to return
        
        Returns:
            List of result dictionaries
        
        Example:
            >>> results = store.search_by_ticker(
            ...     query_embedding=[0.1, 0.2, ...],
            ...     ticker='RELIANCE',
            ...     top_k=5
            ... )
        """
        return self.search(
            query_embedding=query_embedding,
            top_k=top_k,
            filter_metadata={'ticker': ticker}
        )
    
    def get_by_metadata(self, filter_metadata: Dict, limit: int = 100) -> List[Dict]:
        """
        Retrieve documents by metadata filter.
        
        Args:
            filter_metadata: Metadata filters
            limit: Maximum number of results
        
        Returns:
            List of matching documents
        
        Example:
            >>> docs = store.get_by_metadata({'ticker': 'RELIANCE'}, limit=50)
        """
        try:
            results = self.collection.get(
                where=filter_metadata,
                limit=limit
            )
            
            formatted_results = []
            if results['documents']:
                for i in range(len(results['documents'])):
                    formatted_results.append({
                        'document': results['documents'][i],
                        'metadata': results['metadatas'][i] if results['metadatas'] else {},
                        'id': results['ids'][i]
                    })
            
            return formatted_results
        except Exception as e:
            logger.error(f"Error retrieving by metadata: {e}")
            return []
    
    def delete_by_ids(self, ids: List[str]) -> bool:
        """
        Delete documents by their IDs.
        
        Args:
            ids: List of document IDs to delete
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.collection.delete(ids=ids)
            logger.info(f"Deleted {len(ids)} documents")
            return True
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            return False
    
    def count(self) -> int:
        """
        Get the total number of documents in the collection.
        
        Returns:
            Number of documents
        """
        try:
            return self.collection.count()
        except Exception as e:
            logger.error(f"Error counting documents: {e}")
            return 0
    
    def reset_collection(self) -> bool:
        """
        Delete all documents in the collection.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.client.delete_collection(self.collection_name)
            self._get_or_create_collection()
            logger.info(f"Collection '{self.collection_name}' reset")
            return True
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            return False
