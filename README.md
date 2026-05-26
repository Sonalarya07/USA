# USA Universal Search Agent

> AI-powered universal shopping intelligence platform — "Jarvis for online shopping."

Search across Amazon, Walmart, Best Buy (and more) simultaneously. Get AI recommendations, review analysis, price tracking, and intelligent product matching in a single futuristic interface.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT (Next.js)                        │
│  Search → AI Stream → Product Grid → Compare → Saved → Alerts  │
└─────────────────────────┬───────────────────────────────────────┘
                          │ REST + SSE
┌─────────────────────────▼───────────────────────────────────────┐
│                     API GATEWAY (FastAPI)                       │
│  /search  /products  /ai  /alerts                               │
├─────────────┬───────────────────┬───────────────────────────────┤
│  Scraper    │   AI Layer        │   Data Layer                  │
│  Manager   │  • OpenAI GPT-4o  │  • PostgreSQL (products)      │
│  • Amazon  │  • Embeddings     │  • Redis (cache/queue)        │
│  • Walmart │  • Rec Engine     │  • Elasticsearch (search)     │
│  • BestBuy │  • Review AI      │                               │
├─────────────┴───────────────────┴───────────────────────────────┤
│                   Celery Workers (Background)                   │
│           Price Alert Checker · Search Refresh Jobs             │
└─────────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 15, React 19, TailwindCSS, Framer Motion, Shadcn UI |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic |
| AI | OpenAI GPT-4o, text-embedding-3-small, LangChain |
| Scraping | Playwright (headless Chromium), async, stealth UA rotation |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| Search | Elasticsearch 8 |
| Queue | Celery + Redis |
| Deploy | Docker Compose, Vercel (frontend), AWS/GCP (backend) |

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- OpenAI API Key

### 1. Clone & Configure

```bash
cp backend/.env.example backend/.env
# Edit backend/.env and set OPENAI_API_KEY=sk-...
```

### 2. Start Everything

```bash
docker-compose up --build
```

Services:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Elasticsearch: http://localhost:9200

### 3. Run Migrations (first time)

```bash
docker-compose exec backend alembic upgrade head
```

---

## Local Development (without Docker)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

cp .env.example .env            # Edit with your keys

uvicorn app.main:app --reload --port 8000
```

### Celery Workers (separate terminal)

```bash
cd backend
celery -A app.tasks.celery_app worker --loglevel=info
celery -A app.tasks.celery_app beat --loglevel=info
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

---

## API Reference

### Search Products
```
POST /api/v1/search
{
  "query": "iPhone 15 Pro 256GB",
  "stores": ["amazon", "walmart", "bestbuy"],   // optional
  "max_price": 1200,                             // optional
  "min_rating": 4.0,                             // optional
  "page": 1,
  "limit": 20
}
```

### Stream AI Insights
```
GET /api/v1/search/stream?query=iPhone+15+Pro
Content-Type: text/event-stream
```

### Get Product Detail
```
GET /api/v1/products/{id}
```

### Create Price Alert
```
POST /api/v1/products/{id}/alerts
{
  "product_id": "...",
  "user_email": "you@example.com",
  "target_price": 899.99
}
```

### AI Recommendation
```
POST /api/v1/ai/recommend
{
  "product_ids": ["id1", "id2", "id3"],
  "query": "best phone"
}
```

---

## Project Structure

```
USA/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry
│   │   ├── core/
│   │   │   ├── config.py              # Settings (pydantic)
│   │   │   ├── database.py            # SQLAlchemy async engine
│   │   │   ├── redis_client.py        # Redis helpers
│   │   │   └── elasticsearch_client.py
│   │   ├── models/
│   │   │   ├── product.py             # DB models (ORM)
│   │   │   └── schemas.py             # Pydantic schemas
│   │   ├── scrapers/
│   │   │   ├── base.py                # Playwright base class
│   │   │   ├── amazon.py
│   │   │   ├── walmart.py
│   │   │   ├── bestbuy.py
│   │   │   └── manager.py             # Concurrent scraper orchestrator
│   │   ├── ai/
│   │   │   ├── embeddings.py          # OpenAI embedding helpers
│   │   │   ├── product_matcher.py     # Semantic product grouping
│   │   │   ├── recommendation.py      # GPT-4o recommendation engine
│   │   │   └── review_analyzer.py     # Review summarization + fake detection
│   │   ├── tasks/
│   │   │   ├── celery_app.py          # Celery config + beat schedule
│   │   │   ├── search_tasks.py        # Background search jobs
│   │   │   └── alert_tasks.py         # Price alert checker
│   │   └── api/routes/
│   │       ├── search.py              # /search endpoints + SSE stream
│   │       ├── products.py            # /products CRUD
│   │       └── ai.py                  # /ai endpoints
│   ├── migrations/                    # Alembic migrations
│   ├── tests/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx               # Main search page (hero + results)
│   │   │   ├── compare/page.tsx       # Side-by-side product comparison
│   │   │   ├── saved/page.tsx         # Saved/wishlist
│   │   │   ├── alerts/page.tsx        # Price alert management
│   │   │   └── product/[id]/page.tsx  # Product detail + price history
│   │   ├── components/
│   │   │   ├── search/SearchBar.tsx   # AI search bar with suggestions
│   │   │   ├── product/
│   │   │   │   ├── ProductCard.tsx    # Product card with badges
│   │   │   │   └── ProductGrid.tsx    # Grid with sort/filter controls
│   │   │   ├── ai/AIInsightsPanel.tsx # Streaming AI recommendation panel
│   │   │   └── ui/LoadingSkeleton.tsx # Shimmer loading states
│   │   ├── lib/
│   │   │   ├── api.ts                 # Axios API client
│   │   │   └── utils.ts               # Formatters + store color map
│   │   ├── store/searchStore.ts       # Zustand global state
│   │   └── types/index.ts             # TypeScript interfaces
│   ├── package.json
│   ├── tailwind.config.ts
│   └── Dockerfile
└── docker-compose.yml
```

---

## Database Schema

```sql
-- Products (one row per store listing)
products (
  id UUID PK, store ENUM, external_id VARCHAR,
  title VARCHAR, brand VARCHAR, model VARCHAR,
  url TEXT, image_url TEXT, image_urls JSONB,
  price FLOAT, original_price FLOAT, discount_percent FLOAT,
  rating FLOAT, review_count INT,
  availability VARCHAR, delivery_date VARCHAR, free_shipping BOOL,
  warranty VARCHAR, return_policy VARCHAR,
  specifications JSONB,
  normalized_group_id UUID,           -- links same product across stores
  scraped_at TIMESTAMPTZ
)

-- Price tracking
price_history (id, product_id FK, price FLOAT, recorded_at TIMESTAMPTZ)

-- User alerts
price_alerts (id, product_id FK, user_email, target_price, is_active, triggered_at)

-- Search analytics
search_queries (id, query, session_id, result_count, created_at)
```

---

## AI Features

### 1. Product Matching
Products from different stores representing the same physical item are grouped using OpenAI `text-embedding-3-small` embeddings + cosine similarity (threshold: 0.88). This enables cross-store price comparison.

### 2. Recommendation Engine
GPT-4o analyzes the top results and explains:
- Best overall (trust + value + speed)
- Cheapest option
- Best value (rating/price ratio)
- Fastest delivery

Responses stream via SSE for a real-time "Jarvis" feel.

### 3. Review Analysis
GPT-4o summarizes review sentiment, extracts pros/cons, and flags suspicious patterns (fake review detection).

---

## Adding New Stores

1. Create `backend/app/scrapers/{store}.py` extending `BaseScraper`
2. Implement `_search(page, query) -> List[ProductCreate]`
3. Register in `backend/app/scrapers/manager.py`
4. Add to `StoreEnum` in schemas and models

---

## MVP Roadmap

### Phase 1 (Current) ✅
- [x] Multi-store search (Amazon, Walmart, Best Buy)
- [x] AI recommendations with streaming
- [x] Product comparison
- [x] Price alert system
- [x] Saved products / wishlist
- [x] Review analysis
- [x] Search history + suggestions

### Phase 2
- [ ] Target, eBay, Costco, Newegg scrapers
- [ ] User accounts (OAuth)
- [ ] Email notifications for price alerts
- [ ] Browser extension
- [ ] Mobile app (React Native)

### Phase 3
- [ ] Automated checkout agent (Playwright + AI)
- [ ] Voice search
- [ ] Deal of the day
- [ ] Social sharing + deal communities

---

## Scaling for Production

```
Current (MVP):      1 API server + 1 worker = handles ~100 req/min
Medium scale:       3 API servers + 4 workers + proxy rotation
High scale:         K8s + autoscaling + distributed Elasticsearch cluster
                    + dedicated scraping cluster with proxy rotation
```

Key levers:
- **Proxy rotation**: Add `PROXY_LIST` env var with rotating residential proxies
- **Caching**: 5-min Redis cache on searches means repeated queries cost nothing
- **Background refresh**: Celery beat refreshes popular products hourly
- **Elasticsearch**: Full-text + vector search ready (dense_vector mapping included)

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | Required. GPT-4o + embeddings |
| `DATABASE_URL` | PostgreSQL async URL |
| `REDIS_URL` | Redis for cache + queues |
| `ELASTICSEARCH_URL` | ES for advanced search |
| `PROXY_LIST` | Comma-separated HTTP proxies for scraping |
| `MAX_CONCURRENT_SCRAPERS` | Parallel scraper limit (default: 5) |

---

Built with FastAPI · Next.js · OpenAI · Playwright
