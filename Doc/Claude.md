# Chess Coach AI - Project Specification for Claude Code

## Project Overview
Build an MVP of a personal chess improvement dashboard that automatically analyzes games from Lichess, identifies recurring mistakes using Stockfish, and provides personalized training recommendations using AI.

**IMPORTANT**: The entire application MUST be deployed using Docker containers for consistency, isolation, and easy deployment.

## Docker-First Project Structure

```
chess-coach-mvp/
├── docker-compose.yml          # Main orchestration
├── docker-compose.dev.yml      # Development overrides
├── docker-compose.prod.yml     # Production optimizations
├── .env.example               # Template for environment variables
├── .dockerignore              # Exclude unnecessary files
│
├── backend/
│   ├── Dockerfile             # Python + Stockfish container
│   ├── requirements.txt       # Python dependencies
│   ├── src/
│   │   ├── main.py           # FastAPI application
│   │   ├── services/         # Business logic
│   │   ├── models/           # Data models
│   │   └── database/         # SQLite connection
│   └── tests/
│
├── frontend/
│   ├── Dockerfile            # Multi-stage: Node build + Nginx serve
│   ├── nginx.conf           # Nginx configuration for SPA
│   ├── package.json         # Node dependencies
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── services/        # API calls
│   │   └── App.jsx         # Main component
│   └── .env.production     # Frontend environment
│
├── nginx/
│   ├── Dockerfile          # Main reverse proxy
│   └── nginx.conf         # Proxy configuration
│
└── data/                  # Docker volume mount point
    ├── database/          # SQLite files
    └── cache/            # Analysis cache
```

## Core Concept
- Users play chess on Lichess (external platform)
- Dashboard imports their games via Lichess API
- Stockfish analyzes games for technical errors
- AI (via OpenRouter) interprets errors and generates insights
- System tracks patterns over time and creates personalized exercises

## Technical Stack

### Backend
- **Framework**: FastAPI (Python)
- **Chess Engine**: Stockfish (local installation, open source)
- **AI Service**: OpenRouter API (access to Mistral, GPT-4, Claude)
- **Database**: SQLite for MVP (embedded, no setup)
- **Authentication**: None for MVP (single user)

### Frontend
- **Framework**: React with Vite
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Chess Board**: chess.js + react-chessboard
- **HTTP Client**: Fetch API

### Infrastructure
- **Hosting**: Single VPS (2 vCores, 2GB RAM, 80GB NVMe)
- **Containerization**: Docker & Docker Compose (REQUIRED)
- **Web Server**: Nginx (reverse proxy + static files) in container
- **Backend**: FastAPI in Python container
- **Process Manager**: Docker containers managed by Docker Compose
- **Domain**: User to provide

## MVP Features (Priority Order)

### 1. Game Import
- Connect to Lichess API with user token
- Fetch last 10-20 games
- Store games locally in SQLite
- Parse PGN format

### 2. Game Analysis
- Feed games to Stockfish engine
- Detect blunders (>300 cp loss)
- Detect mistakes (>100 cp loss)  
- Detect inaccuracies (>50 cp loss)
- Identify critical positions

### 3. AI Interpretation
- Send top 3-5 errors to OpenRouter
- Use Mistral-7B for cost efficiency ($0.0001/1K tokens)
- Generate human-readable explanations
- Identify recurring patterns

### 4. Dashboard Display
- Show user stats (rating, games played)
- List imported games
- Display analysis for selected game
- Show AI insights and recommendations
- Simple progress chart

### 5. Exercise Generation
- Create 3-5 exercises based on detected weaknesses
- Use positions from actual errors
- Include explanation of concept
- Track completion (optional for MVP)

## API Endpoints

### Backend Endpoints
```
POST /api/import-games
  Body: {username: string, count: number}
  Returns: {games: [...]}

POST /api/analyze
  Body: {game_id: string, pgn: string}  
  Returns: {errors: [...], insights: {...}, exercises: [...]}

GET /api/stats/{username}
  Returns: {ratings: {...}, games_played: number}

GET /api/health
  Returns: {stockfish: status, openrouter: status, lichess: status}
```

## Database Schema (SQLite)

### Tables Needed
```
games
  - id (primary key)
  - lichess_id (string, unique)
  - pgn (text)
  - white_player (string)
  - black_player (string)
  - result (string)
  - date_played (datetime)
  - imported_at (datetime)

analyses
  - id (primary key)
  - game_id (foreign key)
  - errors_json (text) 
  - insights_json (text)
  - created_at (datetime)

exercises (optional for MVP)
  - id (primary key)
  - analysis_id (foreign key)
  - position_fen (string)
  - solution (string)
  - explanation (text)
  - completed (boolean)
```

## External Services Configuration

### Lichess API
- Endpoint: https://lichess.org/api
- Auth: Bearer token (user must generate)
- Rate limit: 8000 requests/hour
- Docs: https://lichess.org/api

### Stockfish Engine
- Install via: `apt install stockfish`
- Communication: UCI protocol
- Python library: python-chess
- Config for low RAM:
  - Hash: 128 MB
  - Threads: 1
  - Depth: 15-18

### OpenRouter API
- Endpoint: https://openrouter.ai/api/v1
- Auth: Bearer token (sk-or-...)
- Models to use:
  - Primary: mistralai/mistral-7b-instruct ($0.0001/1K tokens)
  - Fallback: meta-llama/llama-3.1-8b-instruct
- Budget: ~$5/month for 500 analyses

## VPS Optimization (2GB RAM)

### Memory Management
- Run Stockfish on-demand only (not as service)
- Kill Stockfish after each analysis
- Use single worker for FastAPI
- Enable 4GB swap file
- Nginx for static files (not Node.js)

### Performance Limits
- 1 analysis at a time (queue system)
- Max 10 concurrent users
- ~100 analyses per day
- Cache analyses to avoid re-computing

## Docker Architecture (REQUIRED)

### Container Structure
```
chess-coach/
├── docker-compose.yml         # Orchestration principale
├── .env                      # Variables d'environnement
├── backend/
│   ├── Dockerfile           # Image Python + Stockfish
│   ├── requirements.txt
│   └── src/
├── frontend/
│   ├── Dockerfile          # Build React + serve avec Nginx
│   ├── nginx.conf         # Config Nginx pour frontend
│   └── src/
└── stockfish/
    └── Dockerfile          # Image Stockfish optimisée (optionnel)
```

### Docker Compose Services
```yaml
services:
  backend:
    - FastAPI + Stockfish dans même container
    - Port: 8000 (interne)
    - Restart: always
    - Volumes: ./data pour SQLite
    - Memory limit: 800MB

  frontend:
    - Nginx serving React build
    - Port: 3000 (interne)  
    - Depends on: backend
    - Memory limit: 200MB

  nginx:
    - Reverse proxy principal
    - Port: 80 (exposed)
    - Routes: / → frontend, /api → backend
    - Memory limit: 100MB
```

### Docker Optimization for Low RAM
- Multi-stage builds (reduce image size)
- Alpine Linux base images when possible
- Share Stockfish binary via volume
- Use .dockerignore aggressively
- Set memory limits per container
- Enable swap on host VPS

### Container Images
```
backend:
  FROM python:3.11-slim
  - Install Stockfish from package
  - Copy requirements → pip install
  - Copy source code
  - CMD: uvicorn with 1 worker

frontend:  
  FROM node:18-alpine AS builder
  - npm install & build
  FROM nginx:alpine
  - Copy build from builder
  - Custom nginx.conf

nginx-proxy:
  FROM nginx:alpine
  - Custom proxy configuration
  - Upstream to other containers
```

### Development vs Production
```bash
# Development (with hot reload)
docker-compose -f docker-compose.dev.yml up

# Production (optimized)
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose logs -f backend

# Restart single service
docker-compose restart backend

# Update deployment
git pull && docker-compose build && docker-compose up -d
```

### Deployment Steps
1. Setup Ubuntu VPS with Docker
2. Install Docker & Docker Compose
3. Clone repository
4. Configure .env file with tokens
5. Run `docker-compose build`
6. Run `docker-compose up -d`
7. Check logs with `docker-compose logs -f`
8. Access application on port 80

## Environment Variables
```
LICHESS_TOKEN=lip_xxxxx
OPENROUTER_KEY=sk-or-xxxxx  
STOCKFISH_PATH=/usr/games/stockfish
DATABASE_URL=sqlite:///./chess_coach.db
AI_MODEL=mistralai/mistral-7b-instruct
ANALYSIS_DEPTH=15
```

## User Flow

1. User enters Lichess username
2. Clicks "Import Games"
3. System fetches games from Lichess
4. User selects a game to analyze
5. System runs Stockfish analysis
6. System sends errors to AI for interpretation
7. Dashboard displays:
   - List of errors with explanations
   - Key insights about patterns
   - 3-5 personalized exercises
8. User reviews analysis and practices exercises

## Error Handling

- Lichess API down → Show cached games
- Stockfish timeout → Limit depth, show partial
- OpenRouter API fail → Show technical analysis only
- No games found → Clear error message
- Rate limited → Queue system with status

## Success Metrics for MVP

- ✅ Can import last 10 games from Lichess
- ✅ Detects blunders and mistakes accurately  
- ✅ Generates 1+ insight per game
- ✅ Analysis completes in <30 seconds
- ✅ Dashboard loads in <3 seconds
- ✅ Handles 10 users without crashing

## NOT in MVP Scope

- ❌ User authentication/accounts
- ❌ Real-time analysis during games
- ❌ Complex puzzle generation
- ❌ Social features
- ❌ Mobile app
- ❌ Payment system
- ❌ Email notifications
- ❌ Advanced visualizations
- ❌ Multi-language support
- ❌ Chess.com integration

## Development Phases

### Phase 1: Core Setup (Days 1-2)
- Setup VPS with all dependencies
- Create project structure
- Setup Lichess API connection
- Basic Stockfish integration

### Phase 2: Analysis Pipeline (Days 3-5)
- Import games endpoint
- Stockfish analysis service
- Error detection logic
- Database storage

### Phase 3: AI Integration (Days 6-7)
- OpenRouter setup
- Prompt engineering
- Insight generation
- Exercise creation

### Phase 4: Frontend (Days 8-10)
- React dashboard setup
- Game list component
- Analysis display
- Basic charts

### Phase 5: Integration (Days 11-12)
- Connect frontend to backend
- Error handling
- Loading states
- Basic styling

### Phase 6: Deployment (Days 13-14)
- VPS configuration
- Production build
- Testing
- Bug fixes

## Code Quality Guidelines

- Keep it simple - this is an MVP
- Prioritize working over perfect
- Comment complex logic
- Handle errors gracefully
- Log important events
- Use type hints in Python
- Keep functions small and focused
- Avoid premature optimization

## Testing Strategy

### Manual Testing Checklist
- [ ] Can import games from valid username
- [ ] Handles invalid username gracefully  
- [ ] Stockfish analyzes without crashing
- [ ] AI returns readable insights
- [ ] Dashboard displays all data correctly
- [ ] Works on mobile browser
- [ ] Handles slow connections
- [ ] Errors show user-friendly messages

## Future Enhancements (Post-MVP)

1. **User System**: Authentication, multiple users
2. **Advanced Analysis**: Opening preparation, endgame patterns
3. **Progress Tracking**: Long-term improvement metrics
4. **Puzzle Mode**: Interactive training positions
5. **Coach Chat**: Conversational AI assistant
6. **Chess.com Support**: Import from multiple platforms
7. **Sharing**: Export analyses, share progress
8. **Notifications**: Weekly progress reports
9. **Premium Features**: Deeper analysis, more AI insights
10. **Mobile App**: Native iOS/Android apps

## Quick Start Commands

```bash
# Initial setup on VPS
sudo apt update
sudo apt install docker.io docker-compose git
sudo usermod -aG docker $USER

# Clone and setup
git clone <repository>
cd chess-coach-mvp
cp .env.example .env
# Edit .env with your tokens

# Development
docker-compose -f docker-compose.dev.yml up

# Production deployment
docker-compose build
docker-compose up -d

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Restart services
docker-compose restart

# Stop everything
docker-compose down

# Clean rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Enter container for debugging
docker exec -it chess-coach-backend bash

# Test Stockfish in container
docker exec chess-coach-backend stockfish

# Database backup
docker exec chess-coach-backend sqlite3 /data/chess_coach.db ".backup /data/backup.db"
```

## Support Resources

- Lichess API Docs: https://lichess.org/api
- Stockfish UCI Docs: https://github.com/official-stockfish/Stockfish
- OpenRouter Docs: https://openrouter.ai/docs
- Python-chess: https://python-chess.readthedocs.io
- FastAPI: https://fastapi.tiangolo.com

## Important Notes

1. **Docker Deployment**: ALL services MUST run in Docker containers for consistency and isolation
2. **Stockfish Licensing**: Stockfish is GPL-3.0. Our usage is compliant as a service.
3. **Rate Limits**: Respect Lichess rate limits (max 8000/hour)
4. **Cost Control**: Monitor OpenRouter usage to stay within budget
5. **Privacy**: Don't log user games permanently without consent
6. **Fair Use**: This is for personal improvement, not cheating
7. **Container Memory**: Set explicit memory limits to prevent OOM on 2GB VPS
8. **Volume Persistence**: Database and analysis cache must use Docker volumes

## Contact for Questions

This specification should contain everything needed to build the MVP. Focus on getting a working version first, then iterate based on user feedback. The goal is a functional tool that provides real value, not a perfect application.

Remember: Simple, functional, and useful > Complex and perfect