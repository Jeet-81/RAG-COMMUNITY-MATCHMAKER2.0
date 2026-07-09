from typing import Union
from app.models import UserProfile, UserProfileCreate

def compile_profile_text(profile: Union[UserProfile, UserProfileCreate]) -> str:
    """
    Compiles user profile details into a single rich text block.
    This structured text will be embedded and indexed in Pinecone for vector search.
    """
    skills_str = ", ".join(profile.skills)
    interests_str = ", ".join(profile.interests)
    
    compiled_text = (
        f"Student Name: {profile.name}\n"
        f"College/University: {profile.college}\n"
        f"Technical Skills: {skills_str}\n"
        f"Fields of Interest: {interests_str}\n"
        f"Experience and Projects: {profile.experience}\n"
        f"Short Bio: {profile.bio}"
    )
    return compiled_text
