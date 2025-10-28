# Chess Coach AI - MVP

Personal chess improvement dashboard that automatically analyzes games from Lichess, identifies recurring mistakes using Stockfish, and provides personalized training recommendations using AI.

## Project Status

**Phase 1: Docker Infrastructure Setup ✅ COMPLETED**

- ✅ Complete project structure
- ✅ Docker Compose configuration (base, dev, prod)
- ✅ Backend Dockerfile and basic FastAPI app
- ✅ Frontend Dockerfile and basic React app
- ✅ Nginx reverse proxy configuration
- ✅ Environment variable templates

**Next Phase**: Phase 2 - Backend Core Development (FastAPI + Stockfish + Database)

## Quick Start

### Prerequisites

- Docker & Docker Compose installed
- Git
- Lichess API token (get from https://lichess.org/account/oauth/token)
- OpenRouter API key (get from https://openrouter.ai/)

### Setup

1. **Clone the repository**
```bash
git clone git@github.com:JJayVibe/ChessProject.git
cd ChessProject
```

2. **Create environment file**
```bash
cp .env.example .env
# Edit .env with your actual API keys
nano .env
```

3. **Build and run (Production)**
```bash
docker-compose build
docker-compose up -d
```

4. **Build and run (Development with hot-reload)**
```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

5. **Access the application**
- Frontend: http://localhost
- Backend API: http://localhost/api/health
- Backend direct (dev only): http://localhost:8000

### Verify Installation

```bash
# Check all containers are running
docker-compose ps

# Check backend health
curl http://localhost/api/health

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f nginx
```

## Project Structure

```
ChessProject/
├── backend/                 # FastAPI backend
│   ├── Dockerfile
│   ├── requirements.txt
│   └── src/
│       ├── main.py         # FastAPI app
│       ├── services/       # Business logic
│       ├── models/         # Data models
│       └── database/       # SQLite connection
│
├── frontend/               # React frontend
│   ├── Dockerfile
│   ├── nginx.conf         # Nginx config for SPA
│   ├── package.json
│   └── src/
│       ├── App.jsx        # Main component
│       ├── components/    # React components
│       └── services/      # API calls
│
├── nginx/                 # Reverse proxy
│   ├── Dockerfile
│   └── nginx.conf        # Main proxy config
│
├── data/                  # Docker volume (persistent)
│   ├── database/         # SQLite files
│   └── cache/           # Analysis cache
│
├── Doc/                   # Documentation
│   ├── Claude.md         # Full specifications
│   └── DEVELOPMENT_PLAN.md  # 6-phase dev plan
│
├── docker-compose.yml     # Base configuration
├── docker-compose.dev.yml # Development overrides
├── docker-compose.prod.yml # Production optimizations
└── .env.example          # Environment template
```

## Development Commands

```bash
# Start development environment
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# Rebuild after code changes
docker-compose build backend
docker-compose restart backend

# View real-time logs
docker-compose logs -f

# Stop all services
docker-compose down

# Clean rebuild (no cache)
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Enter container for debugging
docker exec -it chess-coach-backend bash
docker exec -it chess-coach-frontend sh

# Test Stockfish in backend
docker exec chess-coach-backend stockfish

# Database operations
docker exec chess-coach-backend sqlite3 /data/chess_coach.db ".tables"
docker exec chess-coach-backend sqlite3 /data/chess_coach.db ".backup /data/backup.db"
```

## API Endpoints (Current)

### Health Check
```bash
GET /api/health
```

Returns system status including Stockfish, OpenRouter, and Lichess configuration.

### User Stats (Placeholder)
```bash
GET /api/stats/{username}
```

Placeholder endpoint for Phase 3.

## Memory Optimization

The application is designed to run on a VPS with only 2GB RAM:

- Backend: Limited to 800MB
- Frontend: Limited to 200MB
- Nginx: Limited to 100MB
- Stockfish runs on-demand and is terminated after analysis

## Tech Stack

**Backend**
- FastAPI (Python)
- Stockfish chess engine
- OpenRouter API (Mistral-7B)
- SQLite database
- python-chess library

**Frontend**
- React 18 with Vite
- Tailwind CSS
- Recharts for charts
- chess.js + react-chessboard

**Infrastructure**
- Docker & Docker Compose
- Nginx reverse proxy
- Ubuntu VPS (2GB RAM)

## Environment Variables

See [.env.example](.env.example) for all available configuration options.

Required variables:
- `LICHESS_TOKEN` - Your Lichess API token
- `OPENROUTER_KEY` - Your OpenRouter API key

## Troubleshooting

### Backend won't start
```bash
docker-compose logs backend
# Check if all Python dependencies installed correctly
docker-compose build --no-cache backend
```

### Frontend won't build
```bash
docker-compose logs frontend
# Try rebuilding
docker-compose build --no-cache frontend
```

### Stockfish not found
```bash
docker exec chess-coach-backend which stockfish
# Should return: /usr/games/stockfish
```

### Database permissions
```bash
ls -la data/
# Ensure data directory is writable
chmod -R 755 data/
```

## Development Roadmap

- [x] **Phase 1**: Docker Infrastructure Setup
- [ ] **Phase 2**: Backend Core (FastAPI + Stockfish + Database)
- [ ] **Phase 3**: Lichess API Integration
- [ ] **Phase 4**: AI Integration (OpenRouter)
- [ ] **Phase 5**: Frontend Dashboard
- [ ] **Phase 6**: Integration & Deployment

See [Doc/DEVELOPMENT_PLAN.md](Doc/DEVELOPMENT_PLAN.md) for detailed phase breakdown.

## Contributing

This is an MVP project. Focus on:
- Simple, working solutions over complex ones
- Proper error handling
- Memory efficiency (2GB RAM constraint)
- Docker-first approach

## Resources

- [Lichess API Docs](https://lichess.org/api)
- [Stockfish UCI Protocol](https://github.com/official-stockfish/Stockfish)
- [OpenRouter API](https://openrouter.ai/docs)
- [Python-chess Docs](https://python-chess.readthedocs.io)
- [FastAPI Docs](https://fastapi.tiangolo.com)

## License

This project uses Stockfish, which is licensed under GPL-3.0.

---

**Built with [Claude Code](https://claude.com/claude-code)**
