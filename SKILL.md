---
name: short-drama-finishing
description: 根据剧本和已有视频逐集精剪短剧，定位对白、口型、节奏、穿帮、字幕、配乐和输出问题，独立审片、判断最小补镜范围并按版本交付。适用于单集返修、多集滚动制作和交接。
---

# 短剧精剪

初次配置、管理素材或追查版本时，参考[从零开始的环境配置](references/setup.md)。ChatCut 用于可视化管理工程与时间线，Ego 用于网页溯源，两者均可选。沿用现有工具也可以，不因缺少扩展中止能做的工作，不自动安装。

**先让观众看懂一整场戏。** 一处剪点再干净，如果接上后不知道谁在说话、人物为何行动或情绪为何变化，就退回再剪。

先明确任务是剪辑、返修、只审还是整理补片。只审时不改文件。已有工程优先用原工具和确认过的样式。保持原片和已签版本可恢复。没有相关工具或素材时，说明能验证什么，不虚构执行结果。

## 每集都要核实

1. [项目准备](references/project.md)与[剧情粗剪](references/story.md)。检查集号、关键转折、末句和相邻集承接。缺场转[最小补镜](references/reshoot.md)。
2. [声画与穿帮](references/sync.md)、[对白与语速](references/speech.md)。用原速判断，再逐句核人、声、嘴、动作和听者反应。遇到裁切、变速或借镜，按[动作检查](references/motion.md)复看完整动作。
3. [字幕与人物名牌](references/captions.md)、[声音、配乐与调色](references/sound.md)。先定表演和构图，再按成片逐句排字、布置音乐与留白。
4. [独立审核与内容预审](references/review.md)、[技术验收与交付](references/delivery.md)。使用实际导出文件，完整复看。返修必须对应新版本复审。技术检测、实机观看、内部预审和平台结果分开写。

## 按任务追加

| 任务 | 要用的文件 |
|---|---|
| 多集、资源不足、换岗 | [分工与恢复](references/dispatch.md) · [五集自查](references/batch.md) · [交接单](assets/handoff.md) |
| 独立审片或回查 | [审核表](assets/review.md) · [本地预查](scripts/preflight.py) |
| 下载、整理和试听短剧 BGM | [网盘分享入口与本地分类](references/sound.md#精选短剧-bgm-分类整理)，先核本地已有曲库和可获取范围 |
| 明显缺陷且无法自然修复 | [内部补镜单](assets/reshoot.md)，对外交付仅列集号、片段和最少补什么 |
| 更新与检验方法 | [示例](references/history.md) · [维护说明](references/maintenance.md) · [结构检查](scripts/check_skill.py) |

**恢复工作时**，先确认当前集、版本、责任人和仍在运行的任务。只读本阶段原文和必要证据。未完成的审核不能沿用旧版签字。
