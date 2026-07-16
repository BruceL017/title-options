# title-options

[中文](README.md) | [English](README_EN.md)

`title-options` is an installable bilingual Agent Skill that generates factual, supportable, platform-adapted titles from a finished article, fragment, or an old title paired with its body. The repository displays the Chinese README by default, while the Skill supports both Chinese and English input and output.

## Supported Platforms

- WeChat Official Accounts
- Xiaohongshu
- Zhihu
- Weibo
- Toutiao

The Skill handles title generation and old-title optimization only. It does not create topics, body copy, covers, openings, video titles, SEO title tags, landing-page or advertising headlines, email subjects, product names, or course names.

## Truth Boundary

Expressive tension is allowed, but the Skill never invents a time, number, authority, quotation, causal claim, conflict, or result absent from the source. Ordinary generation uses the supplied body as its only factual source. Medical, legal, financial, and safety content cannot be strengthened into certainty or guarantees.

## Content-Aware Routing

After building the Fact Card, the Skill creates a hidden `ContentProfile` and selects exactly one primary content type for each article:

- Tutorial workflow
- Comparison benchmark
- Product review
- Research explainer
- Open-source project
- News release
- Case experience
- Resource list
- Opinion analysis

The primary type only prioritizes canonical strategies. It never creates facts or changes the public output structure.

Candidate generation also uses these internal mechanisms:

- Questions, first-person claims, numbered lists, attached resources, comparisons, and corrections have form-level fact gates.
- Every initial hidden pool covers the `ACCURATE_CLEAR`, `PLATFORM_NATIVE`, and `INFORMATION_DENSE` lanes.
- When `time_dependency != intrinsic`, every initial pool generates at least two `EVERGREEN` candidates.
- `ContentProfile`, primary type, candidate lanes, internal scores, and routing rationale are never displayed.

## Input

- One pasted finished article or fragment, or one local `.md` file
- At least one supported platform
- Optional: old title, goal, quantity, language, tone, brand reference, and an explicit web-verification request

Version 1 does not accept URL, DOCX, PDF, or TXT article inputs.

## Default Output

- One platform: 10 candidates and Top 3
- Multiple platforms: 5 candidates and Top 1 per platform
- One-platform old-title path: 5 Preserve Direction and 5 Change Strategy candidates
- Chinese output by default with English entities preserved; users may explicitly override language, quantity, goal, or request `titles only`

User preferences cannot override truth, safety, input, or required platform-format gates.

## Installation

Copy the inner `title-options/` directory into the Agent's Skills directory:

```bash
cp -R title-options "${CODEX_HOME:-$HOME/.codex}/skills/title-options"
```

## Repository Layout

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

The inner `title-options/` directory is the installable Skill. The outer directory is the standalone source repository.

## Validation

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" title-options
python3 -m unittest discover -s tests -v
git diff --check
```

The current static contract suite contains 41 tests.

## License And Provenance

Licensed under the [MIT License](LICENSE), Copyright (c) 2026 BruceL017.

See [NOTICE](NOTICE) for method-level provenance and license boundaries.
