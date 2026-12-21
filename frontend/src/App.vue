<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from "vue";
import * as Cesium from "cesium";

interface GlbAsset {
  id: string;
  name: string;
  kind: "GLB";
  source: string;
  visible: boolean;
  entity: Cesium.Entity;
  objectUrl?: string;
  longitude: number;
  latitude: number;
  height: number;
  heading: number;
  pitch: number;
  roll: number;
  scale: number;
}

interface TilesetAsset {
  id: string;
  name: string;
  kind: "3D Tiles";
  source: string;
  visible: boolean;
  tileset: Cesium.Cesium3DTileset;
}

type SceneAsset = GlbAsset | TilesetAsset;

const viewerHost = ref<HTMLDivElement | null>(null);
const fileInput = ref<HTMLInputElement | null>(null);
const viewer = shallowRef<Cesium.Viewer | null>(null);
const assets = shallowRef<SceneAsset[]>([]);
const selectedAssetId = ref("");
const theme = ref("hologram");
const status = ref("等待加载模型资源");
const busy = ref(false);

const glbUrl = ref("");
const tilesetUrl = ref("");
const longitude = ref(108.9398);
const latitude = ref(34.3416);
const height = ref(0);
const heading = ref(0);
const pitch = ref(0);
const roll = ref(0);
const scale = ref(1);

const selectedAsset = computed(() =>
  assets.value.find((asset) => asset.id === selectedAssetId.value)
);

const themes = {
  hologram: { label: "全息科技蓝", background: "#071525", globe: "#10263b" },
  engineering: { label: "工程白模", background: "#dce5ec", globe: "#cbd7df" },
  industrial: { label: "工业深灰", background: "#202a33", globe: "#303d48" },
};

function applyTheme() {
  const currentViewer = viewer.value;
  if (!currentViewer) return;

  const selectedTheme = themes[theme.value as keyof typeof themes] ?? themes.hologram;
  currentViewer.scene.backgroundColor = Cesium.Color.fromCssColorString(selectedTheme.background);
  currentViewer.scene.globe.baseColor = Cesium.Color.fromCssColorString(selectedTheme.globe);
}

function createAssetId() {
  return "asset-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 8);
}

function nameFromUrl(url: string, fallback: string) {
  try {
    const path = new URL(url, window.location.href).pathname;
    const name = path.split("/").filter(Boolean).pop();
    return name ? decodeURIComponent(name) : fallback;
  } catch {
    return fallback;
  }
}

function refreshAssetList() {
  assets.value = [...assets.value];
}

function selectAsset(asset: SceneAsset) {
  selectedAssetId.value = asset.id;
}

function toggleAssetVisibility(asset: SceneAsset) {
  asset.visible = !asset.visible;
  if (asset.kind === "GLB") {
    asset.entity.show = asset.visible;
  } else {
    asset.tileset.show = asset.visible;
  }
  refreshAssetList();
}

function removeAsset(asset: SceneAsset) {
  const currentViewer = viewer.value;
  if (currentViewer) {
    if (asset.kind === "GLB") {
      currentViewer.entities.remove(asset.entity);
      if (asset.objectUrl) URL.revokeObjectURL(asset.objectUrl);
    } else {
      currentViewer.scene.primitives.remove(asset.tileset);
    }
  }

  assets.value = assets.value.filter((item) => item.id !== asset.id);
  if (selectedAssetId.value === asset.id) {
    selectedAssetId.value = assets.value[0]?.id ?? "";
  }
  status.value = "已移除：" + asset.name;
}

function clearAllAssets() {
  for (const asset of [...assets.value]) {
    removeAsset(asset);
  }
  status.value = "场景资源已清空";
}

async function addGlb(source: string, name: string, objectUrl?: string) {
  const currentViewer = viewer.value;
  if (!currentViewer) return;

  const position = Cesium.Cartesian3.fromDegrees(
    longitude.value,
    latitude.value,
    height.value
  );
  const hpr = new Cesium.HeadingPitchRoll(
    Cesium.Math.toRadians(heading.value),
    Cesium.Math.toRadians(pitch.value),
    Cesium.Math.toRadians(roll.value)
  );
  const orientation = Cesium.Transforms.headingPitchRollQuaternion(position, hpr);

  const entity = currentViewer.entities.add({
    id: createAssetId(),
    name,
    position,
    orientation,
    model: {
      uri: source,
      scale: scale.value,
      minimumPixelSize: 24,
      maximumScale: 10000,
    },
  });

  const asset: GlbAsset = {
    id: entity.id,
    name,
    kind: "GLB",
    source,
    visible: true,
    entity,
    objectUrl,
    longitude: longitude.value,
    latitude: latitude.value,
    height: height.value,
    heading: heading.value,
    pitch: pitch.value,
    roll: roll.value,
    scale: scale.value,
  };

  assets.value = [...assets.value, asset];
  selectedAssetId.value = asset.id;
  status.value = "GLB 已加入场景：" + name;

  const cameraHeight = Math.max(80, Math.abs(scale.value) * 60);
  currentViewer.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(
      longitude.value,
      latitude.value,
      height.value + cameraHeight
    ),
    orientation: {
      heading: Cesium.Math.toRadians(heading.value),
      pitch: Cesium.Math.toRadians(-25),
      roll: 0,
    },
    duration: 0.8,
  });
}

async function loadGlbFromUrl() {
  const source = glbUrl.value.trim();
  if (!source) {
    status.value = "请先填写 GLB 文件 URL";
    return;
  }

  try {
    await addGlb(source, nameFromUrl(source, "GLB 模型"));
  } catch (error) {
    status.value = "GLB 加载失败：" + getErrorMessage(error);
  }
}

function openGlbFilePicker() {
  fileInput.value?.click();
}

async function handleGlbFileSelect(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  input.value = "";

  if (!file) return;
  if (!file.name.toLowerCase().endsWith(".glb")) {
    status.value = "请选择 .glb 文件";
    return;
  }

  const objectUrl = URL.createObjectURL(file);
  try {
    await addGlb(objectUrl, file.name, objectUrl);
  } catch (error) {
    URL.revokeObjectURL(objectUrl);
    status.value = "本地 GLB 加载失败：" + getErrorMessage(error);
  }
}

async function loadTileset() {
  const currentViewer = viewer.value;
  const source = tilesetUrl.value.trim();

  if (!currentViewer) return;
  if (!source) {
    status.value = "请填写 3D Tiles 的 tileset.json 地址";
    return;
  }

  busy.value = true;
  status.value = "正在读取 3D Tiles：" + source;

  try {
    const tileset = await Cesium.Cesium3DTileset.fromUrl(source, {
      maximumScreenSpaceError: 16,
    });

    currentViewer.scene.primitives.add(tileset);

    const asset: TilesetAsset = {
      id: createAssetId(),
      name: nameFromUrl(source, "3D Tiles 场景"),
      kind: "3D Tiles",
      source,
      visible: true,
      tileset,
    };

    assets.value = [...assets.value, asset];
    selectedAssetId.value = asset.id;
    status.value = "3D Tiles 已加载：" + asset.name;

    try {
      await currentViewer.zoomTo(tileset);
    } catch {
      status.value = "3D Tiles 已加入场景，但自动定位失败；请检查数据的空间范围";
    }
  } catch (error) {
    status.value = "3D Tiles 加载失败：" + getErrorMessage(error);
  } finally {
    busy.value = false;
  }
}

function flyToAsset(asset: SceneAsset) {
  const currentViewer = viewer.value;
  if (!currentViewer) return;

  if (asset.kind === "3D Tiles") {
    void currentViewer.zoomTo(asset.tileset);
    return;
  }

  currentViewer.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(
      asset.longitude,
      asset.latitude,
      asset.height + Math.max(80, Math.abs(asset.scale) * 60)
    ),
    orientation: {
      heading: Cesium.Math.toRadians(asset.heading),
      pitch: Cesium.Math.toRadians(-25),
      roll: 0,
    },
    duration: 0.8,
  });
}

function getErrorMessage(error: unknown) {
  if (error instanceof Error) return error.message;
  return String(error);
}

onMounted(() => {
  if (!viewerHost.value) return;

  const cesiumViewer = new Cesium.Viewer(viewerHost.value, {
    animation: false,
    timeline: false,
    baseLayerPicker: false,
    geocoder: false,
    homeButton: false,
    sceneModePicker: false,
    navigationHelpButton: false,
    fullscreenButton: true,
    infoBox: false,
    selectionIndicator: false,
    shouldAnimate: true,
  });

  viewer.value = cesiumViewer;
  cesiumViewer.scene.globe.depthTestAgainstTerrain = false;
  cesiumViewer.scene.postProcessStages.fxaa.enabled = true;
  cesiumViewer.camera.setView({
    destination: Cesium.Cartesian3.fromDegrees(108.9398, 34.3416, 45000),
    orientation: {
      heading: 0,
      pitch: Cesium.Math.toRadians(-40),
      roll: 0,
    },
  });
  applyTheme();
});

onBeforeUnmount(() => {
  for (const asset of assets.value) {
    if (asset.kind === "GLB" && asset.objectUrl) {
      URL.revokeObjectURL(asset.objectUrl);
    }
  }

  if (viewer.value && !viewer.value.isDestroyed()) {
    viewer.value.destroy();
  }
  viewer.value = null;
});
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand">
        <span class="brand-mark">ST</span>
        <div>
          <strong>SMART TUNNEL TWIN</strong>
          <small>三维场景资源加载 MVP</small>
        </div>
      </div>
      <div class="topbar-actions">
        <span class="top-status"><i></i> 3D 场景引擎就绪</span>
        <label class="theme-control">
          <span>场景主题</span>
          <select v-model="theme" @change="applyTheme">
            <option v-for="(item, key) in themes" :key="key" :value="key">
              {{ item.label }}
            </option>
          </select>
        </label>
      </div>
    </header>

    <main class="workspace">
      <aside class="panel left-panel">
        <div class="panel-heading">
          <div>
            <span class="eyebrow">ASSET IMPORT</span>
            <h2>资源加载</h2>
          </div>
          <span class="step-mark">01</span>
        </div>

        <section class="form-section">
          <div class="section-title">
            <span class="format-icon glb-icon">GLB</span>
            <div>
              <strong>加载 GLB 模型</strong>
              <small>单体模型 / 隧道模型 / 设备模型</small>
            </div>
          </div>

          <label class="field-label">模型 URL</label>
          <input
            v-model="glbUrl"
            class="text-input"
            type="url"
            placeholder="https://example.com/model.glb"
          />
          <button class="button primary full" :disabled="!glbUrl.trim()" @click="loadGlbFromUrl">
            从 URL 加载 GLB
          </button>
          <button class="button secondary full" @click="openGlbFilePicker">
            选择本地 GLB 文件
          </button>
          <input
            ref="fileInput"
            class="hidden-input"
            type="file"
            accept=".glb,model/gltf-binary"
            @change="handleGlbFileSelect"
          />

          <div class="subsection-title">模型地理定位与姿态</div>
          <div class="field-grid">
            <label>
              <span>经度</span>
              <input v-model.number="longitude" class="text-input" type="number" step="0.000001" />
            </label>
            <label>
              <span>纬度</span>
              <input v-model.number="latitude" class="text-input" type="number" step="0.000001" />
            </label>
            <label>
              <span>高程 (m)</span>
              <input v-model.number="height" class="text-input" type="number" step="1" />
            </label>
            <label>
              <span>缩放</span>
              <input v-model.number="scale" class="text-input" type="number" min="0.001" step="0.1" />
            </label>
            <label>
              <span>航向 (°)</span>
              <input v-model.number="heading" class="text-input" type="number" step="1" />
            </label>
            <label>
              <span>俯仰 (°)</span>
              <input v-model.number="pitch" class="text-input" type="number" step="1" />
            </label>
            <label>
              <span>翻滚 (°)</span>
              <input v-model.number="roll" class="text-input" type="number" step="1" />
            </label>
          </div>
          <p class="helper-text">GLB 默认放置在西安坐标附近。根据模型原点和朝向调整定位参数。</p>
        </section>

        <section class="form-section">
          <div class="section-title">
            <span class="format-icon tiles-icon">3D</span>
            <div>
              <strong>加载 3D Tiles</strong>
              <small>倾斜摄影 / 城市模型 / 实景三维</small>
            </div>
          </div>
          <label class="field-label">tileset.json URL</label>
          <input
            v-model="tilesetUrl"
            class="text-input"
            type="url"
            placeholder="/assets/tiles/tunnel/tileset.json"
          />
          <button class="button primary full" :disabled="busy || !tilesetUrl.trim()" @click="loadTileset">
            {{ busy ? "正在加载..." : "加载 3D Tiles" }}
          </button>
          <p class="helper-text">
            3D Tiles 需要通过 HTTP 地址访问 tileset.json，且其引用的子瓦片、纹理等文件必须能正常访问。
          </p>
        </section>

        <div class="panel-footnote">
          当前版本只负责加载和管理已有模型，不生成 GLB、不转换 GeoJSON。
        </div>
      </aside>

      <section class="scene-panel">
        <div ref="viewerHost" class="cesium-host"></div>
        <div class="scene-toolbar">
          <div class="scene-title">
            <span class="live-dot"></span>
            <div>
              <strong>三维场景视图</strong>
              <small>CesiumJS · GLB · 3D Tiles</small>
            </div>
          </div>
          <div class="scene-count">已加载资源 <b>{{ assets.length }}</b></div>
        </div>
        <div v-if="assets.length === 0" class="empty-hint">
          <div class="empty-cube">◇</div>
          <strong>等待加载三维资源</strong>
          <span>从左侧加载 GLB 模型或 3D Tiles 数据</span>
        </div>
      </section>

      <aside class="panel right-panel">
        <div class="panel-heading">
          <div>
            <span class="eyebrow">SCENE CONTENTS</span>
            <h2>场景资源</h2>
          </div>
          <button class="text-button" :disabled="assets.length === 0" @click="clearAllAssets">清空</button>
        </div>

        <div v-if="assets.length === 0" class="empty-list">
          <span class="empty-list-icon">▧</span>
          <strong>暂无场景资源</strong>
          <small>加载成功的模型会显示在这里</small>
        </div>

        <div v-else class="asset-list">
          <div
            v-for="asset in assets"
            :key="asset.id"
            class="asset-card"
            :class="{ active: selectedAssetId === asset.id }"
            @click="selectAsset(asset)"
          >
            <div class="asset-card-main">
              <span class="asset-type" :class="asset.kind === 'GLB' ? 'glb-tag' : 'tiles-tag'">
                {{ asset.kind === "GLB" ? "GLB" : "3DT" }}
              </span>
              <div class="asset-name">
                <strong :title="asset.name">{{ asset.name }}</strong>
                <small>{{ asset.kind }}</small>
              </div>
            </div>
            <div class="asset-actions">
              <button
                class="icon-button"
                :title="asset.visible ? '隐藏资源' : '显示资源'"
                @click.stop="toggleAssetVisibility(asset)"
              >
                {{ asset.visible ? "◉" : "○" }}
              </button>
              <button class="icon-button danger" title="移除资源" @click.stop="removeAsset(asset)">×</button>
            </div>
          </div>
        </div>

        <section v-if="selectedAsset" class="inspector">
          <div class="inspector-heading">
            <span class="eyebrow">PROPERTIES</span>
            <h3>属性检查器</h3>
          </div>
          <div class="property-row">
            <span>资源名称</span>
            <strong>{{ selectedAsset.name }}</strong>
          </div>
          <div class="property-row">
            <span>资源类型</span>
            <strong>{{ selectedAsset.kind }}</strong>
          </div>
          <template v-if="selectedAsset.kind === 'GLB'">
            <div class="property-row">
              <span>经度 / 纬度</span>
              <strong>{{ selectedAsset.longitude.toFixed(6) }}, {{ selectedAsset.latitude.toFixed(6) }}</strong>
            </div>
            <div class="property-row">
              <span>高程</span>
              <strong>{{ selectedAsset.height }} m</strong>
            </div>
            <div class="property-row">
              <span>模型缩放</span>
              <strong>{{ selectedAsset.scale }}</strong>
            </div>
          </template>
          <div class="property-source">
            <span>数据来源</span>
            <code>{{ selectedAsset.source }}</code>
          </div>
          <button class="button secondary full" @click="flyToAsset(selectedAsset)">定位到资源</button>
        </section>

        <section class="status-section">
          <span class="eyebrow">LOADING STATUS</span>
          <p>{{ status }}</p>
        </section>
      </aside>
    </main>
  </div>
</template>
