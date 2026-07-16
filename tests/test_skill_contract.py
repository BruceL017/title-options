import re
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = REPO_ROOT / "title-options"
SKILL_MD = SKILL_ROOT / "SKILL.md"
TITLE_SYSTEM = SKILL_ROOT / "references" / "title-system.md"
CONTENT_ROUTING = SKILL_ROOT / "references" / "content-routing.md"
PLATFORM_PLAYBOOKS = SKILL_ROOT / "references" / "platform-playbooks.md"

SOURCES = (
    "songxrui/dbs-xhs-title@5d84e96560fb2695a919cef123b73470ba11673a",
    "dontbesilent2025/dbskill@f1204d7807ca5d5f851afa519b56ec6a706843b7",
    "JuneYaooo/xhs-writer-skill@6adef3b97db63dd931a1fd6b29550b31832355bd",
    "HeyClioo/ai-title-generator@301bffcf0cfa6171b66b30ab445d2624cda3d1d6",
    "majiabin2020/xinzhiyuan-title-craft@84e2e84c7b28ab3e554f3fbdbfcb4ec8dc49ed19",
    "ren644/xhs-title-skill@9800f8aee0adda4eee0503776ecb907b3c9ffb8e",
    "sungwong/wq-gzh-title@ad7a6e2ac4ad6f5389b5885ec1df0af06f1467d8",
    "liucongg/liucong-skills@d488b68613e05d70d0283f23bd7eec63b21c1697",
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
        cls.content_routing = read(CONTENT_ROUTING) if CONTENT_ROUTING.is_file() else ""
        cls.playbooks = read(PLATFORM_PLAYBOOKS)
        cls.corpus = "\n".join(
            (cls.skill, cls.title_system, cls.content_routing, cls.playbooks)
        )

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
            CONTENT_ROUTING,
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

    def test_skill_references_existing_playbooks_in_required_order(self):
        for relative in (
            "references/title-system.md",
            "references/content-routing.md",
            "references/platform-playbooks.md",
        ):
            with self.subTest(relative=relative):
                self.assertIn(relative, self.skill)
                self.assertTrue((SKILL_ROOT / relative).is_file())
        positions = [
            self.skill.index(relative)
            for relative in (
                "references/title-system.md",
                "references/content-routing.md",
                "references/platform-playbooks.md",
            )
        ]
        self.assertEqual(positions, sorted(positions))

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

    def test_notice_describes_new_source_as_method_only_apache_research(self):
        notice = read(REPO_ROOT / "NOTICE")
        source_block = notice[notice.index(SOURCES[-1]) :]
        self.assertRegex(source_block, re.compile(r"Apache-2\.0", re.IGNORECASE))
        self.assertSemantic(
            r"(?:method-level|方法级|方法层).{0,160}"
            r"(?:no|不|未).{0,100}(?:templates?|模板|examples?|样例|经验数据|historical data)",
            text=source_block,
        )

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
        self.assertSemantic(
            r"(?:multiple|多个).{0,80}(?:articles?|fragments?|\.md|文章|片段)"
            r".{0,120}(?:choose exactly one source|只选择一个来源)"
        )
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
        self.assertSemantic(
            r"old-title Weibo recommendation.{0,220}\[branch\].{0,100}"
            r"first-line hook.{0,100}topic phrase",
            text=self.title_system,
        )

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

    def test_content_profile_has_fixed_internal_fields_without_new_questions(self):
        self.assertIn("ContentProfile", self.content_routing)
        for field in (
            "primary_content_type",
            "target_reader",
            "reader_problem",
            "core_result_or_conclusion",
            "strongest_evidence",
            "deliverable",
            "voice_mode",
            "time_dependency",
            "evergreen_applicable",
        ):
            with self.subTest(field=field):
                self.assertIn(field, self.content_routing)
        self.assertIn("unknown", self.content_routing)
        self.assertIn("not_present", self.content_routing)
        self.assertSemantic(
            r"ContentProfile.{0,500}(?:不得|不|never|must not).{0,80}"
            r"(?:新增|额外|additional|extra).{0,30}(?:追问|question|clarification)",
            text=self.content_routing,
        )

    def test_exactly_one_primary_content_type_uses_fixed_decision_order(self):
        content_types = (
            "TUTORIAL_WORKFLOW",
            "COMPARISON_BENCHMARK",
            "PRODUCT_REVIEW",
            "RESEARCH_EXPLAINER",
            "OPEN_SOURCE_PROJECT",
            "NEWS_RELEASE",
            "CASE_EXPERIENCE",
            "RESOURCE_LIST",
            "OPINION_ANALYSIS",
        )
        for content_type in content_types:
            with self.subTest(content_type=content_type):
                self.assertIn(content_type, self.content_routing)
        self.assertSemantic(
            r"(?:exactly one|只能选择一个|且仅一个|一个主类型).{0,80}"
            r"(?:primary_content_type|主类型)",
            text=self.content_routing,
        )
        self.assertSemantic(
            r"(?:用户明确|user explicitly).{0,120}(?:正文|source|body).{0,60}"
            r"(?:支持|support).{0,80}(?:采用|use|accept)",
            text=self.content_routing,
        )
        positions = [self.content_routing.find(content_type) for content_type in content_types]
        self.assertTrue(all(position >= 0 for position in positions))
        self.assertEqual(
            positions,
            sorted(positions),
            "the normative single-type decision tree must retain the approved priority",
        )
        self.assertSemantic(
            r"OPINION_ANALYSIS.{0,100}(?:兜底|fallback)",
            text=self.content_routing,
        )

    def test_content_types_prioritize_approved_canonical_strategies(self):
        expected = {
            "TUTORIAL_WORKFLOW": ("VALUE_FIRST", "STRUCTURED_LIST", "PROBLEM_ANSWER"),
            "COMPARISON_BENCHMARK": ("CONTRAST", "EVIDENCE_LED", "DECISION_GUIDE"),
            "PRODUCT_REVIEW": ("EVIDENCE_LED", "DECISION_GUIDE", "BOUNDARY_CLARITY"),
            "RESEARCH_EXPLAINER": ("EVIDENCE_LED", "MECHANISM", "UNCERTAINTY_EXPLAINER"),
            "OPEN_SOURCE_PROJECT": ("ENTITY_CHANGE", "VALUE_FIRST", "IMPACT_SCOPE"),
            "NEWS_RELEASE": ("ENTITY_CHANGE", "IMPACT_SCOPE", "SEARCH_EXACT"),
            "CASE_EXPERIENCE": ("EVIDENCE_LED", "PERSPECTIVE", "BOUNDARY_CLARITY"),
            "RESOURCE_LIST": ("STRUCTURED_LIST", "VALUE_FIRST", "SEARCH_EXACT"),
            "OPINION_ANALYSIS": ("PERSPECTIVE", "TENSION_GAP", "CONTRAST"),
        }
        for content_type, strategies in expected.items():
            with self.subTest(content_type=content_type):
                row = next(
                    (
                        line
                        for line in self.content_routing.splitlines()
                        if content_type in line and all(strategy in line for strategy in strategies)
                    ),
                    None,
                )
                self.assertIsNotNone(
                    row, f"missing approved strategy mapping for {content_type}"
                )
        self.assertSemantic(
            r"min\(3,\s*target,\s*surviving_type_preferred_id_count\)",
            text=self.content_routing,
        )
        self.assertSemantic(
            r"(?:不是|不成为|does not become|not).{0,80}(?:事实门禁|fact gate)",
            text=self.content_routing,
        )

    def test_factual_form_mechanics_are_hard_gates(self):
        hard_gate_requirements = (
            r"(?:疑问|question).{0,100}(?:正文|source|article).{0,60}(?:回答|answer)",
            r"(?:第一人称|first.person).{0,100}(?:作者|author).{0,60}(?:经历|experience|行动|action)",
            r"(?:数字清单|numbered list).{0,100}(?:精确|exact).{0,40}(?:条目|items?)",
            r"(?:附源码|附教程|附提示词|source code|tutorial|prompt).{0,100}(?:对应|corresponding).{0,50}(?:资源|deliverable)",
            r"(?:对比|纠正|comparison|corrective).{0,100}(?:双方|both sides).{0,50}(?:事实|support)",
        )
        for requirement in hard_gate_requirements:
            with self.subTest(requirement=requirement):
                self.assertSemantic(requirement, text=self.content_routing)
        self.assertSemantic(
            r"(?:硬门禁|hard gates?).{0,500}(?:疑问|question).{0,500}"
            r"(?:第一人称|first.person).{0,500}(?:数字清单|numbered list)",
            text=self.content_routing,
        )

    def test_style_mechanics_only_affect_generation_and_ranking(self):
        for mechanism in (
            r"(?:明确结论|clear conclusion).{0,80}(?:肯定句|affirmative)",
            r"(?:一个|one).{0,30}(?:主承诺|main promise)",
            r"(?:第二分句|second clause).{0,80}(?:证据|evidence).{0,80}(?:结果|result).{0,80}(?:交付物|deliverable)",
            r"(?:实体|entity).{0,80}(?:核心变化|core change).{0,50}(?:前置|front)",
            r"(?:标点|punctuation).{0,40}(?:克制|restrain)",
            r"(?:语气|tone).{0,60}voice_mode",
        ):
            with self.subTest(mechanism=mechanism):
                self.assertSemantic(mechanism, text=self.content_routing)
        self.assertSemantic(
            r"(?:只|only).{0,60}(?:生成|generation).{0,40}(?:排序|ranking)",
            text=self.content_routing,
        )
        self.assertSemantic(
            r"(?:不替代|不得替代|never replace|does not replace).{0,60}"
            r"(?:平台)?(?:硬门禁|hard gates?)",
            text=self.content_routing,
        )

    def test_hidden_candidate_lanes_and_conditional_evergreen_contract(self):
        for lane in (
            "ACCURATE_CLEAR",
            "PLATFORM_NATIVE",
            "INFORMATION_DENSE",
            "EVERGREEN",
        ):
            with self.subTest(lane=lane):
                self.assertIn(lane, self.content_routing)
        self.assertSemantic(
            r"(?:lanes?|通道).{0,180}(?:不展示|不得展示|hidden|never display)",
            text=self.content_routing,
        )
        self.assertSemantic(
            r"(?:lanes?|通道).{0,220}(?:不参与|不计入|not counted).{0,80}"
            r"canonical(?:_strategy_id)?",
            text=self.content_routing,
        )
        self.assertSemantic(
            r"time_dependency`?\s*!=\s*`?intrinsic.{0,160}"
            r"(?:每个桶|each bucket).{0,80}(?:至少|at least).{0,20}2.{0,40}EVERGREEN",
            text=self.content_routing,
        )
        self.assertSemantic(
            r"time_dependency.{0,80}intrinsic.{0,160}"
            r"evergreen_applicable`?.{0,20}false.{0,160}"
            r"(?:不强行|不得强行|do not force|must not force)",
            text=self.content_routing,
        )

    def test_content_routing_internals_do_not_change_public_output_schema(self):
        self.assertSemantic(
            r"(?:输出|public output|output).{0,120}(?:不变|unchanged)",
            text=self.content_routing,
        )
        self.assertSemantic(
            r"(?:不得展示|不展示|never display|never render|must not expose).{0,160}"
            r"(?:ContentProfile|primary_content_type|portfolio_lane|候选通道)",
            text=self.content_routing,
        )
        schemas = self.title_system.split(
            "## 11. Stable Output Schemas / 稳定输出结构", 1
        )[1].split("## 12. Completion Conditions / 完成条件", 1)[0]
        for internal_field in (
            "ContentProfile",
            "primary_content_type",
            "portfolio_lane",
            "ACCURATE_CLEAR",
            "PLATFORM_NATIVE",
            "INFORMATION_DENSE",
            "EVERGREEN",
        ):
            with self.subTest(internal_field=internal_field):
                self.assertNotIn(internal_field, schemas)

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
        for scope in ("ARTICLE_FACT", "BRAND_STYLE", "PLATFORM_RULE"):
            with self.subTest(scope=scope):
                self.assertIn(scope, self.title_system)
        self.assertSemantic(
            r"ARTICLE_FACT.{0,180}externally_verified",
            text=self.title_system,
        )
        self.assertSemantic(
            r"(?:BRAND_STYLE|PLATFORM_RULE).{0,120}(?:never enter|绝不进入).{0,40}"
            r"(?:Fact Card|事实卡)",
            text=self.title_system,
        )
        self.assertSemantic(
            r"(?:every scope|三种范围).{0,80}(?:Verification Sources|核验来源)",
            text=self.title_system,
        )
        self.assertSemantic(
            r"Verified claim.{0,180}(?:outcome-neutral|不预设结果).{0,180}Result",
            text=self.title_system,
        )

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
