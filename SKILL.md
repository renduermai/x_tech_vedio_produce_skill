---
name: agent-video-studio
description: |
  v2：将 GitHub 项目或参考视频制作成 Agent 协作与可视化输入输出演示；先生成5–10秒横版预览和GIF，支持弹窗或聊天修改、中文输出多选、英文需求确认、英文输出多选、多语言文字层与ZIP交付。
  触发词：Agent 演示视频、GitHub 项目视频、横版预览GIF、竖版完整视频、Remotion、参考视频风格、视频转英文、多语言视频。
allowed-tools: Bash(node:*) Bash(npm:*) Bash(npx:*) Bash(python:*) Bash(git:*) Bash(ffmpeg:*) Bash(ffprobe:*) read write edit glob grep websearch browser question
---

# Agent Video Studio · v2

把 GitHub 项目转换为可编辑、可复用、可本地渲染的 Agent 协作演示视频。默认使用 Remotion + React + TypeScript + SVG/CSS 帧动画，不以网页录屏代替程序化动画，不默认调用付费模型或 AI 视频 API。

## 启动

> 欢迎使用 Agent Video Studio。我可以把 GitHub 或本地项目转化为可视化输入输出与 Agent 协作演示视频。请发送项目链接/路径，或直接上传参考视频；然后选择内置视觉模板或参考视频模式。

1. GitHub 链接、本地项目路径均为可接受的项目输入；只有参考视频时也可开始，但需在聊天中补充产品名、核心输入输出和 Agent/流程说明，不强制要求 GitHub。
2. 选择内置视觉模板、上传参考视频或两者结合。模板提供视觉规范与生成提示词，不声称附带现成组件库。
3. 按 `permissions.md` 一次性申请全部可预见权限；不得把声明当作已获授权。
4. 按 `workflow.md` 执行状态机，按 `estimates.md` 汇报进度和积分。

## v2 状态机

```text
INTAKE → PERMISSION → ANALYZE → DESIGN
→ 5–10秒横版预览 MP4 + 横版 GIF
→ 弹窗/聊天：确认或修改
→ 中文输出多选：
   [竖屏预览+GIF] [横版完整视频] [竖版完整视频]
→ 是否需要英文版？
   否 → VERIFY → PACKAGE
   是 → 英文输出多选：
        [英文横版预览+GIF] [英文横版完整视频] [英文竖版完整视频]
        → 中英文对照表确认 → ENGLISH PRODUCTION
        → VERIFY → PACKAGE
```

## 强制门禁

- 初版未确认，不生成中文完整版。
- 修改意见只影响指定层，并同时更新预览 MP4 与 GIF。
- 所有 MP4 未选择不生成；所有 GIF 由对应 MP4 经 FFmpeg 转换，不重复渲染动画。
- 不需要英文版时跳过英文全流程。
- 英文渲染前必须先提交中英文对照表并确认；所有英文输出共用一次提取、翻译和 OCR 缓存。
- 不修改原业务系统，不伪造新闻、行情、成交、收益、实际积分或未开发功能。

## 进度与对话约束

每完成 20%、40%、60%、80%、100% 汇报一次：

> 目前进行到：{阶段}；已完成 {N}%；{实测或估算}消耗：{points} 积分。

客户端有计数器时使用实测，否则标注估算。初版后报告已耗与当前所选后续输出的预计增量。不贴完整代码、视频帧或长日志，不逐帧展示，只报告异常、确认点和结果。

## 视觉基线

近黑背景、白色主文字、等宽数字、圆角面板；青绿表示确认/运行，黄色表示待验证，红色表示反证/风险，灰色表示未激活。保持明确焦点，不堆叠全部 Agent 说明，不做成 PPT 翻页，不添加无意义粒子和夸张收益宣传。

## 资源导航

| 资源 | 用途 |
|---|---|
| `workflow.md` | v2 完整交互和制作流程 |
| `permissions.md` | 一次性权限与操作边界 |
| `prompts.md` | 实际提示词、可复用模板与功能映射 |
| `case-study.md` | 本次实践证据与优化经验 |
| `estimates.md` | 进度和积分模型 |
| `progress.py` | 一致的进度报告 |
| `media_tools.py` | OCR 缓存与翻译一致性核验 |
| `selection_plan.py` | 选择矩阵、精确文件、GIF 来源与动态估算 |
| `package_delivery.py` | 安全 ZIP 打包 |
| `project-brief.json` | v2 中英文输出选择矩阵 |
| `locales` | 中英文案示例 |
| `translation-table.template.md` | 翻译确认表 |
| `CHANGELOG.md` | v1 / v2 变更记录 |

资源分别位于同名 references、scripts、assets 目录；CHANGELOG 位于 Skill 根目录。

## 失败处理

优先读取错误日志并局部修复，不轻易推倒重做。OCR 不可用、权限未批准、素材无法读取或用户尚未确认时，明确暂停在对应阶段，不伪造完成状态。
