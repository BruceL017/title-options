# title-options

`title-options` 是一个可安装的中英双语 Agent Skill，为已完成的文章、片段或“旧标题 + 正文”生成真实、可兑现且适配平台的标题。

`title-options` is an installable bilingual Agent Skill that generates factual, supportable, platform-adapted titles from a finished article, fragment, or an old title paired with its body.

## 范围 / Scope

支持 / Supported:

- 微信公众号 / WeChat Official Accounts
- 小红书 / Xiaohongshu
- 知乎 / Zhihu
- 微博 / Weibo
- 头条号 / Toutiao

只负责标题生成和优化。不负责选题、正文、封面、开头、视频标题、SEO title tags 或产品命名。

It handles title generation and optimization only. It does not create topics, body copy, covers, openings, video titles, SEO title tags, or product names.

## 核心边界 / Truth Boundary

允许有张力的表达，但绝不新增原文没有的时间、数字、权威、引语、因果、冲突或结果。

Expressive tension is allowed, but the Skill never invents a time, number, authority, quotation, causal claim, conflict, or result absent from the source.

## 内容感知增强 / Content-Aware Routing

Skill 会在事实卡之后建立隐藏的 `ContentProfile`，只选择一个正文支持的主内容类型，再据此调整 canonical strategy 的候选优先级。无法判断的字段保留为未知或未出现，不会因此追加追问。

After the Fact Card, the Skill builds a hidden `ContentProfile`, selects exactly one source-supported primary content type, and uses it only to prioritize canonical strategies. Unknown or absent fields remain unresolved without triggering another clarification.

候选生成还会执行句式事实门禁：正文必须真的回答疑问、包含作者经历、提供精确条目或对应交付物，标题才能使用相应的疑问句、第一人称、数字清单或“附源码/教程/提示词”等表达；对比和纠正式标题必须有双方事实支持。

Candidate generation also applies form-level truth gates: the source must actually answer a question, contain author experience, list exact items, or provide the named deliverable before the title may use the corresponding question, first-person, numbered-list, or attached-resource form. Comparisons and corrections require source support for both sides.

每个初始隐藏候选池覆盖 `ACCURATE_CLEAR`、`PLATFORM_NATIVE`、`INFORMATION_DENSE` 和 `EVERGREEN` 通道；仅当 `time_dependency != intrinsic` 时，每个初始池才要求至少 2 个长期型候选。补充池不重复这组配额。这些内部字段和路由理由都不会显示给用户。

Each initial hidden candidate pool covers the `ACCURATE_CLEAR`, `PLATFORM_NATIVE`, `INFORMATION_DENSE`, and `EVERGREEN` lanes; each initial pool requires at least two evergreen candidates only when `time_dependency != intrinsic`. Refill pools do not repeat these quotas. These internal fields and routing reasons are never shown.

此次增强不改变输入或输出合同：支持的输入、候选数量、Top N、策略标签、旧标题分组、平台格式、`titles only`、事实边界与核验来源规则均保持不变，也不扩张到标题比较、发布复盘或历史表现数据。

This enhancement does not change the input or output contract: supported inputs, candidate counts, Top N selections, strategy labels, old-title groups, platform formats, `titles only`, Fact Boundary, and Verification Sources behavior remain unchanged. It does not add title comparison, publishing retrospectives, or historical performance data.

## 输入 / Input

- 粘贴的已完成文章或片段 / pasted finished article or fragment
- 一个本地 `.md` 文件 / one local `.md` file
- 至少一个支持的平台 / at least one supported platform

首版不接受 URL、DOCX、PDF 或 TXT 作为文章输入。

Version 1 does not accept URL, DOCX, PDF, or TXT article inputs.

## 目录 / Layout

```text
title-options/
├── .gitignore
├── README.md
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

内层 `title-options/` 是可安装的 Skill 目录；外层是独立源码仓库。

The inner `title-options/` directory is the installable Skill; the outer directory is the standalone source repository.

## 验证 / Validation

```bash
python3 /Users/hkd-xiaobei/.codex/skills/.system/skill-creator/scripts/quick_validate.py title-options
python3 -m unittest discover -s tests -v
git diff --check
```

## 许可 / License

MIT License. Copyright (c) 2026 BruceL017. See `NOTICE` for method-level provenance and license boundaries.
