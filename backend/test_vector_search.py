#!/usr/bin/env python3
"""Test vector search functionality."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from pymongo import MongoClient
from dotenv import load_dotenv
import os

async def test_search():
    load_dotenv('../.env')
    
    client = MongoClient(os.getenv('MONGODB_URI'))
    db = client['stories']
    collection = db['rag_userstories']
    
    # Check data
    count = collection.count_documents({})
    print(f"✓ Total documents: {count}")
    
    # Check sample document schema
    sample = collection.find_one({})
    print(f"\n✓ Document fields: {list(sample.keys())}")
    
    # Check if vector search works
    print("\n\nTesting vector search...")
    test_vector = [0.1] * 1024  # Dummy vector
    
    try:
        pipeline = [
            {
                "$vectorSearch": {
                    "index": "user_stories_vector_index",
                    "path": "embedding",
                    "queryVector": test_vector,
                    "numCandidates": 100,
                    "limit": 5
                }
            },
            {
                "$addFields": {
                    "vector_score": {"$meta": "vectorSearchScore"}
                }
            },
            {
                "$project": {
                    "embedding": 0
                }
            }
        ]
        
        results = list(collection.aggregate(pipeline))
        
        if results:
            print(f"✓ Vector search working! Found {len(results)} results")
            print(f"\nTop result:")
            print(f"  Summary: {results[0].get('summary', 'N/A')[:100]}")
            print(f"  Score: {results[0].get('vector_score', 0)}")
        else:
            print("✗ Vector search returned no results")
            print("  This might mean the index is still building...")
            
    except Exception as e:
        print(f"✗ Vector search failed: {e}")
        print("  Make sure the vector search index is created in Atlas")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(test_search())
