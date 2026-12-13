# AI-Powered Multi-Agent College Support System Using RAG

This is a **reconstructed restoration starter** based on project details and code patterns preserved in prior conversations. It is not a byte-for-byte recovery of the lost laptop folder. Some original agents, UI details, datasets, and official documents were not fully preserved and must be restored/verified.

## Included
- Flask application with student registration/login
- SQLite database using Flask-SQLAlchemy
- Chat route and browser UI
- Orchestrator/query router
- Daily Conversation Agent with the 71 question-response pairs most recently shown
- Course, exam, notice, study, career, library, and student-service agent entry points
- RAG document loader and SentenceTransformer semantic retrieval with lexical fallback
- Starter official-document folder layout

## Run on Windows PowerShell

```powershell
cd "path\to\college_support_restore"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m agent.daily_agent
python app.py
```

Open `http://127.0.0.1:5000`, register a student account, then log in.

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Knowledge base

Place verified `.txt` documents under `documents/officials/<category>/`.
Categories used by the router:
- `daily`
- `course`
- `exam`
- `notice`
- `study`
- `career`
- `library`
- `service`

For course coverage, add verified JNTUH R22 files such as:
`cse.txt`, `aiml.txt`, `ece.txt`, `mechanical.txt`, `civil.txt`,
`common_subjects.txt`, and `branch_comparison.txt`.

**Important:** The current archive does not recreate the complete official JNTUH R22 syllabus, notices, or all prior scraped data. Do not treat placeholder README files as official college information. Add the exact verified source documents.

## Architecture

`app.py` → `routes/chat.py` → `orchestrator/query_router.py` → agent → `rag/retriever.py` → `documents/officials/`

## Known reconstruction notes

- The project path remembered from prior work was `C:\Users\nares\Downloads\multi-agent college`.
- Earlier confirmed module chain: `app.py` → `routes.chat` → `orchestrator.query_router` → `agent.course_agent` → `rag.retriever`.
- Earlier RAG implementation used `SentenceTransformer("all-MiniLM-L6-v2")` and FAISS. This restoration uses the same embedding model but keeps retrieval lazy and falls back to lexical matching if embedding setup fails.
- The earlier project had more agents and features (including FAQ, Email, Support Ticket, Faculty, admin functionality, scraping/scheduling, and other dashboards). Their exact complete source code was not preserved in the available conversation context, so they are not falsely represented as fully restored here.
- This is a baseline to get the core application running. Test locally before adding deployment credentials or publishing.
