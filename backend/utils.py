import re
from typing import List
from models import UserStory, UserStoryInput


class TextNormalizer:
    """Text normalization utilities."""
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """Clean and normalize text."""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        
        # Trim
        text = text.strip()
        
        return text
    
    @staticmethod
    def flatten_acceptance_criteria(criteria) -> str:
        """Flatten acceptance criteria (string or list) into a single string."""
        if not criteria:
            return ""
        if isinstance(criteria, str):
            return criteria
        if isinstance(criteria, list):
            return " ".join([f"AC{i+1}: {ac}" for i, ac in enumerate(criteria)])
        return str(criteria)
    
    @classmethod
    def normalize_user_story(cls, story: UserStoryInput) -> str:
        """
        Normalize a user story into a single searchable text.
        Combines summary, text, and acceptance criteria.
        """
        parts = [
            f"Summary: {cls.normalize_text(story.summary)}",
            f"Text: {cls.normalize_text(story.text or '')}",
            f"Project: {cls.normalize_text(story.projectName or '')}",
            f"Priority: {cls.normalize_text(story.priority or '')}",
            f"Acceptance Criteria: {cls.normalize_text(cls.flatten_acceptance_criteria(story.acceptanceCriteria))}"
        ]
        
        return " ".join(parts)
    
    @classmethod
    def normalize_stored_story(cls, story: UserStory) -> str:
        """
        Normalize a stored user story for comparison.
        """
        parts = [
            f"Summary: {cls.normalize_text(story.summary)}",
            f"Text: {cls.normalize_text(story.text or '')}",
            f"Project: {cls.normalize_text(story.projectName or '')}",
            f"Priority: {cls.normalize_text(story.priority or '')}",
            f"Acceptance Criteria: {cls.normalize_text(cls.flatten_acceptance_criteria(story.acceptanceCriteria))}"
        ]
        
        return " ".join(parts)
