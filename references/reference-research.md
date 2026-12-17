# 参考检索与整理

目标：在动手写提示词和建模之前，把"用户脑中的画面"变成一组有角色、有来源、可追溯、已亲眼核对的图。

## 1. 拆对象清单

先写一行总意图，再列对象（例："俯瞰水月观音：浮岛 + 巨型石像 + 古建群 + 云海"）：

| 对象 | 要什么参考 | 备注 |
|---|---|---|
| 主体（雕像 / 塔 / 船 / 建筑） | 多角度全身、局部特写（面部/冠饰/衣褶/构件）、尺寸或比例图 | 决定形体与尺度 |
| 场地（岛体 / 山体 / 地形） | 俯视图、侧视轮廓、材质近景 | 决定体块与占比 |
| 建筑群（若场景含） | 单体立面/剖面、构件示意、屋顶/斗拱/开间图、群落布局图 | 供"构件→模板→组合"使用 |
| 环境（云海 / 天空 / 水 / 雾） | 层次与光照参考、色板 | 只取氛围与光，不取构图（除非主参考就是它） |
| 光与色 | 主光方向、暖冷对比、局部色值 | 主参考优先 |

## 2. 检索式

- 中英各一组；主体先找"标准名"再找俗名、朝代、作者、收藏机构。
- 模板：`<主体> 多角度` / `<主体> 三视图` / `<主体> 背面` / `<主体> 侧面` / `<主体> 细节 特写`；英文 `<subject> all angles` / `<subject> multiple views` / `orthographic` / `rear view` / `detail`。
- 建筑：`<类型> 结构 分解图` / `<构件> 示意图` / `Chinese temple architecture elements diagram` / `dougong bracket diagram` / `斗拱 构件 图`。
- 资产示意：`<资产> 平面图` / `立面图` / `结构图` / `exploded view` / `blueprint` / `cutaway`。
- 工具：`web_search` / `research` 找页面 → `web_fetch` 读正文与图链；`platform_search`（github/artstation 等平台）；`video_search` 可补充动态多角度。
- 直接取图源：
  - Wikimedia Commons API：`https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=<关键词>&gsrnamespace=6&gsrlimit=20&prop=imageinfo&iiprop=url|mime|extmetadata&format=json`（取 `imageinfo[0].url` 下载；`extmetadata` 里有许可与作者）。
  - 博物馆 / 文物机构开放数据页（馆藏编号、多视角图）。
  - 建筑 / 游戏资产站的概念图与线稿（ArtStation、Pinterest、DeviantArt；注意水印与许可）。
  - 学术图库与图书扫描页。
- 图片 URL 若取不到，可从页面 HTML 的 `<img src>` / `og:image` 里找；下载用 Python `urllib` 或 `Invoke-WebRequest`。下载后转成可直接看的格式（Pillow 打开 webp/avif 保存为 png 即可）。

## 3. 筛选规则（每张都要真正打开看过）

- 剔除：带明显水印、压缩糊、低于约 800px、主体不符、机位不符角色。
- 同一物体至少保留：1 张全局主视角、2 张不同角度、1 张局部特写；有结构图更好。
- 记录每张图的角色（主参考 / 引导图 / 细节 / 资产示意）与"只取什么"。
- 主参考只能有一张。若用户已给图，以用户给的为准；若用户给的是多张，选一张作主参考并说明冲突时以它为准。
- 版权：参考图只用于理解造型与比例；最终 3D 场景不得把参考图作为贴图/背景/投影使用。若角色需要商用，优先选 CC0 / 公有领域 / 开放许可（在 `INDEX.md` 记许可）。

## 4. 索引模板 `refs/INDEX.md`

```markdown
# 参考索引

| 文件 | 角色 | 只取什么 | 来源 URL | 许可 / 作者 | 备注 |
|---|---|---|---|---|---|
| main.png | 主参考（pilot） | 机位、构图、比例、明暗 | https://... | CC BY-SA / 作者 | 分辨率 1920×1080 |
| statue_front.png | 引导图 | 冠饰、肩臂、衣褶 | https://... | 公有领域 / 馆藏 | 博物馆藏 |
| roof_kit.png | 资产示意 | 瓦垄、斗拱、脊兽构件 | https://... | 教程页 | 只取构件形式 |
```

打印式检查：`INDEX.md` 里每张引导图是否都写清了"只取什么"；有没有未记来源的图。

## 5. 从参考到数字

看完了别直接开始建模，先把量出来的东西写进 `SPEC.md`：主参考的构图占比、相机角度、尺寸关系、色彩、数量、禁止项。方法见 `prompt-blueprint.md` 与 `case-water-moon-guanyin.md`。
