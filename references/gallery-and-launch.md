# 画廊与一键启动（多作品交付）

适用：多个独立场景 / 短片做完以后，需要一个本地「馆」页把作品摆出来，再给用户一个双击就能进入的启动器；也适用于对外发布的演示包。**画廊只是索引，不是把场景耦合在一起**——每个作品保留独立目录与相对路径，启动器只做两件事：本地静态服务 + 打开大厅。

## 1. 交付布局

```
workspace/
  hub/                 gallery.html + 封面（或直接放在 launcher/ 下）
  scenes/<slug>/      index.html · main.js · vendor/ · renders/ · SPEC.md · ITERATIONS.md · README.md
  films/<name>.mp4    成片（可选）
  launcher/           Launcher.exe · launcher.conf · icon.ico · hub.html
  start.cmd / start.sh（可选：不装启动器时的兜底）
```

- **所有作品入口文件用相对路径**：`importmap` 写成 `"./vendor/three.module.js"`、`"three/addons/": "./vendor/jsm/"`，脚本用 `./main.js`。不要写 `/vendor/...` 或硬编码端口——启动器端口可能顺延，根目录也可能变。
- **封面**：从各作品 `renders/main.png` 导出 16:9 缩略图（960×540 JPG/WebP，带后处理更好），不要用纯色/纯文字占位。多作品按重要度排序，桌面端 3 列网格，窄屏 2 列 → 1 列（断点 980 / 640）。
- **卡片信息**：编号徽标、标题（可加斜体英文名）、一两句「是什么、能做什么、怎么玩」、3–4 个短标签（技术看点 / 互动名）、底部「进入 →」。点整张卡片跳转作品。
- **成片区**：左视频右文案；`<video controls preload="metadata" poster="...">`；给 720p（轻量）与 1080p（收藏）两档下载，写清发送建议（微信/文件大小）；成片文件放根目录便于直接拖进聊天窗口。
- **更多场景 / 说明 / 复盘链接**：用「小卡片」补充次要作品，用「审图·复盘·经验」小组件链接 QA_LOG、SUMMARY、SPEC 等文档。
- 馆页自包含：内联 `<style>`，无外链字体或脚本；`lang="zh-CN"`；深色底 + 暖金/冷蓝等低饱和主色；`max-width:1260px` 居中；封面 `aspect-ratio:16/9`。

## 2. 一键启动器（Windows 零依赖）

`scripts/windows-launcher/Launcher.cs` 是一个可直接编译的模板：.NET Framework 4.x WinForms 托盘程序 + 内置 `TcpListener` 静态服务器，用 Windows 自带的 `csc.exe` 编译，不需要安装 SDK。

必须做到的能力（全部在模板里）：

| 能力 | 原因 / 做法 |
|---|---|
| 只监听 `127.0.0.1` | 本地服务不对局域网暴露 |
| GET / HEAD，正确 MIME | `.js` 必须 `text/javascript`；覆盖 `.hdr`/`.glb`/`.wasm`/`.mp3`/`.flac`/`.mp4`/`.webm`/`.woff2` 等 |
| Range 请求 206 / 416 | 没有 Range，`<video>` 无法拖动、部分浏览器不播 |
| 目录穿越防护 | `Path.GetFullPath` 后校验前缀仍在 root 内，越界 403 |
| 端口范围自动顺延 | 默认 64000–64020，被占则下一个 |
| 单实例 Mutex | 再次双击不重复起服务，只唤起大厅（按 `/__ping` 找到运行中的端口） |
| 托盘菜单 | 打开大厅 / 各作品直达 / 退出（退出时停服务） |
| 外置配置 | `launcher.conf` 改标题、端口、根目录、菜单，不用为每个作品重编译 |
| 短缓存 | `.html/.js/.css/.json` 用 `no-cache`，媒体可 `max-age=86400` 或按需调 |

`launcher.conf` 每行 `key=value`（菜单可多行）：

```ini
title=我的 3D 场景馆
port_start=64000
port_end=64020
root=..
hub=/
menu=打开启动大厅|/
menu=风车暮色|/scenes/windmills/index.html
```

编译（Windows PowerShell）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\windows-launcher\build.ps1 -Out launcher\SceneLauncher.exe
```

`build.ps1` 会调用 `%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe`，自动加 `/target:winexe /codepage:65001 /optimize+`；图标放在同目录 `icon.ico` 会自动带上。图标可用 Pillow 生成多尺寸 ICO（16/32/48/64/128/256）。

快捷方式（桌面 + 开始菜单 + 工作区根目录各一个）：

```powershell
$sh = New-Object -ComObject WScript.Shell
$lnk = $sh.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) '场景馆.lnk'))
$lnk.TargetPath = '...\launcher\SceneLauncher.exe'
$lnk.WorkingDirectory = '...\launcher'
$lnk.IconLocation = '...\launcher\SceneLauncher.exe,0'
$lnk.Save()
```

**自测坑**：从某些自动化终端用 `Start-Process` 启动 GUI exe 时，管道继承会出现命令挂起、或子进程随父进程取消而消失的现象——这不代表 exe 坏了。用 WMI 脱离启动（`Invoke-CimMethod Win32_Process Create`）或直接双击测试，检查 `http://127.0.0.1:<port>/__ping` 与无头截图。启动器退出会停服务，所以「永久」靠的是**快捷方式 + 随时可重开**；如需开机常驻，把快捷方式放进 `shell:startup`（属于可选操作，先问用户）。

**非 Windows / 不想编译**：用同样带 Range 的 Python/Node 静态服务器（如 `scripts/windows-launcher/README.md` 给出的最小实现建议），配 `.bat` / `.sh` / `.command` 启动脚本；`python -m http.server` 标准库版本不保证 Range 与所有 MIME，视频体验会打折扣，只作兜底。

## 3. 验收（逐项做，不看日志）

1. `http://127.0.0.1:<port>/` → 大厅 200；每张卡封面 200；每个作品入口 200；`main.js`、`vendor/three.module.js`、`.hdr`、视频 poster 均 200。
2. 视频带 `Range: bytes=0-` 请求返回 206；拖动进度条正常；poster 在首屏可见。下载按钮指向根目录 MP4。
3. 随手请求 `../../../Windows/win.ini` 或 URL 编码的 `..%2f` 返回 403，不泄漏文件。
4. 占位端口（先临时监听 64000）再启动 → 自动换到 64001 且页面仍可用。
5. 已运行时再次启动：不新开服务进程，只打开大厅。
6. 用无头 Edge 从启动器地址截图大厅 + 每个作品（`?static=1` 或等场景自带的固定帧参数），确认不是旧缓存/404。
7. 托盘「退出」后端口释放；重新双击快捷方式恢复。
8. 无外链扫描：`https?://` 只剩注释或规范链接；运行时不触网。

## 4. 发布前清理与提交社区

- **敏感信息清零**：本机绝对路径（用户目录、盘符路径、Windows 字体/浏览器安装路径）、机器名、用户名、真实姓名、社交账号、个人作品/礼物题跋、`.log`、临时 `.tmp/`、缓存、API key/token/私钥、未授权图片或字体——一律不进发布包。
  - 自检：`grep -RInE '([A-Za-z]:\\\\|/Users/|/home/|\\.dsh|@[A-Za-z0-9]|ghp_|sk-)' .`，逐条改成 `<workspace>`、`<python>`、`<browser>` 等占位符，或删除；命中的示例路径也要改成占位写法。
  - 示例图/演示资产必须写清许可与来源；案例文档里只保留可公开的作品名与技法；参考图作者不详时在案例开头注明「仅文字评述、未分发图片、可补署名/可撤销」，并写进 `NOTICE.md`。
  - 第三方许可：Three.js（MIT）、Blender（GPL）、Godot（MIT）、Python 库、ffmpeg 等各自保留原许可，统一列在 `NOTICE.md`；主许可（尤其含非商业限制时）**不能覆盖**这些许可以及参考素材本身的版权。
- **干净历史**：`git log` 检查提交作者邮箱与历史文件，别把个人路径/隐私提交后再追加删除——历史里会留下；一旦公开过，最稳妥是重写历史（强制推送 main 与 tags）或删掉重建仓库，然后确认远端不再有旧 ref。
- **发布包结构**：`SKILL.md` + `references/` + `scripts/` + `LICENSE` + `README.md`（含徽章、3 张截图/动图、安装/快速开始/贡献指引）。`SKILL.md` 的 `description` 要写触发条件和能力边界（这是路由的依据）。
- **GitHub**：公开仓库（如 `reference-to-3d-scene`），README 顶部三句话讲清「是什么 + 能做什么 + 怎么用」，放 `topics`：`agent-skills`、`threejs`、`blender`、`3d`、`procedural-art` 等；首次发版打 tag；`LICENSE` 按作者意愿选：MIT / CC-BY-4.0，或 **PolyForm Noncommercial 1.0.0**（免费开源、严禁任何商业用途——注意它不是 OSI 定义的开源许可证，README 需说明「源代码公开、非商业免费」），并把选择写进 README。
- **社区目录**：在 community skill 目录 / DSH 生态目录提一条 entry（GitHub PR 按目录要求填表：名称、描述、仓库、安装方式、截图、许可）；同时可在社区帖里放：演示 GIF + 一句话方法 + 已知差距 + 招募共建方向（更多场景模板、Windows/macOS 启动器、验证脚本、案例投稿）。
- **收尾话术**（给社区）：写清「这套流程来自多次真实迭代；仍不完美的地方在 X/Y；欢迎提 issue、PR 案例或改进验证脚本」——具体、真诚，比空泛的「欢迎 star」更能招来贡献。
