# 短剧精剪与独立审片

一套中文 Agent Skill，适合把分段短剧素材剪成完整单集、返修已交付版本，或独立检查字幕、节奏和声画连续性。

**第一次使用？** 先看[从零开始的环境配置参考](references/setup.md)。ChatCut 和 Ego 都是可选扩展。前者方便在时间线上对照素材与版本，后者方便记录网页来源。手册还提供了不用这两项工具的做法，以及一张可直接复制的来源与版本台账。

**判断一处修改是否值得保留，可以从三个问题开始。** 第一次看，能听懂谁在说什么吗？看得到对方为什么这么反应吗？这一个动作接到下一镜，还自然吗？

## 快速使用

把仓库作为一个名为 `short-drama-finishing` 的目录放入支持 Skill 的工具中。使用 Codex 时，可在目标项目的 `.agents/skills/` 下放这个目录。确认目录内能直接找到 [SKILL.md](SKILL.md)。同名目录已有私有配置时，先另存或选择独立项目。

可以从下面的任务开始。

> 用 $short-drama-finishing 检查这集的电话戏。先独立看成片，再对照剧本和原声。只列正常观看会误认说话人的地方，标出成片和原片时码，先别改视频。

> 用 $short-drama-finishing 按集号滚动精剪。原速清楚就保持，字幕与音乐跟着表演走。每集交独立审核，复审通过后再放进交付目录。无法自然修复时只给最小补镜范围。

## 仓库内容

| 入口 | 用途 |
|---|---|
| [工作步骤](SKILL.md) | 按当前任务打开相应手册 |
| [精选短剧 BGM 分类整理](references/sound.md#精选短剧-bgm-分类整理) | 夸克、百度网盘分享入口与 Agent 本地入库流程 |
| [判断案例](references/history.md) | 练习辨别误口型、停顿、裁切和缺场 |
| [交接单](assets/handoff.md) · [审核表](assets/review.md) · [补镜单](assets/reshoot.md) | 复制到自己的工作区填写 |
| [字幕与成片预查](scripts/preflight.py) | 本地检查 ASS、可选的音视频时间与跨集复用 |
| [结构自检](scripts/check_skill.py) | 核对模块、链接与预查样例 |

## 本地验证

在仓库根目录，用 Python 3.10 或更高版本执行。结构和字幕检查仅用标准库。

```sh
python scripts/check_skill.py
python scripts/preflight.py --help
python scripts/preflight.py --ass episode.ass
```

可选的 MP4 解码检查需要在当前 Python 环境安装 PyAV。参数示例和检查范围见[技术验收](references/delivery.md)。脚本在本地读取指定文件，仅向终端打印结果。实际剪辑需要可用的剪辑工具和自己的素材。脚本没有自动签审、生成媒体或发布功能。

项目路径、剧本、媒体、曲库、字体和已填写的表格留在自己的项目中。请按实际使用范围核实素材授权和投稿要求。
