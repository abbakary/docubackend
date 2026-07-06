# AI Asset Management — FastAPI Backend

## Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy .env.example .env
python run.py
```

Make sure your MySQL server is running and that the DATABASE_URL in .env points to your database, for example:

```env
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/asset_management
```

API: http://localhost:8000  
Docs: http://localhost:8000/docs

## Demo login

All users use password: `password123`

- `admin@institution.gov` (admin)
- `officer@institution.gov` (asset_manager)
- `auditor@institution.gov` (viewer)

## AI features

- **Document classification**: OCR (PDF/text) + keyword model on upload
- **Suggestions**: Relationship/dependency inference, maintenance, compliance gaps
- **Compliance**: Rule engine + alerts for missing/expired documents

## Frontend

Set in `.env.local`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```
