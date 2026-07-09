import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from app.routes import router
from app.database import init_db
from app.sample_data import seed_sample_data

# Set up logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="RAG Community Matchmaker API",
    description="A FastAPI backend for student team matchmaking using vector embeddings and LangChain RAG.",
    version="1.0.0"
)

# Configure CORS to allow Streamlit frontend to make requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the actual frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    logger.info("Starting up RAG Community Matchmaker backend...")
    
    # 1. Initialize SQLite tables
    logger.info("Initializing database tables...")
    init_db()
    
    # 2. Seed database with mock profiles
    root_dir = Path(__file__).resolve().parent.parent.parent
    sample_json_path = root_dir / "data" / "sample_users.json"
    
    logger.info("Running database seeder...")
    seed_sample_data(sample_json_path)

# Register routes router
app.include_router(router)
