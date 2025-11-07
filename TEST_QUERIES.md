# Test Queries for RAG User Stories Application

## How to Test:
1. Open http://localhost:3000 in your browser
2. Enter any query from below in the search box
3. Optionally add acceptance criteria
4. Click "Search" to see results with scores

---

## Sample Test Queries

### General Searches

**Query 1: Doctor Activities**
```
doctor activities
```
Expected: Stories related to doctors, medical staff, and their workflows

**Query 2: Patient Management**
```
patient registration and management
```
Expected: Stories about patient data, registration, records

**Query 3: Appointment System**
```
appointment scheduling
```
Expected: Stories about booking, scheduling, calendar management

**Query 4: Medical Records**
```
medical records and history
```
Expected: Stories about patient history, medical data storage

**Query 5: Authentication**
```
user login and authentication
```
Expected: Stories about login, security, access control

---

### Specific Feature Searches

**Query 6: Request Management**
```
raise request and approval workflow
```
Expected: Stories about request creation, approval processes

**Query 7: Reports and Analytics**
```
generate reports and analytics
```
Expected: Stories about reporting, dashboards, data visualization

**Query 8: Notifications**
```
send notifications to users
```
Expected: Stories about alerts, emails, push notifications

**Query 9: Data Export**
```
export data to excel or pdf
```
Expected: Stories about data export functionality

**Query 10: Search Functionality**
```
search and filter records
```
Expected: Stories about search features, filters, queries

---

### With Acceptance Criteria

**Test Case 1:**
- **Query:** `doctor can view patient information`
- **Acceptance Criteria:** `User must be authenticated, Patient data displayed in readable format`

**Test Case 2:**
- **Query:** `appointment booking system`
- **Acceptance Criteria:** `Show available time slots, Allow date selection, Send confirmation`

**Test Case 3:**
- **Query:** `user registration process`
- **Acceptance Criteria:** `Validate email format, Check password strength, Send welcome email`

---

## API Testing with cURL

If you want to test the backend API directly:

### Test 1: Simple Search
```bash
curl -X POST http://localhost:8000/api/retrieve \
  -H "Content-Type: application/json" \
  -d '{
    "query": "doctor activities",
    "acceptance_criteria": "",
    "top_k": 5
  }'
```

### Test 2: Search with Acceptance Criteria
```bash
curl -X POST http://localhost:8000/api/retrieve \
  -H "Content-Type: application/json" \
  -d '{
    "query": "patient registration",
    "acceptance_criteria": "Validate user input, Store in database securely",
    "top_k": 10
  }'
```

### Test 3: Health Check
```bash
curl http://localhost:8000/health
```

---

## Expected Results Format

Each result should show:
- **Summary**: User story title
- **Text**: Detailed description
- **Project Name**: Associated project
- **Priority**: P0, P1, P2, etc.
- **Acceptance Criteria**: Requirements
- **Vector Score**: Semantic similarity (0-1)
- **BM25 Score**: Keyword relevance score
- **Combined Score**: Final hybrid score (60% vector + 40% BM25)
- **Rank**: Position in results (1-10)

---

## Scoring Guide

- **Vector Score**: Higher = more semantically similar (typical range: 0.3 - 0.9)
- **BM25 Score**: Higher = more keyword matches (typical range: 0 - 30+)
- **Combined Score**: Normalized hybrid score (0-1)
- **Rank**: Lower number = better match

---

## Tips for Better Results

1. **Use descriptive queries**: "patient appointment scheduling" works better than "appointment"
2. **Add acceptance criteria**: Helps narrow down results to specific requirements
3. **Try synonyms**: If no results, try different terms (e.g., "doctor" vs "physician")
4. **Check top 10 results**: The hybrid scoring ensures best matches appear first

---

## Troubleshooting

**No Results?**
- Check if backend is running: http://localhost:8000/health
- Check if frontend is running: http://localhost:3000
- Verify MongoDB connection in backend logs
- Ensure vector search index exists in Atlas

**Wrong Results?**
- Vector search might need different query phrasing
- Adjust scoring weights in .env file (VECTOR_WEIGHT and BM25_WEIGHT)
- Check if your query matches the domain of stored stories

**Slow Performance?**
- Vector search with 190 documents should be fast (<500ms)
- Check network latency to MongoDB Atlas
- Monitor backend logs for errors
