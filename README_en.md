# Campus Event Scheduler

A full-stack campus scheduling app with venue booking, resource borrowing, conflict detection, RBAC, JWT auth, dashboard stats, and advanced filters.

## Tech Stack
- Frontend: Vue 3, Element Plus, Vue Router, Axios, ECharts
- Backend: Flask, SQLAlchemy (Raw SQL), PyMySQL
- Auth: flask-jwt-extended (Bearer Token)

## Features
- Login/Register (JWT), roles: ADMIN / TEACHER / STUDENT
- Event management: create, approve, reject, cancel, resubmit (after reject/cancel)
- Venue conflict detection; strict resource stock check by time window
- Resource borrowing: multiple resources, quantity checks
- Dashboard: overview, 7-day trend, status distribution, popular venues, real-time resource monitor
- Advanced filters: keyword, venue, status, date range, own-only; pagination; RBAC-aware UI

## Project Structure
```
backend/           Flask API
frontend/          Vue 3 app
├─ src
│  ├─ layout       Main layout (sidebar)
│  ├─ router       Vue Router definitions
│  ├─ views        Pages (Login, Dashboard, Events, AdminAssets)
│  └─ ...          Components/assets/styles
README.md          Root readme (bilingual index)
README_en.md       English readme
README_zh.md       Chinese readme
database_dump.sql  Sample schema/data (if provided)
generate_data.py   Helper script (if any)
install.py         Env/bootstrap helper (if any)
```

## Environment
- Python 3.8+ (validated on 3.8)
- Node.js 18+
- MySQL (e.g., database name: finalproject)

## Backend Setup
1) Install deps
```bash
cd backend
pip install -r requirements.txt
```
2) Configure DB  
   Edit `app.py`: `DB_URI = 'mysql+pymysql://user:pass@host/finalproject?charset=utf8mb4'`
3) Run
```bash
python app.py
```
Default: http://127.0.0.1:5000

## Frontend Setup
1) Install deps
```bash
cd frontend
npm install
```
2) Run dev
```bash
npm run dev
```
Default: http://127.0.0.1:5173 (Vite)

## Key APIs (brief)
- POST /api/register — register with role
- POST /api/login — get access_token + user_info
- GET /api/events — filters: venue_id, status, date_start, date_end, keyword, own_only
- POST /api/book — create booking (JWT user)
- PUT /api/events/:id/approve|reject|cancel|resubmit — actions
- GET /api/resources — resource list
- GET /api/stats — dashboard data (admins: active_users; others: upcoming_events)

## Notes
- Ensure tables: users(role), venues, events(status), resources(total_stock), event_resources
- Resource checks are time-window based; exceeding stock returns 409
- RBAC and filtering enforced server-side

## License
MIT (adjust as needed)
