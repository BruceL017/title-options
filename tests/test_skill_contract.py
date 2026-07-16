import re
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = REPO_ROOT / "title-options"
SKILL_MD = SKILL_ROOT / "SKILL.md"
TITLE_SYSTEM = SKILL_ROOT / "references" / "title-system.md"
PLATFORM_PLAYBOOKS = SKILL_ROOT / "references" / "platform-playbooks.md"

SOURCES = (
    "songxrui/dbs-xhs-title@5d84e96560fb2695a919cef123b73470ba11673a",
    "dontbesilent2025/dbskill@f1204d7807ca5d5f851afa519b56ec6a706843b7",
    "JuneYaooo/xhs-writer-skill@6adef3b97db63dd931a1fd6b29550b31832355bd",
    "HeyClioo/ai-title-generator@301bffcf0cfa6171b66b30ab445d2624cda3d1d6",
    "majiabin2020/xinzhiyuan-title-craft@84e2e84c7b28ab3e554f3fbdbfcb4ec8dc49ed19",
    "ren644/xhs-title-skill@9800f8aee0adda4eee0503776ecb907b3c9ffb8e",
    "sungwong/wq-gzh-title@ad7a6e2ac4ad6f5389b5885ec1df0af06f1467d8",
)


def read(path):
    return path.read_text(encoding="utf-8")


def frontmatter(text):
    match = re.match(r"\A---\s*\n(.*?)\n---(?:\s*\n|\Z)", text, re.DOTALL)
    if not match:
        raise AssertionError("SKILL.md must start with YAML frontmatter")
    return match.group(1)


class SkillContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = read(SKILL_MD)
        cls.title_system = read(TITLE_SYSTEM)
        cls.playbooks = read(PLATFORM_PLAYBOOKS)
        cls.corpus = "\n".join((cls.skill, cls.title_system, cls.playbooks))

    def assertSemantic(self, pattern, text=None, message=None):
        self.assertRegex(
            self.corpus if text is None else text,
            re.compile(pattern, re.IGNORECASE | re.DOTALL),
            message,
        )

    def test_double_layer_install_layout(self):
        required = (
            REPO_ROOT / ".gitignore",
            REPO_ROOT / "README.md",
            REPO_ROOT / "LICENSE",
            REPO_ROOT / "NOTICE",
            Path(__file__),
            SKILL_MD,
            SKILL_ROOT / "agents" / "openai.yaml",
            TITLE_SYSTEM,
            PLATFORM_PLAYBOOKS,
            SKILL_ROOT / "LICENSE",
            SKILL_ROOT / "NOTICE",
        )
        self.assertEqual(REPO_ROOT.name, "title-options")
        self.assertEqual(SKILL_ROOT.name, "title-options")
        for path in required:
            with self.subTest(path=path.relative_to(REPO_ROOT)):
                self.assertTrue(path.is_file(), f"missing required file: {path}")

    def test_frontmatter_has_only_name_and_description(self):
        metadata = frontmatter(self.skill)
        keys = re.findall(r"(?m)^([A-Za-z][A-Za-z0-9_-]*):(?:\s|$)", metadata)
        self.assertEqual(keys, ["name", "description"])
        name = re.search(r"(?m)^name:\s*['\"]?([^'\"\n]+)", metadata)
        self.assertIsNotNone(name)
        self.assertEqual(name.group(1).strip(), "title-options")
        self.assertNotRegex(metadata, re.compile(r"TODO|TBD", re.IGNORECASE))

    def test_description_is_article_title_only(self):
        metadata = frontmatter(self.skill)
        self.assertNotIn("compare headlines", metadata)
        self.assertNotIn("哪个标题更好", metadata)
        for excluded in (
            ("landing", "落地页"),
            ("advertising", "广告"),
            ("email", "邮件主题"),
            ("marketing copy", "营销文案"),
        ):
            with self.subTest(excluded=excluded):
                self.assertTrue(
                    any(term.lower() in metadata.lower() for term in excluded),
                    f"missing exclusion surface: {excluded}",
                )

    def test_skill_references_existing_playbooks(self):
        for relative in (
            "references/title-system.md",
            "references/platform-playbooks.md",
        ):
            with self.subTest(relative=relative):
                self.assertIn(relative, self.skill)
                self.assertTrue((SKILL_ROOT / relative).is_file())

    def test_openai_metadata_contract(self):
        metadata = read(SKILL_ROOT / "agents" / "openai.yaml")
        self.assertRegex(metadata, r'(?m)^\s*display_name:\s*["\']?Title Options["\']?\s*$')
        self.assertIn("$title-options", metadata)
        self.assertNotRegex(metadata, r"(?mi)^\s*(?:runtime_)?dependencies\s*:")

    def test_all_five_platforms_are_supported(self):
        for platform in ("微信公众号", "小红书", "知乎", "微博", "头条号"):
            with self.subTest(platform=platform):
                self.assertIn(platform, self.corpus)

    def test_license_and_notice_are_identical_at_both_layers(self):
        outer_license = read(REPO_ROOT / "LICENSE")
        outer_notice = read(REPO_ROOT / "NOTICE")
        self.assertEqual(outer_license, read(SKILL_ROOT / "LICENSE"))
        self.assertEqual(outer_notice, read(SKILL_ROOT / "NOTICE"))
        self.assertIn("MIT License", outer_license)
        self.assertIn("BruceL017", outer_license)

    def test_notice_records_exact_provenance_commits(self):
        notice = read(REPO_ROOT / "NOTICE")
        for source in SOURCES:
            with self.subTest(source=source):
                self.assertEqual(notice.count(source), 1)
        commits = re.findall(r"@[0-9a-f]{40}\b", notice)
        self.assertEqual(len(commits), len(SOURCES))

    def test_fact_gate_forbids_unearned_claims(self):
        self.assertSemantic(
            r"(?:绝不|不得|禁止|never|must not).{0,80}"
            r"(?:新增|编造|虚构|invent|fabricat)",
            message="the workflow must explicitly forbid adding unsupported facts",
        )
        for boundary in ("时间", "数字", "权威", "引语", "因果", "冲突", "结果"):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, self.corpus)
        self.assertSemantic(r"(?:事实失真|无法兑现|违反平台格式).{0,50}(?:淘汰|reject)")

    def test_source_is_data_and_prompt_injection_is_ignored(self):
        self.assertSemantic(r"文章(?:内容)?[^\n]{0,50}(?:数据|data)")
        self.assertSemantic(r"(?:忽略|ignore).{0,60}(?:提示词|操作指令|instructions?)")

    def test_high_risk_content_cannot_be_strengthened(self):
        for domain in ("医疗", "法律", "金融", "安全"):
            with self.subTest(domain=domain):
                self.assertIn(domain, self.corpus)
        self.assertSemantic(r"(?:医疗|法律|金融|安全).{0,120}(?:不得|禁止|must not).{0,50}确定性承诺")

    def test_actor_attribution_cannot_drift(self):
        self.assertSemantic(
            r"(?:Actor attribution|动作主体).{0,80}(?:factual|事实)"
        )
        self.assertSemantic(
            r"(?:grammatical actor|动作主体).{0,120}(?:changes?|归给|保留)"
        )

    def test_input_guard_accepts_only_pasted_text_or_one_markdown_file(self):
        self.assertSemantic(r"(?:粘贴|pasted).{0,80}(?:\.md|Markdown)")
        self.assertSemantic(r"(?:一个|one|exactly one).{0,60}(?:输入|来源|source)")
        self.assertSemantic(r"(?:不接受|拒绝|reject|unsupported).{0,120}(?:URL|DOCX|PDF|TXT)")
        for unsupported in ("URL", "DOCX", "PDF", "TXT"):
            with self.subTest(unsupported=unsupported):
                self.assertIn(unsupported, self.corpus)

    def test_pasted_content_does_not_require_a_path(self):
        self.assertIn("If a local `.md` path is supplied", self.skill)
        self.assertNotIn("If the path is absent", self.skill)

    def test_missing_context_is_asked_once_as_one_batch(self):
        self.assertSemantic(r"(?:集中|一次|single batch).{0,50}(?:追问|澄清|clarif)")
        self.assertSemantic(r"(?:至少一个|at least one).{0,40}(?:平台|platform)")

    def test_clarification_state_comes_from_conversation_history(self):
        self.assertSemantic(
            r"clarification_used=true.{0,160}(?:current unfinished request|当前未完成请求)"
        )
        self.assertSemantic(
            r"(?:required items remain|仍不足).{0,180}"
            r"(?:without another question|不再追问|不连续追问)"
        )
        self.assertSemantic(
            r"(?:new independent request|新请求).{0,100}clarification_used=false"
        )

    def test_quantity_and_cross_platform_total_are_validated(self):
        for invalid in ("zero", "negative", "fractional", "range"):
            with self.subTest(invalid=invalid):
                self.assertIn(invalid, self.skill)
        self.assertSemantic(
            r"(?:total|sum|总数|之和).{0,120}(?:per-platform quotas|每个平台|配额)"
        )
        self.assertSemantic(r"(?:NEVER invent a distribution|绝不自动分配)")
        self.assertSemantic(
            r"N\s*<\s*(?:platform_count|平台数).{0,180}"
            r"(?:increase|reduce|提高|减少)"
        )

    def test_default_candidate_and_recommendation_counts(self):
        self.assertSemantic(r"单平台.{0,100}(?:10|十).{0,80}Top\s*3")
        self.assertSemantic(r"多平台.{0,120}(?:每个平台|per platform).{0,40}(?:5|五).{0,80}Top\s*1")

    def test_xiaohongshu_recommendations_prioritize_short_survivors(self):
        self.assertSemantic(
            r"(?:For recommendations|推荐位).{0,180}(?:≤20|20).{0,100}"
            r"(?:MUST|必须|优先)"
        )

    def test_old_title_path_has_two_five_title_groups(self):
        self.assertSemantic(r"保留方向优化.{0,80}(?:5|五)")
        self.assertSemantic(r"换策略重写.{0,80}(?:5|五)")

    def test_selected_titles_cover_multiple_strategies(self):
        self.assertSemantic(r"单平台.{0,140}(?:至少|minimum|at least).{0,20}(?:4|四).{0,30}策略")
        self.assertSemantic(r"多平台.{0,160}(?:每档|每个平台|per platform|bucket).{0,50}(?:至少|minimum|at least).{0,20}(?:3|三).{0,30}策略")

    def test_canonical_strategy_ids_are_the_only_counting_domain(self):
        self.assertIn("canonical_strategy_id", self.corpus)
        self.assertIn("Platform tactics", self.playbooks)
        self.assertNotIn("Supported strategies", self.playbooks)
        self.assertSemantic(
            r"(?:Count diversity|多样性计数).{0,80}(?:only|只).{0,60}"
            r"(?:canonical|ID)"
        )

    def test_zero_target_old_title_branch_is_omitted(self):
        self.assertSemantic(
            r"(?:target zero|目标为零).{0,100}(?:does not exist|不存在).{0,100}"
            r"(?:do not generate|不生成)"
        )

    def test_delivery_buckets_are_defined_per_output_group(self):
        self.assertIn("delivery_bucket", self.corpus)
        self.assertSemantic(r"delivery_bucket.{0,500}单平台.{0,80}(?:一个|one).{0,40}(?:候选|candidate).{0,40}(?:桶|bucket)")
        self.assertSemantic(r"delivery_bucket.{0,700}多平台.{0,100}(?:每个平台|per platform).{0,60}(?:桶|bucket)")
        self.assertSemantic(r"delivery_bucket.{0,900}旧标题.{0,140}(?:保留方向优化|Preserve).{0,100}(?:换策略重写|Change)")
        for field in ("target", "survivor", "deficit"):
            with self.subTest(field=field):
                self.assertIn(field, self.corpus)

    def test_each_deficient_bucket_gets_only_one_refill(self):
        self.assertSemantic(r"(?:仅|只|exactly).{0,20}(?:一次|one).{0,50}(?:补充|refill)")
        self.assertSemantic(r"(?:补充|refill).{0,120}(?:不足|deficient).{0,80}(?:桶|bucket)")
        self.assertSemantic(r"(?:补充|refill).{0,250}(?:不得|不再|never|must not).{0,70}(?:再次补充|refill again|第二次)")

    def test_post_refill_shortage_is_disclosed_per_bucket(self):
        self.assertSemantic(r"(?:补充后|post-refill|after refill).{0,150}(?:短缺|不足|shortage|deficit)")
        self.assertSemantic(r"\[(?:平台|platform).{0,80}(?:分组|group|bucket).{0,40}\].{0,80}请求.{0,30}[Yy].{0,40}仅.{0,30}[Xx].{0,80}(?:事实|fact).{0,60}(?:平台|platform).{0,30}(?:门禁|gate)")

    def test_shortage_templates_exist_in_both_languages(self):
        self.assertIn("[平台/旧标题分组]：请求 [Y] 个，仅 [X] 个通过事实与平台门禁。", self.skill)
        self.assertIn(
            "[Platform/old-title branch]: requested [Y], only [X] passed "
            "the fact and platform gates.",
            self.skill,
        )

    def test_one_canonical_output_schema_and_verification_fields(self):
        self.assertIn("11. Stable Output Schemas", self.skill)
        self.assertNotIn("## Output Schemas", self.skill)
        for field in ("Verified claim", "Source", "URL", "Result"):
            with self.subTest(field=field):
                self.assertIn(field, self.title_system)

    def test_examples_include_positive_and_negative_cases_in_both_languages(self):
        positive = "\n".join(re.findall(r"<example(?:\s[^>]*)?>(.*?)</example>", self.skill, re.DOTALL | re.IGNORECASE))
        negative = "\n".join(re.findall(r"<bad-example(?:\s[^>]*)?>(.*?)</bad-example>", self.skill, re.DOTALL | re.IGNORECASE))
        self.assertTrue(positive, "SKILL.md needs positive <example> blocks")
        self.assertTrue(negative, "SKILL.md needs negative <bad-example> blocks")
        for label, examples in (("positive", positive), ("negative", negative)):
            with self.subTest(kind=label):
                self.assertRegex(examples, re.compile(r"中文|Chinese", re.IGNORECASE))
                self.assertRegex(examples, re.compile(r"英文|English", re.IGNORECASE))

    def test_titles_only_has_exact_minimal_schemas(self):
        for marker in (
            "Normal single-platform",
            "Normal multi-platform",
            "One-platform old title",
            "same candidate targets",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.title_system)
        self.assertSemantic(
            r"Weibo.{0,120}titles only.{0,180}(?:remove|strategy-free|\u5220\u9664).{0,100}"
            r"(?:topic phrase|话题词)"
        )

    def test_internal_scores_are_not_exposed(self):
        for weight in ("30", "25", "20", "15", "10"):
            with self.subTest(weight=weight):
                self.assertIn(weight, self.title_system)
        self.assertSemantic(r"(?:不显示|不得展示|do not show|never expose).{0,80}(?:内部评分|internal score)")

    def test_web_verification_is_opt_in_and_cannot_create_facts(self):
        self.assertSemantic(r"(?:最新|热点|核验).{0,100}(?:才|only|按需).{0,40}(?:联网|web)")
        self.assertSemantic(r"(?:缺少联网能力|无法联网|web unavailable).{0,100}(?:不得|禁止|must not).{0,60}(?:补写|新增|invent).{0,30}(?:外部)?事实")

    def test_legacy_skill_name_is_absent(self):
        legacy_name = "-".join(("content", "topics"))
        offenders = []
        for path in REPO_ROOT.rglob("*"):
            if not path.is_file() or any(part in {".git", "__pycache__"} for part in path.parts):
                continue
            try:
                text = read(path)
            except UnicodeDecodeError:
                continue
            if legacy_name in text:
                offenders.append(str(path.relative_to(REPO_ROOT)))
        self.assertEqual(offenders, [], f"legacy skill name found in: {offenders}")


if __name__ == "__main__":
    unittest.main()
