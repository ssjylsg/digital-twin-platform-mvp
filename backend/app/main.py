import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import PROJECTS_DIR, OVERPASS_TIMEOUT
from app.schemas import ProjectCreate, OSMDownloadRequest, SceneBuildRequest
from app.services.osm_service import download_osm
from app.services.scene_service import build_scene

app = FastAPI(title="Digital Twin Platform API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def get_project_dir(project_id: str) -> Path:
    if not project_id or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in project_id):
        raise HTTPException(400, "invalid project_id")
    return PROJECTS_DIR / project_id

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/projects")
def create_project(req: ProjectCreate):
    pid = f"project_{len(list(PROJECTS_DIR.glob('project_*'))) + 1:04d}"
    pdir = get_project_dir(pid)
    pdir.mkdir(parents=True, exist_ok=True)
    record = {"project_id": pid, "name": req.name, "scene_type": req.scene_type, "polygon": req.polygon}
    (pdir / "project.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return record

@app.get("/api/projects")
def list_projects():
    result = []
    for folder in PROJECTS_DIR.glob("project_*"):
        file = folder / "project.json"
        if file.exists():
            result.append(json.loads(file.read_text(encoding="utf-8")))
    return result

@app.post("/api/osm/download")
def osm_download(req: OSMDownloadRequest):
    pdir = get_project_dir(req.project_id)
    if not pdir.exists():
        raise HTTPException(404, "project not found; create project first")
    try:
        return {"status": "completed", **download_osm(req.polygon, req.layers, pdir / "source" / "osm", OVERPASS_TIMEOUT)}
    except Exception as exc:
        raise HTTPException(502, f"OSM download failed: {exc}") from exc

@app.post("/api/generator/build")
def generate_scene(req: SceneBuildRequest):
    pdir = get_project_dir(req.project_id)
    if not pdir.exists():
        raise HTTPException(404, "project not found")
    try:
        return {"status": "completed", **build_scene(pdir, req.project_id, req.scene_type, req.theme_id)}
    except Exception as exc:
        raise HTTPException(500, f"scene generation failed: {exc}") from exc

@app.get("/api/scenes/{project_id}")
def get_scene(project_id: str):
    path = get_project_dir(project_id) / "output" / "scene.json"
    if not path.exists():
        raise HTTPException(404, "scene not generated")
    return json.loads(path.read_text(encoding="utf-8"))
