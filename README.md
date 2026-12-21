# Digital Twin Platform MVP

OSM 驱动的数字孪生场景生成平台原型，当前增加 Smart Tunnel Twin 三维资源加载 MVP。

## Smart Tunnel Twin MVP

当前第一阶段聚焦于：在同一个 CesiumJS 场景中加载和管理已有的 GLB 与 3D Tiles 数据。

- 本地文件或 URL 加载 GLB
- GLB 地理位置、姿态和缩放设置
- 通过 tileset.json URL 加载 3D Tiles
- 场景资源列表、显隐、定位和移除
- 基础场景主题切换

**方案文档与概念效果图：** [docs/SMART_TUNNEL_TWIN_MVP.md](docs/SMART_TUNNEL_TWIN_MVP.md)

注意：文档中的效果图是界面概念示意图，不是实际运行截图。GeoJSON 自动建模、雷视车辆跟踪等功能不属于当前 MVP。

## 原有平台说明

原有平台技术栈包括 FastAPI、OSMnx、GeoPandas、Vue 3、CesiumJS 和 Three.js。

- backend/：FastAPI 服务、OSM 数据下载、场景 JSON 生成
- frontend/：Vue 3 + CesiumJS 场景查看器
- scene-templates/：服务区、隧道、园区、桥梁模板
- themes/：真实写实、科技蓝、工业运维、白模工程、低多边形主题
- docker-compose.yml：PostGIS、Redis、MinIO 本地依赖

## 启动前端

~~~bash
cd frontend
npm install
npm run dev
~~~

## Smart Tunnel Twin 资源要求

- GLB：本地选择文件，或使用浏览器可访问的 URL。
- 3D Tiles：使用 tileset.json 的 HTTP/HTTPS URL，并确保其引用的子瓦片、纹理和元数据可以访问。
- 远程数据服务需要正确配置 CORS。

当前 MVP 只负责加载已有 GLB / 3D Tiles，不生成隧道几何，不接入雷视实时车辆数据。

## 原有后端启动

~~~bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
~~~

API 文档： http://localhost:8000/docs

## 原有 OSM API 流程

1. POST /api/projects 创建项目。
2. POST /api/osm/download 传入 GeoJSON Polygon 下载 OSM。
3. POST /api/generator/build 生成 scene.json。
4. GET /api/scenes/{project_id} 获取场景数据。

原有平台仍属于 MVP 工程骨架；工程级桥梁/隧道结构建模、真实 3D Tiles 切片流水线、任务队列、身份认证和生产级限流仍需后续开发。
