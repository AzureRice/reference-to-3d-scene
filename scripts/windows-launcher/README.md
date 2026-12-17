# windows-launcher

一个零依赖的本地「一键启动器」模板：Windows 托盘小程序 + 内置静态服务器。

## 用法

1. 把 `Launcher.cs`、`build.ps1`、`launcher.conf.example`（复制为 `launcher.conf` 并改菜单）放到任意目录，建议命名 `launcher/`，与站点根目录平级（`root=..` 默认指向上一级）。
2. 可选图标：准备 `icon.ico` 放在同目录（Pillow 可生成 16/32/48/64/128/256 多尺寸 ICO）。
3. 编译：

   ```powershell
   powershell -ExecutionPolicy Bypass -File build.ps1 -Out SceneLauncher.exe
   ```

4. 双击 exe：首次启动会选空闲端口（64000–64020）、打开默认浏览器到大厅页、托盘留图标。再次双击不会重复起服务，只会再开大厅。托盘右键可直达各作品或退出（退出即停服务）。
5. 快捷方式可用 `WScript.Shell` 的 `CreateShortcut` 指向 exe；桌面、开始菜单、工作区根目录各放一个即可「永久」。

## 行为要点

- 只监听 `127.0.0.1`；`GET/HEAD`；`Range` → `206/416`（视频可拖动）；`/__ping` 返回 `LocalSceneLauncher`。
- 静态根由 `root` 决定；越界路径 403；`/` 映射到 `hub`（默认 `/` → `index.html`）；目录 URL 自动补 `index.html`。
- 常见 MIME 内置（html/js/css/json 图片/字体/音频/视频/hdr/glb/wasm）。
- `.html/.js/.css/.json` 用 `no-cache`，其余 `max-age=86400`。
- 退出时停止监听；重新双击恢复。
- 日志只在出错时写 `launcher.log`（同目录）。

## 手动编译（等价命令）

```powershell
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /target:winexe /optimize+ /out:SceneLauncher.exe /r:System.Windows.Forms.dll /r:System.Drawing.dll Launcher.cs
```

## 非 Windows

在 macOS/Linux 可用带 Range 的静态服务器（Node `serve-handler` 或 Python `RangeHTTPServer` 等）配 `.sh/.command` 启动脚本；标准库 `python -m http.server` 不保证 Range，视频拖动体验会差，仅作兜底。

详见仓库根目录的 `references/gallery-and-launch.md`。
