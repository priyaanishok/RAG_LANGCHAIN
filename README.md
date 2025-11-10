# 🔍 RAG User Stories Finder

A full-stack application for finding relevant user stories using hybrid search (Vector + BM25) with RAG (Retrieval-Augmented Generation) capabilities.

## 🌟 Features

### Search Capabilities
- **Hybrid Search**: Combines vector similarity search with BM25 keyword search
- **Dynamic Weight Control**: Adjust vector and BM25 weights in real-time via UI sliders
- **Configurable Results**: Select number of results (5-20)
- **Semantic Understanding**: Uses Mistral AI embeddings for deep semantic matching
- **Keyword Matching**: BM25 algorithm for exact keyword matches

### Story Quality Analysis
- **Comprehensive Scoring**: Analyze story quality across 5 dimensions
  - Title Quality (clarity, conciseness, action words)
  - Description Quality (format, user story template, business value)
  - Acceptance Criteria Quality (testability, specificity, completeness)
  - Clarity Score (unambiguous language, precise terms)
  - Completeness Score (all required fields present)
- **Overall Quality Score**: Weighted average of all dimensions (0-100)
- **Strengths & Weaknesses**: Automatic identification of good practices and areas for improvement
- **Actionable Suggestions**: Specific recommendations for each quality dimension

### Story Refinement
- **Automatic Enhancement**: AI-powered story improvements
- **Side-by-Side Comparison**: View original vs refined versions
- **Improvements Tracking**: See exactly what was changed and why
- **Format Standardization**: Apply user story templates automatically
- **Database Ingestion**: Save refined stories directly to MongoDB

### Story Ingestion
- **Single Story Upload**: Add individual user stories with detailed fields
- **Bulk JSON Upload**: Ingest multiple stories at once via JSON array
- **Automatic Embedding Generation**: Stories are automatically vectorized for search
- **Real-time Database Updates**: See story count update immediately

### Architecture
- **Backend**: FastAPI (Python 3.13)
- **Frontend**: React 18.2.0
- **Database**: MongoDB Atlas with Vector Search
- **Embeddings**: Mistral AI (1024 dimensions)
- **Vector Search**: MongoDB Atlas Vector Search with cosine similarity

## 📋 Prerequisites

- Python 3.13+
- Node.js 14+
- MongoDB Atlas account with Vector Search capability
- Mistral AI API key

## 🚀 Quick Start

### 1. Environment Setup

Create a `.env` file in the root directory:

```bash
# MongoDB Configuration
MONGODB_URI=your_mongodb_atlas_connection_string
DB_NAME=stories
COLLECTION_NAME=rag_userstories

# Vector Search Configuration
VECTOR_INDEX_NAME=user_stories_vector_index
EMBEDDING_DIMENSIONS=1024

# Embedding Provider (mistral or testleaf)
EMBEDDING_PROVIDER=mistral
EMBEDDING_MODEL=mistral-embed

# Mistral AI Configuration
MISTRAL_API_KEY=your_mistral_api_key

# TestLeaf Configuration (if using testleaf provider)
TESTLEAF_API_BASE=https://api.testleaf.com/v1
TESTLEAF_USER_EMAIL=your_email
TESTLEAF_AUTH_TOKEN=your_token

# Search Configuration
VECTOR_WEIGHT=0.6
BM25_WEIGHT=0.4
TOP_K=10

# Server Configuration
PORT=8000
HOST=0.0.0.0
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt

# Run the backend server (in background)
nohup venv/bin/python3 main.py > backend.log 2>&1 &
```

Backend will run on: http://localhost:8000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will run on: http://localhost:3000

### 4. MongoDB Vector Search Index Setup

Create a vector search index in MongoDB Atlas:

1. Go to your MongoDB Atlas cluster
2. Navigate to "Search" → "Create Search Index"
3. Choose "JSON Editor"
4. Use this configuration:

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
      "path": "priority"
    },
    {
      "type": "filter",
      "path": "projectName"
    },
    {
      "type": "filter",
      "path": "statusCategory"
    }
  ]
}
```

5. Name it: `user_stories_vector_index`

## 📖 Usage

### Searching for Similar Stories

1. Navigate to the **Search Stories** tab
2. Fill in your user story details:
   - **Summary/Title** (required): Brief description
   - **Description**: Detailed story description
   - **Project Name**: Associated project
   - **Priority**: P0 (Critical) to P3 (Low)
   - **Acceptance Criteria**: Story requirements
3. Adjust search configuration:
   - **Vector Search Weight**: Semantic similarity (0-100%)
   - **BM25 Weight**: Auto-calculated complement
   - **Number of Results**: 5-20 stories
4. Click **Find Similar Stories**

### Ingesting New Stories

#### Single Story Mode

1. Navigate to the **Ingest Stories** tab
2. Select **Single Story** mode
3. Fill in the form:
   - **Summary/Title** (required)
   - Description
   - Story ID
   - Project Name
   - Priority
   - Status
   - Parent Summary
   - Risk Level
   - Acceptance Criteria
4. Click **Ingest Story**

#### Bulk Upload Mode

1. Navigate to the **Ingest Stories** tab
2. Select **Bulk Upload (JSON)** mode
3. Paste a JSON array of stories:

```json
[
  {
    "summary": "Patient Registration",
    "text": "As a receptionist, I want to register new patients so they can access the system",
    "projectName": "Healthcare Portal",
    "priority": "P1",
    "acceptanceCriteria": "Patient can be registered with name, contact info, and insurance details",
    "storyId": "US-1001",
    "statusCategory": "In Progress",
    "risk": "Low"
  },
  {
    "summary": "Doctor Appointment Booking",
    "text": "As a patient, I want to book appointments with doctors online",
    "projectName": "Healthcare Portal",
    "priority": "P2",
    "acceptanceCriteria": "Patients can view available slots and book appointments"
  }
]
```

4. Click **Ingest Stories**

### Analyzing Story Quality

After performing a search, you can analyze the quality of any found story:

1. **Locate a Story**: Find a story in your search results
2. **Click "Analyze Story Quality"**: Each result card has an analysis button
3. **View Quality Scores**: See scores for each quality dimension:
   - **Overall Score**: Weighted average (0-100)
   - **Title Quality**: Clarity, conciseness, action words (0-100)
   - **Description Quality**: Format adherence, business value (0-100)
   - **Acceptance Criteria**: Testability, specificity (0-100)
   - **Clarity**: Unambiguous language (0-100)
   - **Completeness**: All required fields present (0-100)

4. **Review Feedback**: Each score includes specific feedback and suggestions
5. **See Strengths & Weaknesses**: Review automatically identified areas
6. **Compare Original vs Refined**: View side-by-side comparison of the story

### Using Refined Stories

After quality analysis, you can use the refined version:

1. **Review Improvements**: See the list of applied improvements
2. **Compare Changes**: Check original vs refined in side-by-side view:
   - Title improvements (capitalization, clarity, action words)
   - Description enhancements (user story format, business value)
   - Acceptance criteria formatting (Given-When-Then structure)
3. **Ingest Refined Story**: Click "Ingest Refined Story to Database" to save it
4. **Verify Success**: Success message confirms the story was added to MongoDB

**Quality Score Interpretation:**
- **70-100**: Good quality, minor improvements suggested
- **50-69**: Moderate quality, several improvements recommended
- **0-49**: Needs significant improvement

### Required vs Optional Fields

**Required:**
- `summary`: Story title/summary

**Optional:**
- `text`: Detailed description
- `projectName`: Project or epic name
- `priority`: P0, P1, P2, P3
- `acceptanceCriteria`: Acceptance criteria
- `storyId`: Unique identifier
- `statusCategory`: Status (e.g., "In Progress", "Done")
- `parentSummary`: Parent epic/feature
- `risk`: Risk level

## 🏗️ Project Structure

```
RAG_LANGCHAIN/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration management
│   ├── database.py          # MongoDB connection
│   ├── models.py            # Pydantic models
│   ├── embeddings.py        # Embedding generation
│   ├── retrieval.py         # Hybrid search logic
│   ├── ingestion.py         # Story ingestion
│   ├── quality.py           # Quality analysis & refinement
│   ├── utils.py             # Utility functions
│   ├── check_db.py          # Database verification script
│   ├── requirements.txt     # Python dependencies
│   └── venv/                # Virtual environment
├── frontend/
│   ├── src/
│   │   ├── App.js           # Main React component
│   │   └── App.css          # Styling
│   ├── public/
│   ├── package.json         # Node dependencies
│   └── node_modules/
├── .env                     # Environment variables
└── README.md               # This file
```

## 🔧 API Endpoints

### Health Check
```bash
GET /health
```
Returns system health status and database statistics.

### Search Stories
```bash
POST /api/retrieve
Content-Type: application/json

{
  "user_story": {
    "summary": "Patient registration",
    "text": "As a receptionist...",
    "projectName": "Healthcare Portal",
    "priority": "P1",
    "acceptanceCriteria": "..."
  },
  "top_k": 10,
  "vector_weight": 0.6,
  "bm25_weight": 0.4
}
```

### Ingest Stories
```bash
POST /api/ingest
Content-Type: application/json

[
  {
    "summary": "Story title",
    "text": "Story description",
    ...
  }
]
```

### Analyze Story Quality
```bash
POST /api/analyze-quality
Content-Type: application/json

{
  "story": {
    "summary": "User story title",
    "text": "As a user, I want...",
    "acceptanceCriteria": "Given... When... Then...",
    "projectName": "Project Name",
    "priority": "P1"
  }
}
```

**Response:**
```json
{
  "analysis": {
    "overall_score": 72.5,
    "title_quality": {
      "score": 80,
      "feedback": "Good length; Contains clear action word",
      "suggestions": []
    },
    "description_quality": {
      "score": 90,
      "feedback": "Appropriate length; Follows user story format; Includes user benefit",
      "suggestions": []
    },
    "acceptance_criteria_quality": {
      "score": 75,
      "feedback": "Has 3 criteria; Uses testable language; Sufficiently detailed",
      "suggestions": ["Include measurable criteria with specific values"]
    },
    "clarity_score": {
      "score": 85,
      "feedback": "Clear and unambiguous; Has descriptive text"
    },
    "completeness_score": {
      "score": 100,
      "feedback": "Has title; Has description; Has acceptance criteria; Has project context; Has priority"
    },
    "strengths": [
      "Well-written title",
      "Clear and comprehensive description",
      "Well-defined acceptance criteria"
    ],
    "weaknesses": []
  },
  "refined_story": {
    "original_summary": "patient registration",
    "refined_summary": "Patient Registration",
    "original_text": "register new patients",
    "refined_text": "As a user, I want to register new patients, so that the desired outcome can be achieved",
    "original_acceptance_criteria": "name and contact",
    "refined_acceptance_criteria": "Given the user is on the patient registration page\nWhen the user performs the required action\nThen the system should respond appropriately\nAnd the result should be visible to the user",
    "improvements_made": [
      "Improved title capitalization and clarity",
      "Applied user story template format",
      "Added business value statement",
      "Added template acceptance criteria with Given-When-Then format"
    ],
    "refinement_notes": "Moderate improvements suggested for better clarity. Applied 4 improvement(s)."
  }
}
```

### Clear Database
```bash
POST /api/clear
```
⚠️ **Warning**: Deletes all stories from the database.

## 🧪 Testing

### Check Database Connection
```bash
cd backend
venv/bin/python3 check_db.py
```

### Test Vector Search
```bash
cd backend
venv/bin/python3 test_vector_search.py
```

### cURL Examples

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Search Stories:**
```bash
curl -X POST http://localhost:8000/api/retrieve \
  -H "Content-Type: application/json" \
  -d '{
    "user_story": {
      "summary": "doctor activities",
      "priority": "P1"
    },
    "top_k": 5
  }'
```

**Ingest Story:**
```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '[{
    "summary": "Patient Registration",
    "text": "As a receptionist, I want to register patients",
    "projectName": "Healthcare Portal",
    "priority": "P1"
  }]'
```

## ⚙️ Configuration

### Search Weight Tuning

- **High Vector Weight (70-90%)**: Better for semantic similarity, finding conceptually related stories
- **Balanced (50-50%)**: Good default for most use cases
- **High BM25 Weight (70-90%)**: Better for exact keyword matches

### Embedding Providers

**Mistral AI (Recommended)**
- Dimensions: 1024
- Fast and accurate
- Free tier available with rate limits

**TestLeaf**
- Dimensions: 1536
- Enterprise option
- Requires API credentials

## 🐛 Troubleshooting

### Rate Limit Errors (429)

**Issue**: "API rate limit exceeded" or "Retrieval error: 'data'"

**Solution**: 
- Wait 5-10 seconds between searches
- The system has automatic retry logic (3 attempts with exponential backoff)
- Consider upgrading to paid Mistral AI tier

### MongoDB Connection Issues

**Issue**: "Service unhealthy" or connection errors

**Solution**:
1. Verify `MONGODB_URI` in `.env`
2. Check MongoDB Atlas IP whitelist
3. Ensure database user has read/write permissions

### Vector Search Returning Zero Results

**Issue**: No results or dimension mismatch errors

**Solution**:
1. Verify vector search index exists in MongoDB Atlas
2. Check index name matches `VECTOR_INDEX_NAME` in `.env`
3. Ensure embedding dimensions match (1024 for Mistral, 1536 for TestLeaf)

### Frontend Not Connecting to Backend

**Issue**: CORS errors or connection refused

**Solution**:
1. Ensure backend is running on port 8000
2. Check `REACT_APP_BACKEND_URL` in frontend `.env` (if exists)
3. Verify CORS is enabled in backend (already configured)

## 📊 Performance

- **Average Search Time**: 2-5 seconds (including embedding generation)
- **Bulk Ingestion**: ~1-2 seconds per story (with embedding generation)
- **Database**: Supports millions of stories with proper indexing

## 🔐 Security Notes

- Never commit `.env` file to version control
- Use environment-specific API keys
- MongoDB connection string should use SSL/TLS
- Consider rate limiting on production deployments

## 🎯 Roadmap

- [ ] Add user authentication
- [ ] Implement caching for embeddings
- [ ] Add export functionality for search results
- [ ] Support for file upload (CSV, Excel)
- [ ] Advanced filtering options
- [ ] Story similarity visualization
- [ ] Batch processing for large datasets
- [ ] API documentation with Swagger/OpenAPI

## 📝 Current Status

- ✅ Backend: FastAPI server with hybrid search
- ✅ Frontend: React UI with search and ingestion
- ✅ MongoDB: Atlas Vector Search configured
- ✅ Embeddings: Mistral AI integration
- ✅ Rate Limiting: Automatic retry with exponential backoff
- ✅ 190 User Stories: Pre-ingested in database
