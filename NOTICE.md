# NOTICE — 第三方组件、素材来源与侵权处理

本项目（**reference-to-3d-scene**）的原创内容（文档、脚本、启动器模板与画廊模板）采用 [PolyForm Noncommercial License 1.0.0](LICENSE)。该许可**只覆盖本项目作者有权授予的内容**，不改变任何第三方组件、素材、软件或字体的许可；若二者冲突，以第三方许可为准。

## 1. 仓库不随附的内容

- 参考图 / 插画、成品截图、3D 模型、HDRI、字体文件、音乐、视频、编译出的 exe/GLB **均不在仓库中**（已被 `.gitignore` 排除）。
- 文档中提到的软件、字体、素材站仅作为工具名或示例出现，仓库不包含其二进制、源码或授权文件。

## 2. 第三方工具与依赖（未捆绑，自行安装并遵守各自许可）

| 名称 | 用途 | 许可 / 条款 | 来源 |
|---|---|---|---|
| Three.js | 浏览器实时 3D 渲染 | MIT | <https://github.com/mrdoob/three.js> |
| Blender | 程序化建模、渲染、导出 | GNU GPL（详见官方 License 页） | <https://www.blender.org/about/license/> |
| Godot Engine（可选） | 游戏引擎导出/运行 | MIT | <https://godotengine.org/license/> |
| Python | 运行辅助脚本 | PSF License | <https://docs.python.org/3/license.html> |
| Pillow | 图像处理 | MIT-CMU | <https://python-pillow.org/> |
| NumPy | 数值计算 | BSD-3-Clause | <https://numpy.org/> |
| Node.js | 运行无头导出脚本 | MIT | <https://nodejs.org/> |
| ffmpeg（可选） | 视频编码 | LGPL / GPL（取决于编译选项，请自行核对） | <https://ffmpeg.org/legal.html> |
| Microsoft Edge / Chrome（可选） | 无头截图 | 各自专有条款；本项目仅调用你在本机安装的浏览器 | — |
| Microsoft .NET Framework（`csc.exe`） | 编译 Windows 启动器模板 | 随 Windows 提供的系统组件，本项目不重新分发 | — |
| 系统字体（如 Georgia / 楷体 / 宋体等） | 画面文字绘制 | 各自字体许可；本仓库不附带字体文件 | — |
| 素材站（如 Poly Haven） | 示例中提到的 CC0 HDRI/贴图来源 | 逐条核对来源页的许可 | <https://polyhaven.com/license> |

使用提示（不构成法律意见）：

- Three.js 为 MIT：把 `three` 复制到项目的 `vendor/` 时，请一并保留其 `LICENSE` 文件与版权声明。
- Blender 是独立程序：通过 `bpy` 脚本驱动它不改变 Blender 本身或你产出作品的所有权/许可；请勿把 Blender 二进制打包进项目。
- ffmpeg 不同构建的许可不同，商用前请核对自己的构建来源。
- 本项目主许可含**非商业限制**，且不能覆盖上述第三方许可；若你要商业使用其中任何第三方组件，须自行取得其许可。

## 3. 参考插画与案例说明

- `references/case-game-art-assets.md`、`scripts/gallery.example.json` 与 README 中的三个案例《风车暮色》《打字机静物》《星夜航迹》源自三张参考插画（由本仓库维护场景时的用户提供）。**原作者信息目前不详**；本仓库**未打包任何参考图或成品图文件**，仅以文字描述其构图、配色与工作流作为教学案例。
- **署名与删除**：如你是原作者或权利人——希望补充署名/来源说明，请通过 Issue 告知，我们会在文档中注明；如不希望作品被用作流程示例，请告知，我们会核实后**立即移除或替换**相关文字描述与示例条目。
- **贡献规则**：提交参考图/案例的作者必须确保其为自产、CC0 或已获明确授权并注明来源；不得提交他人未授权的图片、字体、模型或音频。
- `gallery.example.json` 中的标题、场景名为占位示例，请替换为自己的项目内容。

## 4. 侵权通知与处理（Takedown）

请在本仓库 [Issues](https://github.com/AzureRice/reference-to-3d-scene/issues) 提交，标题注明 `Notice / Takedown`，并附：作品名称、权利证明、涉及的文件路径或段落。已核实的内容会尽快删除或替换；本项目为非商业开放项目，无商业收益，我们会以最快速度协作处理。

## 5. 许可关系

| 内容 | 许可 |
|---|---|
| 本项目原创文档、脚本、模板 | PolyForm Noncommercial License 1.0.0（见 [LICENSE](LICENSE)） |
| 第三方工具与依赖 | 各自许可（见 §2） |
| 第三方素材（参考插画等） | 权利归原作者；本仓库仅文字评述，不再分发 |

本仓库不授予任何第三方素材、字体、软件或插画的再分发权。
