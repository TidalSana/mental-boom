# Technical Specification: mental-boom.lol

## Architecture Overview

mental-boom.lol is a full-stack web application that analyzes League of Legends player performance to detect tilt (mental boom) using AI. The system follows a microservices architecture with separate backend (Python/FastAPI) and frontend (Next.js) services.

## System Architecture

\`\`\`
┌─────────────────────────────────────────────────────────┐
│                        User                             │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│           Frontend (Vercel)                             │
│           - Next.js 14 (App Router)                     │
│           - TypeScript                                  │
│           - Tailwind CSS + shadcn/ui                    │
└────────────────────┬────────────────────────────────────┘
                     │ HTTPS (JSON)
                     ▼
┌─────────────────────────────────────────────────────────┐
│           Backend (GCP Cloud Run)                       │
│           - FastAPI (Python 3.11)                       │
│           - Auto-scaling (0-10 instances)               │
│           - 512MB RAM, 1 vCPU per instance              │
└────────┬────────────┬────────────┬──────────────────────┘
         │            │            │
         ▼            ▼            ▼
    ┌────────┐  ┌─────────┐  ┌──────────┐
    │ Redis  │  │  Riot   │  │ Claude   │
    │(Upstash)│  │  API    │  │   API    │
    │ Cache  │  │         │  │ (Haiku)  │
    └────────┘  └─────────┘  └──────────┘
\`\`\`

## Data Flow / ETL Pipeline

### Request Flow (User → Analysis)

\`\`\`
1. User Input
   └─> Summoner Name + Region
       │
2. Frontend Validation
   └─> POST /api/analyze
       │
3. Backend Processing:
   │
   ├─> Step 1: Riot API - Get Summoner
   │   └─> Cache: Redis (1 hour TTL)
   │
   ├─> Step 2: Riot API - Get Match History
   │   └─> Filter: Ranked Solo/Duo only
   │   └─> Cache: Redis (10 min TTL)
   │
   ├─> Step 3: Riot API - Get Match Details (parallel)
   │   └─> Fetch 5-10 games concurrently
   │   └─> Cache: Redis (24 hour TTL)
   │
   ├─> Step 4: Tilt Service - Calculate Metrics
   │   └─> Extract per-game metrics:
   │       ├─> KDA (Kills/Deaths/Assists)
   │       ├─> Gold difference @ 15min
   │       ├─> Deaths before 15min
   │       ├─> Game duration
   │       └─> Win/Loss
   │   └─> Aggregate statistics:
   │       ├─> Average deaths per game
   │       ├─> Win rate
   │       ├─> Performance drop percentage
   │       └─> Worst game index
   │
   ├─> Step 5: LLM Service - AI Analysis
   │   └─> Send to Claude Haiku:
   │       ├─> Game history summary
   │       ├─> Aggregate statistics
   │       └─> Prompt with structured output schema
   │   └─> Receive JSON response:
   │       ├─> Roast (funny critique)
   │       ├─> Analysis (detailed breakdown)
   │       ├─> Advice (actionable tips)
   │       ├─> Boom Score (0-10)
   │       └─> Boom Moment (critical game)
   │
   └─> Step 6: Return Response
       └─> JSON with games + analysis
           │
4. Frontend Display
   └─> Render results with charts and cards
\`\`\`

## Component Details

### Backend Services

#### 1. **Riot Service** (`riot_service.py`)
- **Purpose:** Interface with Riot Games API
- **Key Methods:**
  - `get_summoner_by_name(summoner_name, region)` - Fetch summoner data
  - `get_match_history(puuid, count)` - Get recent ranked match IDs
  - `get_match(match_id)` - Get detailed match data
- **Caching Strategy:**
  - Summoner data: 1 hour (infrequently changes)
  - Match history: 10 minutes (balances freshness vs API calls)
  - Match details: 24 hours (immutable once complete)
- **Rate Limiting:** Handled by `tenacity` retry logic with exponential backoff
- **Error Handling:** 3 retry attempts with 1-10 second waits

#### 2. **Tilt Service** (`tilt_service.py`)
- **Purpose:** Calculate tilt metrics from match data
- **Key Methods:**
  - `calculate_game_metrics(match_data, puuid)` - Extract single game metrics
  - `calculate_aggregate_stats(games)` - Compute aggregate statistics
- **Metrics Calculated:**
  - **Per-game:**
    - Gold at 15min (from challenges data)
    - Gold difference vs opponent
    - Deaths before 15min (proportional estimate)
    - KDA ratio
  - **Aggregate:**
    - Average deaths per game
    - Win rate %
    - Performance degradation trend
    - Worst performing game

#### 3. **LLM Service** (`llm_service.py`)
- **Purpose:** Generate AI-powered tilt analysis
- **Model:** Claude Haiku 4 (fast + cost-effective)
- **Input:** Game history + aggregate stats
- **Output:** Structured JSON (Pydantic validated)
- **Prompt Engineering:**
  - Context: Recent game history
  - Task: Analyze tilt level with scoring guide
  - Format: Strict JSON schema enforcement
  - Tone: Sarcastic but helpful (League culture)
- **Cost:** ~$0.0005 per analysis (500 input + 300 output tokens)

### Frontend Components

#### 1. **Main Page** (`app/page.tsx`)
- **Purpose:** User interface for analysis
- **Components:**
  - Search form (summoner name + region selector)
  - Loading state
  - Results display:
    - Boom score card
    - Roast section
    - Analysis breakdown
    - Advice list
    - Game history cards

#### 2. **Styling**
- Dark mode theme (League aesthetic)
- Gradient accents (red/orange for "boom")
- Responsive design (mobile-first)
- Charts: Recharts for data visualization (future)

## Data Models

### Pydantic Schemas

\`\`\`python
class AnalyzeRequest(BaseModel):
    summoner_name: str
    region: str  # na1, euw1, kr, etc.
    game_count: int = 5  # 1-10 games

class GameMetrics(BaseModel):
    match_id: str
    champion: str
    kills: int
    deaths: int
    assists: int
    gold_at_15: int
    enemy_gold_at_15: int
    gold_diff_15: int
    deaths_before_15: int
    game_duration: int
    win: bool

class TiltAnalysis(BaseModel):
    roast: str
    analysis: str
    advice: List[str]
    boom_score: float  # 0-10
    boom_moment: Optional[str]

class AnalyzeResponse(BaseModel):
    summoner_name: str
    region: str
    games: List[GameMetrics]
    analysis: TiltAnalysis
    aggregate_stats: dict
\`\`\`

## Infrastructure

### GCP Cloud Run

**Configuration:**
- **Memory:** 512MB (sufficient for Python + FastAPI)
- **CPU:** 1 vCPU
- **Scaling:** 0-10 instances (auto-scale on demand)
- **Cold Start:** ~2-3 seconds (acceptable for analysis use case)
- **Request Timeout:** 60 seconds (default)

**Why Cloud Run:**
- ✅ Pay per use (no idle costs)
- ✅ Auto-scaling (handle traffic spikes)
- ✅ Built-in SSL/HTTPS
- ✅ Simple deployment (Docker-based)
- ✅ Free tier: 2M requests/month

### Redis (Upstash)

**Purpose:** API response caching to reduce Riot API calls

**Cache Strategy:**
\`\`\`
summoner:{region}:{name}     → 1 hour TTL
matches:{region}:{puuid}:{count} → 10 min TTL
match:{match_id}                → 24 hour TTL
\`\`\`

**Why Upstash:**
- ✅ Free tier: 10k requests/day
- ✅ Global edge network (low latency)
- ✅ No server management
- ✅ REST API fallback (if needed)

### Vercel (Frontend)

**Features:**
- Automatic deployment from Git
- Edge network (global CDN)
- Server-side rendering (SSR) support
- Environment variables management
- Free tier: Unlimited bandwidth

## API Endpoints

### POST /api/analyze

**Request:**
\`\`\`json
{
  "summoner_name": "Doublelift",
  "region": "na1",
  "game_count": 5
}
\`\`\`

**Response:**
\`\`\`json
{
  "summoner_name": "Doublelift",
  "region": "na1",
  "games": [
    {
      "match_id": "NA1_1234567890",
      "champion": "Lucian",
      "kills": 8,
      "deaths": 3,
      "assists": 5,
      "gold_at_15": 8200,
      "enemy_gold_at_15": 7500,
      "gold_diff_15": 700,
      "deaths_before_15": 1,
      "game_duration": 1800,
      "win": true
    }
  ],
  "analysis": {
    "roast": "You're not inting, you're just... creatively feeding.",
    "analysis": "Performance dropped 47% after Game 2...",
    "advice": [
      "Stop forcing fights when behind",
      "Ward more (died to ganks 18 times)",
      "Take a break after 2 losses"
    ],
    "boom_score": 7.5,
    "boom_moment": "Game 3 - when you went 2/11/3 on Yasuo"
  },
  "aggregate_stats": {
    "total_games": 5,
    "total_deaths": 37,
    "avg_deaths_per_game": 7.4,
    "win_rate": 40.0,
    "avg_gold_diff_15": -1200,
    "performance_drop_pct": 45.2
  }
}
\`\`\`

## Performance Considerations

### Latency Breakdown

\`\`\`
User Input → Backend:               ~50ms
Backend → Riot API (cached):        ~10ms
Backend → Riot API (uncached):      ~500ms
Backend → Claude API:                ~1000ms
Total (cached):                     ~1100ms
Total (uncached):                   ~1600ms
\`\`\`

### Optimization Strategies

1. **Parallel API Calls:** Fetch multiple matches concurrently
2. **Aggressive Caching:** Redis for all Riot API responses
3. **LLM Efficiency:** Use Claude Haiku (fastest model)
4. **Connection Pooling:** httpx async client
5. **Auto-scaling:** Cloud Run handles traffic spikes

## Security

### API Keys
- Stored as environment variables (never committed)
- GCP Secret Manager (production)
- GitHub Secrets (CI/CD)

### CORS
- Whitelist: production domain + Vercel previews
- No credentials exposure

### Rate Limiting
- Riot API: Handled by Redis caching (minimize calls)
- Backend: Cloud Run auto-scales (no artificial limits)

## Cost Optimization

### Monthly Cost Estimate (1000 analyses)

\`\`\`
Riot API:             Free (within rate limits)
Claude API:           $0.50 (1000 × $0.0005)
GCP Cloud Run:        Free (within 2M request tier)
Redis (Upstash):      Free (within 10k/day tier)
Vercel:               Free
──────────────────────
Total:                $0.50/month
\`\`\`

### Scaling Costs (10,000 analyses)

\`\`\`
Claude API:           $5.00
GCP Cloud Run:        ~$2.00 (exceeds free tier)
Redis (Upstash):      Free (still within limits)
Vercel:               Free
──────────────────────
Total:                ~$7/month
\`\`\`

## Deployment

### CI/CD Pipeline

\`\`\`
1. Push to main branch
   │
2. GitHub Actions:
   ├─> Backend Workflow
   │   ├─> Build Docker image
   │   ├─> Push to GCR
   │   └─> Deploy to Cloud Run
   │
   └─> Frontend Workflow
       ├─> Build Next.js
       └─> Deploy to Vercel
   │
3. Deployed!
\`\`\`

### Environment Variables

**GitHub Secrets (CI/CD):**
- `GCP_SA_KEY` - Service account JSON
- `RIOT_API_KEY`
- `ANTHROPIC_API_KEY`
- `REDIS_URL`
- `VERCEL_TOKEN`
- `NEXT_PUBLIC_API_URL`

**GCP Cloud Run (Runtime):**
- `RIOT_API_KEY`
- `ANTHROPIC_API_KEY`
- `REDIS_URL`
- `NODE_ENV=production`

## Future Enhancements

### V2 Features
- [ ] User accounts (save analysis history)
- [ ] Compare with friends
- [ ] Champion-specific analysis
- [ ] Timeline API integration (precise gold @15 data)
- [ ] Advanced charts (Recharts integration)
- [ ] Shareable result cards (social sharing)
- [ ] Email/Discord notifications for boom detection

### Technical Improvements
- [ ] Add pytest test suite
- [ ] Add Playwright E2E tests
- [ ] Set up Sentry error tracking
- [ ] Add Axiom logging
- [ ] Implement PostgreSQL for user data
- [ ] Add GraphQL API option
- [ ] WebSocket for real-time updates

---

**Document Version:** 1.0  
**Last Updated:** 2026-05-10  
**Author:** Joshua Semana
