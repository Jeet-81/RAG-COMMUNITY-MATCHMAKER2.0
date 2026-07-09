import logging
from typing import List
from sentence_transformers import SentenceTransformer
from app.config import settings

logger = logging.getLogger(__name__)

class EmbeddingsManager:
    """
    Manages vector embedding generation using the Sentence Transformers library.
    By default, it uses 'all-MiniLM-L6-v2' which produces 384-dimensional vectors.
    """
    def __init__(self, model_name: str = settings.EMBEDDING_MODEL_NAME):
        logger.info(f"Initializing SentenceTransformer model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        logger.info("Model loaded successfully.")

    def get_embedding(self, text: str) -> List[float]:
        """
        Generates a vector embedding for a single text string.
        """
        if not text.strip():
            raise ValueError("Cannot embed an empty string.")
        
        # Convert numpy array to standard list of floats
        embedding = self.model.encode(text, convert_to_numpy=True)
        return [float(val) for val in embedding]

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generates vector embeddings for a list of text strings.
        """
        if not texts:
            return []
            
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return [[float(val) for val in vector] for vector in embeddings]

# Singleton instance to avoid reloading the model on every request
embeddings_manager = EmbeddingsManager()
