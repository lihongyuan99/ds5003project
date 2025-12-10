# Campus Event Scheduler / 校园活动调度系统

This is the bilingual index. For full details see:
- English: `README_en.md`
- 中文: `README_zh.md`

## Project Structure
```
backend/           Flask API (JWT, RBAC, booking, resources, stats)
frontend/          Vue 3 app (Element Plus, Router, ECharts)
├─ src
│  ├─ layout       Main layout (sidebar)
│  ├─ router       Vue Router definitions
│  ├─ views        Pages (Login, Dashboard, Events, AdminAssets)
│  └─ ...          Components/assets/styles
README_en.md       English readme
README_zh.md       Chinese readme
database_dump.sql  Sample schema/data (if provided)
generate_data.py   Helper script (if any)
install.py         Setup helper (if any)
```

## Quick Start
- Backend: Python 3.8+, MySQL; set `DB_URI` in `backend/app.py`, then `pip install -r backend/requirements.txt` and `python app.py`.
- Frontend: Node.js 18+, `cd frontend && npm install && npm run dev`.
