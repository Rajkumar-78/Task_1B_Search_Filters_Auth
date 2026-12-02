# Task 1B - Search Filters and API Key

Run:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:API_KEY="week6-demo-key"
py -m uvicorn app.main:app --reload
```
Protected endpoints require header `X-API-Key: week6-demo-key`.
Includes GET `/health`, GET `/documents`, POST `/search`, filters `doc_type`, `source`, `min_score`, and top_k validation (1-20). Open http://127.0.0.1:8000/docs.
