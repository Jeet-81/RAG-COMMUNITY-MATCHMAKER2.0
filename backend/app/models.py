from pydantic import BaseModel, Field, HttpUrl, validator
from typing import List, Optional

class UserProfileBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, description="Full name of the student")
    college: str = Field(..., min_length=2, max_length=150, description="College or University name")
    skills: List[str] = Field(..., description="List of technical skills")
    interests: List[str] = Field(..., description="List of fields of interest")
    experience: str = Field(..., min_length=10, max_length=1000, description="Short summary of project/work experience")
    github: str = Field(..., description="GitHub profile URL")
    bio: str = Field(..., min_length=10, max_length=500, description="Short personal bio")

    @validator('github')
    def validate_github_url(cls, v):
        v_str = str(v).strip()
        if not (v_str.startswith("http://github.com") or v_str.startswith("https://github.com") or v_str.startswith("github.com")):
            raise ValueError("Must be a valid GitHub URL (e.g., https://github.com/username)")
        # Clean it up to have https:// if not present
        if not v_str.startswith("http"):
            v_str = "https://" + v_str
        return v_str

class UserProfileCreate(UserProfileBase):
    pass

class UserProfile(UserProfileBase):
    id: int = Field(..., description="Unique database ID of the user")

class MatchRequest(BaseModel):
    skills: List[str] = Field(..., description="List of your skills to match with")
    interests: List[str] = Field(..., description="List of your interests to match with")
    limit: int = Field(default=3, ge=1, le=10, description="Number of matches to return")

class MatchResult(BaseModel):
    id: int
    name: str
    college: str
    skills: List[str]
    interests: List[str]
    experience: str
    github: str
    bio: str
    score: float = Field(..., description="Cosine similarity score from Pinecone")

class MatchResponse(BaseModel):
    matches: List[MatchResult] = Field(..., description="Top recommended teammates")
    ai_explanation: str = Field(..., description="RAG generated explanation of the matchmaking")
