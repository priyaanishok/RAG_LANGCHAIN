# 🎯 GETTING STARTED - Step by Step Guide

Welcome! This guide will walk you through setting up and running the RAG User Stories application.

## ⏱️ Time Required

- **Setup**: 10-15 minutes
- **Data Ingestion**: 5-10 minutes
- **Total**: 20-25 minutes

## ✅ Prerequisites Check

Before starting, ensure you have:

- [ ] Python 3.9 or higher (`python3 --version`)
- [ ] Node.js 16 or higher (`node --version`)
- [ ] MongoDB Atlas account (free tier is fine)
- [ ] TestLeaf API account OR Mistral API account
- [ ] Git (optional, for version control)

## 📋 Step-by-Step Setup

### Step 1: MongoDB Atlas Setup (10 minutes)

This is the **most important** step!

1. **Create Account**
   - Go to https://www.mongodb.com/cloud/atlas
   - Sign up for free (no credit card required)

2. **Create Cluster**
   - Click "Build a Database"
   - Choose **FREE** tier (M0 Sandbox)
   - Select a region close to you
   - Click "Create"
   - Wait 2-3 minutes for cluster to be ready

3. **Setup Access**
   - Go to "Network Access" → Add IP Address
   - For development: "Allow Access from Anywhere"
   - Go to "Database Access" → Add Database User
   - Create username and password (save these!)
   - Give "Read and write to any database" permission

4. **Get Connection String**
   - Go to "Database" → Click "Connect"
   - Choose "Connect your application"
   - Copy the connection string
   - Replace `<password>` with your actual password

   Example:
   ```
   mongodb+srv://myuser:mypassword@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```

5. **Create Database and Collection**
   - Click "Browse Collections"
   - Click "Add My Own Data"
   - Database name: `rag_userstories`
   - Collection name: `stories`
   - Click "Create"

6. **Create Vector Search Index** ⚠️ CRITICAL!
   - Go to "Search" tab
   - Click "Create Search Index"
   - Choose "JSON Editor"
   - Select **"Vector Search"** type (not regular Search!)
   - Paste this configuration:

   ```json
   {
     "fields": [
       {
         "type": "vector",
         "path": "embedding",
         "numDimensions": 1024,
         "similarity": "cosine"
       }
     ]
   }
   ```

   - Name it: `user_stories_vector_index`
   - Click "Create Search Index"
   - **WAIT** for status to become "ACTIVE" (2-5 minutes)

📚 Need more help? See `MONGODB_SETUP.md`

### Step 2: Get API Credentials (5 minutes)

#### Option A: TestLeaf API (Recommended)

1. Visit TestLeaf API portal
2. Get your credentials:
   - Email address
   - Bearer token
3. Save these for the .env file

#### Option B: Mistral AI

1. Visit https://console.mistral.ai/
2. Create API key
3. Save for the .env file

### Step 3: Configure Application (2 minutes)

1. **Navigate to project**
   ```bash
   cd /Users/dheerapriyaanishok/Desktop/RAG_LANGCHAIN
   ```

2. **Copy environment file**
   ```bash
   cp .env.example .env
   ```

3. **Edit .env file**
   ```bash
   # Use your favorite editor
   nano .env
   # or
   code .env
   ```

4. **Update these values**:
   ```env
   # MongoDB - REQUIRED
   MONGODB_URI=mongodb+srv://YOUR_USER:YOUR_PASSWORD@YOUR_CLUSTER.mongodb.net/?retryWrites=true&w=majority
   
   # TestLeaf - REQUIRED (if using TestLeaf)
   TESTLEAF_USER_EMAIL=your-email@example.com
   TESTLEAF_AUTH_TOKEN=your-bearer-token
   
   # OR Mistral - REQUIRED (if using Mistral)
   MISTRAL_API_KEY=your-mistral-key
   EMBEDDING_PROVIDER=mistral
   ```

5. **Save and close** (Ctrl+X, then Y in nano)

### Step 4: Install Backend (3 minutes)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate    # On Windows

# Install dependencies
pip install -r requirements.txt

# Go back to root
cd ..
```

### Step 5: Install Frontend (2 minutes)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Go back to root
cd ..
```

## 🚀 Running the Application

### Terminal 1: Start Backend

```bash
cd backend
source venv/bin/activate
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

✅ Backend is running!

### Terminal 2: Ingest Sample Data (First Time Only)

⚠️ **Important**: Wait until the MongoDB vector index is ACTIVE!

```bash
cd backend
source venv/bin/activate
python ingest_data.py
```

You should see progress:
```
INFO - Starting ingestion from ../data/user_stories.json
INFO - This may take 5-10 minutes for 100 stories...
INFO - Successfully ingested story US-001 (1/100)
INFO - Successfully ingested story US-002 (2/100)
...
INFO - ✅ Successfully ingested 100 stories!
```

⏱️ This takes 5-10 minutes. Be patient!

### Terminal 3: Start Frontend

```bash
cd frontend
npm start
```

Your browser should automatically open to http://localhost:3000

✅ Application is ready!

## 🎉 Using the Application

1. **Open Browser**
   - Go to http://localhost:3000
   - You should see the RAG User Stories interface

2. **Check Health**
   - Look for "Status: healthy | Stories in DB: 100"
   - If stories count is 0, wait for ingestion to complete

3. **Enter a User Story**
   - Fill in the form:
     - Title: "User Authentication"
     - Description: "As a user, I want to log in securely"
     - Epic: "Security"
     - Priority: "High"
     - Add acceptance criteria

4. **Search**
   - Click "Find Similar Stories"
   - View ranked results with scores

5. **Analyze Results**
   - Each result shows:
     - Vector score (semantic similarity)
     - BM25 score (keyword matching)
     - Combined score (hybrid)
     - Final rank

## 🔍 Verify Everything Works

### Check Backend
```bash
curl http://localhost:8000/health
```

Should return:
```json
{
  "status": "healthy",
  "database": "connected",
  "collection": "stories",
  "total_stories": 100,
  "embedding_provider": "testleaf",
  "embedding_model": "text-embedding-3-small"
}
```

### Check Frontend
- Open http://localhost:3000
- Should load without errors
- Health status should show "healthy"

### Test Search
- Enter a sample user story
- Click "Find Similar Stories"
- Should see ranked results

## ❌ Common Issues & Solutions

### Issue: Backend won't start
```bash
# Check Python version
python3 --version  # Should be 3.9+

# Reinstall dependencies
cd backend
pip install --upgrade -r requirements.txt
```

### Issue: "Connection refused" to MongoDB
- Check MONGODB_URI in .env
- Verify password doesn't contain special characters (if so, URL encode it)
- Check Network Access in MongoDB Atlas

### Issue: No search results
- Verify MongoDB vector index is ACTIVE
- Check data was ingested (look at health endpoint)
- Ensure index name is correct: `user_stories_vector_index`

### Issue: Embedding API errors
- Verify TESTLEAF_USER_EMAIL and TESTLEAF_AUTH_TOKEN
- Check API quota/limits
- Try switching to Mistral AI

### Issue: Frontend won't start
```bash
# Clear and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

## 📊 Understanding Results

### Scores Explained

**Vector Score** (0-1)
- Semantic similarity
- Higher = more similar meaning
- Based on embedding cosine similarity

**BM25 Score** (unbounded)
- Keyword relevance
- Higher = better keyword match
- Based on term frequency

**Combined Score** (0-1)
- Hybrid: 60% vector + 40% BM25 (default)
- Used for final ranking
- Adjustable in .env

### Example Result

```
Rank #1: User Login
Vector Score: 0.9234
BM25 Score: 12.4567
Combined Score: 0.8456

This story ranked #1 because it has:
- Very high semantic similarity (0.92)
- Strong keyword match (12.45)
- Best combined score (0.84)
```

## 🎓 Next Steps

Now that everything is running:

1. **Try Different Queries**
   - Search for different types of user stories
   - Compare results across epics

2. **Adjust Weights**
   - Edit .env to change VECTOR_WEIGHT and BM25_WEIGHT
   - Restart backend to apply changes

3. **Add Your Own Stories**
   - Use POST /api/ingest endpoint
   - Or modify data/user_stories.json and re-ingest

4. **Explore API**
   - Visit http://localhost:8000/docs
   - Interactive API documentation

5. **Read Documentation**
   - README.md - Full documentation
   - ARCHITECTURE.md - How it works
   - MONGODB_SETUP.md - Database details

## 💡 Tips for Best Results

1. **Write clear descriptions** - More detail = better matches
2. **Use consistent terminology** - Helps both vector and keyword search
3. **Add multiple acceptance criteria** - Provides more context
4. **Choose appropriate epic** - Helps filter results

## 🆘 Need Help?

1. **Check the docs**:
   - README.md
   - QUICKREF.md
   - MONGODB_SETUP.md

2. **Check logs**:
   - Backend: Terminal where you ran `python main.py`
   - Frontend: Browser console (F12)

3. **Verify setup**:
   - MongoDB index is ACTIVE
   - Environment variables are correct
   - All dependencies installed

4. **Common solutions**:
   - Restart backend/frontend
   - Clear browser cache
   - Check API quotas

## ✅ Success Checklist

- [ ] MongoDB Atlas cluster created
- [ ] Vector search index is ACTIVE
- [ ] .env file configured with credentials
- [ ] Backend starts without errors
- [ ] 100 stories ingested successfully
- [ ] Frontend loads at http://localhost:3000
- [ ] Health check shows 100 stories
- [ ] Search returns ranked results

## 🎊 Congratulations!

You've successfully set up the RAG User Stories application!

**What you can do now**:
- Search for similar user stories
- Analyze the hybrid search results
- Add your own stories
- Customize the scoring weights
- Integrate into your workflow

**Happy RAG-ing!** 🚀

---

Questions? Check the documentation or troubleshooting guides!
