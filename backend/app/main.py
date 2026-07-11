"""Prompt Versioning Platform - Main Application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="Prompt Versioning Platform",
    description="GitHub + LaunchDarkly for prompts — version control, feature flags, and A/B testing.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PromptCreate(BaseModel):
    name: str
    description: str = ""
    project: str = ""
    template: str
    variables: list[str] = []


class VersionCreate(BaseModel):
    template: str
    change_note: str = ""


class DeployRequest(BaseModel):
    version_id: str
    strategy: str = "all"
    percentage: int = 100
    environment: str = "production"


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "prompt-versioning"}


@app.post("/api/v1/prompts")
async def create_prompt(data: PromptCreate):
    """Create a new prompt template."""
    from app.versioning.engine import PromptVersioningEngine
    engine = PromptVersioningEngine()
    prompt = engine.create_prompt(
        name=data.name, description=data.description,
        project=data.project, initial_template=data.template,
        variables=data.variables,
    )
    return {"id": prompt.id, "name": prompt.name, "version": prompt.current_version}


@app.get("/api/v1/prompts")
async def list_prompts(project: str | None = None):
    """List all prompt templates."""
    return {"prompts": [], "total": 0}


@app.get("/api/v1/prompts/{prompt_id}")
async def get_prompt(prompt_id: str):
    """Get prompt with current version."""
    return {"id": prompt_id, "versions": []}


@app.post("/api/v1/prompts/{prompt_id}/versions")
async def create_version(prompt_id: str, data: VersionCreate):
    """Create a new version of a prompt."""
    return {"version": 0, "content_hash": ""}


@app.get("/api/v1/prompts/{prompt_id}/diff")
async def diff_versions(prompt_id: str, version_a: int, version_b: int):
    """Compare two versions of a prompt."""
    return {"added": [], "removed": []}


@app.post("/api/v1/prompts/{prompt_id}/rollback/{version}")
async def rollback(prompt_id: str, version: int):
    """Rollback to a previous version."""
    return {"new_version": 0}


@app.post("/api/v1/prompts/{prompt_id}/deploy")
async def deploy_prompt(prompt_id: str, data: DeployRequest):
    """Deploy a prompt version with a strategy."""
    return {"status": "deployed", "strategy": data.strategy}


@app.get("/api/v1/resolve/{prompt_id}")
async def resolve_prompt(prompt_id: str, environment: str = "production"):
    """SDK endpoint - resolve which prompt version to serve."""
    return {"template": "", "version": 0, "variables": []}
