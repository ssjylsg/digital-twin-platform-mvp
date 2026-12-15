# Digital Twin Platform MVP

OSM 驱动的数字孪生场景生成 MVP。

**技术栈**：FastAPI、OSMnx、GeoPandas、Vue 3、CesiumJS、Three.js。

## 项目结构

- `backend/`：FastAPI 服务、OSM 数据下载、场景 JSON 生成
- `frontend/`：Vue 3 + CesiumJS 场景查看器与主题切换
- `scene-templates/`：服务区、隧道、园区、桥梁模板
- `themes/`：真实写实、科技蓝、工业运维、白模工程、低多边形主题
- `docker-compose.yml`：PostGIS、Redis、MinIO 本地依赖

## 启动后端

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API 文档： http://localhost:8000/docs

## 启动前端

```bash
cd frontend
npm install
npm run dev
```

## API 流程

1. `POST /api/projects` 创建项目。
2. `POST /api/osm/download` 传入 GeoJSON Polygon 下载 OSM。
3. `POST /api/generator/build` 生成 `scene.json`。
4. `GET /api/scenes/{project_id}` 获取场景数据。

## 当前版本边界

这是 MVP 工程骨架：支持 OSM 图层下载、GeoPackage/GeoJSON 落盘、场景对象 JSON 生成及基础 Cesium 页面和主题切换。尚未包含工程级桥梁/隧道结构建模、真实 3D Tiles 切片流水线、任务队列、身份认证和生产级限流。Three.js GLB 设备模型叠加、完整材质风格系统仍需进一步接入。

公共 Overpass 服务存在频率和容量限制；大范围生产下载建议使用 Geofabrik PBF 或自建 Overpass。遵守 OSM ODbL 署名和适用的共享要求。部署前请修改 Docker Compose 中的默认密码。
