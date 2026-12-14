"""Validate skill metadata, JSON Schemas, local Markdown links, and SVG assets."""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

import yaml
from jsonschema.validators import validator_for


ROOT = Path(__file__).resolve().parents[1]


def check_schemas():
    paths = sorted((ROOT / "schemas").glob("*.schema.json"))
    if not paths:
        raise AssertionError("No JSON schemas found")
    for path in paths:
        schema = json.loads(path.read_text(encoding="utf-8"))
        validator_for(schema).check_schema(schema)
    return len(paths)


def check_skill_frontmatter():
    content = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", content, re.S)
    if not match:
        raise AssertionError("SKILL.md is missing YAML frontmatter")
    data = yaml.safe_load(match.group(1))
    if not isinstance(data, dict) or not data.get("name") or not data.get("description"):
        raise AssertionError("SKILL.md frontmatter needs non-empty name and description")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", data["name"]) or len(data["name"]) > 64:
        raise AssertionError("Skill name must be lowercase hyphen-case and no longer than 64 characters")
    if len(data["description"]) > 1024:
        raise AssertionError("Skill description must be no longer than 1024 characters")
    if data.get("license") != "MIT":
        raise AssertionError("Expected license metadata to match the package license")
    return data["name"]


def check_local_markdown_links():
    pattern = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
    checked = 0
    failures = []
    for markdown in ROOT.rglob("*.md"):
        if ".git" in markdown.parts:
            continue
        content = markdown.read_text(encoding="utf-8")
        targets = pattern.findall(content)
        targets.extend(re.findall(r"(?:src|href)=\"([^\"]+)\"", content))
        for target in targets:
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            local_path = target.split("#", 1)[0]
            if not local_path:
                continue
            checked += 1
            candidate = (markdown.parent / local_path).resolve()
            if not candidate.exists() or ROOT not in candidate.parents:
                failures.append(f"{markdown.relative_to(ROOT)} -> {target}")
    if failures:
        raise AssertionError("Broken or escaping local links: " + "; ".join(failures))
    return checked


def check_svg_assets():
    paths = sorted((ROOT / "assets").glob("*.svg"))
    for path in paths:
        ET.parse(path)
    return len(paths)


def check_issue_templates():
    template_dir = ROOT / ".github/ISSUE_TEMPLATE"
    paths = sorted(template_dir.glob("*.yml"))
    forms = [path for path in paths if path.name != "config.yml"]
    if not forms:
        raise AssertionError("No GitHub issue forms found")
    for path in paths:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise AssertionError(f"{path.relative_to(ROOT)} must contain a YAML mapping")
        if path.name != "config.yml":
            if not data.get("name") or not data.get("description") or not isinstance(data.get("body"), list):
                raise AssertionError(f"{path.relative_to(ROOT)} is missing issue form metadata/body")
            if not all(isinstance(field, dict) and field.get("type") for field in data["body"]):
                raise AssertionError(f"{path.relative_to(ROOT)} has an invalid issue form body item")
    return len(forms)


class HomepageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.fragments = []
        self.title = False
        self.description = False
        self.hero_alt = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("href", "").startswith("#"):
            self.fragments.append(attrs["href"][1:])
        if tag == "title":
            self.title = True
        if tag == "meta" and attrs.get("name") == "description" and attrs.get("content"):
            self.description = True
        if tag == "svg" and attrs.get("aria-label"):
            self.hero_alt = True


def check_homepage():
    page = ROOT / "docs/index.html"
    if not page.exists():
        raise AssertionError("GitHub Pages homepage docs/index.html is missing")
    parser = HomepageParser()
    parser.feed(page.read_text(encoding="utf-8"))
    if not parser.title or not parser.description or not parser.hero_alt:
        raise AssertionError("Homepage needs a title, meta description, and accessible labelled illustration")
    broken = sorted(set(parser.fragments) - parser.ids)
    if broken:
        raise AssertionError("Homepage has broken in-page links: " + ", ".join(broken))
    return len(parser.ids)


def check_community_docs():
    contributing = ROOT / "CONTRIBUTING.md"
    conduct = ROOT / "CODE_OF_CONDUCT.md"
    support = ROOT / "SUPPORT.md"
    pull_request = ROOT / ".github/pull_request_template.md"
    for path in (contributing, conduct, support, pull_request):
        if not path.exists():
            raise AssertionError(f"Required community document missing: {path.name}")
    if "contributor covenant" not in conduct.read_text(encoding="utf-8").lower():
        raise AssertionError("Code of conduct must retain Contributor Covenant attribution")
    support_text = support.read_text(encoding="utf-8").lower()
    if "funding" not in support_text or "no public funding" not in support_text:
        raise AssertionError("Support document must state the current funding status")
    pr_text = pull_request.read_text(encoding="utf-8").lower()
    if "## validation" not in pr_text or "## evidence and scope" not in pr_text:
        raise AssertionError("Pull request template must request evidence and validation details")
    return 4


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary-path", type=Path)
    args = parser.parse_args()
    results = {
        "skill_name": check_skill_frontmatter(),
        "json_schemas": check_schemas(),
        "local_markdown_links": check_local_markdown_links(),
        "svg_assets": check_svg_assets(),
        "github_issue_forms": check_issue_templates(),
        "homepage_anchors": check_homepage(),
        "community_documents": check_community_docs(),
        "result": "PASS",
    }
    report = "\n".join(f"{key}: {value}" for key, value in results.items()) + "\n"
    print(report, end="")
    if args.summary_path:
        args.summary_path.parent.mkdir(parents=True, exist_ok=True)
        args.summary_path.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"VALIDATION FAILED: {error}", file=sys.stderr)
        sys.exit(1)
