<div align="center">

# Agent Video Studio

**把 GitHub 项目转化为可编辑、可复用、可本地渲染的 Agent 协作演示视频。**

可视化输入输出 · Agent 节点协作 · 事件流转 · 多语言文字层 · 本地渲染

![Version](https://img.shields.io/badge/version-v2.0-35e0bd)
![Remotion](https://img.shields.io/badge/Remotion-React%20%2B%20TypeScript-18181b)
![FFmpeg](https://img.shields.io/badge/FFmpeg-local-f4c95d)

[快速开始](#快速开始) · [工作流程](#工作流程) · [输出选择](#输出选择) · [更新记录](./CHANGELOG.md)

</div>

## 视频预览 / Preview

![Agent Video Studio 动态预览](./assets/preview.gif)

**[在 B 站查看完整视频效果](https://www.bilibili.com/video/BV1gQ1kzqEMd/?vd_source=db64a6a12d7e62f2c0a80895156f2fb4)**

这个视频对应的项目是 **[Antifragile Multi-Agent System](https://github.com/renduermai/Antifragile-Multi-Agent-System-)**：

> 观察世界 → 发现异常 → 积累证据 → 推演事件 → 判断市场有没有低估 → 计算期权赔率

## 这是什么？

Agent Video Studio 是一个面向 Coding Agent 的视频制作 Skill。它读取 GitHub 或本地项目，理解产品的输入、处理过程和输出，再使用 **Remotion + React + TypeScript + SVG/CSS** 生成程序化动画。

你可以直接选择内置的深色 Agent 研究终端视觉模板，也可以上传参考视频，让 Skill 提取其布局、配色、节点高亮、信息流动和动态时间推进方式。

不以网页录屏代替程序化动画，不默认调用付费模型或 AI 视频生成 API。

## 核心能力

- **项目驱动**：读取 README、架构、案例和运行记录，提取真实输入输出与 Agent 职责。
- **模板或参考视频**：使用内置视觉规范，或通过少量关键帧分析用户上传的视频。
- **低成本初版**：首先生成 5–10 秒横版 MP4 和横版 GIF，避免直接渲染完整版。
- **确认与修改**：通过弹窗/选项确认，或直接在聊天框输入修改意见。
- **按需多选**：未选择的视频和衍生文件不会生成。
- **中文与英文分离**：文案分别保存于 `zh.json`、`en.json`，组件读取统一数据键。
- **翻译确认门**：英文渲染前先提交中英文对照表，确认后才修改文字层。
- **OCR 缓存**：只有成片时，OCR 按视频哈希缓存；完整结果可复用，失败结果不会误命中。
- **权限集中申请**：开始时一次说明文件、命令、网络、预览和渲染权限。
- **进度与积分提示**：每完成 20% 汇报阶段；优先使用实测值，否则明确标注估算。
- **完整交付**：源工程、语言 JSON、分镜、脚本和实际选择的视频/GIF 可打包为 ZIP。

## 工作流程

```text
GitHub / 本地项目 / 参考视频
          ↓
统一权限申请与项目分析
          ↓
5–10 秒横版预览 MP4 + 横版 GIF
          ↓
弹窗或聊天框：确认 / 修改
          ↓
中文输出多选
[竖屏预览+GIF] [横版完整视频] [竖版完整视频]
          ↓
是否需要英文版？
          ├─ 否 → 校验与 ZIP 交付
          └─ 是 → 英文输出多选
                  [英文横版预览+GIF]
                  [英文横版完整视频]
                  [英文竖版完整视频]
                          ↓
                  中英文对照表确认
                          ↓
                  英文渲染、校验与 ZIP 交付
```

## 输出选择

所有输出均为可选项；只有用户实际选择后才渲染。

| 语言 | 可选输出 | 说明 |
|---|---|---|
| 中文 | 竖屏预览 + GIF | 5–10 秒，按竖屏重新排版 |
| 中文 | 横版完整视频 | 默认约 80–85 秒，1920×1080 |
| 中文 | 竖版完整视频 | 默认约 60 秒，1080×1920 |
| 英文 | 横版预览 + GIF | 5–10 秒英文横版 |
| 英文 | 横版完整视频 | 复用同一英文文案与场景 |
| 英文 | 竖版完整视频 | 复用同一英文文案与竖屏布局 |

GIF 均由对应 MP4 通过 FFmpeg 转换，**不会重复渲染动画**。

## 快速开始

### 1. 获取项目

```bash
git clone https://github.com/renduermai/x_tech_vedio_produce_skill.git
```

也可以直接下载经过校验的 Skill 包：

**[agent-video-studio-v2.zip](./assets/agent-video-studio-v2.zip)**

### 2. 导入 Coding Agent

将本仓库中 `SKILL.md` 所在的目录导入支持 Agent Skills 的客户端。CodeArts 可将技能放入用户 skills 目录后重新开启会话。

运行环境根据实际任务需要：

- Node.js、npm / npx
- Python
- Git
- FFmpeg、FFprobe
- Remotion 及其本地浏览器渲染环境

只有成片且没有源工程或字幕时，还需要可用的本地 OCR 引擎或平台 OCR 能力。

### 3. 在聊天框开始

```text
使用 agent-video-studio，读取 https://github.com/your-name/your-project，使用内置视觉模板，先生成横版预览和 GIF。
```

上传参考视频时：

```text
使用 agent-video-studio，读取我的项目，并参考我上传的视频风格生成产品演示。
```

英文版可以直接说：

```text
把刚才的视频里面所有的中文，改成英文，其他都不变，再给我一版
```

Skill 会先提供中英文对照表；确认后才渲染。

## 视觉模板

内置模板采用简洁、专业的金融研究终端风格：

- 深灰色或近黑色背景，白色主要文字和等宽数字。
- 青绿色：证据确认、路径推进、正常运行。
- 黄色：待验证和不确定性。
- 红色：反证、风险和审核失败。
- 灰色：未激活或失效路径。
- 支持信息卡片、Agent 小球、节点高亮、关联线、事件演化树、动态数字、运行日志与邮件提醒。

模板包含视觉规范和代码生成提示词，并按项目生成 Remotion 工程；不是一个独立的通用组件库。

## 项目结构

```text
x_tech_vedio_produce_skill/
├── SKILL.md
├── CHANGELOG.md
├── assets/
│   ├── preview.gif
│   ├── agent-video-studio-v2.zip
│   ├── project-brief.json
│   ├── translation-table.template.md
│   └── locales/
├── references/
│   ├── workflow.md
│   ├── permissions.md
│   ├── prompts.md
│   ├── estimates.md
│   └── case-study.md
└── scripts/
│   ├── selection_plan.py
│   ├── progress.py
│   ├── media_tools.py
│   └── package_delivery.py
```

## 工具脚本

```bash
# 生成当前语言的精确 MP4/GIF 文件与任务清单
python -m scripts.selection_plan --brief <brief.json> --language zh

# 按实际选择输出进度与估算积分
python -m scripts.progress --mode full --percent 40 --brief <brief.json>

# 检查视频编码、画幅、FPS、时长及参考一致性
python -m scripts.media_tools verify <video.mp4> --reference <source.mp4>

# 将明确指定的交付文件安全打包
python -m scripts.package_delivery <files...> --root <project> --output <delivery.zip>
```

## 权限与数据边界

- 只在独立视频目录写入，不修改原 Python 后端、数据库、业务逻辑或正常前端功能。
- 删除用户文件、付费服务、外部上传、真实邮件发送和系统级修改需要单独确认。
- 不伪造真实新闻、市场行情、成交记录、投资收益、实际积分或未开发功能。
- 模拟内容必须明确标注。
- 私有仓库优先复用用户已有 Git 凭据，不在聊天中索取 token。
- 不将密钥、凭据、node_modules、浏览器缓存或大段日志打入交付 ZIP。

完整权限说明见 [permissions.md](./references/permissions.md)。

## 更新记录

- **v2**：5–10 秒横版预览+GIF、弹窗/聊天修改、中文输出多选、英文需求确认、英文输出多选、选择驱动的文件名与动态估算。
- **v1**：GitHub 输入、参考视频、初版确认、按需完整版、多语言、OCR 缓存和 ZIP 交付。

详见 [CHANGELOG.md](./CHANGELOG.md)。

## 联系 / Contact

- **邮箱**：1124742205@qq.com
- **个人网站 / Website**：[myrenduermai.com](https://myrenduermai.com)
