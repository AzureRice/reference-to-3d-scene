# reference-to-3d-scene

**参考驱动的 3D 场景工作流** —— 把一句话、一张参考图或一段美术设定，变成可重新生成、可编辑、可导出、可检验的三维场景：既能产出 Blender 静帧，也能产出 Three.js 实时场景，并附带画廊大厅与 Windows 一键启动器。

> **许可：PolyForm Noncommercial License 1.0.0** —— 免费使用、修改、分享，**严禁任何商业用途**。详见 [LICENSE](LICENSE)。

**Reference-to-3D-Scene** is an agent skill that turns a reference image or an art-direction prompt into a reproducible 3D scene: scripted Blender builds and stills, interactive Three.js real-time scenes, audit/compare tooling, gallery hub generation and a zero-dependency Windows one-click launcher. Free for non-commercial use only.

## 这个仓库是什么

一个给 AI 编程 Agent 用的 Skill：`SKILL.md` 是入口纪律，`references/` 是分领域手册，`scripts/` 是可复用工具。它不绑定特定模型或厂商——凡是能读 `SKILL.md`、运行终端与 Python 的 Agent 都可以使用。

核心不是「让模型直接生成一张图」，而是把**参考还原、程序化建模、逐轮对比、可复现交付**固化成可执行流程：每个数字要有证据，每轮渲染必须亲眼看图，每个作品能重新生成、能编辑、能导出、能被审计。

## 能做什么

- **参考研究**：检索全局/多角度/构件示意图，记录来源与许可；选主参考与引导图；网格叠图与取色统计
- **场景提示词**：把意图写成机器可执行的场景 prompt（相机、构图、硬约束、阶段顺序）；冲突以主参考为准
- **Blender 程序化建模**：`build.py` 脚本化搭建可重渲染场景；最终静帧；审计脚本；GLB 导出与 LOD
- **Three.js 实时场景**：程序化几何、着色器、粒子、飞鸟、风/水、太阳与昼夜变化；无头截图迭代；`?static=1&t=` 可复现；真实交互与状态校验
- **网页导出**：GLB 统计（三角面/材质/贴图/动画/扩展）、减面与法线烘焙、实例化与 LOD 策略
- **插画风重建立**：手绘墨线、toon 平涂/水彩着色器、纸纹颗粒后处理；HDRI 写实天空与海面
- **质量循环**：并排/叠加/差分/接触表；死机块、穿模、悬空、法线、比例审计
- **多作品交付**：manifest → 自包含画廊大厅 HTML；Windows 零依赖托盘启动器（本地静态服务 + Range + 单实例）
- **长片制作**：逐帧导出 + ffmpeg 编码；音画/时长/帧差/接触表核对

## 仓库结构

```text
SKILL.md                         入口：四段主流程 + 各阶段纪律 + 验收清单
references/
  reference-research.md          参考图检索、来源许可、选片与取证
  prompt-blueprint.md            场景提示词模板与硬约束写法
  blender-scene-pipeline.md      Blender 端到端：建模、材质、相机、渲染、审计
  illustrated-to-threejs-scene.md 插画/参考图 → 程序化 Three.js 场景（含手绘感、互动、坑速查）
  web-export-threejs.md          Blender → glTF → Three.js：预算、烘焙、加载、动画、LOD、性能
  realtime-scene-qa.md           实时场景验收与调试：动态验收、量化指标、调试开关、数据-vs-显示
  gallery-and-launch.md          画廊大厅 + 一键启动器：设计、服务器协议、验收、发布前清理
NOTICE.md                        第三方依赖许可、参考插画署名/可撤销与侵权处理说明
LICENSE                          PolyForm Noncommercial 1.0.0（仅覆盖本项目原创内容）
  case-water-moon-guanyin.md     案例：一段详细提示词如何落成 Blender 场景
  case-game-art-assets.md        案例：三张参考图 → 三个 Three.js 动态美术资产
scripts/
  blender_audit.py               Blender 场景审计（相机、材质、外部资源、集合、贴图等）
  glb_report.py                  GLB 统计（纯标准库）
  scene_kit.py                   可复用 Blender 件（Poisson Disk、体积云、渲染配置等）
  reference_compare.py           并排 / 叠加 / 差分 / 接触表（Pillow）
  make_gallery.py                manifest → 自包含画廊 HTML
  gallery.example.json           画廊 manifest 示例
  windows-launcher/              可编译的通用 Windows 启动器模板（Launcher.cs / build.ps1 / conf）
```

## 快速开始

1. **安装为 Agent Skill**
   - DeepSeek Harness：把本目录放进 `~/.dsh/skills/reference-to-3d-scene`（或项目内 `.dsh/skills/`）
   - 其他 Agent（Claude Code / Codex / Cursor 等）：放进对应的 skills 目录，或让 Agent 直接读取 `SKILL.md`
2. **让 Agent 先读 `SKILL.md`**，再按任务选读 `references/`，脚本从 `scripts/` 取用
3. **环境**（按任务取用，不全部必需）
   - Python 3.10+（`Pillow`；部分步骤需要 `numpy`）
   - Blender 4.x/5.x（建模、静帧渲染、导出）—— 路径用 `--version` 自行确认
   - Node 18+（Three.js 场景、离线 vendor、无头截图/导出）
   - Edge / Chrome + 无头模式（截图迭代；建议独立 `--user-data-dir`）
   - ffmpeg（视频编码，可选）

## 实现方法（简述）

- **证据循环**：参考 → SPEC → 程序化构建 → 主图/细节渲染 → 并排/叠加/差分图 → `read_image` 亲眼看图 → `ITERATIONS.md` 记录 → 改。没有亲眼看过图，不算通过。
- **可复现**：固定随机 seed；`?static=1&t=<秒>` 冻结时间、隐藏 UI、不响应交互；导出帧用 `window.__film`；每个场景目录自带 `index.html` + `main.js` + 离线 `vendor/`。
- **阶段门禁**：环境检查 → blockout 对齐 → 细节构建 → 材质/光/氛围 → 穿模与尺寸审计 → 导出；每阶段有产物与验收项。
- **Blender**：`bpy` 脚本生成几何与材质；相机/灯光/渲染设置全部代码化；步骤脚本可 `preview`/`final`，输出 `.blend` 与静帧；`blender_audit.py` 查结构、贴图打包与贴片。
- **Three.js**：程序化 CanvasTexture + GLSL 着色器 + 半浮点后处理（bloom、纸纹、暗角、颗粒）；层化渲染（天空/云/海/山脊/前景）；手绘墨线与 toon 着色；音频时间轴与 `?act=` 回放；窗口 `__still/__film` 调试接口。
- **交互与收藏级**：真实 QWERTY 键帽与打字机卷纸、翻页日历、窗与灯、键盘输入与本地存档；星夜流星、云隙破云、可加速飞机；风车黄昏入夜、起风、涟漪与麦浪——互动均有前后帧差与状态证据。
- **审计与对比**：`glb_report.py` 统计三角面/材质/贴图/动画/扩展；`reference_compare.py` 生成 side-by-side / overlay / diff / contact sheet；尺寸/穿模/悬空/地面接触写入 SPEC。
- **画廊与启动器**：`make_gallery.py` 从 manifest 生成自包含 HTML（卡片、成片区、更多场景，无外链）；`windows-launcher` 使用系统自带 `csc.exe` 编译 C# WinForms 托盘 + `TcpListener` 静态服务器（仅 `127.0.0.1`、GET/HEAD、Range→206、防目录穿越、端口顺延、单实例 Mutex、`/__ping`），全程零第三方依赖。
- **影片**：CDP 逐帧导出 JPEG → ffmpeg H.264 `yuv420p` + faststart；检查冻帧/时长/首尾淡入淡出/接触表；音频与画面以 `performance.now` 对齐。

## 已知边界

- Blender 与浏览器自动化依赖本机已安装的软件与可用的无头/GPU 环境；真实 GPU 帧率与低端设备性能未做统一基准。
- 启动器模板默认面向 Windows（使用 .NET Framework 自带 `csc.exe`）；macOS/Linux 需替换启动方式。
- 仓库**不包含**任何参考图、3D 模型、字体、HDRI 或其它第三方素材：这些需在你的项目中自行准备并遵守其许可（Poly Haven 等 CC0 素材可在项目中注明来源）。
- 文档提到的三个案例参考插画（《风车暮色》《打字机静物》《星夜航迹》）原作者信息不详，仓库仅以文字描述其构图与流程、**不分发任何图片文件**；署名补充与权利人删除通道见 [NOTICE.md §3](NOTICE.md)；第三方工具/依赖许可见 [NOTICE.md](NOTICE.md)。
- 不同平台/版本的 Blender 与 Three.js API 可能有差异，脚本为参考实现，按需调整。

## 参与贡献

欢迎一起把它变得更好！无论是新场景模板、更好的验收工具、跨平台启动器、文档翻译，还是一个最小可复现的 bug 报告，都很有价值：

- **Issue**：报告 bug、提出新场景/新风格请求、分享你的作品截图或结果对比。
- **PR**：小步提交；先看 `CONTRIBUTING.md`；新参考/案例请附 SPEC 与 `ITERATIONS.md` 关键截图；不要提交他人的未授权素材、个人隐私或密钥。
- 提交贡献即表示同意以本仓库相同的 **PolyForm Noncommercial 1.0.0** 许可发布。
- 想法或展示：欢迎在 Issues / Discussions 交流，把「怎么做出来的」讲清楚，让下一个人也能做出来。

## 许可

本项目采用 **PolyForm Noncommercial License 1.0.0**（完整文本见 [LICENSE](LICENSE)）：

- ✅ 个人学习、研究、实验、娱乐、业余项目使用
- ✅ 学校、科研机构、公益组织、政府机构的非商业使用
- ✅ 修改并分享（需保留许可与 Required Notice；衍生作品同样受非商业限制）
- ❌ **任何商业用途**（出售、商业产品/服务、公司业务使用等）
- 说明：由于包含非商业限制，本许可属于「源码公开、非商业免费」，**并非 OSI 定义的开源许可证**。如需商业授权，请另行联系维护者。
- Required Notice: Copyright (c) 2026 reference-to-3d-scene contributors.
- 第三方组件与素材说明见 [NOTICE.md](NOTICE.md)：本许可**不覆盖** Three.js（MIT）、Blender（GPL）、Godot（MIT）等第三方许可；仓库不随附任何参考图、字体、HDRI 或软件二进制。

---

*Built by the community. 如果你用它做出了喜欢的场景，欢迎回来分享。*
