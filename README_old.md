# RAG User Stories - LangChain Application

A professional RAG (Retrieval-Augmented Generation) application for finding relevant and impacted user stories using hybrid search combining vector similarity and BM25 keyword search.

## 🌟 Features

- **Hybrid Search**: Combines semantic vector search with BM25 keyword search
- **Dual Scoring**: Ranked results with both vector and keyword scores
- **MongoDB Atlas**: Vector search using MongoDB Atlas Search
- **Flexible Embeddings**: Supports TestLeaf API and Mistral AI embeddings
- **REST API**: FastAPI backend with comprehensive endpoints
- **React Frontend**: Modern, responsive UI for querying and viewing results
- **100 Sample Stories**: Pre-loaded sample user stories across multiple epics

## 🏗️ Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│  React Frontend │ ◄─────► │  FastAPI Backend │ ◄─────► │  MongoDB Atlas  │
│   (Port 3000)   │         │   (Port 8000)    │         │  rag_userstories│
└─────────────────┘         └──────────────────┘         └─────────────────┘
                                      │
                                      ▼
                            ┌──────────────────┐
                            │  Embedding APIs  │
                            │  • TestLeaf      │
                            │  • Mistral AI    │
                            └──────────────────┘
```

## 📋 Prerequisites

- Python 3.9+
- Node.js 16+
- MongoDB Atlas account
- TestLeaf API account OR Mistral API account
- Git

## 🚀 Quick Start

### 1. Clone or Navigate to the Project

```bash
cd /Users/dheerapriyaanishok/Desktop/RAG_LANGCHAIN
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and update with your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:

```env
# MongoDB Configuration (REQUIRED)
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
DB_NAME=rag_userstories
COLLECTION_NAME=stories

# Choose Embedding Provider: testleaf or mistral
EMBEDDING_PROVIDER=testleaf

# TestLeaf API Configuration (if using TestLeaf)
TESTLEAF_API_BASE=https://api.testleaf.com/ai
TESTLEAF_USER_EMAIL=your-email@example.com
TESTLEAF_AUTH_TOKEN=your-bearer-token-here

# Mistral API Configuration (if using Mistral)
MISTRAL_API_KEY=your-mistral-api-key-here
```

### 3. Set Up MongoDB Atlas Vector Search Index

1. Log in to MongoDB Atlas
2. Navigate to your cluster → Browse Collections
3. Create database: `rag_userstories`
4. Create collection: `stories`
5. Go to Search → Create Search Index
6. Select **Vector Search** type
7. Use the following configuration:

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
9. Save and wait for the index to build (2-5 minutes)

### 4. Install Backend Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

### 5. Start the Backend Server

```bash
cd backend
python main.py
```

The backend will start on http://localhost:8000

### 6. Ingest Sample User Stories

In a new terminal:

```bash
cd backend
source venv/bin/activate

# Option 1: Using Python script
python << 'EOF'
import asyncio
import json
from database import db
from ingestion import ingestion_service

async def ingest():
    await db.connect_to_database()
    count = await ingestion_service.ingest_stories_from_file("../data/user_stories.json")
    print(f"Ingested {count} stories")
    await db.close_database_connection()

asyncio.run(ingest())
EOF

# Option 2: Using curl (backend must be running)
curl -X POST http://localhost:8000/api/ingest/file \
  -F "file=@../data/user_stories.json"
```

**Note**: Ingestion takes approximately 5-10 minutes for 100 stories as each story needs an embedding generated via API.

### 7. Install Frontend Dependencies

In a new terminal:

```bash
cd frontend
npm install
```

### 8. Start the Frontend

```bash
cd frontend
npm start
```

The frontend will start on http://localhost:3000

## 📖 Usage

### Using the Web Interface

1. Open http://localhost:3000 in your browser
2. Fill in the user story form:
   - **Title**: Brief title of your user story
   - **Description**: Detailed description (use the "As a..., I want..., so that..." format)
   - **Epic/Module**: Which module it belongs to
   - **Priority**: High, Medium, or Low
   - **Acceptance Criteria**: Add multiple criteria using the + button
3. Click "Find Similar Stories"
4. View ranked results with:
   - Vector similarity score (semantic)
   - BM25 keyword score (lexical)
   - Combined hybrid score
   - Final rank

### Using the API Directly

#### Health Check

```bash
curl http://localhost:8000/health
```

#### Search for Similar Stories

```bash
curl -X POST http://localhost:8000/api/retrieve \
  -H "Content-Type: application/json" \
  -d '{
    "user_story": {
      "title": "User Login",
      "description": "As a user, I want to log in so that I can access my account",
      "acceptance_criteria": ["User can enter credentials", "System validates login"],
      "epic/module": "Authentication",
      "priority": "High"
    },
    "top_k": 10
  }'
```

#### Ingest New Stories

```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '[
    {
      "id": "US-101",
      "title": "New Feature",
      "description": "Feature description",
      "acceptance_criteria": ["AC1", "AC2"],
      "epic/module": "Module",
      "priority": "Medium"
    }
  ]'
```

## 🗂️ Project Structure

```
RAG_LANGCHAIN/
├── .env                        # Environment configuration
├── .env.example               # Example environment file
├── README.md                  # This file
│
├── backend/                   # FastAPI backend
│   ├── main.py               # FastAPI application entry point
│   ├── config.py             # Configuration management
│   ├── models.py             # Pydantic data models
│   ├── database.py           # MongoDB connection manager
│   ├── embeddings.py         # Embedding service (TestLeaf/Mistral)
│   ├── utils.py              # Text normalization utilities
│   ├── retrieval.py          # Hybrid retrieval service
│   ├── ingestion.py          # Data ingestion service
│   └── requirements.txt      # Python dependencies
│
├── frontend/                  # React frontend
│   ├── public/
│   │   └── index.html        # HTML template
│   ├── src/
│   │   ├── App.js            # Main React component
│   │   ├── App.css           # Styles
│   │   ├── index.js          # React entry point
│   │   └── index.css         # Global styles
│   └── package.json          # Node dependencies
│
└── data/
    └── user_stories.json     # 100 sample user stories
```

## 🔧 Configuration Options

### Embedding Providers

#### TestLeaf API (Default)
```env
EMBEDDING_PROVIDER=testleaf
TESTLEAF_API_BASE=https://api.testleaf.com/ai
TESTLEAF_USER_EMAIL=your-email@example.com
TESTLEAF_AUTH_TOKEN=your-token
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1024
```

#### Mistral AI
```env
EMBEDDING_PROVIDER=mistral
MISTRAL_API_KEY=your-mistral-key
EMBEDDING_DIMENSIONS=1024
```

### Scoring Weights

Adjust the hybrid search weights in `.env`:

```env
VECTOR_WEIGHT=0.6    # Weight for semantic similarity (0-1)
BM25_WEIGHT=0.4      # Weight for keyword matching (0-1)
```

Higher vector weight = more emphasis on semantic meaning  
Higher BM25 weight = more emphasis on exact keyword matches

### Retrieval Configuration

```env
NUMBER_OF_RESULTS=10  # Number of results to return
BM25_TOP_K=10        # Number of BM25 candidates
```

## 🎯 How It Works

### Ingestion Flow

1. **Normalization**: User story text is cleaned and formatted
2. **Embedding Generation**: Text is converted to vector via API
3. **Storage**: Story + embedding saved to MongoDB
4. **Indexing**: MongoDB Atlas creates vector search index

### Retrieval Flow

1. **Input Normalization**: Clean and format input story
2. **Embedding**: Generate vector for input story
3. **Vector Search**: MongoDB Atlas vector search for semantic similarity
4. **BM25 Search**: Keyword-based search using rank-bm25
5. **Score Combination**: Hybrid score = (0.6 × vector_score) + (0.4 × bm25_normalized)
6. **Ranking**: Sort by hybrid score and assign final ranks
7. **Return**: Top K results with all scores

### Data Model

Each user story includes:
- `id`: Unique identifier (e.g., US-001)
- `title`: Brief title
- `description`: Full description
- `acceptance_criteria`: List of acceptance criteria
- `epic/module`: Epic or module name
- `priority`: High/Medium/Low
- `embedding`: 1024-dimensional vector
- `created_at`: Timestamp
- `updated_at`: Timestamp

## 📊 Sample Data

The project includes 100 diverse user stories covering:

- **Authentication** (Login, Registration, Password Reset)
- **User Management** (Profile, Permissions)
- **Project Management** (Projects, Tasks, Sprints)
- **Task Management** (CRUD, Assignments, Comments)
- **Agile Management** (Sprints, Boards, Reports)
- **Team Collaboration** (Chat, Meetings, Invitations)
- **Reporting** (Analytics, Time Tracking, Custom Reports)
- **Integrations** (Slack, GitHub, Google Calendar)
- **Security** (2FA, Audit Logs, RBAC)
- And much more...

## 🐛 Troubleshooting

### Backend won't start

```bash
# Check if required packages are installed
pip list | grep fastapi

# Verify MongoDB connection string
python -c "from pymongo import MongoClient; print(MongoClient('YOUR_URI').server_info())"
```

### Vector search returns empty results

1. Verify MongoDB Atlas vector search index is built
2. Check index name matches: `user_stories_vector_index`
3. Ensure embedding dimensions are correct (1024)
4. Verify stories have been ingested with embeddings

### Embedding API errors

```bash
# Test TestLeaf API
curl -X POST https://api.testleaf.com/ai/embedding/text/YOUR_EMAIL \
  -H "Content-Type: application/json" \
  -H "x-user-email: YOUR_EMAIL" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"input": "test", "model": "text-embedding-3-small"}'
```

### Frontend can't connect to backend

1. Verify backend is running on port 8000
2. Check CORS settings in `backend/main.py`
3. Ensure `REACT_APP_BACKEND_URL` is set correctly

## 📚 API Documentation

Once the backend is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## 🔒 Security Considerations

- Never commit `.env` file to version control
- Use environment variables for all secrets
- Enable MongoDB authentication
- Use HTTPS in production
- Implement rate limiting for API endpoints
- Regular security audits

## 🚀 Production Deployment

### Backend (FastAPI)

```bash
# Install production server
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
```

### Frontend (React)

```bash
# Build for production
cd frontend
npm run build

# Serve with a static server (e.g., nginx)
```

### Environment-Specific Configuration

Create separate `.env` files:
- `.env.development`
- `.env.production`

## 📈 Performance Tips

1. **Caching**: Implement Redis for frequent queries
2. **Batch Processing**: Use batch embedding generation
3. **Connection Pooling**: Configure MongoDB connection pool
4. **CDN**: Serve frontend assets via CDN
5. **Load Balancing**: Use multiple backend instances

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is provided as-is for educational and commercial use.

## 👥 Support

For issues or questions:
- Check troubleshooting section
- Review API documentation
- Check MongoDB Atlas documentation
- Review LangChain documentation

## 🎉 Acknowledgments

- Built with LangChain framework
- Uses MongoDB Atlas Vector Search
- Powered by TestLeaf/Mistral embedding models
- UI built with React and modern CSS

---

**Happy RAG-ing! 🔍📚**
