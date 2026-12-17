# Blender 场景工程：六阶段与门禁

Blender 无头调用：`"<blender-install>/blender.exe" -b --factory-startup --python build.py -- preview`（先 `--version` 确认可用）。脚本用 Blender 自带 Python（`bpy`/`bmesh`/`mathutils`）；图像对比与审计用带 Pillow 的系统 Python（`python` / `python3`，先确认 Pillow 可用）。

## 项目骨架

```
build.py           唯一真相源（-- preview|final）
refs/ + refs/INDEX.md
SPEC.md  PROMPT.md  ITERATIONS.md
renders/           预览、终稿、cmp_side.png / cmp_overlay.png / cmp_diff.png
audit.json
```

`build.py` 约定：
- 固定 `SEED`，所有随机只用 `random.Random(SEED)` 派生的子 seed 或 hash 派生；写进 blend 的 custom property。
- 分阶段函数，按顺序调用：`check_env()` → `build_terrain()` → `build_subject()` → `build_architecture()` → `build_atmosphere()` → `setup_cameras()` → `setup_render()`。
- `preview` 只降分辨率/采样/体积步进；不删资产、不改相机。`final` 出 1920×1080 与 2×。
- 每个大件放进独立 Collection（`Island`、`Statue`、`Architecture_<type>`、`Clouds`、`Lights`、`Cameras`），对象名带前缀。
- 结尾保存 `.blend` 并打印统计（对象数/面数/随机种子）。

## 1. 环境检查

```python
import bpy
print(bpy.app.version_string, bpy.context.scene.render.engine)
```
- 看引擎/设备/显存、磁盘空间、脚本依赖；写入 `ITERATIONS.md` 或 `audit.json`。
- 确认预览设置：960×540、低采样、体积步进放宽；确认正式设置：1920×1080 + 2×、Cycles 降噪。

## 2. 地形 / 岛体 blockout

- 从 `SPEC.md` 拿尺度（水月观音：直径约 200m），先做低模体块（圆柱/球体变形 + 不规则位移），不要细节。
- 相机先按主参考摆：估算方位角/俯角/等效焦距；用 `look_at`。把相机设成场景相机，渲染 blockout。
- 门禁：`reference_compare.py --ref refs/main.png --render renders/blockout.png --out renders/cmp_blockout --modes side overlay diff`，实际看图：岛体在画面中的位置/占比/轮廓是否对上；不对就改相机或体块，直到对上。

## 3. 主体 / 雕像对齐

顺序：体量（大块面）→ 轮廓特征（冠饰、肩臂、衣褶的剪影）→ 表面细节（雕刻起伏）。
- 用布尔/体块搭姿态；重要特征单独子对象便于调；用 remesh / subsurf / displace 做雕刻起伏。
- 材质：浅色风化石灰岩——暖灰米色基色（不要纯白）、Noise/Voronoi 细节 bump、轻微粗糙度变化，避免塑料高光。
- 每轮渲染跟主参考并排看位置、朝向、占比；记录差值（几度/几米/占画面比例）。
- 门禁：侧视/主视叠图下轮廓不越界、位置对。

## 4. 建筑 / 资产生成（构件 → 模板 → 组合 → 实例）

通用流程（换成目标文化的构件即可）：
1. **标准构件**（mesh 生成函数，bmesh 为主）：瓦垄、斗拱、柱梁开间、脊兽、栏杆、城墙段等；写 `make_<component>(params)`。
2. **参数化模板**：用构件拼出 10 类单体（门厅/主殿/厢房/楼阁/凉亭/门楼/高台殿/十字脊抱厦殿/钟鼓楼/连廊院）；每个模板有开间数、进深、层数、屋顶类型参数。
3. **院落组合**：模板生成院落单元（主殿+厢房+门+院墙）。
4. **群落实例**：
   - 岛缘：沿岛轮廓布线生成闭合城墙带（环向分布 + 法向朝向）。
   - 中环：`poisson_disk(count=12..16, min_dist=...)` 布点院落，避开城墙带与北缘留空区。
   - 核心：高台对称区 + 少量楼阁。
   - 每个实例独立或 linked duplicate；固定 seed 取朝向与模板变体；记数量。
- 门禁：实例数量/分布与 SPEC 对照；渲染建筑视角检查；不出现建筑压到雕像留空区。

## 5. 云海 / 大气 / 光照 / 材质

### 体积云（真三维）
- 用封闭的体网格（大立方/球/圆柱区域）加 Volume 材质；不要用平面贴图/卡片。
- 节点（Cycles）：Principled Volume（或 Volume Scatter）密度 = 大尺度 Noise（scale ≈ 0.01–0.03，控制云团/云层分布）与中尺度 Noise（scale ≈ 0.08–0.2，细节）相乘或混合 → Map Range/ColorRamp 压出云的空隙。基色冷白略偏蓝灰，吸收少量。
- 分层：`Cloud_Sea`（左侧大体积，填满左半画面）、`Cloud_Flow`（贴岛小体积/多个球团，吞没岛缘并半掩雕像下部）、`Cloud_Low`（城市内部低云空隙）。各用不同 Noise 坐标/尺度与 seed。
- 材质要避免均匀白毯：各层给不同密度范围（例如 0.01–0.08），噪声阈值拉出团块感。
- 性能：预览降低体积步进/采样（如 samples 16，体积步进 0.5–1.0）；正式用 Cycles + 降噪（OptiX/OIDN 看设备），1920×1080。
- 渲染边界：噪声体积不会直接产生"雾"的物理感如果密度太低——宁大密度 + 少体积，别堆薄雾。

### 光照
- 主光：大面积柔和（大尺度 Area 或 Sun 带 angle），左上方；色温中性偏冷。
- 环境：低强度冷色（灰蓝）World，提供暗部层次；避免死黑。
- 必要时加边缘光/轮廓光，但主参考优先。
- 色彩管理：AgX/Filmic，按参考色板校正曝光。

### 材质色板
按 `SPEC.md` 取 4–6 个主色（瓦/梁/柱/墙/石/云）；用 Principled BSDF，粗糙度 0.6–0.9，石/瓦加轻微 bump。

## 6. 渲染检查与迭代

- 相机：主视角（`Cam_Main`）、建筑视角、雕像视角、顶部检查（`Cam_Top`）——四台都建。
- 每轮主渲染后跑：
  ```
  python reference_compare.py --ref refs/main.png --render renders/main_vN.png --out renders/cmp_vN --modes side overlay diff
  ```
  出三张图并**实际打开看**（叠加看构图偏差，差分看亮暗/色偏）。
- 在 `ITERATIONS.md` 记录：轮次、改了什么、为什么、对比结论、下一步；差异没解决不许宣布完成。
- 收尾：`renders/main_2x.png`（3840×2160）；`blender_audit.py` 体检；`build.py` 可干净重跑。

## 审计（`scripts/blender_audit.py`）

在 .blend 上跑：
```
blender -b scene.blend --python blender_audit.py -- --out audit.json
```
检查引擎/分辨率/采样、Collection/对象/面数、材质与图像节点、体积材质存在、**是否有 Image Texture 指向参考图/外部图片**（假 3D 红线）、相机列表；输出 JSON 与摘要行。

## 常见坑

- 相机朝向用 `(target - loc).to_track_quat('-Z','Y')`，别手调欧拉角。
- 体积体积太大且步进太高会糊；先在预览定阈值，终值前再提采样。
- Poisson Disk 放不下就放宽 `min_dist` 或减数量，不要硬凑重叠。
- 外部贴图会让场景脱离可复现性；宁可程序化材质。
- 建筑实例共用网格时注意每个对象做 Collection 链接（`coll.objects.link` 而不是仅 `scene.collection`）。
