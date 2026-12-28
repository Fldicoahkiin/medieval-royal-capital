# 中世纪王都 Flacier

架空的 14 世纪王都，在 Blender 5.3 里完全由 Python 脚本生成，没有手工建模。可以从城外过桥、进城、穿过集市，一直走到大教堂和王宫大厅里。

![河湾远眺](stills/01_vista.png)

| | |
|---|---|
| ![石桥](stills/02_bridge.png) | ![集市街](stills/04_market.png) |
| ![大教堂中殿](stills/14_nave.png) | ![王家礼拜堂](stills/17_chapel.png) |
| ![王宫大厅](stills/18_hall.png) | ![俯瞰全城](stills/11_aerial.png) |

其余静帧在 [`stills/`](stills)。原始提示词在 [`docs/提示词.md`](docs/提示词.md)，做法和取舍在 [`docs/制作过程.md`](docs/制作过程.md)。

## 打开

1. 用 Blender 5.3 或更新的版本。保持目录结构不变：`Flacier.blend` 从 `library/` 链接构件，从 `assets/` 读取贴图。
2. 苹果电脑双击 `打开王都.command`，会进入相机视角，并让 Cycles 使用显卡。按 `Z` 选“渲染”看成片效果。内存超过 32 GB 的电脑会直接进入渲染视图。也可以直接打开 `Flacier.blend`。
   - 第一次用显卡渲染要先编译，可能要十几分钟，之后就快了。
   - 场景很大，渲染时约占 9 GB 内存。16 GB 内存的电脑请先关掉其他大程序。
3. **渲染成片画面**：场景选“静帧”，在 `Cameras` 集合里选一个相机，按 `Ctrl+小键盘0` 设为当前相机，再按 `F12`。雾、辉光、调色、暗角都在合成器里，曝光随相机切换，出来的就是 `stills/` 里的画面。
4. **看影片运镜**：场景切到“影片”，按空格播放。演示片的 31 个镜头按时间轴标记自动切换。
5. **自由行走**：视图 › 导航 › 行走导航，`WASD` 移动，`Tab` 开关重力。视口卡顿时先隐藏 `Nature` 和 `Props` 集合。

## 规模

| 项目 | 数量 |
|---|---|
| 城墙内范围 | 约 820 × 570 米，高差约 74 米 |
| 民居 | 2423 栋，96 种户型，另有平原村庄 |
| 道路 | 24 段（含石桥和城堡坡道），其中 4 条石阶巷 |
| 城堡 | 上城堡（王宫）、王后堡、河堡，另有桥头门塔、两座城门 |
| 大教堂 | 长约 110 米，南塔尖顶完工，北塔在建 |
| 室内 | 大教堂（中殿、侧廊、耳堂、唱诗席、祭坛）、王家礼拜堂、王宫大厅；门是真开的，能从街上走进去 |
| 人物与道具 | 约 4700 个实例；植被约 2.5 万个实例 |

## 考据怎么落到设计上

| 参考 | 取用 |
|---|---|
| 托莱多、伯尔尼、捷克克鲁姆洛夫 | 河湾三面环城。实测 1.2 公里见方内高差分别为 112、86、75 米，本城定在约 74 米 |
| 爱丁堡老城 | 岩丘在一端、山脊向东拖尾，高街沿脊连接城堡与主教堂 |
| 卡尔卡松 | 雉堞城墙、圆塔、木制悬廊；老城内建筑占地中位数 59 平方米（按 OpenStreetMap 量得），民居地块据此定为 5–9 米面宽 |
| 查理大桥、瓦伦特雷桥 | 石桥配门塔、分水尖墩、桥上神龛 |
| 阿维尼翁教皇宫、万塞讷、库西、皮埃尔丰 | 大主塔四角附塔、高拱突堞、陡坡石板瓦顶 |
| 兰斯、亚眠一系的哥特主教堂；科隆长期停工的塔 | 三门西立面、玫瑰窗、双层飞扶壁；北塔脚手架与踏轮吊车 |
| 格但斯克老吊车 | 码头踏轮起重塔 |
| 巴黎圣礼拜堂 | 王家礼拜堂：蓝底金星拱顶、彩绘束柱、几乎全为彩窗的墙面 |
| 沙特尔、亚眠、兰斯的中殿 | 三段式立面、四分肋拱、地面迷宫、束柱与拱廊 |
| 威斯敏斯特大厅、彭斯赫斯特庄园大厅 | 锤梁屋架、高台王座、屏风隔间与乐手廊 |
| 约克肉铺街、爱丁堡 Vennel | 逐层出挑的窄巷，石阶巷尽头对着城堡 |
| 《天国：拯救 2》《巫师 3》《瘟疫传说：安魂曲》《刺客信条：大革命》官方截图 | 只学构图层次：前景框景、中景街道、远景塔群；行业聚街、路线上的对景。没有复制任何游戏模型 |

街景只取到 12 个目标机位中的 9 个（丁南、罗滕堡、特鲁瓦没有返回全景）。

## 目录

| 位置 | 内容 |
|---|---|
| `Flacier.blend` | 全城场景：20 个静帧机位，31 个影片镜头 |
| `library/` | 民居、地标、人物道具、植被四个构件库 |
| `assets/` | 贴图、天空、人体基础网格、字体、远山高程 |
| `src/` | 全部生成、渲染和合成脚本 |
| `build/lib_*.blend` | 精简后的植物和小道具扫描，重新生成全城时使用 |
| `stills/` | 20 张 1080p 静帧 |
| `docs/` | 提示词和制作过程 |

影片超过 GitHub 的单文件上限，没有放进仓库。

## 重新生成

脚本需要 `bpy==5.3.1`、`numpy`、`scipy`、`shapely`、`pillow`、`OpenEXR`、`opencv-python-headless`，影片部分还需要 `ffmpeg` 和 `g++`。

生成全城：

```bash
python src/build.py
```

渲染某个机位（最后一项是机位编号）：

```bash
python src/render.py build/flacier.blend out/final 1920 1080 64 01,08
```

导出和仓库里一样的 `Flacier.blend`：

```bash
python src/package_blend.py build/flacier.blend Flacier.blend split
```

| 脚本 | 做什么 |
|---|---|
| `plan.py` | 城市规划：地形、河道、道路、地块 |
| `houses.py` | 96 种民居户型 |
| `landmarks.py`、`interiors.py` | 城堡、大教堂、城墙、石桥和三处室内 |
| `people.py`、`props.py` | 人物与步态、集市、船、植被、炊烟 |
| `mats.py`、`paint.py` | 材质与风化、祭坛画和挂毯 |
| `build.py` | 组装全城 |
| `compose.py`、`grade.py` | 成片调色：合成器版和 Python 版 |
| `parity.py` | 比对两种调色的结果 |
| `film.py`、`keys.py`、`walkers.py` | 运镜、关键帧、行人 |
| `demo_passes.py` | 白模与线框分层、剖切、入夜、户型阵列 |
| `cut4.py`、`fx.py`、`native/fx.cpp` | 补帧、叠加、调色 |
| `score.py`、`longcut.py` | 配乐、剪辑和字幕 |

`get_assets.py` 从 Poly Haven 重新下载原始素材，约 2 GB，只有重做 `build/lib_*.blend` 时才用得到。

## 素材与资料来源

- 材质、天空、部分植物与木桶木箱：[Poly Haven](https://polyhaven.com)（CC0）
- 人体基础网格、骨骼与体型目标：[MakeHuman](http://www.makehumancommunity.org)（CC0）；衣服、头发、鞋帽和姿势由 `people.py` 生成
- 片头字体：Cormorant Garamond、思源宋体（SIL OFL）
- 远山高程：AWS Terrain Tiles（菲森一带阿尔卑斯山麓，南北镜像）
- 街道与建筑占地：© OpenStreetMap 贡献者
- [Cité de Carcassonne（UNESCO）](https://whc.unesco.org/en/list/345/)
- [Kuttenberg: A Medieval Metropolis（Deep Silver）](https://www.deepsilver.com/games/kingdom-come-deliverance-ii/news/kuttenberg-a-medieval-metropolis)
- [Building an Authentic Bohemia（Xbox Wire）](https://news.xbox.com/en-us/2025/02/04/building-an-authentic-bohemia-in-kingdom-come-deliverance-2/)
- [The Witcher in Gdańsk](https://inyourpocket.com/gdansk/the-witcher-in-gdansk-how-the-city-inspired-the_77307f)
- [苏格兰早期城镇的地块与街线（Cambridge）](https://cambridge.org/core/services/aop-cambridge-core/content/view/4FC18665945BC7A9144C4C9165838A5A/S0963926814000789a.pdf/framework_and_form_burgage_plots_street_lines_and_domestic_architecture_in_early_urban_scotland.pdf)
