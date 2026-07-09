import logging
from typing import List, Dict, Any, Optional
from pinecone import Pinecone, ServerlessSpec
from app.config import settings

logger = logging.getLogger(__name__)

class PineconeManager:
    """
    Manages connections and operations on the Pinecone Vector Database.
    Automatically handles index initialization and operations.
    """
    def __init__(self):
        self.pc: Optional[Pinecone] = None
        self.index = None
        
        if not settings.is_pinecone_configured:
            logger.warning("Pinecone API key is missing. Pinecone features will not be active.")
            return

        try:
            self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
            self._init_index()
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone client: {e}")

    def _init_index(self):
        """
        Creates the Pinecone index if it doesn't exist, and binds the index object.
        """
        if not self.pc:
            return

        index_name = settings.PINECONE_INDEX_NAME
        
        try:
            # Get existing index names
            existing_indexes = [idx.name for idx in self.pc.list_indexes()]
            
            if index_name not in existing_indexes:
                logger.info(f"Pinecone index '{index_name}' does not exist. Creating it...")
                self.pc.create_index(
                    name=index_name,
                    dimension=384,  # all-MiniLM-L6-v2 produces 384-dimensional vectors
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region=settings.PINECONE_ENVIRONMENT
                    )
                )
                logger.info(f"Pinecone index '{index_name}' created successfully.")
            
            self.index = self.pc.Index(index_name)
            logger.info(f"Successfully connected to Pinecone index '{index_name}'.")
        except Exception as e:
            logger.error(f"Error checking/creating Pinecone index: {e}")
            raise e

    def upsert_user(self, user_id: int, embedding: List[float], metadata: Dict[str, Any]) -> bool:
        """
        Upserts a student's profile embedding along with metadata into Pinecone.
        """
        if not self.index:
            raise RuntimeError("Pinecone is not initialized or configured. Please set PINECONE_API_KEY.")
            
        try:
            vector_id = str(user_id)
            # Pinecone expects a tuple of (id, vector, metadata)
            self.index.upsert(vectors=[(vector_id, embedding, metadata)])
            logger.info(f"Successfully upserted vector ID {vector_id} to Pinecone.")
            return True
        except Exception as e:
            logger.error(f"Failed to upsert vector to Pinecone: {e}")
            return False

    def query_users(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Queries the Pinecone index to find the top K most similar vectors.
        """
        if not self.index:
            raise RuntimeError("Pinecone is not initialized or configured. Please set PINECONE_API_KEY.")
            
        try:
            response = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )
            
            matches = []
            for match in response.get('matches', []):
                matches.append({
                    "id": int(match.id),
                    "score": float(match.score),
                    "metadata": match.get('metadata', {})
                })
            return matches
        except Exception as e:
            logger.error(f"Error querying Pinecone: {e}")
            return []

# Singleton instance of Pinecone Manager
pinecone_manager = PineconeManager()
