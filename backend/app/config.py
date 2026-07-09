import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the backend directory
backend_dir = Path(__file__).resolve().parent.parent
load_dotenv(backend_dir / ".env")

class Settings:
    # API Keys
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
    
    # Configuration
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "rag-community-matchmaker")
    PINECONE_ENVIRONMENT: str = os.getenv("PINECONE_ENVIRONMENT", "us-east-1") # Needed for older Pinecone versions, or serverless setup
    
    # Model Configurations
    GROQ_MODEL_NAME: str = os.getenv("GROQ_MODEL_NAME", "llama3-8b-8192")
    EMBEDDING_MODEL_NAME: str = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")
    
    # Database
    # Position database in the app folder
    DATABASE_PATH: Path = backend_dir / "app" / "database.db"

    @property
    def is_groq_configured(self) -> bool:
        return bool(self.GROQ_API_KEY)

    @property
    def is_pinecone_configured(self) -> bool:
        return bool(self.PINECONE_API_KEY)

settings = Settings()
