"""Role skills: the seven contracts and the build rules for this kind of skill.

Run from the repository root:
    py -3 -m unittest discover -s scripts/tests -p test_role_skills.py -v
"""

import json
import re
import shutil
import unittest

from test_build import REPO, TempRepoCase, build, errors_of, read

# name: (team, prohibitions stated in ## Never, prohibitions repeated in the first lines)
ROLES = {
    "software-devops": (
        "software-team",
        ("deploy, publish, push images", "cloud, DNS, or production", "real secrets",
         "never edit application code", "Files to touch", "commit, push, or rewrite git history"),
        ("deploy", "production", "secrets", "application code", "commit"),
    ),
    "software-db-engineer": (
        "software-team",
        ("shared, staging, or production databases", "only local or temporary",
         "drop or rewrite data", "rollback", "Files to touch", "commit, push, or rewrite git history"),
        ("production databases", "drop or rewrite data", "rollback", "commit"),
    ),
    "software-diagrammer": (
        "software-team",
        ("outside the diagrams output folder", "edit project code", "install packages or tools",
         "fetch anything from the network", "commit, push, or rewrite git history"),
        ("output folder", "edit project code", "install", "network", "commit"),
    ),
    "software-docs-writer": (
        "software-team",
        ("anything but documentation files", "edit source code", "secrets", "personal data",
         "run the project's code", "commit, push, or rewrite git history"),
        ("source code", "documentation files only", "secrets", "commit"),
    ),
    "product-spec": (
        "product-team",
        ("anything but `spec.md`", "project code", "the brief", "add a feature",
         "no file paths, schemas, or libraries", "run commands or research the web"),
        ("anything but `spec.md`", "project code", "add a feature"),
    ),
    "content-brand": (
        "content-team",
        ("anything but `profile.md` and `visual-system.md`", "media policy", "publishing policy",
         "invent a value", "secret", "personal data", "log into an account", "run commands"),
        ("anything but `profile.md` and `visual-system.md`", "invent a brand value",
         "publishing policy"),
    ),
    "content-writer": (
        "content-team",
        ("any file but `copy.md`, `angles.md`, and `drafts.md`", "invent a source",
         "personal data", "context files or `scout.md`", "post, schedule, or send",
         "run commands, search the web", "or a diff"),
        ("invent a source", "post, schedule, or send", "`copy.md`, `angles.md`, and `drafts.md`",
         "diff", "run commands"),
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
        for phrase in never:
            self.assertIn(phrase, section, (name, phrase))
        first = "\n".join(body.split("\n")[:build.ROLE_SKILL_TOP_LINES])
        for phrase in top:
            self.assertIn(phrase, first, (name, phrase))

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
