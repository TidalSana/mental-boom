# mental-boom.lol

> AI-powered League of Legends tilt analyzer. Find out when you mental boomed.

[![Deploy Backend](https://github.com/yourusername/mental-boom/actions/workflows/deploy-backend.yml/badge.svg)](https://github.com/yourusername/mental-boom/actions/workflows/deploy-backend.yml)
[![Deploy Frontend](https://github.com/yourusername/mental-boom/actions/workflows/deploy-frontend.yml/badge.svg)](https://github.com/yourusername/mental-boom/actions/workflows/deploy-frontend.yml)

## 🎮 What is mental-boom?

mental-boom analyzes your recent League of Legends ranked games and uses AI to detect when you tilted (mental boomed). Get roasted by AI, see your boom score, and get actionable advice to stop inting.

**Features:**
- 🔥 **AI Roasting** - Claude-powered sarcastic analysis of your performance
- 📊 **Boom Score (0-10)** - Quantified mental boom rating
- 📈 **Performance Metrics** - Gold diff @15, death density, KDA trends
- 💡 **Actionable Advice** - Tips to improve and stop tilting
- 🎯 **Boom Moment Detection** - Find the exact game where you mental boomed

## 🏗️ Tech Stack

**Backend:**
- Python 3.11 + FastAPI
- Anthropic Claude API (Haiku) for AI analysis
- Riot Games API (riotwatcher)
- Redis for caching (Upstash)
- GCP Cloud Run (deployment)

**Frontend:**
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS + shadcn/ui
- Vercel (deployment)

**DevOps:**
- Docker + docker-compose
- GitHub Actions (CI/CD)
- GCP Cloud Run
- Redis (Upstash)

## 📂 Project Structure

```
mental-boom/
├── backend/                        # Python FastAPI backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI application entry point
│   │   ├── services/              # Business logic layer
│   │   │   ├── __init__.py
│   │   │   ├── riot_service.py    # Riot API client with Redis caching
│   │   │   ├── tilt_service.py    # Tilt metrics calculation
│   │   │   └── llm_service.py     # Claude AI integration
│   │   ├── models/                # Data models
│   │   │   ├── __init__.py
│   │   │   └── schemas.py         # Pydantic models for validation
│   │   └── routes/                # API endpoints
│   │       ├── __init__.py
│   │       └── analyze.py         # POST /api/analyze
│   ├── Dockerfile                 # Production container image
│   ├── .dockerignore
│   ├── .gcloudignore
│   ├── deploy-gcp.sh             # GCP Cloud Run deployment script
│   ├── requirements.txt          # Python dependencies
│   └── .env.example              # Environment variables template
│
├── frontend/                      # Next.js 14 frontend
│   ├── src/
│   │   ├── app/                  # Next.js App Router
│   │   │   ├── layout.tsx        # Root layout
│   │   │   ├── page.tsx          # Home page (analysis interface)
│   │   │   └── globals.css       # Global styles (Tailwind)
│   │   ├── components/           # React components (future)
│   │   └── lib/                  # Utilities
│   │       └── utils.ts          # Helper functions
│   ├── public/                   # Static assets
│   ├── package.json              # Node dependencies
│   ├── tsconfig.json             # TypeScript configuration
│   ├── tailwind.config.ts        # Tailwind CSS configuration
│   ├── postcss.config.js         # PostCSS configuration
│   ├── next.config.js            # Next.js configuration
│   ├── .gitignore
│   └── .env.local.example        # Environment variables template
│
├── .github/
│   └── workflows/                # GitHub Actions CI/CD
│       ├── deploy-backend.yml    # Auto-deploy backend to GCP
│       ├── deploy-frontend.yml   # Auto-deploy frontend to Vercel
│       └── test.yml              # Automated testing pipeline
│
├── docker-compose.yml            # Local development environment
├── .gitignore                    # Git ignore rules
├── README.md                     # This file
├── SPEC.md                       # Technical specification
└── QUICKSTART.md                 # 5-minute setup guide
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)
- Riot API Key ([get one here](https://developer.riotgames.com/))
- Anthropic API Key ([get one here](https://console.anthropic.com/))
- Redis instance (local or [Upstash](https://upstash.com/))

### Local Development

#### 1. Clone the repository

\`\`\`bash
git clone https://github.com/yourusername/mental-boom.git
cd mental-boom
\`\`\`

#### 2. Set up Backend

\`\`\`bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
\`\`\`

\`\`\`bash
# Run backend
uvicorn app.main:app --reload

# Backend will be available at http://localhost:8000
\`\`\`

#### 3. Set up Frontend

\`\`\`bash
cd frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.local.example .env.local
# Edit .env.local with backend URL
\`\`\`

\`\`\`bash
# Run frontend
npm run dev

# Frontend will be available at http://localhost:3000
\`\`\`

#### 4. Using Docker Compose (Recommended)

\`\`\`bash
# From project root
docker-compose up

# Backend: http://localhost:8000
# Redis: localhost:6379
\`\`\`

## 📦 Deployment

### Backend (GCP Cloud Run)

1. **Install gcloud CLI**
   \`\`\`bash
   brew install google-cloud-sdk
   gcloud init
   gcloud auth login
   \`\`\`

2. **Create GCP Project**
   \`\`\`bash
   gcloud projects create mental-boom --name="Mental Boom"
   gcloud config set project mental-boom
   \`\`\`

3. **Enable APIs**
   \`\`\`bash
   gcloud services enable run.googleapis.com
   gcloud services enable containerregistry.googleapis.com
   \`\`\`

4. **Deploy**
   \`\`\`bash
   cd backend
   ./deploy-gcp.sh
   \`\`\`

   Or manually:
   \`\`\`bash
   gcloud run deploy mental-boom-backend \\
     --source . \\
     --region us-central1 \\
     --allow-unauthenticated \\
     --set-env-vars RIOT_API_KEY=xxx,ANTHROPIC_API_KEY=xxx,REDIS_URL=xxx
   \`\`\`

### Frontend (Vercel)

1. **Install Vercel CLI**
   \`\`\`bash
   npm install -g vercel
   \`\`\`

2. **Deploy**
   \`\`\`bash
   cd frontend
   vercel --prod
   \`\`\`

3. **Set Environment Variables in Vercel Dashboard**
   - `NEXT_PUBLIC_API_URL` = Your GCP Cloud Run URL

### CI/CD (GitHub Actions)

1. **Set GitHub Secrets:**
   - `GCP_SA_KEY` - GCP service account JSON key
   - `RIOT_API_KEY` - Riot API key
   - `ANTHROPIC_API_KEY` - Claude API key
   - `REDIS_URL` - Upstash Redis URL
   - `VERCEL_TOKEN` - Vercel deploy token
   - `NEXT_PUBLIC_API_URL` - Backend URL

2. **Push to main branch** - Automatic deployment triggers

## 🧪 Testing

\`\`\`bash
# Backend
cd backend
pytest tests/

# Frontend
cd frontend
npm run type-check
npm run lint
npm run build
\`\`\`

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Example API Call

\`\`\`bash
curl -X POST "http://localhost:8000/api/analyze" \\
  -H "Content-Type: application/json" \\
  -d '{
    "summoner_name": "Doublelift",
    "region": "na1",
    "game_count": 5
  }'
\`\`\`

## 🗂️ Project Structure

\`\`\`
mental-boom/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── services/
│   │   │   ├── riot_service.py  # Riot API client
│   │   │   ├── tilt_service.py  # Metrics calculation
│   │   │   └── llm_service.py   # Claude AI analysis
│   │   ├── models/
│   │   │   └── schemas.py       # Pydantic models
│   │   └── routes/
│   │       └── analyze.py       # API routes
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js App Router
│   │   ├── components/          # React components
│   │   └── lib/                 # Utilities
│   ├── package.json
│   └── .env.local.example
├── .github/
│   └── workflows/               # GitHub Actions
├── docker-compose.yml
├── README.md
└── SPEC.md
\`\`\`

## 💰 Cost Estimate (Monthly)

\`\`\`
GCP Cloud Run:        Free tier (up to 2M requests)
Redis (Upstash):      Free tier (10k requests/day)
Claude API:           ~$1 (1000 analyses @ $0.001 each)
Vercel:               Free tier
--------------------------------
Total:                ~$1-5/month
\`\`\`

## 📝 Environment Variables

### Backend (.env)

\`\`\`env
RIOT_API_KEY=your_riot_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
REDIS_URL=redis://localhost:6379
NODE_ENV=development
\`\`\`

### Frontend (.env.local)

\`\`\`env
NEXT_PUBLIC_API_URL=http://localhost:8000
\`\`\`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (\`git checkout -b feature/amazing-feature\`)
3. Commit your changes (\`git commit -m 'Add amazing feature'\`)
4. Push to the branch (\`git push origin feature/amazing-feature\`)
5. Open a Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🔗 Links

- **Live Site:** [mental-boom.lol](https://mental-boom.lol)
- **API Docs:** [api.mental-boom.lol/docs](https://api.mental-boom.lol/docs)
- **Riot Developer Portal:** [developer.riotgames.com](https://developer.riotgames.com/)
- **Anthropic Claude:** [anthropic.com](https://www.anthropic.com/)

## 🙏 Acknowledgments

- Riot Games for the API
- Anthropic for Claude AI
- League community for the mental boom memes

---

Built with ❤️ (and a lot of mental booms) by [Joshua Semana](https://github.com/TidalSana)
