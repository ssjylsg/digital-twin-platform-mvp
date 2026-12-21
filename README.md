# Smart Tunnel Twin MVP

基于 Vue 3 + CesiumJS 的三维场景资源加载器。第一阶段聚焦于在同一场景中加载和管理已有的 GLB 与 3D Tiles 数据。

## 当前 MVP 范围

- CesiumJS 三维场景查看器。
- 加载本地 GLB 文件。
- 通过 URL 加载 GLB。
- 通过 tileset.json URL 加载 3D Tiles。
- GLB 地理位置参数：经度、纬度、高程。
- GLB 姿态与缩放参数：航向、俯仰、翻滚、缩放。
- 场景资源列表：选择、显隐、定位、移除、清空。
- 基础主题切换和加载状态提示。

## 当前不包含

- GeoJSON 自动生成隧道几何或 GLB。
- 雷视 WebSocket、车辆实时跟踪。
- 车辆模型匹配、车身换色和轨迹回放。
- 3D Tiles 数据生产、切片或转换。
- 用户、项目、权限和生产级资源存储。

## 技术栈

- Vue 3 + TypeScript + Vite
- CesiumJS（GLB 与 3D Tiles 在同一个 Cesium 场景中加载）
- Three.js 依赖暂时保留，MVP 加载器暂不需要它参与渲染

## 启动前端

~~~bash
cd frontend
npm install
npm run dev
~~~

## 加载 GLB

可以在左侧选择本地 .glb 文件，也可以输入浏览器可访问的 GLB URL。

GLB 需要设置经度、纬度、高程和姿态。GLB 本身通常不包含地理参考信息，模型原点、单位和正方向应先确认；如果模型不是按米建模，需要调整缩放值。

## 加载 3D Tiles

在左侧输入 tileset.json 的 HTTP/HTTPS URL，例如：

~~~text
http://localhost:8000/assets/tunnel/tileset.json
~~~

本地 3D Tiles 数据建议放在可通过 HTTP 访问的静态目录中，例如：

~~~text
frontend/public/assets/tunnel/
|-- tileset.json
|-- tile_0.b3dm
|-- tile_1.b3dm
|-- textures/
~~~

实际目录和文件名以数据集自身的 tileset.json 引用为准。不能只选择单个 tileset.json 文件后期待浏览器自动读取其本地相对路径；tileset 引用的子瓦片、纹理和其他资源都必须能通过 URL 访问。

## 数据服务注意事项

- 远程 GLB / 3D Tiles 服务需要允许浏览器跨域访问（CORS）。
- 如果数据服务需要鉴权，应通过受控代理或后端签发访问地址，不要把长期密钥写进前端。
- 3D Tiles 通常已在 tileset.json 的空间层级和变换中定义地理位置；加载后优先使用资源自身的空间参考。
- 若 3D Tiles 内容使用了当前 CesiumJS 版本不支持的扩展，需要先转换为兼容的数据格式或升级 CesiumJS。

## 版本边界

此 MVP 只负责加载、定位和管理已有的 GLB 与 3D Tiles 数据。隧道结构生成、GeoJSON 车道建模和车辆实时跟踪放在后续阶段。
