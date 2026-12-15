import json
from pathlib import Path
import geopandas as gpd
from shapely.geometry import mapping

def as_float(value):
    if value is None:
        return None
    try:
        return float(str(value).lower().replace("meters", "").replace("meter", "").replace("m", "").strip())
    except (TypeError, ValueError):
        return None

def estimate_building_height(tags: dict) -> tuple[float, bool]:
    height = as_float(tags.get("height"))
    if height and height > 0:
        return height, False
    levels = as_float(tags.get("building:levels"))
    if levels and levels > 0:
        return levels * 3.2, True
    return 8.0, True

def build_scene(project_dir: Path, project_id: str, scene_type: str, theme_id: str) -> dict:
    source_dir = project_dir / "source" / "osm"
    output_dir = project_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    objects = []
    layers = ["buildings", "roads", "facilities", "green", "water", "bridges", "tunnels"]
    for layer in layers:
        path = source_dir / f"{layer}.geojson"
        if not path.exists():
            continue
        gdf = gpd.read_file(path)
        for idx, row in gdf.iterrows():
            geom = row.geometry
            if geom is None:
                continue
            props = {k: v for k, v in row.drop(labels=["geometry"]).to_dict().items() if v is not None}
            if layer == "buildings":
                height, estimated = estimate_building_height(props)
                props["generated_height_m"] = height
                props["height_is_estimated"] = estimated
            props["source_layer"] = layer
            objects.append({
                "object_id": f"{props.get('element', 'feature')}/{props.get('id', idx)}",
                "source": "OpenStreetMap",
                "geometry_type": geom.geom_type,
                "geometry": mapping(geom),
                "properties": props
            })
    scene = {
        "schema_version": "1.0", "project_id": project_id,
        "scene_type": scene_type, "theme_id": theme_id,
        "crs": "EPSG:4326", "generator": "digital-twin-mvp",
        "objects": objects, "statistics": {"object_count": len(objects)}
    }
    target = output_dir / "scene.json"
    target.write_text(json.dumps(scene, ensure_ascii=False, default=str), encoding="utf-8")
    return {"scene_file": str(target), "object_count": len(objects)}
