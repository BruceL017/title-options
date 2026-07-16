# title-options

[中文](README.md) | [English](README_EN.md)

`title-options` 是一个可安装的双语 Agent Skill，为已完成的文章、片段或“旧标题 + 正文”生成真实、可兑现且适配平台的标题。仓库默认展示中文说明，Skill 本身支持中英文输入与输出。

## 支持平台

- 微信公众号
- 小红书
- 知乎
- 微博
- 头条号

Skill 只负责标题生成和旧标题优化，不负责选题、正文、封面、开头、视频标题、SEO title tags、落地页或广告 headline、邮件主题、产品命名或课程命名。

## 事实边界

允许有张力的表达，但绝不新增原文没有的时间、数字、权威、引语、因果、冲突或结果。普通生成只以输入正文为事实源；医疗、法律、金融和安全内容不得被强化为确定性承诺。

## 内容感知路由

Skill 会在事实卡之后建立隐藏的 `ContentProfile`，并为每篇正文只选择一个主内容类型：

- 教程工作流
- 对比评测
- 产品评测
- 研究论文解读
- 开源项目
- 新闻发布
- 案例经验
- 资源清单
- 观点分析

主类型只调整 canonical strategy 的候选优先级，不会创建新事实或改变输出结构。

候选生成还包含以下内部机制：

- 疑问句、第一人称、数字清单、附带资源、对比和纠正式均有事实形式门禁。
- 每个初始隐藏候选池覆盖 `ACCURATE_CLEAR`、`PLATFORM_NATIVE` 和 `INFORMATION_DENSE` 通道。
- 当 `time_dependency != intrinsic` 时，每个初始池至少生成 2 个 `EVERGREEN` 候选。
- `ContentProfile`、主类型、候选通道、内部评分和路由理由均不对外展示。

## 输入

- 一篇粘贴的已完成文章或片段，或一个本地 `.md` 文件
- 至少一个支持的平台
- 可选：旧标题、目标、数量、语言、语气、品牌参考和明确的联网核验要求

首版不接受 URL、DOCX、PDF 或 TXT 作为文章输入。

## 默认输出

- 单平台：10 个候选和 Top 3
- 多平台：每个平台 5 个候选和 Top 1
- 单平台旧标题：5 个“保留方向优化”与 5 个“换策略重写”
- 默认中文输出并保留英文实体；用户可明确覆盖语言、数量、目标或使用 `titles only`

用户偏好不能覆盖事实、安全、输入或平台必需格式门禁。

## 安装

将内层 `title-options/` 目录复制到 Agent 的 Skills 目录：

```bash
cp -R title-options "${CODEX_HOME:-$HOME/.codex}/skills/title-options"
```

## 仓库结构

```text
title-options/
├── .gitignore
├── README.md
├── README_EN.md
├── LICENSE
├── NOTICE
├── tests/test_skill_contract.py
└── title-options/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/title-system.md
    ├── references/content-routing.md
    ├── references/platform-playbooks.md
    ├── LICENSE
    └── NOTICE
```

内层 `title-options/` 是可安装的 Skill，外层目录是独立源码仓库。

## 验证

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" title-options
python3 -m unittest discover -s tests -v
git diff --check
```

当前静态合同测试共 41 项。

## 许可与来源

采用 [MIT License](LICENSE)，Copyright (c) 2026 BruceL017。

方法级来源及许可证边界见 [NOTICE](NOTICE)。
