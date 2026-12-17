---
name: reference-to-3d-scene
description: Use when the user wants a 3D scene or complex model built from an idea or reference images (concept scene, landmark, statue, architecture, island, environment art; 场景/建筑/雕像/概念建模/参考还原), or hands over a reference image or a detailed art-direction prompt to realize as a Blender Python scene with final stills — or as a real-time Three.js game-background art asset (插画风参考图/手绘墨线/toon 平涂/风格化着色器/游戏标题背景/过场背景/动态粒子/竖屏转 16:9 横屏/Three.js 实时场景/无头截图迭代). Covers reference image research (global/multi-angle/asset diagrams), crop-and-color-stat reference study, writing a detailed scene prompt, scripted Blender build or procedural Three.js build, and the side-by-side/overlay/diff review loop with screenshot→read_image→fix iterations. Also covers packaging multiple finished scenes/short films into a gallery hub with an offline one-click local launcher (画廊/启动大厅/一键启动器/本地展厅/Windows 托盘启动器).
---

# 参考驱动的 3D 场景工作流

从一句意图到可重渲染的 Blender 场景，四段：**检索 → 定规格 → 写提示词 → 建造与比对**。
核心原则：参考图是唯一整体依据；场景必须是真三维（禁止参考图贴片 / 2D 生成图冒充渲染）；每一阶段先用实际渲染与主参考并排 / 叠加 / 差分比对过再往下。

大型硬表面载具（坦克、飞机、车辆）的测量与 GLB 导出另见 `blender-vehicle-modeling`；本技能管环境场景、建筑群与大型雕像。

## 0. 立项目录

在工作区内新建项目目录（短英文名，如 `shuiyue-guanyin/`）：

- `refs/` — 参考图 + `refs/INDEX.md`（角色 / 来源 / 许可 / 提取要点）
- `SPEC.md` — 从参考图量出来的硬指标（相机、构图比例、尺寸、数量、禁止项）
- `PROMPT.md` — 生成的详细提示词（用户可直接拿去别处用）
- `build.py` — 唯一真相源：`-- preview|final` 两档、分阶段函数、固定 seed
- `renders/` — 预览 / 终稿 / 对比图（并排、叠加、差分）
- `ITERATIONS.md` — 每轮改了什么、为什么、前后对比

## 1. 参考检索（先图后字）

细则、检索式与下载配方见 `references/reference-research.md`。要点：

- 把意图拆成对象清单：主体（雕像 / 建筑 / 岛体 / 地貌）、环境（云海 / 天空 / 水）、光照、氛围。
- 每个对象要三类参考：**全局与多角度视图**（正面 / 侧面 / 俯视 / 背面 / 四分之三）、**局部特写**（材质 / 纹饰 / 构件）、**建筑或资产示意图**（构件图 / 平面图 / 结构图 / 尺寸图）。
- 检索词中英文各一组；优先博物馆 / 文物官方页、维基共享、学术与建筑资料库、ArtStation 等概念图；工具用 `web_search` / `research` / `platform_search`，`web_fetch` 只给文本，图片 URL 要从页面或 API 里取。
- 每张图实际打开看过（`read_image`）再决定用不用；水印、低清、不符的丢掉。下载进 `refs/`，写 `refs/INDEX.md`。
- 定角色：**主参考（pilot）** 唯一决定整体机位 / 构图 / 比例 / 明暗；**引导图**只取细节、材质、尺度、光照，不得借用构图。冲突以主参考为准。用户已经给了主参考就以它为准，别再自己另立一张。
- 参考图只作依据，不得进入最终场景贴图（版权 + 假 3D 审计）。

## 2. 定规格（量出来，不靠感觉）

- 主参考量：相机俯角 / 焦距 / 景深、主体在画面中的占比与位置、遮挡关系、主色 4–6 个（取色值）。
- 全局图与三视图量：长宽高 / 直径、层数、开间数、道路宽、建筑密度、数量。
- 写进 `SPEC.md` 的硬约束表：每条可验证——数字、范围、数量、"不得出现"项。拿不准的写"约"并标注来源。

## 3. 生成详细提示词（`PROMPT.md`）

用 `references/prompt-blueprint.md` 的骨架，产出与用户示例同密度的一份提示词（用户语言），必须含：

1. 目标与交付物（Blender Python 可重建 / 可编辑 / 可导出 + 终帧；真三维禁用贴片；输出 1920×1080 + 2× 等规格）
2. 参考分工与冲突裁决（主参考唯一 + 每张引导图只取什么）
3. 画面硬约束（机位 / 构图 / 占位 / 遮挡 / 色彩 / 禁止项）
4. 资产分解与生成方式（标准构件 → 参数化模板 → 组合 → 实例；独立集合；数量 / 分布 / seed；留空区）
5. 材质、光照、大气（体积云用真体积材质 + 多层 Noise；禁平面云贴图）
6. 渲染与预览（Cycles + 降噪；预览可降采样但不得删资产或改主相机构图）
7. 分阶段门禁与验收（每阶段过后再下一步；每轮主渲染必须出并排 / 叠加 / 差分并真正看过）
8. 可复现条款（seed、脚本入口、版本）

把 `SPEC.md` 的数字全部写进去；每个形容词都要落到可检查的东西上。范例拆解见 `references/case-water-moon-guanyin.md`。

## 4. 建造（Blender Python）

按 `references/blender-scene-pipeline.md` 六步，每步有门禁：

1. **环境检查** — Blender 版本、渲染引擎 / 设备、脚本依赖、磁盘；记录。
2. **地形 / 岛体与 blockout** — 体量先行，主相机先对准；渲染 blockout，与主参考并排 / 叠加，过了再进下一步。
3. **主体 / 雕像对齐** — 体量块面 → 轮廓特征（冠饰 / 衣褶 / 肩臂）→ 表面雕刻；位置、朝向、占比逐一核对。
4. **建筑 / 资产生成** — 标准构件 → 参数化模板 → 院落组合 → 群落实例（Poisson Disk 等 + 固定 seed），独立 Collection；数量与分布对照 SPEC。
5. **云海 / 大气 / 光照 / 材质** — 真体积（Principled Volume + 多层 Noise）；多层灯光；色彩校正。
6. **渲染检查与迭代** — 每轮主渲染 → `scripts/reference_compare.py` 出并排 / 叠加 / 差分 → 实际查看 → 修 → 记 `ITERATIONS.md`。

工程规则：

- `build.py` 单调、可重跑：固定 seed；分阶段函数；preview / final 只改渲染开销，不改资产与构图。
- 每个大件建完用 `scripts/blender_audit.py` 体检一次；防假 3D（审计会点名 Image Texture 引用）。
- 相机独立（主视 + 建筑 + 雕像 + 顶部检查等）；出主视角图与 2× 图。
- 所有结论落在 `SPEC.md` / `ITERATIONS.md`，不靠记忆。
- 交付物要进 Web（Three.js / WebGL）时，按 `references/web-export-threejs.md` 加一个 Web 化阶段：面数预算、减面与法线烘焙、LOD / 实例化、GLB 导出，并用 `scripts/glb_report.py` 核对三角面、贴图内嵌、动画与扩展；实时观感（HDRI、色调映射、阴影、后处理、镜头构图）见该文档 §9，有主参考时构图仍以主参考为准；比对对象是 Web 实际渲染而不是 Blender 离线图。

## 4.5 插画风参考 → Three.js 实时动态美术资产（游戏背景路线）

参考是**插画 / 手绘墨线 / 版画 / 水粉 / 厚涂**，目标是**浏览器里可运行的动态游戏背景资产**（全屏画布、无 UI 框、离线、可作标题/过场背景）时，走 `references/illustrated-to-threejs-scene.md`。要点（每一步都与 Blender 路线同样有门禁）：

1. **参考研究**：裁切放大参考看细节（字形/云瓣/帆布材质）、取色统计（分区均值 + 亮度分位）、主体位置表（u,v 百分比 + 完整入画验收线）、明暗阶数清点。参考像素不得进入最终材质。
2. **SPEC 先行**：相机（位置/目标/fov/水平半角）、主体位置表、色板与材质配方（墨线 px、平涂阶数与过渡带、高光策略、纸纹颗粒）、竖屏→16:9 的取舍与拓展元素清单、动态表（要素/周期/幅度/循环方式）、禁止项。
3. **程序化构建**：Three.js 几何（真 3D）+ toon 平涂 + 描边（inverted-hull 恒像素墨线；bevel/挤出件改沿轮廓的 TubeGeometry 墨线管）+ Canvas 程序纹理（**canvas 宽高比 = 面片宽高比**）+ 后处理（bloom/纸纹/posterize/暗角/颗粒/色差；`uPaper` 等共享 uniform 构造后显式赋值）。
4. **动态与粒子**：统一 `uTime`、闭式可定格；`?static=1`（`&t=`）复现固定帧；≥2 类主体微动 + 有生命周期的粒子；粒子/光晕不得抢主体（bloom 阈值高于主体亮部）；周期 ≥10s。
5. **无头取证**：本地 http.server + Edge `--headless=new --use-angle=swiftshader --enable-unsafe-swiftshader …` 截图（异步落地要轮询；WebGL 画布抓不到帧时改 CDP 或 `canvas.toDataURL` dump）；每轮 `read_image` 亲眼看过；多时刻定格 + 帧差（平均绝对差 / %像素变化）；真机 GPU 帧率须实测并注明，否则 README 诚实写"未测"。
6. **返工闭环**：自检 ≥2 轮再交；监工意见（位置+严重度+成因+可执行改法）→ ITERATIONS 三列回应（意见/诊断/改法+复查）→ 复审看新 main.png。
7. **审美验收**：A 还原 / B 审美 / C 动态粒子 / D 工程 四维 0–5；高频打回点见该文档 §8（拓展元素抢光、3D 光滑替代手绘线条、球堆云、文字拉伸、自发光过饱和、尾迹被 bloom 推亮、截图时机误判）。实战案例：`game-art-assets/` 的 `01-windmills`、`02-still-life`、`03-starry-sky`。

## 4.6 画廊与一键启动（多作品交付 / 发布前）

多个作品做完后，给一套「馆页 + 一键启动器」，不要把场景揉成一个工程。细则、模板与验收见 `references/gallery-and-launch.md`：

- **作品保持独立**：每个场景目录自带 `index.html` + `main.js` + 离线 `vendor/`，入口全部相对路径（`importmap` 用 `./vendor/...`、`three/addons/` 用 `./vendor/jsm/`）；不要硬编码端口或绝对根路径。
- **画廊大厅**：深色低饱和 + 16:9 封面卡片（编号、标题、一句话玩法、3–4 标签）；成片区用 `<video>` + poster + 720p/1080p 下载；附「更多场景 / 复盘文档」小卡片。用 `scripts/make_gallery.py` 从 `gallery.example.json` 生成自包含 HTML（无外链）。封面从各作品主渲染导出 960×540。
- **一键启动器（Windows）**：编译 `scripts/windows-launcher/Launcher.cs`（`build.ps1` 调用系统 csc，无需 SDK）——.NET 托盘 + 内置 `TcpListener` 静态服务器：仅 127.0.0.1、GET/HEAD、**Range→206（视频可拖动）**、MIME 齐全、目录穿越 403、端口 64000–64020 自动顺延、**单实例 Mutex 再启动只唤起大厅**、托盘直达各作品/退出、`launcher.conf` 外置菜单。桌面 + 开始菜单 + 工作区根目录各建快捷方式（`WScript.Shell`）。
- **自测**：`/`、各作品入口、vendor、封面、视频 Range=206、越界=403、二次启动只开大厅、退出停服务；用无头浏览器从启动器地址截图大厅 + 每个作品。自动化终端用 `Start-Process` 启动 GUI exe 可能受管道/父进程生命周期影响，不代表 exe 坏了；用 WMI `Win32_Process.Create` 或双击验证。
- **发布前清理**：发布包只留 `SKILL.md` + `references/` + `scripts/` + `LICENSE` + `NOTICE.md` + `README.md` + `CONTRIBUTING.md`；本机绝对路径（包括示例里的用户目录/字体/浏览器路径）、用户名、真实姓名、社交账号、`.tmp/`、日志、API key、未授权素材全部移除；`grep` 自检路径与密钥（示例路径改占位符）；**第三方依赖**（Three.js MIT、Blender GPL、Godot MIT、Python 库、ffmpeg、字体、HDRI）列进 `NOTICE.md` 并保留各自许可，主许可不能覆盖第三方许可；**参考插画**作者不详时在案例开头注明「仅文字评述、未分发图片、可补署名、权利人可要求删除」，仓库不打包参考图/字体/HDRI/软件二进制；示例资产注明许可；README 写清「是什么 / 怎么用 / 怎么贡献」。可发 GitHub 公开仓 + 提社区技能目录；邀请社区补场景模板、跨平台启动器与验证脚本。
- **干净提交历史**：发布仓库只保留一个干净初始提交（作者用项目通用身份而非个人邮箱），`git log --stat` 与 `git grep` 复核没有个人路径/隐私；一旦公开过敏感内容，删文件不等于历史清零——用 fresh 仓库或重写历史后强制推送 `main` 与 tags，并确认远端旧 ref 已消失；不要只依赖平台删除。

## 5. 验收清单

- [ ] 主渲染 1920×1080 与 2× 已出，Cycles 降噪
- [ ] 并排 / 叠加 / 差分三图已出并实际看过，差异已修或说明
- [ ] SPEC 硬约束逐条打勾（数量、位置、遮挡、禁止项）
- [ ] 审计：无参考图贴片；集合 / 材质 / 相机 / 体积材质正常；seed 可复现
- [ ] （Web 交付时）`glb_report.py` 统计通过；按扩展配好加载器（Draco / KTX2）；Web 端实际渲染与主参考比对过
- [ ] （收藏级 / 互动场景，见 `references/illustrated-to-threejs-scene.md` §10）2× 细节图 + 交互前后帧差 + 真实事件链证据（CDP 键鼠或 `?act=` 合成事件）；`?static=1` 固定时间、隐藏提示、不响应交互；自动演示与用户输入的接管规则写进 SPEC
- [ ] （Three.js 程序化 / 实时美术资产交付时）`index.html` + `main.js` + 离线 `vendor/` + `renders/main.png`（≥1600×900）+ `SPEC.md` + `ITERATIONS.md` + `README.md` 齐全；`?static=1` 可复现；控制台零 error；外链扫描为空；主体全部完整入画（位置表核对）；墨线/平涂/纸纹配方数字与 SPEC 一致；帧差/多时刻定格证据齐全；真实 GPU 帧率实测或 README 注明未测；拓展元素不抢主体、留标题安全区
- [ ] 有动态元素（风 / 水 / 草 / 粒子 / 动画 / 镜头运动）时：有短片或帧差证据；位移、穿模、分布、景深按 `references/realtime-scene-qa.md` 验过；多机位看过；实机性能实测并注明硬件；README 数字逐项与代码 / 数据复核
- [ ] `build.py` + `PROMPT.md` + `refs/INDEX.md` + `ITERATIONS.md` 齐全
- [ ] （多作品交付 / 对外发布）`references/gallery-and-launch.md` 走过：画廊大厅卡片/封面/视频 Range 206 全过；一键启动器 `/__ping`、单实例、退出、快捷方式验证；发布包 `grep` 无个人路径/姓名/密钥/临时文件；README + LICENSE + NOTICE（第三方许可、参考素材署名/可撤销）+ 许可说明齐全；git 历史只有干净提交

## 附加资源

- `references/reference-research.md` — 检索、筛选、下载与索引
- `references/prompt-blueprint.md` — 提示词骨架与质检表
- `references/blender-scene-pipeline.md` — 场景工程六阶段、资产生成、体积云、相机与渲染
- `references/case-water-moon-guanyin.md` — 范例：一段提示词怎样落到 SPEC 与阶段
- `references/case-game-art-assets.md` — **实战案例**：三张参考图 → 三个 Three.js 实时游戏背景（风车暮色/打字机静物/星夜航迹）：R1 打回高频原因、R2 收藏级+互动、R3 终版决策（减法/接管规则/破云叙事/可转发打包）、验收与证据模板、十条可迁移教训
- `references/web-export-threejs.md` — Blender → glTF / .glb → Three.js：面数预算、UV 与变换、材质烘焙、导出配置、加载与灯光、动画、实例化 / LOD、实时观感清单（资产 / 地形 / 植被 / 水 / 天空、色调映射与阴影、后处理、构图）
- `references/illustrated-to-threejs-scene.md` — **插画风参考 → Three.js 实时风格化场景（游戏背景资产）**：路线决策树、参考裁切研究、toon 平涂/墨线/纸纹数字配方、inverted-hull 陷阱、Canvas 纹理规则、竖屏→16:9 方法、动态与粒子规范、无头截图取证配方（Edge/SwiftShader）、审美验收清单、坑速查
- `references/realtime-scene-qa.md` — 实时场景验收与调试：动态帧差、量纲与分布、景深/岸线分辨率、离线数据管线与调试开关、性能实测、文档复核、自我合理化检查；§8 无头取证与 `?static=1` 约定；§9 风格化/插画风场景的额外检查
- `scripts/glb_report.py` — GLB 三角面 / 贴图 / 动画 / 扩展统计（纯标准库）
- `scripts/reference_compare.py` — 并排 / 叠加 / 差分 / 联系表（Pillow）
- `scripts/blender_audit.py` — 场景体检（防假 3D、统计、设置）
- `scripts/scene_kit.py` — Poisson Disk、体积云材质、渲染配置等可复用件
- `references/gallery-and-launch.md` — 多作品交付：画廊大厅设计、一键启动器（Windows 托盘 + 本地静态服务）、验收清单、发布前清理与社区发布
- `scripts/make_gallery.py` + `scripts/gallery.example.json` — manifest → 自包含画廊 HTML
- `scripts/windows-launcher/` — 可编译的通用启动器模板（`Launcher.cs`、`build.ps1`、`launcher.conf.example`、`README.md`）
