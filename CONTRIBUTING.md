# 参与贡献

感谢你愿意让 **reference-to-3d-scene** 变得更好。这个项目欢迎各种形式的贡献：新场景模板、新风格、审计/对比脚本、跨平台启动器、文档、翻译、案例、问题报告。

## 快速约定

- **许可关系**：提交贡献即表示你同意以本仓库的 [PolyForm Noncommercial License 1.0.0](LICENSE) 发布你的贡献，但这**不覆盖**第三方组件与素材的许可——Three.js（MIT）、Blender（GPL）、Godot（MIT）、Python 库、ffmpeg、字体、HDRI/贴图等各自保留原许可并汇总在 [NOTICE.md](NOTICE.md)。请只提交你有权发布的内容。
- **不要提交**：个人隐私（真实姓名、地址、学校/单位信息、账号、截图中的个人资料）、本机绝对路径（含示例里的用户目录/字体/浏览器安装路径）、API key / token / 私钥、未授权图片/字体/模型/HDRI/音乐、未授权的参考插画。示例素材请使用 CC0 或自产并注明来源；涉及人物肖像的参考图请确保授权；文档中引用他人作品时写明作者与来源，作者不详的应注明「仅文字评述、未分发图片、可补署名、权利人可要求移除」。
- **小步 PR**：一次解决一个问题，说明「改了什么 / 为什么 / 怎么验证」。涉及新流程时同步更新 `SKILL.md` 与对应 `references/` 文档，并附一张实际截图或输出作为证据。
- **脚本**：只依赖常见工具（Python 标准库 + Pillow/NumPy；Node；Blender；ffmpeg），保持离线可运行；不引入新的外部服务依赖；在文件头写用途与用法。
- **格式**：Markdown 保持简洁、可执行、可验证；不要写只有口号没有步骤的「建议」。
- **验证记录**：改了脚本/模板时，在 PR 里贴出你实际运行得到的关键输出或截图（如 `glb_report.py` 输出、`/__ping` 返回、截图文件等）。

## 特别欢迎的方向

1. **新场景模板 / 新风格**：更多参考图风格（水墨、像素、低多边形、黏土、油画厚涂、写实 HDRI 等）的可复用参数与示例。
2. **跨平台启动器**：macOS（.command + 内置 Range 静态服务）、Linux（.desktop + systemd user service 或自带二进制）以及更优雅的 Windows 版本。
3. **审计与对比工具**：穿模/悬空自动检测、地面接触检查、性能基准（真实 GPU FPS / draw calls / texture budget）、可访问性。
4. **画廊与展厅**：可换主题模板（不同色调、排版）、视频章节标记、多语言切换、缩略图自动生成。
5. **案例与教程**：把你的 SPEC / ITERATIONS 关键片段与成品截图整理成 `references/case-*.md`，让别人按同样流程能复现。
6. **翻译**：把 `SKILL.md` 与关键 references 翻译成英文/日文等，帮助更多人使用。
7. **Bug 修复**：任何脚本在 Windows / macOS / Linux，Blender 4.x / 5.x，Chrome / Edge / Firefox 的实际兼容问题。

## 提 Issue 时请包含

- 你的环境（操作系统、Python/Node/Blender/浏览器版本）
- 复现步骤、期望结果、实际结果（错误日志/截图）
- 相关文件与行号或最小示例

## 发布前自检（给维护者）

1. `grep` 整个目录：无绝对路径、用户名、真实姓名、账号、邮箱、手机号、密钥、`.tmp/`、日志、缓存；示例路径都改成 `<workspace>` 等占位符，而不是留着某台机器的真实路径。
2. 不包含任何未授权素材；示例只用 CC0 或自产内容并注明来源；案例里的参考插画作者不详时，开头写明「仅文字评述、未分发图片、可补署名、可撤销」，并同步到 `NOTICE.md`。
3. `SKILL.md` 与各 references 链接有效、脚本语法检查通过（`python -m py_compile`）。
4. 模板脚本实测：`make_gallery.py` 能生成 HTML；`windows-launcher/build.ps1` 能编译出 exe 且 `/__ping` 正常。
5. LICENSE、README 与 NOTICE.md 齐全：README 写清许可与商业限制；NOTICE.md 列出第三方依赖（Three.js MIT、Blender GPL、Godot MIT、Python 库、ffmpeg 等）与各自许可，说明主许可不覆盖第三方许可，仓库不打包参考图/字体/HDRI/软件二进制。
6. git 历史干净：只有一个项目身份的初始提交（无个人邮箱/本机路径/历史里删过的隐私文件）；曾公开过敏感内容时，重写历史或重建仓库后强制推送 main 与 tags，并确认远端旧 ref 已消失。
