# Technical Architecture & Design Decisions

## Overview

This document explains the technical architecture, design decisions, and implementation details of the RAG User Stories application.

## System Architecture

### High-Level Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                         Client Layer                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │            React Frontend (Port 3000)                     │  │
│  │  • User Story Input Form                                  │  │
│  │  • Results Display with Scores                            │  │
│  │  • Real-time API Communication                            │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST
                              ▼
┌────────────────────────────────────────────────────────────────┐
│                      Application Layer                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │         FastAPI Backend (Port 8000)                       │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │  API Endpoints                                      │  │  │
│  │  │  • /api/retrieve (POST) - Search stories           │  │  │
│  │  │  • /api/ingest (POST) - Add stories                │  │  │
│  │  │  • /health (GET) - Health check                    │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │  Services                                           │  │  │
│  │  │  • RetrievalService (Hybrid Search)                │  │  │
│  │  │  • IngestionService (Data Processing)              │  │  │
│  │  │  • EmbeddingService (Vector Generation)            │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
                              │
                              │
              ┌───────────────┴───────────────┐
              │                               │
              ▼                               ▼
┌──────────────────────────┐    ┌──────────────────────────┐
│    Embedding APIs        │    │    Data Layer            │
│  • TestLeaf API          │    │  MongoDB Atlas           │
│  • Mistral AI API        │    │  • rag_userstories DB    │
│                          │    │  • stories collection    │
│  Generate 1024-dim       │    │  • Vector Search Index   │
│  embeddings              │    │  • BM25 Text Index       │
└──────────────────────────┘    └──────────────────────────┘
```

## Core Components

### 1. Backend (FastAPI)

#### Technology Choices

**FastAPI** was chosen because:
- Native async/await support for efficient I/O operations
- Automatic API documentation (OpenAPI/Swagger)
- Type hints and Pydantic for data validation
- High performance (comparable to Node.js and Go)
- Modern Python features

#### Key Modules

**config.py**
- Centralized configuration management
- Environment variable validation using Pydantic Settings
- Type-safe configuration access

**models.py**
- Pydantic models for data validation
- Request/response schemas
- Domain models (UserStory, SearchResult)

**database.py**
- Async MongoDB connection management
- Connection pooling
- Index creation and management
- Singleton pattern for database instance

**embeddings.py**
- Abstraction over embedding providers
- TestLeaf API integration
- Mistral AI integration
- Pluggable embedding architecture

**utils.py**
- Text normalization
- Acceptance criteria flattening
- Consistent text preprocessing

**retrieval.py**
- Hybrid search implementation
- Vector similarity search
- BM25 keyword search
- Score combination and ranking

**ingestion.py**
- Batch data processing
- Embedding generation
- Database insertion with upsert
- Error handling and logging

### 2. Frontend (React)

#### Technology Choices

**React** was chosen because:
- Component-based architecture
- Rich ecosystem
- Easy state management
- Fast development
- Wide community support

#### Key Features

**Form Management**
- Dynamic acceptance criteria fields
- Form validation
- Clear and submit actions

**Results Display**
- Ranked list with visual indicators
- Score breakdown (vector, BM25, combined)
- Responsive design
- Color-coded priorities

**API Integration**
- Axios for HTTP requests
- Error handling
- Loading states
- Health check monitoring

### 3. Database (MongoDB Atlas)

#### Why MongoDB Atlas?

**Vector Search Capabilities**
- Native vector search support
- Efficient approximate nearest neighbor (ANN) search
- HNSW algorithm for fast retrieval

**Document Model**
- Flexible schema for user stories
- Easy to add new fields
- JSON-like documents

**Atlas Features**
- Managed service (no server maintenance)
- Free tier available
- Automatic backups
- Global distribution

**Scalability**
- Horizontal scaling
- Sharding support
- Replica sets for high availability

## Retrieval Strategy

### Hybrid Search Approach

We implement **hybrid retrieval** combining two complementary methods:

#### 1. Vector Search (Semantic)

**Purpose**: Capture semantic similarity and meaning

**How it works**:
1. Convert user story to embedding vector
2. Use MongoDB Atlas vector search with HNSW index
3. Find stories with similar semantic meaning
4. Score based on cosine similarity

**Advantages**:
- Understands context and intent
- Finds conceptually similar stories
- Language understanding (synonyms, paraphrasing)

**Limitations**:
- May miss exact keyword matches
- Computationally expensive
- Requires quality embeddings

#### 2. BM25 Search (Lexical)

**Purpose**: Capture exact term matches and keyword relevance

**How it works**:
1. Tokenize user story text
2. Apply BM25 (Best Matching 25) algorithm
3. Score based on term frequency and document frequency
4. Rank by relevance score

**Advantages**:
- Fast computation
- Good for exact term matching
- Works well for technical terms and IDs
- No ML model required

**Limitations**:
- No semantic understanding
- Sensitive to exact wording
- Doesn't handle synonyms well

### Score Combination

**Hybrid Score Formula**:
```
hybrid_score = (w_vector × vector_score) + (w_bm25 × normalized_bm25_score)
```

**Default Weights**:
- `w_vector = 0.6` (60% semantic)
- `w_bm25 = 0.4` (40% lexical)

**Normalization**:
- Vector scores: Already normalized (0-1) from cosine similarity
- BM25 scores: Normalized using sigmoid function: `1 / (1 + exp(-score/10))`

**Why These Weights?**
- Semantic similarity is generally more important for user stories
- But exact keyword matches shouldn't be ignored
- Weights are configurable via environment variables

### Ranking Process

1. **Execute both searches** in parallel
2. **Combine results** by story ID
3. **Calculate hybrid scores** for each story
4. **Sort by hybrid score** descending
5. **Assign ranks** (1, 2, 3, ...)
6. **Return top-k** results

## Embedding Strategy

### TestLeaf API Integration

**Model**: text-embedding-3-small  
**Dimensions**: 1024  
**API**: https://api.testleaf.com/ai

**Authentication**:
- Email-based identification
- Bearer token authentication
- Custom headers: `x-user-email`

**Rate Limiting**:
- Implemented with timeouts
- Retry logic for transient failures
- Error handling and logging

### Alternative: Mistral AI

**Model**: mistral-embed  
**Dimensions**: 1024  
**API**: https://api.mistral.ai

Easily switchable via `EMBEDDING_PROVIDER` environment variable.

## Data Model

### User Story Schema

```python
{
  "id": str,                          # Unique identifier
  "title": str,                       # Brief title
  "description": str,                 # Full description
  "acceptance_criteria": List[str],   # List of AC
  "epic": str,                        # Epic/Module name
  "priority": str,                    # High/Medium/Low
  "embedding": List[float],           # 1024-dim vector
  "created_at": datetime,             # Creation timestamp
  "updated_at": datetime              # Last update timestamp
}
```

### Search Result Schema

```python
{
  "story": UserStory,        # The matched story
  "vector_score": float,     # Semantic score (0-1)
  "bm25_score": float,       # Keyword score (unbounded)
  "combined_score": float,   # Hybrid score (0-1)
  "rank": int                # Final ranking (1, 2, 3, ...)
}
```

## Performance Considerations

### Ingestion Performance

**Bottleneck**: Embedding API calls
- Each story requires 1 API call
- Average 3-5 seconds per embedding
- 100 stories = ~5-10 minutes

**Optimizations**:
- Batch processing where possible
- Async operations
- Connection pooling
- Progress logging

### Retrieval Performance

**Vector Search**: ~50-200ms
- HNSW index provides fast ANN search
- Scales logarithmically with data size

**BM25 Search**: ~10-50ms
- In-memory computation for small datasets
- Text index for larger datasets

**Total Latency**: ~100-300ms
- Acceptable for user-facing application
- Can be improved with caching

### Scaling Considerations

**Current Capacity** (Free MongoDB Atlas M0):
- 512 MB storage
- ~100,000 user stories with embeddings
- Adequate for most organizations

**Scaling Options**:
1. Upgrade MongoDB tier (M2, M5, M10)
2. Implement caching (Redis)
3. Add read replicas
4. Partition by epic/module

## Security

### Authentication & Authorization

**Current**: No authentication (development)

**Production Recommendations**:
- JWT-based authentication
- Role-based access control
- API key management
- Rate limiting per user

### Data Protection

- Environment variables for secrets
- No credentials in code
- HTTPS in production
- MongoDB network restrictions

### API Security

- CORS configuration
- Input validation (Pydantic)
- SQL injection prevention (parameterized queries)
- XSS prevention (React escaping)

## Monitoring & Observability

### Logging

**Structured Logging**:
- Python `logging` module
- Log levels: INFO, WARNING, ERROR
- Contextual information (user story ID, operation)

**Key Log Points**:
- API requests/responses
- Database operations
- Embedding generation
- Search operations
- Errors and exceptions

### Health Checks

**Endpoint**: `/health`

**Checks**:
- Database connectivity
- Collection accessibility
- Story count
- Configuration status

### Metrics (Future)

- Request latency
- Search performance
- Embedding API response times
- Error rates
- User activity

## Testing Strategy

### Unit Tests (Recommended)

- Model validation
- Text normalization
- Score calculation
- Utility functions

### Integration Tests (Recommended)

- API endpoints
- Database operations
- Embedding service
- Retrieval pipeline

### End-to-End Tests (Recommended)

- Complete ingestion flow
- Complete retrieval flow
- Frontend-backend integration

## Future Enhancements

### Short Term

1. **Caching**: Redis for frequent queries
2. **Batch APIs**: Bulk ingestion and retrieval
3. **Analytics**: Track popular queries
4. **Export**: Download results as CSV/JSON

### Medium Term

1. **Authentication**: User login and permissions
2. **Feedback Loop**: Mark relevant/irrelevant results
3. **Advanced Filters**: Filter by epic, priority, date
4. **Saved Searches**: Bookmark common queries

### Long Term

1. **Fine-tuned Embeddings**: Custom embedding model
2. **LLM Integration**: Generate summaries or insights
3. **Graph Search**: Relationship-based retrieval
4. **Multi-tenant**: Support multiple organizations

## Design Principles

### 1. Separation of Concerns
- Clear module boundaries
- Single responsibility principle
- Loose coupling

### 2. Configuration Over Code
- Environment-based configuration
- Easy to switch providers
- No hardcoded values

### 3. Error Resilience
- Comprehensive error handling
- Graceful degradation
- Informative error messages

### 4. Scalability
- Async operations
- Efficient algorithms
- Database indexing

### 5. Maintainability
- Type hints throughout
- Comprehensive logging
- Clear documentation
- Consistent code style

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 18 | User interface |
| API | FastAPI | REST API server |
| Database | MongoDB Atlas | Data storage & vector search |
| Embeddings | TestLeaf/Mistral | Vector generation |
| Search | MongoDB Vector Search + BM25 | Hybrid retrieval |
| Deployment | Uvicorn | ASGI server |

## Conclusion

This architecture provides:
- **Flexibility**: Easy to swap components
- **Scalability**: Can handle growing data
- **Performance**: Fast retrieval times
- **Maintainability**: Clean, documented code
- **Extensibility**: Easy to add features

The hybrid search approach combines the best of semantic and lexical search, providing comprehensive and relevant results for user story retrieval.

---

**Questions or Suggestions?** Open an issue or submit a pull request!
