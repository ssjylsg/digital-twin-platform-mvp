import json
from pathlib import Path
import osmnx as ox
from shapely.geometry import shape
TAGS = {
 'buildings': {'building': True}, 'roads': {'highway': True},
 'facilities': {'amenity': ['parking','fuel','charging_station','restaurant','toilets','cafe','fast_food']},
 'green': {'leisure': True, 'landuse': ['grass','forest','recreation_ground','meadow'], 'natural': ['tree','wood','scrub']},
 'water': {'waterway': True, 'natural': ['water']}, 'bridges': {'bridge': True}, 'tunnels': {'tunnel': True}}
def download_osm(polygon_geojson: dict, layers: list[str], output_dir: Path, timeout: int=180) -> dict:
    polygon=shape(polygon_geojson)
    if polygon.geom_type not in ('Polygon','MultiPolygon') or polygon.is_empty: raise ValueError('polygon must be a non-empty Polygon or MultiPolygon')
    output_dir.mkdir(parents=True, exist_ok=True); ox.settings.use_cache=True; ox.settings.log_console=True; ox.settings.requests_timeout=timeout
    report={'counts':{},'files':{},'crs':'EPSG:4326'}
    for layer in layers:
        if layer not in TAGS: continue
        gdf=ox.features_from_polygon(polygon,tags=TAGS[layer]); report['counts'][layer]=int(len(gdf))
        if gdf.empty: continue
        gdf=gdf.reset_index()
        if gdf.crs is None: gdf=gdf.set_crs('EPSG:4326')
        gpkg=output_dir/f'{layer}.gpkg'; geojson=output_dir/f'{layer}.geojson'
        gdf.to_file(gpkg,driver='GPKG'); gdf.to_crs('EPSG:4326').to_file(geojson,driver='GeoJSON')
        report['files'][layer]={'gpkg':str(gpkg),'geojson':str(geojson)}
    (output_dir/'download_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return report
