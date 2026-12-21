"""
NOVA AI ARCHITECT API starter.
Image generation uses the server-side OpenAI Image API.
3D endpoint creates a simple parametric starter building as an editable GLB.
This is a massing/concept model, not an architectural construction model.
"""
import os
import base64
import io
import httpx
import trimesh
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

load_dotenv()
app = FastAPI(title="NOVA AI ARCHITECT API", version="0.3.0")

# The Android WebView loads its UI from a local asset (origin: null).
# Allow cross-origin API calls; production deployments should restrict this
# list to the app's known web origin if a hosted web client is added.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

class DesignRequest(BaseModel):
    prompt: str = Field(min_length=5, max_length=4000)
    building_type: str = "Modern Villa"
    floors: str = "2"
    workspace: str = "Version 1 · AI Building Generator"

class DesignBrief(BaseModel):
    title: str
    prompt: str
    building_type: str
    floors: str
    workspace: str
    status: str

@app.get("/health")
def health():
    return {"status": "ok", "app": "NOVA AI ARCHITECT API", "version": "0.3.0"}

@app.post("/design-brief", response_model=DesignBrief)
def create_design_brief(req: DesignRequest):
    return DesignBrief(
        title="NOVA Project Brief", prompt=req.prompt,
        building_type=req.building_type, floors=req.floors,
        workspace=req.workspace, status="Brief created."
    )

@app.post("/generate-image")
async def generate_image(req: DesignRequest):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Image generation is not configured on the server.")
    model = os.getenv("OPENAI_IMAGE_MODEL", "").strip()
    if not model:
        raise HTTPException(
            status_code=503,
            detail="Set OPENAI_IMAGE_MODEL to a currently supported image model on the server."
        )
    prompt = (
        "Create a high-quality architectural concept visualization. "
        f"Building type: {req.building_type}. Floors: {req.floors}. "
        f"Design brief: {req.prompt}. Professional architectural composition, "
        "realistic materials and coherent proportions. Concept image only."
    )
    try:
        async with httpx.AsyncClient(timeout=180.0) as client:
            response = await client.post(
                "https://api.openai.com/v1/images/generations",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": model, "prompt": prompt, "n": 1, "size": "1024x1024"}
            )
        if response.status_code >= 400:
            raise HTTPException(status_code=502, detail="Image provider request failed. Check server access and billing.")
        encoded = response.json().get("data", [{}])[0].get("b64_json")
        if not encoded:
            raise HTTPException(status_code=502, detail="Image provider returned no image.")
        return {"status": "generated", "model": model, "mime_type": "image/png", "image_base64": encoded}
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Image generation timed out.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Could not connect to image provider.")

def add_box(scene, extents, translation, color):
    mesh = trimesh.creation.box(extents=extents)
    mesh.apply_translation(translation)
    mesh.visual.face_colors = color
    scene.add_geometry(mesh)

@app.post("/generate-3d-model")
def generate_3d_model(req: DesignRequest):
    """
    Creates a basic parametric villa massing model and returns editable GLB.
    The prompt is retained as project metadata but is not yet interpreted by AI.
    Open the GLB in Blender to inspect/edit geometry.
    """
    try:
        floors_text = str(req.floors).strip()
        floors = 2 if floors_text == "5+" else max(1, min(int(floors_text), 5))
    except ValueError:
        floors = 2

    scene = trimesh.Scene()
    # Building dimensions in metres (conceptual): 12m x 9m footprint, 3.2m per floor.
    width, depth, floor_h = 12.0, 9.0, 3.2
    wall_color = [224, 218, 202, 255]
    roof_color = [48, 49, 52, 255]
    glass_color = [75, 145, 175, 180]
    trim_color = [190, 150, 65, 255]

    # Floor slabs and main massing blocks
    for level in range(floors):
        z = floor_h * (level + 0.5)
        add_box(scene, [width, depth, floor_h], [0, 0, z], wall_color)
        # Front-facing window panels and entry accent; overlays are conceptual.
        for x in (-3.6, 0.0, 3.6):
            add_box(scene, [2.0, 0.12, 1.55], [x, -depth/2 - 0.08, z + 0.15], glass_color)
        add_box(scene, [1.5, 0.15, 2.35], [-0.2, -depth/2 - 0.10, z - 0.25], trim_color)

    # Flat roof slab and entry canopy
    total_h = floor_h * floors
    add_box(scene, [width + 0.5, depth + 0.5, 0.35], [0, 0, total_h + 0.18], roof_color)
    add_box(scene, [3.4, 1.8, 0.22], [0, -depth/2 - 0.95, 2.55], trim_color)

    # Ground platform
    add_box(scene, [width + 6, depth + 6, 0.15], [0, 0, -0.08], [115, 125, 105, 255])

    # Simple garden path slabs
    for i in range(4):
        add_box(scene, [1.2, 1.0, 0.08], [0, -depth/2 - 1.8 - i*1.05, 0.02], [175, 170, 155, 255])

    glb = scene.export(file_type="glb")
    if isinstance(glb, str):
        glb = glb.encode("utf-8")
    encoded = base64.b64encode(glb).decode("ascii")
    return {
        "status": "generated",
        "format": "glb",
        "filename": "nova_concept_building.glb",
        "editable_in": ["Blender", "other GLB-compatible 3D editors"],
        "note": "Parametric concept massing only. Prompt-to-geometry AI and detailed architectural components are not implemented.",
        "model_base64": encoded
    }


# Video generation job scaffold.
# A real provider adapter must be selected and implemented before this endpoint
# can submit paid video-generation jobs. No provider API is called by this scaffold.
from uuid import uuid4
from datetime import datetime, timezone
from typing import Dict

VIDEO_JOBS: Dict[str, dict] = {}

class VideoRequest(BaseModel):
    prompt: str = Field(min_length=5, max_length=4000)
    building_type: str = "Modern Villa"
    floors: str = "2"
    style: str = "Architectural cinematic flythrough"
    duration_seconds: int = Field(default=8, ge=4, le=20)

@app.post("/video/jobs")
def create_video_job(req: VideoRequest):
    provider_ready = os.getenv("VIDEO_PROVIDER_ADAPTER", "").strip().lower() == "configured"
    if not provider_ready:
        raise HTTPException(
            status_code=503,
            detail="Video generation provider is not configured. This endpoint is a job scaffold; no video has been generated."
        )
    # Deliberately stop here until a specific provider's official API contract,
    # consent, pricing and asynchronous job lifecycle are configured.
    raise HTTPException(
        status_code=501,
        detail="Video provider adapter is not implemented. No video job was submitted."
    )

@app.get("/video/jobs/{job_id}")
def get_video_job(job_id: str):
    job = VIDEO_JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Video job not found.")
    return job


# Cloud project sync (starter).
# Configure NOVA_SYNC_API_TOKEN on the server. This shared-token prototype is
# suitable for private testing only; production should use per-user OAuth/JWT.
import sqlite3
import json
from fastapi import Header
from datetime import datetime, timezone

SYNC_DB = os.getenv("NOVA_SYNC_DB", "nova_sync.sqlite3")
SYNC_TOKEN = os.getenv("NOVA_SYNC_API_TOKEN", "").strip()

class CloudSyncRequest(BaseModel):
    owner_id: str = Field(min_length=3, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    projects: list[dict] = Field(max_length=30)

def _sync_db():
    conn = sqlite3.connect(SYNC_DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS project_backups (
            owner_id TEXT PRIMARY KEY,
            payload TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    return conn

def _require_sync_token(authorization: str | None):
    if not SYNC_TOKEN:
        raise HTTPException(status_code=503, detail="Cloud sync is not configured. Set NOVA_SYNC_API_TOKEN on the server.")
    expected = "Bearer " + SYNC_TOKEN
    if authorization != expected:
        raise HTTPException(status_code=401, detail="Cloud sync authorization failed.")

@app.get("/sync/status")
def sync_status():
    return {"configured": bool(SYNC_TOKEN), "mode": "shared-token prototype",
            "note": "Production deployment should use individual user authentication."}

@app.put("/sync/projects")
def upload_cloud_projects(req: CloudSyncRequest, authorization: str | None = Header(default=None)):
    _require_sync_token(authorization)
    if len(json.dumps(req.projects, ensure_ascii=False)) > 1_000_000:
        raise HTTPException(status_code=413, detail="Backup is too large (1 MB limit).")
    now = datetime.now(timezone.utc).isoformat()
    conn = _sync_db()
    try:
        conn.execute(
            "INSERT INTO project_backups(owner_id,payload,updated_at) VALUES(?,?,?) "
            "ON CONFLICT(owner_id) DO UPDATE SET payload=excluded.payload, updated_at=excluded.updated_at",
            (req.owner_id, json.dumps(req.projects, ensure_ascii=False), now)
        )
        conn.commit()
    finally:
        conn.close()
    return {"status": "uploaded", "project_count": len(req.projects), "updated_at": now}

@app.get("/sync/projects/{owner_id}")
def download_cloud_projects(owner_id: str, authorization: str | None = Header(default=None)):
    _require_sync_token(authorization)
    if not re.fullmatch(r"[A-Za-z0-9_-]{3,80}", owner_id):
        raise HTTPException(status_code=400, detail="Invalid owner ID.")
    conn = _sync_db()
    try:
        row = conn.execute("SELECT payload,updated_at FROM project_backups WHERE owner_id=?", (owner_id,)).fetchone()
    finally:
        conn.close()
    if not row:
        return {"status": "empty", "projects": [], "updated_at": None}
    return {"status": "downloaded", "projects": json.loads(row[0]), "updated_at": row[1]}

