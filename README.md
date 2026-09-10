# AI SOC Dashboard

A production-ready **AI-powered Security Operations Center (SOC) Dashboard** built with React, FastAPI, and SQLAlchemy. Features real-time threat detection, Firecrawl web scraping integration, and a dark-themed cybersecurity UI.

## Screenshots

| Dashboard Overview | Alerts Page |
|:---:|:---:|
| ![Dashboard](docs/screenshots/screenshot-1.png) | ![Alerts](docs/screenshots/screenshot-2.png) |

| Logs Viewer | Threat Intelligence |
|:---:|:---:|
| ![Logs](docs/screenshots/screenshot-3.png) | ![Threat Intel](docs/screenshots/screenshot-4.png) |

| Login Page |
|:---:|
| ![Login](docs/screenshots/screenshot-5.png) |

## Features

### AI-Powered Threat Detection
- **SQL Injection** detection with pattern matching
- **XSS (Cross-Site Scripting)** payload identification
- **Brute Force** attack recognition with IP tracking
- **Malware C2 Communication** detection
- **Privilege Escalation** attempt monitoring
- **Port Scan** identification and alerting
- **DDoS Attack** pattern recognition
- **Phishing** email detection

### Real-Time Dashboard
- Live statistics with auto-refresh
- Interactive charts (severity distribution, trends)
- Geographic threat visualization
- Severity-based alert breakdown
- Top threat types and source countries

### Firecrawl Integration
- Web search for threat intelligence
- URL scraping for IOC extraction
- Real-time threat feed updates

### Security Features
- JWT authentication with token refresh
- Password hashing with bcrypt
- Rate limiting on login/register
- SSRF protection on web scraping
- CORS configuration
- Input validation and sanitization

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Tailwind CSS, Recharts |
| Backend | Python 3.11+, FastAPI, SQLAlchemy (async) |
| Database | SQLite (dev), PostgreSQL (production) |
| Auth | JWT (HS256), bcrypt |
| AI Engine | Custom Python threat detection |
| External | Firecrawl API (optional) |

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Installation

```bash
# Clone the repository
git clone https://github.com/ransubhegauri-svg/ai-soc-dashboard.git
cd ai-soc-dashboard

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install
```

### Running the Application

```bash
# Start backend (Terminal 1)
cd backend
python -m uvicorn app.main:app --reload --port 8000

# Start frontend (Terminal 2)
cd frontend
npm run dev
```

### Seed Demo Data

```bash
cd backend
PYTHONPATH=. python ../scripts/seed_demo_data.py
```

### Default Credentials

| Username | Password | Role |
|----------|----------|------|
| analyst | password123 | Analyst |
| admin | admin123 | Admin |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/login` | Login and get JWT token |
| POST | `/api/v1/auth/register` | Register new user |
| GET | `/api/v1/auth/me` | Get current user info |
| GET | `/api/v1/stats/dashboard` | Dashboard statistics |
| GET | `/api/v1/alerts/` | List alerts with filters |
| POST | `/api/v1/alerts/{id}` | Update alert status |
| GET | `/api/v1/logs/` | List log entries |
| POST | `/api/v1/logs/bulk` | Bulk ingest logs |
| POST | `/api/v1/threat-intel/search` | Search threat intel |
| POST | `/api/v1/threat-intel/scrape` | Scrape URL for IOCs |
| WS | `/ws` | WebSocket for real-time updates |

## Project Structure

```
ai-soc-dashboard/
├── backend/
│   ├── app/
│   │   ├── api/           # FastAPI routes
│   │   ├── core/          # Config, security, database
│   │   ├── models/        # SQLAlchemy + Pydantic models
│   │   ├── services/      # Business logic
│   │   └── ai_engine/     # Threat detection engine
│   ├── tests/             # Unit tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── context/       # Auth context
│   │   ├── hooks/         # Data fetching hooks
│   │   └── utils/         # API client
│   └── package.json
├── scripts/               # Utility scripts
├── docker-compose.yml     # Docker setup
└── README.md
```

## Docker Deployment

```bash
# Build and start all services
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT signing key | Auto-generated |
| `DATABASE_URL` | Database connection string | SQLite |
| `FIRECRAWL_API_KEY` | Firecrawl API key | Optional |
| `CORS_ORIGINS` | Allowed CORS origins | localhost:5173 |

## License

MIT License - see [LICENSE](LICENSE) for details.
