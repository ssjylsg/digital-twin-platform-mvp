<script setup lang="ts">
import { onMounted, ref } from "vue";
import * as Cesium from "cesium";
const theme = ref("realistic");
const status = ref("等待加载场景");
const projectId = ref("project_0001");
let viewer: Cesium.Viewer;
const themes: Record<string, {name:string,bg:string}> = {
  realistic:{name:"真实写实",bg:"#87a9c2"},
  futuristic:{name:"科技蓝",bg:"#06152b"},
  industrial:{name:"工业运维",bg:"#252d36"},
  engineering:{name:"白模工程",bg:"#dce1e5"},
  low_poly:{name:"低多边形",bg:"#a9c8c0"}
};
function applyTheme() {
  if (viewer) viewer.scene.backgroundColor = Cesium.Color.fromCssColorString(themes[theme.value].bg);
}
async function loadScene() {
  try {
    const response = await fetch(`http://localhost:8000/api/scenes/${projectId.value}`);
    if (!response.ok) throw new Error("场景不存在：请先创建项目、下载 OSM 并生成场景");
    const data = await response.json();
    status.value = `已读取 ${data.statistics.object_count} 个地理对象。`;
  } catch (error: any) { status.value = error.message; }
}
onMounted(() => {
  viewer = new Cesium.Viewer("cesiumContainer", {animation:false,timeline:false,baseLayerPicker:false,geocoder:false,sceneModePicker:false});
  viewer.camera.setView({destination:Cesium.Cartesian3.fromDegrees(103.82,1.31,4500)});
  applyTheme();
});
</script>
<template>
<div class="shell">
  <header><strong>数字孪生自动生成平台</strong><div><select v-model="theme" @change="applyTheme"><option v-for="(t,k) in themes" :key="k" :value="k">{{t.name}}</option></select><button @click="loadScene">加载场景</button></div></header>
  <main><aside><h3>场景资源树</h3><div class="status">项目：{{projectId}}</div><div class="status">道路 / 建筑 / 设施</div><div class="status">桥梁 / 隧道 / 绿化</div><p>通过后端 API 下载 OSM 数据并生成 scene.json。</p></aside>
  <section class="viewer"><div id="cesiumContainer"></div></section>
  <aside class="right"><h3>属性检查器</h3><div class="status">{{status}}</div><h3>当前主题</h3><p>{{themes[theme].name}}</p><p>当前为基础主题切换示例；完整渲染需进一步接入 3D Tiles 样式、Three.js 材质覆盖与后处理。</p></aside></main>
</div>
</template>