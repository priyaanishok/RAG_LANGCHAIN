import json
from typing import List
from pathlib import Path
from database import db
from models import UserStory
from embeddings import embedding_service
from utils import TextNormalizer
from config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class IngestionService:
    """Service for ingesting user stories into MongoDB."""
    
    def __init__(self):
        self.settings = settings
        self.normalizer = TextNormalizer()
    
    async def ingest_stories_from_file(self, file_path: str) -> int:
        """
        Ingest user stories from a JSON file.
        
        Args:
            file_path: Path to JSON file containing user stories
        
        Returns:
            Number of stories successfully ingested
        """
        try:
            # Read JSON file
            with open(file_path, 'r') as f:
                stories_data = json.load(f)
            
            if not isinstance(stories_data, list):
                raise ValueError("JSON file must contain a list of user stories")
            
            return await self.ingest_stories(stories_data)
            
        except Exception as e:
            logger.error(f"Error ingesting stories from file: {e}")
            raise
    
    async def ingest_stories(self, stories_data: List[dict]) -> int:
        """
        Ingest a list of user stories.
        
        Args:
            stories_data: List of user story dictionaries
        
        Returns:
            Number of stories successfully ingested
        """
        collection = db.get_collection()
        ingested_count = 0
        
        for story_data in stories_data:
            try:
                # Create UserStory object (without embedding)
                # Handle both "epic" and "epic/module" field names
                if "epic/module" in story_data and "epic" not in story_data:
                    story_data["epic"] = story_data.pop("epic/module")
                elif "epic/module" in story_data:
                    story_data.pop("epic/module")
                
                # Normalize the story text for embedding
                # Handle both old (title/description) and new (summary/text) field names
                summary = story_data.get("summary") or story_data.get("title", "")
                text = story_data.get("text") or story_data.get("description", "")
                acceptance_criteria = story_data.get("acceptanceCriteria") or story_data.get("acceptance_criteria", "")
                project_name = story_data.get("projectName") or story_data.get("epic", "")
                
                story_input = {
                    "summary": summary,
                    "text": text,
                    "acceptanceCriteria": acceptance_criteria,
                    "projectName": project_name,
                    "priority": story_data.get("priority", "P1")
                }
                
                from models import UserStoryInput
                story_obj = UserStoryInput(**story_input)
                normalized_text = self.normalizer.normalize_user_story(story_obj)
                
                # Generate embedding
                story_id = story_data.get('storyId') or story_data.get('id') or 'unknown'
                logger.info(f"Generating embedding for story: {story_id}")
                embedding = await embedding_service.embed_text(normalized_text)
                
                # Prepare document for MongoDB with new schema
                doc = {
                    "summary": summary,
                    "text": text,
                    "acceptanceCriteria": acceptance_criteria,
                    "projectName": project_name,
                    "priority": story_data.get("priority", "P1"),
                    "embedding": embedding
                }
                
                # Add optional fields if present
                if story_data.get("storyId"):
                    doc["storyId"] = story_data["storyId"]
                if story_data.get("parentSummary"):
                    doc["parentSummary"] = story_data["parentSummary"]
                if story_data.get("statusCategory"):
                    doc["statusCategory"] = story_data["statusCategory"]
                if story_data.get("risk"):
                    doc["risk"] = story_data["risk"]
                if story_data.get("createdDate"):
                    doc["createdDate"] = story_data["createdDate"]
                if story_data.get("lastModifiedDate"):
                    doc["lastModifiedDate"] = story_data["lastModifiedDate"]
                
                # Insert or update in MongoDB (use storyId or summary as key)
                query_key = {"storyId": doc.get("storyId")} if doc.get("storyId") else {"summary": summary}
                await collection.update_one(
                    query_key,
                    {"$set": doc},
                    upsert=True
                )
                
                ingested_count += 1
                logger.info(f"Successfully ingested story {story_id} ({ingested_count}/{len(stories_data)})")
                
            except Exception as e:
                logger.error(f"Error ingesting story {story_data.get('storyId', story_data.get('id', 'unknown'))}: {e}")
                continue
        
        logger.info(f"Ingestion complete: {ingested_count}/{len(stories_data)} stories ingested")
        return ingested_count
    
    async def clear_collection(self):
        """Clear all documents from the collection."""
        try:
            collection = db.get_collection()
            result = await collection.delete_many({})
            logger.info(f"Cleared {result.deleted_count} documents from collection")
            return result.deleted_count
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            raise


# Global ingestion service instance
ingestion_service = IngestionService()
