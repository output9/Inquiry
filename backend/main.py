from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.research import router as research_router

app = FastAPI(title="Research Paper Agent API")

# NOTE: allow_origins=["*"] is fine for local development only.
# Before real deployment, restrict this to your actual frontend domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(research_router)


@app.get("/")
def root():
    return {"status": "ok"}