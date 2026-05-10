# CLAUDE.md

Project-specific instructions for Claude Code when working with mental-boom.lol.

## Project Overview

**mental-boom.lol** is an AI-powered League of Legends tilt analyzer. It analyzes a player's recent ranked games and uses Claude AI to detect when they "mental boomed" (tilted), providing a humorous roast, detailed analysis, and actionable advice.

**Architecture:** Separate backend (Python/FastAPI) and frontend (Next.js 14) with GCP Cloud Run deployment.

## Tech Stack

### Backend
- **Language:** Python 3.11
- **Framework:** FastAPI (async)
- **API Clients:** riotwatcher (Riot API), anthropic (Claude)
- **Caching:** Redis (Upstash)
- **Validation:** Pydantic v2
- **Deployment:** GCP Cloud Run (Docker)

### Frontend
- **Framework:** Next.js 14 (App Router)
- **Language:** TypeScript (strict mode)
- **Styling:** Tailwind CSS + shadcn/ui
- **Deployment:** Vercel

### DevOps
- **Containerization:** Docker + docker-compose
- **CI/CD:** GitHub Actions
- **Cloud:** GCP (Cloud Run, Container Registry)

## Development Commands

### Backend (Python)

```bash
# From backend/ directory

# Set up virtual environment (first time)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run development server (hot reload)
uvicorn app.main:app --reload --port 8000

# Run with Docker
docker-compose up backend redis

# API docs (when server running)
http://localhost:8000/docs       # Swagger UI
http://localhost:8000/redoc      # ReDoc

# Testing (when implemented)
pytest tests/
black --check .
flake8 . --max-line-length=120
```

### Frontend (Next.js)

```bash
# From frontend/ directory

# Install dependencies
npm install

# Run development server (hot reload)
npm run dev

# Build for production
npm run build

# Type checking
npm run type-check

# Linting
npm run lint
npm run lint:fix
```

### Docker Compose (Full Stack)

```bash
# From project root

# Start backend + Redis
docker-compose up

# Stop services
docker-compose down

# View logs
docker-compose logs -f backend
```

## Environment Setup

### Backend (.env)
```env
RIOT_API_KEY=RGAPI-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxx
REDIS_URL=redis://localhost:6379  # or Upstash URL
NODE_ENV=development
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Code Conventions

### Python (Backend)

**Style:**
- Follow PEP 8
- Use Black for formatting (line length: 120)
- Type hints for function signatures
- Async/await for I/O operations

**Naming:**
- Services: `{domain}_service.py` (e.g., `riot_service.py`)
- Classes: PascalCase (e.g., `RiotService`)
- Functions: snake_case (e.g., `get_summoner_by_name`)
- Constants: UPPER_SNAKE_CASE (e.g., `MAX_RETRIES`)

**Structure:**
- Services in `app/services/` (business logic)
- Models in `app/models/` (Pydantic schemas)
- Routes in `app/routes/` (API endpoints)
- One service class per file

**Error Handling:**
- Use `tenacity` for retry logic (Riot API calls)
- Raise `HTTPException` with appropriate status codes
- Log errors for debugging (production: use structured logging)

**Example:**
```python
from fastapi import HTTPException
from tenacity import retry, stop_after_attempt, wait_exponential

class RiotService:
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def get_summoner(self, name: str):
        try:
            # API call
            pass
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
```

### TypeScript (Frontend)

**Style:**
- Use TypeScript strict mode
- Prefer `const` over `let`
- Functional components (no class components)
- Named exports for components

**Naming:**
- Components: PascalCase (e.g., `AnalysisCard.tsx`)
- Utilities: camelCase (e.g., `formatKDA.ts`)
- Types/Interfaces: PascalCase with descriptive names

**Structure:**
- Pages in `src/app/` (App Router)
- Components in `src/components/` (organized by feature)
- Utils in `src/lib/`
- Types in respective files or `types.ts`

**Example:**
```typescript
interface AnalysisResult {
  boomScore: number;
  roast: string;
  advice: string[];
}

export function AnalysisCard({ result }: { result: AnalysisResult }) {
  // Component logic
}
```

## API Structure

### Main Endpoint: POST /api/analyze

**Request:**
```json
{
  "summoner_name": "Doublelift",
  "region": "na1",
  "game_count": 5
}
```

**Response:**
```json
{
  "summoner_name": "Doublelift",
  "region": "na1",
  "games": [...],
  "analysis": {
    "roast": "...",
    "analysis": "...",
    "advice": [...],
    "boom_score": 7.5,
    "boom_moment": "Game 3..."
  },
  "aggregate_stats": {...}
}
```

## Service Architecture

### RiotService (riot_service.py)
- **Purpose:** Interface with Riot API
- **Caching:** Redis (TTL: 1h summoner, 10min matches, 24h match details)
- **Rate Limiting:** Handled by retry logic + Redis caching

### TiltService (tilt_service.py)
- **Purpose:** Calculate performance metrics
- **Key Metrics:**
  - Gold difference @ 15min
  - Deaths before 15min
  - KDA trends
  - Performance degradation %

### LLMService (llm_service.py)
- **Purpose:** Generate AI analysis with Claude
- **Model:** Claude Haiku 4 (fast + cheap)
- **Output:** Structured JSON (Pydantic validated)
- **Prompt:** Includes game history + boom scoring guide

## Deployment

### Backend (GCP Cloud Run)

```bash
# From backend/ directory
./deploy-gcp.sh

# Or manually:
gcloud run deploy mental-boom-backend \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars RIOT_API_KEY=xxx,ANTHROPIC_API_KEY=xxx,REDIS_URL=xxx
```

### Frontend (Vercel)

```bash
# From frontend/ directory
vercel --prod

# Set environment variables in Vercel dashboard
```

## Common Tasks

### Add a new API endpoint

1. Create route in `backend/app/routes/`
2. Define Pydantic schemas in `backend/app/models/schemas.py`
3. Implement business logic in appropriate service
4. Include router in `app/main.py`
5. Test with Swagger UI at `/docs`

### Add a new frontend component

1. Create component in `frontend/src/components/`
2. Import and use in `app/page.tsx` or other pages
3. Style with Tailwind classes
4. Type-check with `npm run type-check`

### Update dependencies

**Backend:**
```bash
pip install <package>
pip freeze > requirements.txt
```

**Frontend:**
```bash
npm install <package>
# package.json auto-updates
```

## Testing

### Backend (Future)
- Unit tests: `pytest tests/unit/`
- Integration tests: `pytest tests/integration/`
- Test Riot API with mock data
- Test LLM with cached responses

### Frontend (Future)
- Component tests: Vitest
- E2E tests: Playwright
- Type checking: `npm run type-check`

## Important Notes

### Claude AI Behavior
- **DO NOT run dev servers automatically** - Always ask before running `npm run dev` or `uvicorn`
- **Cost awareness:** Each LLM call costs ~$0.0005 (track usage)
- **Use Claude Haiku** for cost efficiency (not Opus/Sonnet)

### Riot API
- **Development keys expire every 24 hours** - Regenerate at developer.riotgames.com
- **Rate limits:** 20 req/sec, 100 req/2min (free tier)
- **Caching is critical** - Always cache to avoid hitting limits

### Redis
- **Local dev:** Use docker-compose (automatic)
- **Production:** Use Upstash (free tier: 10k/day)
- **Cache strategy:** Aggressive caching for immutable data (match details)

## Troubleshooting

### "No ranked games found"
- Verify summoner has recent ranked games
- Check region is correct (na1, euw1, etc.)

### "RIOT_API_KEY expired"
- Dev keys expire daily - regenerate at developer.riotgames.com

### Backend 500 error
- Check `.env` has all required keys
- Verify Redis is running (`redis-cli ping`)
- Check backend logs for specific error

### Frontend can't connect
- Verify backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Check CORS settings in `backend/app/main.py`

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/your-feature

# Commit changes (no Claude watermark)
git commit -m "feat: add new feature"

# Push and create PR
git push origin feature/your-feature
gh pr create --title "feat: add new feature"
```

**Commit conventions:**
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation
- `refactor:` - Code refactoring
- `test:` - Adding tests
- `chore:` - Maintenance

## Project Goals

**MVP (Week 1-2):**
- ✅ Basic tilt analysis working
- ✅ Deployed to production (GCP + Vercel)
- ✅ Domain pointed (mental-boom.lol)

**V2 (Future):**
- [ ] User accounts (save history)
- [ ] Compare with friends
- [ ] Champion-specific analysis
- [ ] Advanced charts (Recharts)
- [ ] Shareable result cards
- [ ] Timeline API integration (precise @15 data)

## Resources

- **Riot API Docs:** https://developer.riotgames.com/docs/lol
- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **Next.js Docs:** https://nextjs.org/docs
- **Claude API Docs:** https://docs.anthropic.com/
- **GCP Cloud Run Docs:** https://cloud.google.com/run/docs

---

**Last Updated:** 2026-05-10  
**Project Lead:** Joshua Semana (@TidalSana)
