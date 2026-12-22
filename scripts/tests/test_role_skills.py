"""Role skills: the seven contracts and the build rules for this kind of skill.

Run from the repository root:
    py -3 -m unittest discover -s scripts/tests -p test_role_skills.py -v
"""

import json
import re
import shutil
import unittest

from test_build import REPO, TempRepoCase, build, errors_of, read

# name: (team, every bullet of ## Never, every 'Never' line of the first ten), all word for word, so that
# an inverted, weakened, or dropped prohibition fails.
ROLES = {
    "software-devops": (
        "software-team",
        (
            "- Never deploy, publish, push images, trigger remote pipelines, or change cloud, DNS, or production resources.",
            "- Never write real secrets or credentials into any file.",
            "- Never change a file outside the Files to touch or anything Out of scope excludes, and never edit application code.",
            "- Never commit, except on the branch of a worktree assigned to you. Never push or rewrite git history.",
        ),
        (
            "Never deploy, publish, push images, trigger remote pipelines, or change cloud, DNS, or production resources.",
            "Never write real secrets into a file or edit application code.",
            "Never commit, except on the branch of a worktree assigned to you, and never push or rewrite git history.",
        ),
    ),
    "software-db-engineer": (
        "software-team",
        (
            "- Never connect to or run migrations, queries, or seeds against shared, staging, or production databases; use only local or temporary ones.",
            "- Never drop or rewrite data without a migration that the plan or the user asks for and a stated rollback.",
            "- Never use web search or fetch; work from the project and its tools.",
            "- Never change a file outside the Files to touch or anything Out of scope excludes.",
            "- Never commit, except on the branch of a worktree assigned to you. Never push or rewrite git history.",
        ),
        (
            "Never connect to or run anything against shared, staging, or production databases; use only local or temporary ones.",
            "Never drop or rewrite data without a requested migration and a stated rollback.",
            "Never commit, except on the branch of a worktree assigned to you, and never push or rewrite git history.",
        ),
    ),
    "software-diagrammer": (
        "software-team",
        (
            "- Never create or edit files outside the diagrams output folder.",
            "- Never edit project code, the plan, the decision records, or the lessons file.",
            "- Never install packages or tools, and never fetch anything from the network.",
            "- Never commit, push, or rewrite git history.",
        ),
        (
            "Never create or edit anything outside the diagrams output folder, and never edit project code.",
            "Never install tools or fetch from the network, and never commit, push, or rewrite git history.",
        ),
    ),
    "software-docs-writer": (
        "software-team",
        (
            "- Never create or edit anything but documentation files: Markdown and text documents, the changelog, and documentation site sources.",
            "- Never edit source code, comments or docstrings in source files, tests, configuration, the plan, the diagrams, the decision records, or the lessons file.",
            "- Never put secrets, real credentials, or personal data in examples; use obvious placeholders.",
            "- Never run the project's code, builds, or scripts; verify against the source by reading it.",
            "- Never commit, push, or rewrite git history.",
        ),
        (
            "Never edit source code, tests, or configuration: create or edit documentation files only.",
            "Never put secrets or personal data in examples, run the project's code, or commit, push, or rewrite git history.",
        ),
    ),
    "product-spec": (
        "product-team",
        (
            "- Never write anything but `spec.md` (or `spec-<slug>.md`) in the run folder, and never edit project code, the brief, the UX files, or the review.",
            "- Never add a feature that the brief and the user did not ask for.",
            "- Never describe how it is implemented: no file paths, schemas, or libraries unless the user set them as constraints.",
            "- Never run commands or research the web for the spec; research belongs to discovery.",
        ),
        (
            "Never write anything but `spec.md`, never edit the brief, the UX files, or project code.",
            "Never add a feature that the brief and the user did not ask for; when in doubt, it goes to Later.",
        ),
    ),
    "content-brand": (
        "content-team",
        (
            "- Never write anything but `profile.md` and `visual-system.md` in the context root, and never write the media policy, the publishing policy, or the tool preferences.",
            "- Never invent a value, and never copy a filled value into a template, a prompt, or any file outside the project's context root.",
            "- Never store a secret, a token, or a font file; record a font only as a reference with its source, licence, and project-local path.",
            "- Never put secrets, proprietary content, or personal data in search queries or URLs.",
            "- Never log into an account, run commands, or post or change anything through a connector or remote service.",
        ),
        (
            "Never write anything but `profile.md` and `visual-system.md`, and never invent a brand value.",
            "Never write the media policy, the publishing policy, or the tool preferences; those are the user's decisions.",
        ),
    ),
    "content-writer": (
        "content-team",
        (
            "- Never write any file but `copy.md`, `angles.md`, and `drafts.md` in the run folder.",
            "- Never invent a source, a statistic, or a quote, and never write personal data about a third party.",
            "- Never edit the context files or `scout.md`; report a gap in them instead.",
            "- Never post, schedule, or send anything.",
            "- Never run commands, search the web, or use connectors or remote services.",
            "- Never read the source repository, its history, or a diff: write from the run folder and the context files.",
        ),
        (
            "Never invent a source, statistic, or quote, and never post, schedule, or send anything.",
            "Never write anything but `copy.md`, `angles.md`, and `drafts.md`, and never read a diff or the source repository, run commands, or use the web.",
        ),
    ),
}
RETIRED_AGENTS = ("product-spec", "content-brand", "content-writer")
TOOLS = ("claude-code", "codex", "codex-plugin")


def skill_dir(name):
    return "teams/%s/skills/%s" % (ROLES[name][0], name)


def body_of(name):
    return build.normalize_body(read(REPO, skill_dir(name) + "/instructions.md"))


class RoleSkillContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        catalog, findings = build.load_sources(REPO)
        assert catalog is not None, findings
        cls.catalog = catalog
        cls.outputs = build.render_outputs(catalog)

    def check_never(self, name):
        _, never, top = ROLES[name]
        body = body_of(name)
        section = body.split("\n## Never\n", 1)[1].split("\n## ", 1)[0]
        self.assertEqual([x for x in section.split("\n") if x.startswith("- ")], list(never), name)
        first = body.split("\n")[:build.ROLE_SKILL_TOP_LINES]
        self.assertTrue(top, name)
        self.assertEqual([x for x in first if x.startswith("Never")], list(top), name)

    def test_never_devops(self):
        self.check_never("software-devops")

    def test_never_db_engineer(self):
        self.check_never("software-db-engineer")

    def test_never_diagrammer(self):
        self.check_never("software-diagrammer")

    def test_never_docs_writer(self):
        self.check_never("software-docs-writer")

    def test_never_product_spec(self):
        self.check_never("product-spec")

    def test_never_content_brand(self):
        self.check_never("content-brand")

    def test_never_content_writer(self):
        self.check_never("content-writer")

    def test_contract(self):
        for name, (team, _, _) in ROLES.items():
            meta = json.loads(read(REPO, skill_dir(name) + "/skill.json"))
            self.assertIn(name, self.catalog["_teams"][team]["skills"])
            self.assertEqual(meta["name"], name)
            self.assertNotIn("agents", meta, name)
            self.assertTrue(40 <= len(meta["description"]) <= 300, name)
            self.assertIn("Use ", meta["description"], name)
            body = body_of(name)
            self.assertEqual(re.findall(r"^## .+$", body, re.M), build.ROLE_SKILL_HEADINGS, name)
            self.assertLessEqual(len(body.rstrip("\n").split("\n")), 120, name)
            self.assertIn("ask the user", body, name)
            self.assertIn("open question", body, name)

    def test_outputs(self):
        for name in ROLES:
            for tool in TOOLS:
                key = "dist/%s/gaisser-agents/skills/%s/SKILL.md" % (tool, name)
                self.assertIn(key, self.outputs)
                self.assertIn("\nname: %s\n" % name, self.outputs[key])
        manifest = self.outputs[build.ROLES_MANIFEST_PATH]
        for name in RETIRED_AGENTS:
            self.assertNotIn('"%s"' % name, manifest)
            self.assertFalse((REPO / "teams" / ROLES[name][0] / "agents" / name).exists(), name)

    def test_team_skills_point_to_the_role_skills(self):
        product = read(REPO, "teams/product-team/skills/product-team/instructions.md")
        self.assertIn("../product-spec/SKILL.md", product)
        self.assertIn("product-reviewer}} with a clean context", product)
        content = read(REPO, "teams/content-team/skills/content-team/instructions.md")
        for name in ("content-brand", "content-writer"):
            self.assertIn("../%s/SKILL.md" % name, content)

    def test_sibling_skill_paths_exist(self):
        skills = {p.name: p for p in (REPO / "teams").glob("*/skills/*")}
        seen = 0
        for folder in skills.values():
            text = (folder / "instructions.md").read_text(encoding="utf-8")
            for target, rest in re.findall(r"\.\./([a-z0-9-]+)/([A-Za-z0-9_./-]*[A-Za-z0-9])", text):
                self.assertIn(target, skills, (folder.name, target))
                rel = "instructions.md" if rest == "SKILL.md" else rest
                self.assertTrue((skills[target] / rel).exists(), (folder.name, target, rest))
                seen += 1
        self.assertTrue(seen)

    def test_reference_and_asset_paths_exist(self):
        """Every references/ and assets/ path that a skill names is a file of that skill or of the sibling named."""
        seen = set()
        for folder in sorted((REPO / "teams").glob("*/skills/*")):
            for doc in [folder / "instructions.md", *folder.glob("references/*.md")]:
                if doc.name == "design-skills.md":  # a catalogue of files inside third-party skills
                    continue
                text = doc.read_text(encoding="utf-8")
                for sibling, rel in re.findall(
                        r"(?<![\w./-])(?:\.\./([a-z0-9-]+)/)?((?:references|assets)/[A-Za-z0-9_.-]*[A-Za-z0-9])",
                        text):
                    owner = folder.parent / sibling if sibling else folder
                    self.assertTrue((owner / rel).is_file(), (doc.name, folder.name, rel))
                    seen.add((folder.name, rel))
        self.assertIn(("game-team", "references/role-designer.md"), seen)


class RoleSkillBuildTest(TempRepoCase):
    """Each build rule fails on a bad fixture, with exactly one new error."""

    SPEC = "teams/product-team/skills/product-spec"

    def setUp(self):
        super().setUp()
        self.baseline = self.errors()

    def errors(self):
        return {(f.path, f.message) for f in errors_of(build.validate(self.root))}

    def assertNewError(self, text, path):
        new = self.errors() - self.baseline
        self.assertEqual(len(new), 1, new)
        got_path, message = new.pop()
        self.assertEqual(got_path, path)
        self.assertIn(text, message)

    def with_instructions(self, fn, text):
        rel = self.SPEC + "/instructions.md"
        original = read(self.root, rel)
        self.edit_text(rel, fn)
        self.assertNewError(text, rel)
        self.edit_text(rel, lambda _: original)

    def with_meta(self, update, text):
        rel = self.SPEC + "/skill.json"
        original = read(self.root, rel)
        self.edit_json(rel, lambda d: d.update(update))
        self.assertNewError(text, rel)
        self.edit_text(rel, lambda _: original)

    def test_missing_section(self):
        for heading in build.ROLE_SKILL_HEADINGS:
            self.with_instructions(lambda t: t.replace("\n%s\n" % heading, "\n"),
                                   "missing heading line '%s'" % heading)

    def test_section_out_of_order(self):
        self.with_instructions(
            lambda t: t.replace("## Checks", "## TMP").replace("## Never", "## Checks")
            .replace("## TMP", "## Never"), "out of order")

    def test_missing_title(self):
        self.with_instructions(lambda t: t.replace("# Product spec\n", "Product spec\n", 1),
                               "'# <Role>' title")

    def test_never_without_a_bullet(self):
        self.with_instructions(
            lambda t: t[:t.index("## Never")] + "## Never\n\nNothing here.\n\n" + t[t.index("## Report"):],
            "'## Never' must list at least one bullet")

    def test_bridge_with_the_team_prefix_is_not_a_role_skill(self):
        bridge = self.root / "teams/software-team/skills/software-to-content"
        bridge.mkdir()
        (bridge / "skill.json").write_text(json.dumps({
            "name": "software-to-content", "agents": [],
            "description": "A fixture bridge with its own team's prefix, longer than a role skill may be. " * 5,
        }), encoding="utf-8")
        (bridge / "instructions.md").write_text("# Bridge\n\nReads one team's files.\n", encoding="utf-8")
        self.edit_text("README.md", lambda t: t + "\n`software-to-content`\n")
        self.assertEqual(self.errors(), self.baseline)

    def test_too_many_lines(self):
        self.with_instructions(lambda t: t + "- more\n" * build.ROLE_SKILL_MAX_LINES, "the limit is 120")

    def test_prohibitions_not_in_the_first_lines(self):
        self.with_instructions(lambda t: t.replace("\n\n", "\n\n" + "filler\n" * 10, 1),
                               "the first 10 lines")

    def test_description_too_long(self):
        self.with_meta({"description": "Use " + "x" * 297}, "expected 40 to 300")
        self.edit_json(self.SPEC + "/skill.json", lambda d: d.update(description="Use " + "x" * 296))
        self.assertEqual(self.errors(), self.baseline)

    def test_description_without_use(self):
        self.with_meta({"description": "Writes the lean spec of a product run from its approved brief."},
                       "must contain 'Use '")

    def test_agents_key(self):
        self.with_meta({"agents": []}, "must not set 'agents'")

    def test_agent_and_skill_with_the_same_name(self):
        clash = "teams/product-team/skills/product-ux"
        shutil.copytree(self.root / self.SPEC, self.root / clash)
        self.edit_json(clash + "/skill.json", lambda d: d.update(name="product-ux"))
        self.assertNewError("'product-ux' is both an agent and a skill", clash)

    def test_readme_must_mention_each_role_skill(self):
        self.edit_text("README.md", lambda t: t.replace("`product-spec`", "product-spec"))
        self.assertNewError("`product-spec`", "README.md")


if __name__ == "__main__":
    unittest.main()
