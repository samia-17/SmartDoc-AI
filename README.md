# SmartDoc AI

**Student:** Samia Hassan El Sayed Abdo
**Course:** AI Agents Development using Python
**Project:** Final Project
**Project Title:** SmartDoc AI

## Features

* Document CRUD operations
* Text file upload
* SQLite database
* SQLAlchemy ORM
* Alembic migrations
* AI document analysis using Gemini
* Structured AI analysis
* Read-only tool-calling agent
* Swagger API documentation
* Postman API collection

## Project Structure

```text
FINAL_PROJECT/
├── main.py
├── database.py
├── models.py
├── schemas.py
├── settings.py
├── documents.db
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── AI_REVIEW.md
├── SmartDoc_AI_Postman_Collection.json
├── routes/
│   ├── __init__.py
│   ├── documents.py
│   └── ai.py
├── services/
│   ├── __init__.py
│   ├── gemini_service.py
│   └── agent_service.py
├── alembic.ini
└── alembic/
    ├── env.py
    ├── script.py.mako
    └── versions/
        ├── db9b12ac7b2a_add_description.py
        └── ea0de44d4899_add_ai_summary.py
```

## Installation

Create a virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Configuration

Create a `.env` file with:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-2.5-flash
DATABASE_URL=sqlite:///documents.db
```

Never commit or submit the `.env` file.

Use `.env.example` as the configuration template.

## Database Migration

Run:

```powershell
python -m alembic upgrade head
```

Check the current migration:

```powershell
python -m alembic current
```

The current schema includes the nullable `ai_summary` field added by the latest migration.

## Run the Application

Run:

```powershell
python -m uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint                  | Description                      |
| ------ | ------------------------- | -------------------------------- |
| GET    | `/health`                 | Health check                     |
| GET    | `/documents`              | List documents                   |
| POST   | `/documents`              | Create a document                |
| GET    | `/documents/{id}`         | Get a document                   |
| PUT    | `/documents/{id}`         | Update a document                |
| DELETE | `/documents/{id}`         | Delete a document                |
| POST   | `/documents/upload`       | Upload a text file               |
| POST   | `/documents/{id}/analyze` | Analyze a document with Gemini   |
| POST   | `/agent/ask`              | Ask the read-only document agent |

## Document Upload

The upload endpoint accepts `text/plain` files.

The uploaded UTF-8 text is decoded and stored in the `content` field.

Unsupported file types return HTTP 400.

## AI Analysis

The document analysis endpoint uses Gemini and returns structured JSON:

```json
{
  "summary": "short summary",
  "key_points": [
    "point 1",
    "point 2"
  ],
  "category": "technical",
  "suggested_priority": 1
}
```

The allowed categories are:

* `technical`
* `business`
* `general`

Only the returned `summary` is stored in the document `ai_summary` field.

AI failures return a controlled application error without exposing secrets or raw tracebacks.

## Agent

The document agent is read-only.

It can use only these tools:

* `list_documents`
* `get_document`
* `search_documents`

The agent uses a maximum of 5 tool-calling steps.

### list_documents

Returns document:

* id
* title
* priority

### get_document

Retrieves a selected document using a positive integer document ID.

### search_documents

Searches local documents using the document ID or title.

The agent cannot create, update, or delete documents.

Tool arguments are validated before execution.

## Testing

The API can be tested using:

* Swagger UI
* curl
* Postman

The project includes:

```text
SmartDoc_AI_Postman_Collection.json
```

The collection uses:

```text
base_url
document_id
```

as variables.

## Contract Verification

| Test                       | Endpoint                         | Expected Status | Verification                       |
| -------------------------- | -------------------------------- | --------------: | ---------------------------------- |
| Health check               | `GET /health`                    |             200 | Verified                           |
| List documents             | `GET /documents`                 |             200 | Verified                           |
| Valid document creation    | `POST /documents`                |             201 | Verified                           |
| Invalid document creation  | `POST /documents`                |             422 | Defined                            |
| Missing document           | `GET /documents/999999`          |             404 | Defined                            |
| Unsupported upload         | `POST /documents/upload`         |             400 | Defined                            |
| Existing document analysis | `POST /documents/{id}/analyze`   |             200 | Requires configured Gemini API key |
| Missing document analysis  | `POST /documents/999999/analyze` |             404 | Defined                            |
| Agent request              | `POST /agent/ask`                |             200 | Requires configured Gemini API key |

## Database Migration History

The project preserves the existing documents database and the previous description migration.

Migration history:

```text
db9b12ac7b2a
    add description

ea0de44d4899
    add ai summary
```

The latest migration adds the nullable `ai_summary` column without deleting existing documents.

## Security

* Gemini API credentials are loaded from environment variables.
* API keys are never hardcoded.
* `.env` is excluded from Git.
* `.env.example` is provided for configuration.
* AI failures return controlled application errors.
* The agent uses a whitelist of read-only tools.
* Tool arguments are validated before execution.
* Database internals are not exposed to the agent user.

## AI-Assisted Development

The project includes:

```text
AI_REVIEW.md
```

This document records the scoped AI-assisted development change, the prompt used, and the manual review performed on the implementation.

## Submission Files

The submission should include:

* Source code
* Alembic configuration and migration files
* `.env.example`
* `.gitignore`
* `requirements.txt`
* `README.md`
* `AI_REVIEW.md`
* `SmartDoc_AI_Postman_Collection.json`

Do not submit the `.env` file or the virtual environment.
