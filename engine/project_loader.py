import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_json(relative_path):
    path = ROOT / relative_path
    if not path.is_file():
        raise FileNotFoundError(f"Missing file: {relative_path}")
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)

def load_project(project_id):
    registry = read_json("projects/registry.json")
    item = next((p for p in registry.get("projects", []) if p.get("id") == project_id), None)
    if not item:
        raise ValueError(f"Project not registered: {project_id}")
    if not item.get("enabled", False):
        raise ValueError(f"Project disabled: {project_id}")
    config = read_json(item["config"])
    content = read_json(item["content"])
    keywords = read_json(item["keywords"])
    if config.get("project_id") != project_id:
        raise ValueError("Project ID mismatch.")
    return config, content, keywords
