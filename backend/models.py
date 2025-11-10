from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


class UserStory(BaseModel):
    """User story model with all required fields."""
    
    storyId: Optional[str] = Field(None, description="Unique identifier for the user story")
    summary: str = Field(..., description="Summary/title of the user story")
    text: Optional[str] = Field(None, description="Detailed text of the user story")
    acceptanceCriteria: Optional[str] = Field(None, description="Acceptance criteria")
    projectName: Optional[str] = Field(None, description="Project name")
    priority: Optional[str] = Field(None, description="Priority level")
    parentSummary: Optional[str] = Field(None, description="Parent summary")
    statusCategory: Optional[str] = Field(None, description="Status category")
    risk: Optional[str] = Field(None, description="Risk level")
    createdDate: Optional[str] = Field(None, description="Created date")
    lastModifiedDate: Optional[str] = Field(None, description="Last modified date")
    embedding: Optional[List[float]] = Field(None, description="Vector embedding of the story")
    
    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "storyId": "US-001",
                "summary": "User Login",
                "text": "As a user, I want to log in to the system",
                "acceptanceCriteria": "User can enter username and password; System validates credentials",
                "projectName": "Authentication",
                "priority": "High"
            }
        }


class UserStoryInput(BaseModel):
    """Input model for new user story (without embedding)."""
    
    summary: str = Field(..., description="Summary/title of the user story")
    text: Optional[str] = Field(None, description="Detailed text of the user story")
    acceptanceCriteria: Optional[str] = Field(None, description="Acceptance criteria")
    projectName: Optional[str] = Field(None, description="Project name")
    priority: Optional[str] = Field(None, description="Priority level")
    
    class Config:
        populate_by_name = True


class SearchResult(BaseModel):
    """Model for search results with scoring."""
    
    story: UserStory
    vector_score: float = Field(..., description="Semantic similarity score")
    bm25_score: float = Field(..., description="Keyword relevance score")
    combined_score: float = Field(..., description="Final hybrid score")
    rank: int = Field(..., description="Final ranking position")
    
    class Config:
        json_schema_extra = {
            "example": {
                "story": {
                    "storyId": "US-001",
                    "summary": "User Login",
                    "text": "As a user, I want to log in to the system",
                    "acceptanceCriteria": "User can enter credentials",
                    "projectName": "Authentication",
                    "priority": "High"
                },
                "vector_score": 0.85,
                "bm25_score": 12.5,
                "combined_score": 0.78,
                "rank": 1
            }
        }


class RetrievalRequest(BaseModel):
    """Request model for retrieval."""
    
    user_story: UserStoryInput
    top_k: Optional[int] = Field(10, description="Number of results to return")
    vector_weight: Optional[float] = Field(None, description="Weight for vector search (0-1)")
    bm25_weight: Optional[float] = Field(None, description="Weight for BM25 search (0-1)")


class RetrievalResponse(BaseModel):
    """Response model for retrieval."""
    
    query_story: UserStoryInput
    results: List[SearchResult]
    total_found: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "query_story": {
                    "title": "New Feature",
                    "description": "Description",
                    "acceptance_criteria": ["AC1"],
                    "epic/module": "Feature",
                    "priority": "Medium"
                },
                "results": [],
                "total_found": 0
            }
        }


class IngestionResponse(BaseModel):
    """Response model for ingestion."""
    
    success: bool
    message: str
    stories_ingested: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Successfully ingested user stories",
                "stories_ingested": 100
            }
        }


class QualityScore(BaseModel):
    """Quality score for a specific aspect."""
    
    score: float = Field(..., description="Score from 0-100")
    feedback: str = Field(..., description="Feedback on this aspect")
    suggestions: List[str] = Field(default_factory=list, description="Improvement suggestions")


class StoryQualityAnalysis(BaseModel):
    """Analysis of user story quality."""
    
    overall_score: float = Field(..., description="Overall quality score (0-100)")
    title_quality: QualityScore
    description_quality: QualityScore
    acceptance_criteria_quality: QualityScore
    clarity_score: QualityScore
    completeness_score: QualityScore
    strengths: List[str] = Field(default_factory=list, description="Story strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Areas for improvement")


class RefinedStory(BaseModel):
    """Refined version of user story."""
    
    original_summary: str
    refined_summary: str
    original_text: Optional[str]
    refined_text: str
    original_acceptance_criteria: Optional[str]
    refined_acceptance_criteria: str
    improvements_made: List[str] = Field(default_factory=list, description="List of improvements")
    refinement_notes: str = Field(..., description="Explanation of refinements")


class QualityAnalysisRequest(BaseModel):
    """Request for quality analysis and refinement."""
    
    user_story: UserStoryInput


class QualityAnalysisResponse(BaseModel):
    """Response with quality analysis and refinement."""
    
    analysis: StoryQualityAnalysis
    refined_story: RefinedStory
