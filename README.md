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
