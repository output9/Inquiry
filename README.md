<p align="center">
  <img src="./assets/hero.svg" width="100%" alt="Inquiry autonomous research intelligence"/>
</p>

<p align="center">
  <a href="https://github.com/output9"><img src="https://img.shields.io/badge/Author%20Profile-10121B?style=for-the-badge&logo=github&logoColor=C6B4FF" alt="Author Profile"/></a>
  <img src="https://img.shields.io/badge/Gemini-10121B?style=for-the-badge&logo=googlegemini&logoColor=C6B4FF" alt="Gemini"/>
  <img src="https://img.shields.io/badge/FastAPI-10121B?style=for-the-badge&logo=fastapi&logoColor=C6B4FF" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/React-10121B?style=for-the-badge&logo=react&logoColor=C6B4FF" alt="React"/>
  <img src="https://img.shields.io/badge/License-MIT-10121B?style=for-the-badge&logoColor=C6B4FF" alt="MIT License"/>
</p>

## What this project is

Inquiry is an autonomous research system that takes a topic or claim, retrieves evidence, generates a research manuscript and actively challenges its central argument before returning a draft. Instead of treating research as a single LLM response, it separates evidence collection, generation, editorial review, adversarial critique and evaluation into specialized components.

The result is a source grounded research workspace with live agent activity, an AI generated citation assessment, plain language notes and contextual follow up chat.

<table>
<tr>
<td width="25%" align="center"><b>7</b><br/><sub>Specialized agents</sub></td>
<td width="25%" align="center"><b>6</b><br/><sub>Maximum review rounds</sub></td>
<td width="25%" align="center"><b>2</b><br/><sub>Consecutive satisfactory rounds for early exit</sub></td>
<td width="25%" align="center"><b>SSE</b><br/><sub>Live workflow progress</sub></td>
</tr>
</table>

## System architecture

```mermaid
flowchart TD
    A[Topic or claim] --> B[Crawler]
    B --> C[(Isolated Chroma store)]
    B --> D[Generator]
    C --> D
    D --> E[Reviewer]
    E --> F[Disprover]
    C --> F
    W[Counter evidence search] --> F
    F --> G{Iteration controller}
    G -->|Revise| D
    G -->|Stop| H[Final editorial revision]
    H --> I[Evaluator]
    C --> I
    I --> J[Notes agent]
    J --> K[Research workspace]
    K --> L[Grounded chat]
    C --> L
```

## Agent design

| Component | Responsibility |
|---|---|
| Crawler | Live web search, source filtering and isolated evidence indexing |
| Generator | Drafts and revises the manuscript using retrieved context |
| Reviewer | Checks argument quality, structure and citation discipline |
| Disprover | Independently searches for counter evidence and challenges the claim |
| Iteration controller | Estimates a review budget and determines when the loop stops |
| Evaluator | Assesses citation accuracy, groundedness and bibliography consistency |
| Notes agent | Produces a plain language summary of the manuscript |
| Chat agent | Answers questions using the completed paper and retrieved evidence |

## Engineering highlights

### Adversarial revision

The Reviewer and Disprover have different objectives. One examines editorial and research quality; the other explicitly seeks evidence against the central argument. Their feedback feeds the next draft instead of merely accompanying the answer.

The iteration controller estimates a starting budget of two to six rounds, allows one extension within a hard cap of six, and can stop early after two consecutive rounds where both critics are satisfied. Reaching the iteration limit can also end the loop without consensus. The pipeline then performs final editorial revisions.

### Retrieval and grounding

* Live DuckDuckGo search with retry logic and domain filtering.
* Gemini embeddings and Chroma for similarity search over retrieved titles and snippets.
* A fresh vector store per run to avoid mixing evidence from earlier requests.
* Explicit source attribution constraints in generation and adversarial critique.
* A separate AI evaluator for citation accuracy, groundedness and bibliography hygiene.

### Product and orchestration

* FastAPI background research jobs and REST endpoints.
* Streaming stage changes through Server Sent Events.
* React research workspace showing the editorial process as it unfolds.
* Markdown manuscript rendering, notes panel and grounded conversational interface.
* Explicit completion and failure states.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/research/start` | Start a research job |
| GET | `/research/{job_id}/stream` | Stream progress |
| GET | `/research/{job_id}/result` | Retrieve manuscript, evaluation and sources |
| GET | `/research/{job_id}/notes` | Retrieve plain language notes |
| POST | `/research/{job_id}/chat` | Ask a contextual follow up question |

## Repository structure

```text
Inquiry/
  assets/                 Repository presentation
  backend/
    agents/               Research, critique, evaluation, notes and chat
    rag/                  Retrieval and source filtering
    routes/               Research API
    pipeline.py           Workflow orchestration
    job_store.py          In memory job state
    config.py             Environment configuration
    main.py               FastAPI entrypoint
    requirements.txt
  frontend/
    src/components/       Research workspace and live activity
    src/lib/              API client and workflow stages
    package.json
  test_*.py               Integration and workflow scripts
  LICENSE
  README.md
```

## Running locally

From the repository root, create a Python virtual environment and install the backend dependencies.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
```

Create a root `.env` file with your own Gemini API key:

```dotenv
GOOGLE_API_KEY=your_key_here
```

Start the API from the repository root:

```bash
uvicorn backend.main:app --reload
```

In a separate terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173`. The UI connects to `http://127.0.0.1:8000` by default. See [frontend setup](frontend/README.md) for configuration and build instructions.

## Evaluation and limitations

The included integration scripts cover API, streaming, crawler, chat and review flow experiments. Live runs require internet access and a configured Gemini API key. No benchmark or production reliability claim is made here.

The current retrieval pipeline indexes search titles and snippets rather than full papers, and domain filtering does not establish peer review. Citation checks and satisfaction signals are model generated assessments, not independent guarantees of truth. The final manuscript should be verified against original sources, particularly for consequential research.

The current API stores job state in memory and is configured for local development. Authentication, durable job storage, deployment appropriate CORS and stronger deterministic citation verification are relevant production extensions.

## Technology

**Python | Gemini | LangChain | ChromaDB | FastAPI | React | Vite | Tailwind CSS | Server Sent Events**

## Author

**Siddharth Ranjeet Umathe** · [GitHub](https://github.com/output9) · [Portfolio](https://siddharthumathe.com)

<p align="center">
  <a href="https://github.com/output9"><b>More Applied AI systems</b></a>
</p>
