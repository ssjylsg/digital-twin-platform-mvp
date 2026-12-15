from pathlib import Path
import os
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv('DT_DATA_DIR', BASE_DIR / 'data'))
PROJECTS_DIR = DATA_DIR / 'projects'
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
OVERPASS_TIMEOUT = int(os.getenv('OSM_TIMEOUT', '180'))
