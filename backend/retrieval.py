from typing import List, Dict, Tuple
import numpy as np
from rank_bm25 import BM25Okapi
from database import db
from models import UserStory, UserStoryInput, SearchResult
from embeddings import embedding_service
from utils import TextNormalizer
from config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class RetrievalService:
    """Service for retrieving relevant user stories."""
    
    def __init__(self):
        self.settings = settings
        self.normalizer = TextNormalizer()
    
    async def vector_search(
        self,
        query_embedding: List[float],
        top_k: int = 10
    ) -> List[Tuple[UserStory, float]]:
        """
        Perform vector similarity search using MongoDB Atlas Vector Search.
        Returns list of (story, score) tuples.
        """
        try:
            collection = db.get_collection()
            
            # MongoDB Atlas Vector Search pipeline
            pipeline = [
                {
                    "$vectorSearch": {
                        "index": settings.vector_index_name,
                        "path": "embedding",
                        "queryVector": query_embedding,
                        "numCandidates": top_k * 10,  # Consider more candidates
                        "limit": top_k
                    }
                },
                {
                    "$addFields": {
                        "vector_score": {"$meta": "vectorSearchScore"}
                    }
                },
                {
                    "$project": {
                        "_id": 0,
                        "embedding": 0  # Don't return embeddings in results
                    }
                }
            ]
            
            results = []
            cursor = collection.aggregate(pipeline)
            
            async for doc in cursor:
                score = doc.pop("vector_score", 0.0)
                story = UserStory(**doc)
                results.append((story, score))
            
            logger.info(f"Vector search found {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Error in vector search: {e}")
            # If vector search fails, return empty results
            return []
    
    async def bm25_search(
        self,
        query_text: str,
        top_k: int = 10
    ) -> List[Tuple[UserStory, float]]:
        """
        Perform BM25 keyword search.
        Returns list of (story, score) tuples.
        """
        try:
            collection = db.get_collection()
            
            # Get all documents for BM25 ranking
            # In production, you might want to use MongoDB text search first to filter
            cursor = collection.find({}, {"embedding": 0})
            documents = await cursor.to_list(length=None)
            
            if not documents:
                logger.warning("No documents found for BM25 search")
                return []
            
            # Convert documents to UserStory objects
            stories = [UserStory(**doc) for doc in documents]
            
            # Prepare corpus for BM25
            corpus = [
                self.normalizer.normalize_stored_story(story).split()
                for story in stories
            ]
            
            # Initialize BM25
            bm25 = BM25Okapi(corpus)
            
            # Tokenize query
            query_tokens = query_text.split()
            
            # Get BM25 scores
            scores = bm25.get_scores(query_tokens)
            
            # Combine stories with scores and sort
            story_scores = list(zip(stories, scores))
            story_scores.sort(key=lambda x: x[1], reverse=True)
            
            # Return top_k results
            results = story_scores[:top_k]
            
            logger.info(f"BM25 search found {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Error in BM25 search: {e}")
            return []
    
    def calculate_hybrid_score(
        self,
        vector_score: float,
        bm25_score: float,
        vector_weight: float = None,
        bm25_weight: float = None
    ) -> float:
        """
        Calculate hybrid score combining vector and BM25 scores.
        
        Args:
            vector_score: Semantic similarity score (0-1)
            bm25_score: BM25 relevance score (unbounded)
            vector_weight: Weight for vector score (default from settings)
            bm25_weight: Weight for BM25 score (default from settings)
        
        Returns:
            Combined score normalized to 0-1 range
        """
        if vector_weight is None:
            vector_weight = self.settings.vector_weight
        if bm25_weight is None:
            bm25_weight = self.settings.bm25_weight
        
        # Normalize BM25 score to 0-1 range using sigmoid
        normalized_bm25 = 1 / (1 + np.exp(-bm25_score / 10))
        
        # Calculate weighted combination
        hybrid_score = (vector_weight * vector_score) + (bm25_weight * normalized_bm25)
        
        return float(hybrid_score)
    
    async def retrieve_relevant_stories(
        self,
        query_story: UserStoryInput,
        top_k: int = None,
        vector_weight: float = None,
        bm25_weight: float = None
    ) -> List[SearchResult]:
        """
        Main retrieval function that combines vector and BM25 search.
        
        Args:
            query_story: The input user story to find matches for
            top_k: Number of results to return (default from settings)
            vector_weight: Custom weight for vector search (overrides settings)
            bm25_weight: Custom weight for BM25 search (overrides settings)
        
        Returns:
            List of SearchResult objects, ranked by hybrid score
        """
        if top_k is None:
            top_k = self.settings.number_of_results
        
        # Step 1: Normalize the input story
        normalized_query = self.normalizer.normalize_user_story(query_story)
        logger.info(f"Normalized query: {normalized_query[:100]}...")
        
        # Step 2: Generate embedding for the query
        query_embedding = await embedding_service.embed_text(normalized_query)
        logger.info(f"Generated query embedding with dimension {len(query_embedding)}")
        
        # Step 3: Perform vector search
        vector_results = await self.vector_search(query_embedding, top_k=top_k)
        
        # Step 4: Perform BM25 search
        bm25_results = await self.bm25_search(normalized_query, top_k=top_k)
        
        # Step 5: Combine results
        # Create a dictionary to store combined scores
        combined_results: Dict[str, Dict] = {}
        
        # Add vector search results
        for story, score in vector_results:
            story_key = story.storyId or story.summary or id(story)
            combined_results[story_key] = {
                "story": story,
                "vector_score": score,
                "bm25_score": 0.0
            }
        
        # Add/update with BM25 results
        for story, score in bm25_results:
            story_key = story.storyId or story.summary or id(story)
            if story_key in combined_results:
                combined_results[story_key]["bm25_score"] = score
            else:
                combined_results[story_key] = {
                    "story": story,
                    "vector_score": 0.0,
                    "bm25_score": score
                }
        
        # Step 6: Calculate hybrid scores and create SearchResult objects
        search_results = []
        for story_data in combined_results.values():
            hybrid_score = self.calculate_hybrid_score(
                story_data["vector_score"],
                story_data["bm25_score"],
                vector_weight=vector_weight,
                bm25_weight=bm25_weight
            )
            
            search_results.append(SearchResult(
                story=story_data["story"],
                vector_score=story_data["vector_score"],
                bm25_score=story_data["bm25_score"],
                combined_score=hybrid_score,
                rank=0  # Will be set after sorting
            ))
        
        # Step 7: Sort by hybrid score and assign ranks
        search_results.sort(key=lambda x: x.combined_score, reverse=True)
        for i, result in enumerate(search_results, 1):
            result.rank = i
        
        # Step 8: Return top_k results
        final_results = search_results[:top_k]
        
        logger.info(f"Retrieved {len(final_results)} ranked results")
        return final_results


# Global retrieval service instance
retrieval_service = RetrievalService()
