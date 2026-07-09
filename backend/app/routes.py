import logging
from fastapi import APIRouter, HTTPException, status
from typing import List
from app.models import UserProfile, UserProfileCreate, MatchRequest, MatchResult, MatchResponse
from app.config import settings
from app.database import add_user, get_users, get_user, get_users_by_ids
from app.embeddings import embeddings_manager
from app.pinecone_db import pinecone_manager
from app.utils import compile_profile_text
from app.rag import rag_matchmaker

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", status_code=status.HTTP_200_OK)
def read_root():
    return {
        "message": "Welcome to the RAG Community Matchmaker API!",
        "version": "1.0.0",
        "configuration": {
            "pinecone_active": settings.is_pinecone_configured,
            "groq_active": settings.is_groq_configured
        }
    }

@router.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    health = {
        "status": "healthy",
        "sqlite_db": "connected",
        "pinecone_connection": "disconnected"
    }
    
    if settings.is_pinecone_configured:
        try:
            if pinecone_manager.index is not None:
                health["pinecone_connection"] = "connected"
            else:
                health["pinecone_connection"] = "error"
        except Exception:
            health["pinecone_connection"] = "error"
            
    return health

@router.post("/register", response_model=UserProfile, status_code=status.HTTP_201_CREATED)
def register_user(profile: UserProfileCreate):
    try:
        # 1. Store in SQLite Local Database
        new_profile = add_user(profile)
        logger.info(f"Registered user '{new_profile.name}' in SQLite.")
        
        # 2. Vectorize and Index in Pinecone if configured
        if settings.is_pinecone_configured and pinecone_manager.index is not None:
            profile_text = compile_profile_text(new_profile)
            embedding = embeddings_manager.get_embedding(profile_text)
            
            metadata = {
                "name": new_profile.name,
                "college": new_profile.college,
                "skills": ", ".join(new_profile.skills),
                "interests": ", ".join(new_profile.interests)
            }
            
            success = pinecone_manager.upsert_user(new_profile.id, embedding, metadata)
            if success:
                logger.info(f"Successfully indexed user ID {new_profile.id} in Pinecone.")
            else:
                logger.warning(f"Failed to index user ID {new_profile.id} in Pinecone.")
        else:
            logger.warning("Pinecone not configured/online. Registered user only in local database.")
            
        return new_profile
    except Exception as e:
        logger.error(f"Error registering user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.post("/match", response_model=MatchResponse, status_code=status.HTTP_200_OK)
def match_teammates(request: MatchRequest):
    if not request.skills and not request.interests:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Must provide at least one skill or interest to search."
        )

    # Compile search query into textual representation
    skills_query = ", ".join(request.skills)
    interests_query = ", ".join(request.interests)
    search_query = f"Looking for teammates with skills: {skills_query}. Fields of interest: {interests_query}."
    
    match_results = []
    
    # Check if Pinecone is configured and working
    if settings.is_pinecone_configured and pinecone_manager.index is not None:
        try:
            # 1. Embed search query
            query_embedding = embeddings_manager.get_embedding(search_query)
            
            # 2. Retrieve top matches from Pinecone (get top 5, we'll recommend best 3)
            pinecone_matches = pinecone_manager.query_users(query_embedding, top_k=5)
            
            if pinecone_matches:
                # Extract vector IDs and scores
                match_ids = [m['id'] for m in pinecone_matches]
                scores_map = {m['id']: m['score'] for m in pinecone_matches}
                
                # Fetch full user details from SQLite
                profiles = get_users_by_ids(match_ids)
                
                # Format into MatchResult models
                for profile in profiles:
                    match_results.append(MatchResult(
                        id=profile.id,
                        name=profile.name,
                        college=profile.college,
                        skills=profile.skills,
                        interests=profile.interests,
                        experience=profile.experience,
                        github=profile.github,
                        bio=profile.bio,
                        score=scores_map[profile.id]
                    ))
                    
                # Sort by score descending
                match_results.sort(key=lambda x: x.score, reverse=True)
        except Exception as e:
            logger.error(f"Vector search failed, falling back to local search: {e}")
            
    # Local Fallback Search: If Pinecone is disabled or query fails, perform simple keyword overlap matching
    if not match_results:
        logger.info("Executing local matching fallback...")
        all_profiles = get_users()
        fallback_matches = []
        
        search_skills_set = set(s.lower() for s in request.skills)
        search_interests_set = set(i.lower() for i in request.interests)
        
        for profile in all_profiles:
            # Score calculated based on overlaps
            skills_overlap = len(set(s.lower() for s in profile.skills) & search_skills_set)
            interests_overlap = len(set(i.lower() for i in profile.interests) & search_interests_set)
            
            # Simple scoring metric
            score = (skills_overlap * 2.0) + (interests_overlap * 1.0)
            
            # Standardize score between 0.0 and 1.0 roughly
            max_possible = (len(search_skills_set) * 2.0) + len(search_interests_set)
            normalized_score = (score / max_possible) if max_possible > 0 else 0.0
            
            if score > 0:
                fallback_matches.append((profile, normalized_score))
                
        # Sort by score descending and take top 5
        fallback_matches.sort(key=lambda x: x[1], reverse=True)
        fallback_matches = fallback_matches[:5]
        
        for profile, score in fallback_matches:
            match_results.append(MatchResult(
                id=profile.id,
                name=profile.name,
                college=profile.college,
                skills=profile.skills,
                interests=profile.interests,
                experience=profile.experience,
                github=profile.github,
                bio=profile.bio,
                score=score
            ))
            
    # 3. Limit candidates to top 3 and pass to LangChain RAG logic
    top_candidates = match_results[:request.limit]
    
    # Generate RAG Explanation
    ai_explanation = rag_matchmaker.generate_matchmaking_explanation(
        query_text=search_query,
        candidate_profiles=top_candidates
    )
    
    return MatchResponse(
        matches=top_candidates,
        ai_explanation=ai_explanation
    )

@router.get("/users", response_model=List[UserProfile], status_code=status.HTTP_200_OK)
def get_all_users():
    try:
        users = get_users()
        return users
    except Exception as e:
        logger.error(f"Error fetching users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not retrieve users: {str(e)}"
        )
