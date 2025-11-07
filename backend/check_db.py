#!/usr/bin/env python3
"""Script to check MongoDB collection and vector search configuration."""

from pymongo import MongoClient
import os
from dotenv import load_dotenv
import sys

# Load environment variables
load_dotenv('../.env')

# Connect to MongoDB
mongo_uri = os.getenv('MONGODB_URI')
db_name = os.getenv('DB_NAME', 'rag_userstories')
collection_name = os.getenv('COLLECTION_NAME', 'stories')

print(f"Connecting to MongoDB...")
print(f"Database: {db_name}")
print(f"Collection: {collection_name}\n")

client = MongoClient(mongo_uri)
db = client[db_name]
collection = db[collection_name]

# Check document count
count = collection.count_documents({})
print(f"✓ Total documents in collection: {count}")

if count == 0:
    print("\n❌ ERROR: Collection is empty! No documents found.")
    sys.exit(1)

# Check if documents have embeddings
sample = collection.find_one({})
if sample:
    print(f"\n✓ Sample document found")
    print(f"Document keys: {list(sample.keys())}")
    
    if 'embedding' in sample:
        print(f"\n✓ Embedding field exists: Yes")
        print(f"✓ Embedding dimension: {len(sample['embedding'])}")
    else:
        print(f"\n❌ ERROR: Embedding field does NOT exist!")
        print("Documents need to have 'embedding' field for vector search.")
    
    print(f"\nSample document structure:")
    for key in ['_id', 'title', 'description', 'acceptance_criteria', 'story_points', 'priority']:
        if key in sample:
            value = str(sample[key])
            if len(value) > 100:
                value = value[:100] + "..."
            print(f"  {key}: {value}")
else:
    print("\n❌ ERROR: Could not retrieve sample document")

# Check indexes
print(f"\n\nIndexes in collection:")
indexes = list(collection.list_indexes())
has_vector_index = False
for idx in indexes:
    print(f"  - {idx['name']}")
    if 'vector' in idx['name'].lower():
        has_vector_index = True
        print(f"    Type: Vector Search Index")

if not has_vector_index:
    print("\n⚠️  WARNING: No vector search index detected!")
    print("You need to create a vector search index in MongoDB Atlas.")
    print("Index name should be: user_stories_vector_index")

print("\n" + "="*60)
print("Summary:")
print(f"  Documents: {count}")
print(f"  Has embeddings: {'Yes' if 'embedding' in (sample or {}) else 'No'}")
print(f"  Has vector index: {'Yes' if has_vector_index else 'No'}")
print("="*60)

client.close()
