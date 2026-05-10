# Quick Start Guide - mental-boom.lol

Get up and running in 5 minutes.

## Step 1: Get API Keys

### Riot API Key (Required)
1. Go to [https://developer.riotgames.com/](https://developer.riotgames.com/)
2. Sign in with your Riot account
3. Click "REGENERATE API KEY"
4. Copy the key (expires in 24 hours for development)

### Anthropic API Key (Required)
1. Go to [https://console.anthropic.com/](https://console.anthropic.com/)
2. Sign up for an account
3. Go to "API Keys" section
4. Create a new key
5. Copy the key

### Upstash Redis (Required)
1. Go to [https://upstash.com/](https://upstash.com/)
2. Sign up (free tier)
3. Create a new Redis database
4. Copy the `UPSTASH_REDIS_REST_URL`

## Step 2: Set Up Environment

\`\`\`bash
# Clone and navigate
cd /Users/joshuasemana/Desktop/projects/mental-boom

# Backend setup
cd backend
cp .env.example .env

# Edit .env with your keys:
# RIOT_API_KEY=RGAPI-...
# ANTHROPIC_API_KEY=sk-ant-...
# REDIS_URL=redis://...

# Frontend setup
cd ../frontend
cp .env.local.example .env.local

# Edit .env.local:
# NEXT_PUBLIC_API_URL=http://localhost:8000
\`\`\`

## Step 3: Run with Docker (Easiest)

\`\`\`bash
# From project root
docker-compose up

# That's it! 
# Backend: http://localhost:8000
# Frontend: http://localhost:3000 (run separately)
\`\`\`

## Step 4: Or Run Manually

### Terminal 1 - Backend
\`\`\`bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload

# ✅ Backend running at http://localhost:8000
# ✅ API docs at http://localhost:8000/docs
\`\`\`

### Terminal 2 - Redis (if not using Upstash)
\`\`\`bash
# Option 1: Docker
docker run -d -p 6379:6379 redis:7-alpine

# Option 2: Homebrew (Mac)
brew install redis
redis-server
\`\`\`

### Terminal 3 - Frontend
\`\`\`bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# ✅ Frontend running at http://localhost:3000
\`\`\`

## Step 5: Test It Out

1. Open [http://localhost:3000](http://localhost:3000)
2. Enter a League summoner name (e.g., "Doublelift")
3. Select region (e.g., "NA")
4. Click "Find My Boom"
5. Wait ~5-10 seconds for AI analysis
6. Get roasted! 🔥

## Common Issues

### "No ranked games found"
- Make sure the summoner has played ranked games recently
- Check that the region is correct

### "RIOT_API_KEY expired"
- Development keys expire every 24 hours
- Regenerate at [developer.riotgames.com](https://developer.riotgames.com/)

### Backend 500 error
- Check `.env` file has all keys set
- Check Redis is running (`redis-cli ping` → should return `PONG`)
- Check backend logs for errors

### Frontend can't connect to backend
- Make sure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Check CORS settings in `backend/app/main.py`

## Next Steps

- [ ] Deploy backend to GCP Cloud Run (see README.md)
- [ ] Deploy frontend to Vercel (see README.md)
- [ ] Set up GitHub Actions (see README.md)
- [ ] Get a production Riot API key (lasts longer)
- [ ] Add more features (see SPEC.md)

## Useful Commands

\`\`\`bash
# Backend
pip freeze > requirements.txt        # Update dependencies
uvicorn app.main:app --reload        # Run with hot reload
pytest tests/                        # Run tests

# Frontend
npm run dev                          # Development
npm run build                        # Production build
npm run type-check                   # TypeScript check
npm run lint                         # ESLint

# Docker
docker-compose up                    # Start all services
docker-compose down                  # Stop all services
docker-compose logs -f backend       # View backend logs
\`\`\`

---

Questions? Check README.md or SPEC.md for more details!
