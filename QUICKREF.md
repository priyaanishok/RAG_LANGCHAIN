# Quick Reference Cheat Sheet

## 🚀 Quick Start Commands

### Initial Setup
```bash
# 1. Copy environment file
cp .env.example .env

# 2. Edit .env with your credentials
nano .env

# 3. Run automated setup
./setup.sh
```

### Start Backend
```bash
cd backend
source venv/bin/activate  # On macOS/Linux
python main.py
```

### Ingest Data
```bash
cd backend
source venv/bin/activate
python ingest_data.py
```

### Start Frontend
```bash
cd frontend
npm start
```

## 🔑 Environment Variables Reference

### Required
```env
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/
TESTLEAF_USER_EMAIL=your-email@example.com
TESTLEAF_AUTH_TOKEN=your-token
```

### Optional
```env
EMBEDDING_PROVIDER=testleaf  # or mistral
VECTOR_WEIGHT=0.6           # Semantic importance
BM25_WEIGHT=0.4             # Keyword importance
NUMBER_OF_RESULTS=10        # Results to return
```

## 📡 API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### Search Stories
```bash
curl -X POST http://localhost:8000/api/retrieve \
  -H "Content-Type: application/json" \
  -d '{
    "user_story": {
      "title": "User Login",
      "description": "Login functionality",
      "acceptance_criteria": ["AC1"],
      "epic/module": "Auth",
      "priority": "High"
    },
    "top_k": 5
  }'
```

### Ingest Stories
```bash
curl -X POST http://localhost:8000/api/ingest/file \
  -F "file=@data/user_stories.json"
```

## 🗄️ MongoDB Atlas

### Create Vector Index
```javascript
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

**Index Name**: `user_stories_vector_index`

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.9+

# Reinstall dependencies
pip install -r requirements.txt
```

### No search results
```bash
# Check MongoDB connection
python -c "from pymongo import MongoClient; MongoClient('YOUR_URI').admin.command('ping')"

# Check if data is ingested
curl http://localhost:8000/health
```

### Frontend errors
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

## 📂 Project Structure

```
RAG_LANGCHAIN/
├── backend/          # Python backend
│   ├── main.py      # API server
│   ├── retrieval.py # Search logic
│   └── ...
├── frontend/         # React frontend
│   └── src/
│       ├── App.js   # Main component
│       └── ...
├── data/
│   └── user_stories.json  # Sample data
└── .env             # Configuration
```

## 🔧 Common Tasks

### Add new user story
```python
story = {
    "id": "US-101",
    "title": "New Feature",
    "description": "Description here",
    "acceptance_criteria": ["AC1", "AC2"],
    "epic/module": "Module Name",
    "priority": "Medium"
}
```

### Adjust search weights
Edit `.env`:
```env
VECTOR_WEIGHT=0.7  # More semantic
BM25_WEIGHT=0.3    # Less keyword
```

### Change embedding provider
Edit `.env`:
```env
EMBEDDING_PROVIDER=mistral
MISTRAL_API_KEY=your-key
```

## 🎯 URLs

- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health

## 📊 Performance Tips

1. **Faster ingestion**: Use batch embedding APIs (if available)
2. **Faster retrieval**: Increase MongoDB cache
3. **Better results**: Adjust VECTOR_WEIGHT and BM25_WEIGHT
4. **More results**: Increase NUMBER_OF_RESULTS

## 🔒 Security Checklist

- [ ] `.env` not committed to git
- [ ] Strong MongoDB password
- [ ] Network access restricted
- [ ] API keys kept secret
- [ ] HTTPS in production

## 📖 Documentation Files

- `README.md` - Main documentation
- `MONGODB_SETUP.md` - Database setup
- `ARCHITECTURE.md` - Technical details
- `PROJECT_SUMMARY.md` - Project overview
- `QUICKREF.md` - This file

## 💡 Tips

1. **Always activate venv** before running Python commands
2. **Check health endpoint** to verify setup
3. **Wait for vector index** to be ACTIVE before ingesting
4. **Ingestion takes time** (~5-10 min for 100 stories)
5. **Check logs** for detailed error information

## 🆘 Getting Help

1. Check the troubleshooting section in README.md
2. Review MONGODB_SETUP.md for database issues
3. Check API docs at http://localhost:8000/docs
4. Look at browser console for frontend errors
5. Check backend logs for server errors

## ✅ Success Indicators

- ✅ Health check returns 200 OK
- ✅ `total_stories` > 0 in health response
- ✅ Vector index shows "ACTIVE" in MongoDB
- ✅ Frontend loads without errors
- ✅ Search returns ranked results

---

**Keep this file handy for quick reference!**
