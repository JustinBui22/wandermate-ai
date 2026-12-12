# WanderMate AI — Day 1 starter

**Goal:** a genuine, testable LLM tool-calling module that can read WanderMate trip data and perform deterministic itinerary analysis. Python service is **separate** from the existing Java Spring Boot + React Native application.

## What is working (Day 1)

- Offline mock trip repository (no OpenAI key or Java server needed)
- Read-only tools: `get_trip`, `analyze_schedule`
- Deterministic gap calculation; no invented live opening hours or transit times
- OpenAI Responses API tool-calling loop with max-turn cap (runs when your key is configured)
- Configurable HTTP adapter for the existing WanderMate backend (requires exact controller route and DTO mapping verification)
- Six unittest cases, including a simulated LLM tool request

**Not yet implemented:** MCP client/server, RAG document ingestion, real write operations, approval UI, React Native AI tab or deployment.

## Setup in PyCharm / Windows PowerShell

1. Open this folder in PyCharm with Python 3.12 or newer.
2. In the PyCharm terminal:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python main.py --demo
```

If PowerShell execution policy blocks activation, skip activation and use `./.venv/Scripts/python.exe` for commands.

3. To use the LLM, copy `.env.example` to `.env` and set `OPENAI_API_KEY`. API billing is separate from ChatGPT subscriptions.

```powershell
python main.py --question "Read trip demo-tokyo, summarise the itinerary, and find gaps of 90 minutes or more."
```

`python main.py --demo` runs without API calls. The live model should request one or both available tools; it may ask for a trip ID if you omit one.

## Connect to the actual WanderMate backend

The public repository README confirms the application context path `/Wandermate` and normal protected request headers:

- `Authorization: Bearer <access token>`
- `Session-Token: <session token>`

However, **the exact trip URL and JSON response mapping have not yet been verified**. For local usage, look up the correct GET trip operation in `http://localhost:8080/Wandermate/swagger-ui/index.html` while Spring Boot is running. Then configure `.env`:

```dotenv
WANDERMATE_DATA_SOURCE=http
WANDERMATE_BASE_URL=http://localhost:8080/Wandermate
WANDERMATE_TRIP_PATH_TEMPLATE=/THE_VERIFIED_TRIP_PATH/{trip_id}
WANDERMATE_ACCESS_TOKEN=your_development_access_token
WANDERMATE_SESSION_TOKEN=your_development_session_token
```

**Do not use** `/THE_VERIFIED_TRIP_PATH/{trip_id}` literally. Replace it with the actual path from Swagger. Update `HttpWanderMateRepository.get_trip()` or add a mapping function if your actual Java DTO does not match the sample JSON field names (`destinations`, `activities`, `startAt`, `endAt`).

This is developer-only authentication. Production integration should associate every request with the logged-in WanderMate user, keep secrets server-side, enforce OWNER/EDITOR/VIEWER authorisation in Spring Boot and require confirmation before modifying plans.

## Mental model

`User -> Python agent -> OpenAI function-call decision -> Python tool -> WanderMate repository adapter -> Spring Boot REST -> MariaDB`

The LLM never executes SQL directly and only receives data returned by the permitted tool.

## Roadmap

- Day 2: verify actual Swagger trip DTO and wire HTTP adapter; move tools behind an MCP server, connect an MCP client.
- Day 3: retrieval over saved trip notes/curated guide documents (RAG), with citations.
- Day 4: plan-change proposals and deterministic validation; no automatic writes.
- Day 5: authenticated user approval -> Java API write, permission checks, audit log.
- Day 6–7: frontend demo, tests, Docker, interview walkthrough.

Source repository: https://github.com/JustinBui22/wandermate-fullstack
