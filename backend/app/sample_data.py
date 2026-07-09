import os
import json
import logging
from pathlib import Path
from app.models import UserProfileCreate
from app.database import add_user, get_users
from app.embeddings import embeddings_manager
from app.pinecone_db import pinecone_manager
from app.utils import compile_profile_text

logger = logging.getLogger(__name__)

def seed_sample_data(sample_json_path: Path):
    """
    Seeds sample users from a JSON file into SQLite and Pinecone.
    """
    if not sample_json_path.exists():
        logger.error(f"Sample data file not found at: {sample_json_path}")
        return

    # Check if we already have users in SQLite
    existing_users = get_users()
    if existing_users:
        logger.info(f"SQLite database already has {len(existing_users)} users. Skipping seeding.")
        return

    logger.info(f"Seeding database with sample users from {sample_json_path}...")
    try:
        with open(sample_json_path, 'r', encoding='utf-8') as f:
            profiles = json.load(f)
    except Exception as e:
        logger.error(f"Failed to read sample users JSON: {e}")
        return

    for profile_data in profiles:
        try:
            profile_create = UserProfileCreate(**profile_data)
            # 1. Add to SQLite DB
            db_profile = add_user(profile_create)
            logger.info(f"Added '{db_profile.name}' to SQLite database (ID: {db_profile.id}).")

            # 2. Embed and add to Pinecone if Pinecone is configured
            if pinecone_manager.index:
                # Compile profile text
                profile_text = compile_profile_text(db_profile)
                
                # Generate embedding
                embedding = embeddings_manager.get_embedding(profile_text)
                
                # Metadata to store in Pinecone (to make it readable if needed)
                metadata = {
                    "name": db_profile.name,
                    "college": db_profile.college,
                    "skills": ", ".join(db_profile.skills),
                    "interests": ", ".join(db_profile.interests)
                }
                
                # Upsert to Pinecone
                success = pinecone_manager.upsert_user(db_profile.id, embedding, metadata)
                if success:
                    logger.info(f"Indexed '{db_profile.name}' vector in Pinecone.")
                else:
                    logger.warning(f"Failed to index '{db_profile.name}' vector in Pinecone.")
            else:
                logger.warning("Pinecone index is offline/unconfigured. Skipping vector indexing for this profile.")
        except Exception as e:
            logger.error(f"Error seeding profile {profile_data.get('name')}: {e}")

    logger.info("Database seeding process finished.")
