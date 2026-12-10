# Verity Lens

**Discover research. Follow engineering. Understand the world.**

Verity Lens is a searchable news and research dashboard that aggregates RSS/Atom updates from Indian and international publishers, engineering organisations, and academic preprint repositories. The interface is built with **React + TypeScript + Vite** and the feed aggregator runs on **Python + FastAPI**.

## What you can explore

### Research disciplines
- **Mechanical** — mechanical design, manufacturing, mechanisms, robotics, fluids, thermal engineering and applied mechanics.
- **Computer** — artificial intelligence, machine learning, computer vision, robotics and computing systems.
- **Electronics** — semiconductors, signal processing, electronic systems and component-industry updates.
- **Civil** — construction, infrastructure, structural and civil engineering developments.

Select one of these disciplines in the Genre filter to focus on its research feed. Research sources include ASME journal feeds, arXiv subject feeds, IEEE Spectrum, Electronics Weekly, EE Times and civil-engineering publications.

### News and other updates
- Indian and international coverage.
- Technology, marketing, politics, business, stocks and general news.
- English, Tamil, Malayalam and Hindi feeds where configured.
- Search by headline, entity or publisher.
- Headlines grouped by publication date, with source and time labels.
- Refresh control, ten-minute in-memory backend cache and unavailable-feed status.
- Responsive dark interface with genre-coloured cards.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript |
| Build and development | Vite 5 |
| Styling | CSS |
| Backend | Python, FastAPI |
| Feed ingestion | RSS 2.0 / Atom XML |
| API | REST (`GET /api/news`) |

## Project structure

```text
verity-lens/
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   └── main.tsx
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
└── backend/
    ├── main.py
    └── requirements.txt
```

## Run locally

Requirements: Node.js LTS, npm, Python 3.10+, and internet access for external feeds.

### 1. Backend

```bash
cd backend
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install and start the API:
```bash
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

API docs: `http://127.0.0.1:8000/docs`

### 2. Frontend

Open a second terminal:
```bash
cd frontend
npm install
npm run dev
```

Open the local Vite URL (usually `http://localhost:5173`). The Vite development proxy forwards `/api` requests to FastAPI at port 8000.

### Useful frontend commands

```bash
npm run dev        # development server
npm run typecheck  # TypeScript validation
npm run build      # production build
npm run preview    # preview production build
```

## API

### `GET /api/news`

Returns `items`, `fetched_at`, `source_count`, and `failed` feed names. Each item includes its headline, URL, publisher, region, genre, language, timestamp, summary and detected entity.

Use `GET /api/news?refresh=true` to bypass the ten-minute cache and fetch again.

## Research and publisher source directory

The backend feed list is maintained in `backend/main.py` as `FEEDS`. Each record follows:

```python
(source_name, feed_url, region, genre, language)
```

The four research disciplines are stored as the genre values `Mechanical`, `Computer`, `Electronics`, and `Civil`. To add a source, use one of the supported genre, region and language values, then confirm that the URL returns valid RSS or Atom XML.

Useful official source directories and research portals:

- ASME journal RSS directory: https://www.asme.org/publications-submissions/journals/administration/rss-feeds-asme-journals
- ASCE Library RSS directory: https://ascelibrary.org/feeds
- arXiv RSS documentation: https://info.arxiv.org/help/rss.html
- IEEE Spectrum: https://spectrum.ieee.org/
- Electronics Weekly: https://www.electronicsweekly.com/
- EE Times: https://www.eetimes.com/
- New Civil Engineer: https://www.newcivilengineer.com/
- The Constructor: https://theconstructor.org/
- Nature: https://www.nature.com/
- ScienceDaily: https://www.sciencedaily.com/

## Deployment notes

Deploy the frontend and backend as separate services. The frontend needs a production API URL or a host-level reverse proxy for `/api`; the local Vite proxy only works during development. Configure FastAPI CORS to allow your deployed frontend origin instead of using `*` in production. The current cache is in memory and resets when the backend restarts.

## Important notes

- Verity Lens aggregates headlines and short descriptions; the original publisher remains the source of the full article or paper.
- Some academic articles may be preprints and may not have completed peer review. Check the publisher or journal page for publication and peer-review status before citing research.
- External RSS providers can change URLs, limit requests or temporarily become unavailable. Failed feeds are skipped and reported by the API.
- Feed availability and publication frequency are controlled by each provider; the dashboard does not guarantee real-time or exhaustive coverage.

## License

No license is specified. Add a `LICENSE` file if you plan to distribute this repository as open source.


## News categories and subcategories

Verity Lens uses a two-level classification system. Choose a **Category** first, then narrow the feed with **Subcategory**. The existing Region filter remains available as an independent filter.

| Category | Subcategories currently supported |
| --- | --- |
| Politics | Indian, International |
| Research | Computer, Mechanical, Electronics, Civil |
| Technology | Technology |
| Science | Science & Environment |
| Marketing, Business, Stocks, General | Category-level filtering |

Research discipline feeds are normalized under the Research category. Political feeds are labelled Indian or International based on their configured source region. News cards display the assigned subcategory where one is available.

## Interface styling

The interface uses an editorial-inspired dark slate background, a subtle grid texture, restrained warm accent details, and clean news-card surfaces. The background is intentionally less animated and less neon-heavy to keep headlines and summaries easy to read.
