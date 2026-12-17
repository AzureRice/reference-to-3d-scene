# 从 Blender 场景到 Web 3D（Three.js）

交付物如果要在浏览器里实时看（Three.js / WebGL），从建模阶段就要按 Web 约束做，而不是做完再减面。核心桥梁是 **glTF 2.0 / .glb**。下面数字是**起始经验值**，不是硬指标；以目标设备实测与 `glb_report.py` 的统计为准。

## 1. 面数与预算（先量再减）

- 起始参考：近景主体 5k–50k 三角面；远景/背景 0.5k–2k；整场景尽量 < 30 万（移动端约减半）。最终看目标机帧率与绘制调用数。
- 减面：Decimate 从 1.0 慢慢降（0.5–0.7 往往是不明显损失细节的开始）；高模细节烤进**法线贴图**而不是留在几何里。
- 多精度：同一资产备高/中/低三档，在 Three.js 端用 `THREE.LOD()` 按距离切换（Blender 的 glTF 导出不会自动生成 Three LOD，要自己搭）。
- 大量重复件（瓦、柱、树、石）：Blender 里 linked duplicate 导出后仍是多个节点，Three.js 里用同一 geometry + material 建 `THREE.InstancedMesh` 才是真正把 draw call 合掉；或按材质合并几何。

## 2. UV 与变换

- 所有贴图都靠 UV。机械/硬表面用 Smart UV Project 快出；有机体手动标缝 Unwrap；UV 岛之间留 ≥4 px 边距防渗色；除对称共用贴图外别重叠。
- Blender 是 Z 朝上、+Y 朝前；glTF 导出默认 +Y Up，Blender 会自动转坐标，**不要手工再转一次**。
- 导出前应用**缩放与旋转**（Ctrl+A → Apply Scale / Rotation），避免非均匀缩放带进引擎。**不要**对带骨骼、形态键或父子层级的东西 Apply All Transforms，也不要求把 Location 归零（节点平移本来就随 glTF 导出）。
- 导出后在 Three.js 的坐标/朝向以实际加载为准，别只信导出面板。

## 3. 材质：Principled BSDF → glTF PBR

- 对应关系：Base Color → `baseColorFactor`/`baseColorTexture`；Metallic + Roughness → 一张 `metallicRoughnessTexture`（glTF 规范：**G = Roughness，B = Metallic**，R 不用）；Normal → `normalTexture`；Emission → `emissiveFactor`/`emissiveTexture`；AO → `occlusionTexture`。Three.js 的 `GLTFLoader` 会自动拆解，不用手动处理通道。
- Blender 里用 Principled BSDF 接好贴图即可；glTF 导出器会打包 metallic/roughness。复杂程序化节点（Noise/Voronoi/渐变）**必须烘焙**成位图：
  1. 引擎切 Cycles；选中物体；
  2. 新建 Image Texture 节点（不连线）并选中它作为烘焙目标；
  3. Bake：`Diffuse`（关 Direct/Indirect，只留 Color）→ Base Color；`Roughness` → Roughness；`Normal`（Space: **Tangent**）→ 法线；需要时 `Ambient Occlusion`；
  4. 法线图存 PNG/EXR（别用 JPEG，有损压缩会毁法线）；颜色图可 JPEG/PNG。
- 法线空间：默认切线空间，Three.js 同样默认；若烤成 Object Space 法线，Three.js 要设 `material.normalMapType = THREE.ObjectSpaceNormalMap`。
- 透明/自发光：透射和体积（云、烟、体积光）在 glTF/Three.js 里没有对应的体积渲染；Web 端要么用贴片动画/粒子近似，要么接受只做静帧渲染；别指望把体积云完整带进 glb。
- 色彩：Blender 色管控（AgX/Filmic）不会随 glb 导出；Three.js 端设 `renderer.outputColorSpace = THREE.SRGBColorSpace`，并按需配 `renderer.toneMapping`，用实拍/参考校准，别默认"会自动像 Blender"。

## 4. 导出配置（.glb）

- 生产用 `.glb`（单文件、少请求、材质/贴图/动画都在里面）。
- Blender → Export → glTF 2.0 关键项：
  - Format: **glTF Binary (.glb)**
  - Include: Selected Objects（只导目标）；Custom Properties（需要把自定义属性带到 JS 时）
  - Transform: **+Y Up**
  - Geometry: **Apply Modifiers**（用导出器的应用，别在场景里提前 Apply）；UV / Normals / Tangents / Vertex Colors；Loose Edges / Points 通常关；可开 Draco（需 `DRACOLoader` + 解码器文件；小场景可不开以省依赖）
  - Animation: Animations；有骨骼/形态键/多 Action 时勾 Skinning、Shape Keys、NLA Strips（每个 NLA Strip 成一个独立 AnimationClip，命名会成为 `clip.name`）
  - Images: 需自包含时选打包贴图（glb 内嵌）；想外挂 KTX2/WebP 再在 Three.js 端接 `KTX2Loader` 等
- 导出后立刻核对：`python scripts/glb_report.py scene.glb` 看三角面、贴图是否自包含、动画列表、是否用了 Draco/KTX2 扩展；大项目用 glTF Validator（Khronos 官方）再查 schema 错误。

## 5. Three.js 加载与灯光

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const loader = new GLTFLoader();
loader.load('/models/scene.glb', (gltf) => {
  const model = gltf.scene;
  model.traverse(n => { if (n.isMesh) { n.castShadow = true; n.receiveShadow = true; } });
  scene.add(model);
});
```
- Draco：`DRACOLoader` 设 `setDecoderPath('/draco/')`，再 `loader.setDRACOLoader(...)`；KTX2：`KTX2Loader` 设 `setTranscoderPath('/basis/').detectSupport(renderer)`，再 `loader.setKTX2Loader(...)`。两种解码器文件要随站点部署。
- 环境与灯：glTF 的 `KHR_lights_punctual` 只支持 Directional / Point / Spot；**Area 灯导不出去**。Web 端用 HDR 环境（`RGBELoader` + `PMREMGenerator.fromEquirectangular` → `scene.environment`，Poly Haven 等 CC0 HDRI）承担环境反射与底光，再在 Three.js 里补关键方向光/阴影；`renderer.shadowMap.enabled = true`，阴影贴图尺寸、bias、相机范围按场景调。

## 6. 动画：AnimationMixer

- `gltf.animations` 是 `AnimationClip[]`；用 `AnimationMixer(model)` 播放：`mixer.clipAction(clip).play()`，渲染循环里每帧 `mixer.update(delta)`。
- 动作切换用 `crossFadeTo`（先 `newAction.reset().play()` 再旧 action `crossFadeTo(newAction, duration, true)`），防止两段动画重叠。
- Blender 端把每个动作压成一条 NLA Strip（如 Idle / Walk / Run / Attack），导出 NLA Strips；Clip 名字就是 `clip.name`。
- 程序化动画（相机路径、爆炸、云流动）留在 Three.js/Blender 各自端，不要硬塞进 glb。

## 7. 从参考图到 Web 场景的工程衔接

- `build.py` 分阶段函数保持可用；网页交付时另加一个阶段：生成 LOD、烘焙贴图、导出 glb、跑 `glb_report.py` 与 `reference_compare.py`（导出的 glb 重新导回 Blender 或直接 Three.js 截图与主参考比对——**比对对象是 Web 实际渲染，不是 Blender 离线图**）。
- 建筑群/植被/瓦片等大量重复件：在生成时保留实例清单（位置、旋转、尺度、模板名），Web 端可以按清单用 InstancedMesh 重建；或导出合并后的静态场景。
- 体积云/雾在 Web 端用粒子/贴图/着色器近似时，把"真体积只用于静帧终稿"写清楚，别两套都声称 1:1。

## 8. 别照抄的点（检查结论）

- "Apply All Transforms + Location 归零"不是普适规范：会破坏蒙皮/形态键/层级；只 Apply Scale/Rotation，节点 Location 可保留。
- 面数预算不是固定标准，是经验起点；以目标设备实测和 `glb_report.py` 为准。
- `onBeforeCompile` 注入 shader 时，替换串要带空格：`'#include <begin_vertex>'`（文章里的 `'#include<begin_vertex>'` 匹配不上）；多材质变体要配 `material.customProgramCacheKey`。
- KTX2/Draco 都是"导出开了就得配解码器"，不是免费；三者（glb、KTX2、Draco）叠加时先验证加载链再谈体积收益。

## 9. 实时观感清单（自由镜头 / 无主参考时用，按交付目标取舍）

**资产与材质**

- 别全靠手搓纯色几何体：HDRI / 模型 / PBR 贴图优先用可商用许可的现成资产（Poly Haven CC0、ambientCG CC0；Quixel/Fab、Sketchfab 逐个查许可）。扫描高模要先重拓扑 / 减面再进 Web，不能直接把百万面扫描件丢进浏览器。参考图仍是造型唯一依据，现成资产只补材质与细节，不得引入与参考冲突的结构。
- 地形：多层噪声高度图（fBm 多 octave）→ 可选侵蚀模拟（水力 / 热侵蚀）→ 按高度 / 坡度 / 曲率写顶点色；别用一块平板。
- 草 / 树 / 石头：`InstancedMesh` 批量实例化，每实例随机旋转、缩放、轻微色差；风摆用顶点 shader 注入（`#include <begin_vertex>` + `customProgramCacheKey`）。
- 水面：自定义 shader（菲涅尔反射 + 两层法线波纹滚动 + 深浅色渐变），或用 `MeshPhysicalMaterial` 的透射参数；注意 Web 端开销。
- 天空：HDRI（`scene.background` + `scene.environment`）最省事；大气散射 shader 也行。体积云在 Web 端很贵：用分层 billboard / 程序化云 shader / 低步进 raymarch，按目标设备取舍，别假设 Blender 体积云能原样进 Three.js。

**光照与渲染**

- 优先 HDRI / PMREM 环境光（不是非 HDRI 不可：也可用场景生成环境）；three r155+ 灯光默认按物理量（lux / candela）取值，别沿用旧版经验强度。
- 色调映射：`renderer.toneMapping = THREE.ACESFilmicToneMapping` 或 `AgXToneMapping`（r181 两者都在）；设 `renderer.outputColorSpace = THREE.SRGBColorSpace`。
- 阴影：`PCFSoftShadowMap` / `VSMShadowMap`，调 shadow map 尺寸、bias 与相机范围；加方向主光、冷色补光、环境遮蔽，避免"实验室白炽灯 + 死黑"。
- AO：可用 `GTAOPass` 或 `SSAOPass`；也可在 Blender 里把 AO 烤进贴图，Web 端省一个 pass。

**后处理**（`three/addons/postprocessing/*`，r181 实测全部可导入）

- 常用链路：`RenderPass` → `GTAOPass` / `SSAOPass` → `UnrealBloomPass`（强度别过猛）→ `BokehPass`（景深）→ `OutputPass`。
- 色彩校正、轻微暗角、颗粒：`ShaderPass`；抗锯齿：`SMAAPass` 或 `FXAAShader`（经 `ShaderPass`），或直接开 renderer 的 `antialias: true`。
- `OutputPass` 负责色调映射与色彩空间输出，**放最后一步**，否则会被前面的 pass 二次处理；后处理每加一个 pass 都涨开销，移动端逐项取舍。
- 空气透视：`scene.fog = new THREE.FogExp2(color, density)` 最直接；高度雾（贴地浓、高处淡）要自定义 shader，内建 fog 做不到。

**构图与镜头**

- 无主参考或做自由展示镜头时：压低机位、加前景遮挡（草 / 石 / 枝）、控制 FOV、远景浅景深、留画面呼吸感，避免"上帝视角看几何体"的工程截图感。
- **有主参考时这套不生效**：机位、俯角、构图、明暗以主参考为唯一依据（例如要求近垂直俯视时，不能为了"电影感"擅自压机位）。

**参数别写死，量纲先算清**

- 景深焦点由 `lookAt` 或主体距离算；按"30m 处模糊不超过 N 像素"反推光圈/最大模糊。
- 风摆等乘过 `instanceMatrix` 的位移是实例局部单位，世界位移 = 局部 × 实例缩放；调参前先换算成米，和物体高度比（草尖位移建议 ≤ 草高 10%–15%）。
- 草 / 树 / 石用实例化时，贴图切边用 `alphaTest` 而非 `transparent: true`；黑底 atlas 要验 mipmap 后不成黑点；每个实例留随机旋转/缩放/色差，别千篇一律。
- 水面反射只取 HDRI 时不会出现本场景的树、山、云；岸线清晰度 = 覆盖范围 ÷ 数据像素数，先算分辨率再定数据尺寸。
- 验收、调试开关、动态帧差、性能实测与文档复核见同目录 `realtime-scene-qa.md`。

**本工作区验证环境**：`three-viewer/` 已装 three `0.181.2`（Node 经 DSH 运行时 `load_workspace_dependencies` 取得）；`node -e` 可验模块导入，Edge 可做 headless 截图，但最终比对以浏览器里实际渲染为准。
