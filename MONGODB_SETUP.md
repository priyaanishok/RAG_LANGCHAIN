# MongoDB Atlas Vector Search Setup Guide

This guide walks you through setting up MongoDB Atlas for RAG User Stories.

## Prerequisites

- MongoDB Atlas account (free tier works fine)
- Project created in MongoDB Atlas

## Step-by-Step Setup

### 1. Create a Cluster (if you don't have one)

1. Log in to [MongoDB Atlas](https://cloud.mongodb.com/)
2. Click "Build a Database"
3. Choose the **Free** tier (M0 Sandbox)
4. Select a cloud provider and region close to you
5. Name your cluster (e.g., "RAG-Cluster")
6. Click "Create"
7. Wait for the cluster to be created (2-3 minutes)

### 2. Configure Network Access

1. In the left sidebar, click "Network Access"
2. Click "Add IP Address"
3. For development, you can click "Allow Access from Anywhere"
   - **Warning**: In production, restrict to specific IPs
4. Click "Confirm"

### 3. Create Database User

1. In the left sidebar, click "Database Access"
2. Click "Add New Database User"
3. Choose "Password" authentication
4. Create a username and strong password (save these!)
5. Under "Database User Privileges", select "Read and write to any database"
6. Click "Add User"

### 4. Get Connection String

1. Go back to "Database" in the left sidebar
2. Click "Connect" on your cluster
3. Choose "Connect your application"
4. Select "Python" as driver and "3.12 or later" as version
5. Copy the connection string
6. Replace `<password>` with your actual password
7. Save this string for your `.env` file

Example:
```
mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
```

### 5. Create Database and Collection

1. Click "Browse Collections" on your cluster
2. Click "Add My Own Data"
3. Database name: `rag_userstories`
4. Collection name: `stories`
5. Click "Create"

### 6. Create Vector Search Index

This is the **most important step** for vector search to work!

#### Option A: Using Atlas UI

1. Go to your cluster → Browse Collections
2. Select the `stories` collection
3. Click on the "Search Indexes" tab
4. Click "Create Search Index"
5. Choose "JSON Editor"
6. Select "Vector Search" as the index type
7. Paste the following configuration:

```json
{
  "fields": [
    {
      "type": "vector",
      "path": "embedding",
      "numDimensions": 1024,
      "similarity": "cosine"
    },
    {
      "type": "filter",
      "path": "epic"
    },
    {
      "type": "filter",
      "path": "priority"
    }
  ]
}
```

8. Name the index: `user_stories_vector_index`
9. Click "Create Search Index"
10. Wait for the index to become "ACTIVE" (2-5 minutes)

#### Option B: Using mongosh (CLI)

If you prefer using the MongoDB shell:

```javascript
use rag_userstories

db.stories.createSearchIndex(
  "user_stories_vector_index",
  "vectorSearch",
  {
    fields: [
      {
        type: "vector",
        path: "embedding",
        numDimensions: 1024,
        similarity: "cosine"
      },
      {
        type: "filter",
        path: "epic"
      },
      {
        type: "filter",
        path: "priority"
      }
    ]
  }
)
```

### 7. Verify Index Status

1. Go to Search Indexes tab
2. Ensure the index status shows "ACTIVE"
3. If status is "BUILDING", wait a few more minutes
4. If status is "FAILED", check the configuration and try again

### 8. Configure Environment Variables

Update your `.env` file with the MongoDB connection string:

```env
MONGODB_URI=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
DB_NAME=rag_userstories
COLLECTION_NAME=stories
VECTOR_INDEX_NAME=user_stories_vector_index
```

## Important Notes

### Vector Search Index Configuration

- **numDimensions**: Must match your embedding model (1024 for TestLeaf text-embedding-3-small)
- **similarity**: "cosine" is recommended for most text embeddings
- **Index name**: Must exactly match `VECTOR_INDEX_NAME` in .env

### Common Mistakes

❌ **Wrong index type**: Make sure you create a "Vector Search" index, not a regular "Search Index"

❌ **Wrong dimensions**: If you change embedding models, update `numDimensions`

❌ **Index not active**: Vector search won't work until index status is "ACTIVE"

❌ **Wrong index name**: The name must match exactly (case-sensitive)

### Troubleshooting

#### "Index not found" error

- Verify the index name matches exactly
- Check the index status is "ACTIVE"
- Wait a few more minutes if status is "BUILDING"

#### "No results" from vector search

- Ensure data has been ingested with embeddings
- Verify the embedding field path is "embedding"
- Check that embedding dimensions match (1024)

#### Connection timeout

- Check Network Access allows your IP
- Verify the connection string is correct
- Ensure username and password are correct

## Testing the Setup

Once everything is configured, test the connection:

```python
from pymongo import MongoClient

uri = "your-connection-string"
client = MongoClient(uri)

# Test connection
try:
    client.admin.command('ping')
    print("✅ Connected to MongoDB!")
except Exception as e:
    print(f"❌ Connection failed: {e}")

# Check database and collection
db = client.rag_userstories
collection = db.stories
print(f"Collection count: {collection.count_documents({})}")
```

## Cost Considerations

### Free Tier (M0)
- **Storage**: 512 MB
- **RAM**: 512 MB
- **100 user stories**: ~2-5 MB with embeddings
- **Plenty of space** for this project

### If You Need More

Upgrade to M2 or higher for:
- More storage
- Better performance
- Backup capabilities
- Advanced features

## Security Best Practices

1. **Never commit credentials** to version control
2. **Use strong passwords** for database users
3. **Restrict IP access** in production
4. **Enable backup** for important data
5. **Rotate credentials** regularly
6. **Use connection string secrets** in production

## Additional Resources

- [MongoDB Atlas Documentation](https://docs.atlas.mongodb.com/)
- [Vector Search Guide](https://www.mongodb.com/docs/atlas/atlas-vector-search/vector-search-overview/)
- [Python Driver Documentation](https://pymongo.readthedocs.io/)
- [LangChain MongoDB Integration](https://python.langchain.com/docs/integrations/vectorstores/mongodb_atlas)

---

**Need Help?** Check the main README.md troubleshooting section or MongoDB Atlas support documentation.
