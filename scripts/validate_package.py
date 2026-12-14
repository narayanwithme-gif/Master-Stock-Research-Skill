"""Validate skill metadata, JSON Schemas, local Markdown links, and SVG assets."""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary-path", type=Path)
    args = parser.parse_args()
    results = {
        "skill_name": check_skill_frontmatter(),
        "json_schemas": check_schemas(),
        "local_markdown_links": check_local_markdown_links(),
        "svg_assets": check_svg_assets(),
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
