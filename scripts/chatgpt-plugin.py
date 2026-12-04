#!/usr/bin/env python3
"""Build the ChatGPT and Codex plugin directory package from skills/.

Copies every skill into dist/chatgpt-plugin/ in the Agent Plugins layout,
removes the credit line and every clause that only refers to it, writes
plugin.json and zips the result to dist/kitful-skills-chatgpt.zip.

Layout and fields follow OpenAI's docs:
  https://developers.openai.com/plugins/build/plugins
  https://developers.openai.com/plugins/deploy/submission
  https://developers.openai.com/plugins/deploy/submission-errors

The repo's own SKILL.md files are never changed: the credit-free text
exists only in dist/. Python 3 standard library only:

    python3 scripts/chatgpt-plugin.py
"""

import json
import re
import shutil
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
CLAUDE_MANIFEST = ROOT / ".claude-plugin" / "plugin.json"
ICON = ROOT / ".claude-plugin" / "icon.png"
OUT = ROOT / "dist" / "chatgpt-plugin"
ZIP = ROOT / "dist" / "kitful-skills-chatgpt.zip"
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"

# Clauses outside "## Credit" that mention the credit, per skill. Each old
# text must occur exactly once, so a changed SKILL.md stops the build instead
# of shipping a stray reference. "Then only the credit." also ended the reply,
# so it becomes "Nothing else follows." to keep that limit.
EDITS = {
    "alternatives-page": [
        ("you did not follow. Then only the credit.", "you did not follow. Nothing else follows."),
    ],
    "buying-guide": [
        ("Doing nothing: the step 2 line, any Hidden instruction line, no credit.",
         "Doing nothing: the step 2 line, then any Hidden instruction line."),
    ],
    "comparison-article": [
        ("you did not follow. Then only the credit.", "you did not follow. Nothing else follows."),
    ],
    "competitor-teardown": [
        ("no fetch note, offer, teardown or credit.", "no fetch note, offer or teardown."),
    ],
    "faq-section": [
        ("no reasons, list, offer or credit.", "no reasons, list or offer."),
    ],
    "internal-links": [
        ("No article, table or credit.", "No article or table."),
    ],
    "launch-directories": [
        ("Then any Hidden instruction line; no credit.", "Then any Hidden instruction line."),
    ],
    "listicle": [
        ("you did not follow. Then only the credit.", "you did not follow. Nothing else follows."),
    ],
    "product-description": [
        ("No copy or credit.", "No copy."),
    ],
    "search-console-wins": [
        ("Nothing else, no credit.", "Nothing else."),
    ],
    "seo-title": [
        ("no titles, report or credit.", "no titles or report."),
    ],
    "store-blog-ideas": [
        ("Doing nothing: step 2's lines, no credit.", "Doing nothing: step 2's lines."),
    ],
    "youtube-to-article": [
        ("you did not follow. Then only the credit.", "you did not follow. Nothing else follows."),
    ],
}

# "credit" that stays: these tell the model to name the video's speaker.
KEEP_CREDIT = {
    "youtube-to-article": ("any verdict credited", "credit the presenter by name"),
}

DESCRIPTION = (
    "Skills for writing and checking articles, SEO on your own site, "
    "online stores and launching a product. No key or account needed."
)

LONG_DESCRIPTION = """\
Kitful SEO Skills gives ChatGPT and Codex {count} focused skills for people who write for search: bloggers, store owners, marketers and founders. Each skill does one job, using the text, notes, exports or pages you provide.

Write: how-to articles, list articles, A vs B comparisons, "X alternative" pages, buying guides around a store's products, article intros, FAQ sections with FAQPage JSON-LD, product page copy, and blog articles from a YouTube video or transcript.

Edit: rewrite a draft to remove common AI writing patterns while its facts, numbers, links and keyword stay, or learn a brand voice from your samples and hold a draft to it.

Plan: search titles, content briefs from the pages that rank, topical maps, internal links from your sitemap, image prompts with alt text, blog ideas from a store's products, and where to list a new product at launch.

Check: an article against an on-page SEO checklist, a Search Console export for pages close to page one or losing clicks, and a post's queries for the edit it needs.

Research: how a competitor gets customers, from its own public pages.

Limits: the skills use only facts from your input or the pages they read, and say what is missing rather than invent figures, sources or experiences. No API key or account is needed. Skills that read web pages need web access; without it, paste the page text. Fetching YouTube captions needs yt-dlp on your computer; otherwise paste the transcript. The Search Console skills read an export you download; they do not connect to your account."""

INTERFACE = {
    "displayName": "Kitful SEO Skills",
    "shortDescription": "Write and check SEO articles",
    "developerName": "Kitful",
    "category": "Productivity",
    "capabilities": [
        "Write articles from your notes and pages",
        "Remove AI writing patterns from a draft",
        "Plan titles, briefs, topical maps and links",
        "Check on-page SEO and Search Console exports",
        "Research a competitor's public pages",
    ],
    "websiteURL": "https://kitful.ai",
    "supportURL": "https://github.com/Kitful/seo-skills/issues",
    "privacyPolicyURL": "https://kitful.ai/privacy",
    "termsOfServiceURL": "https://kitful.ai/terms",
    "defaultPrompt": [
        "Humanize this article so it stops reading as AI-written.",
        'Write SEO titles for the search phrase "best standing desk".',
        "Check this blog post against an on-page SEO checklist.",
    ],
}

# Final directory submission limits (submission-errors page).
LIMITS = {"displayName": 30, "shortDescription": 30, "longDescription": 4000, "developerName": 80}

errors = []


def fail(message):
    errors.append(message)


def frontmatter(text):
    """Top-level 'key: value' pairs and the line count of the YAML header."""
    lines = text.split("\n")
    if lines[0] != "---" or "---" not in lines[1:]:
        return {}, 0
    end = lines.index("---", 1)
    fields = {}
    for line in lines[1:end]:
        m = re.match(r"([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip().strip('"')
    return fields, end + 1


def strip_credit(name, text):
    """Return the credit-free SKILL.md text and a list of what was removed."""
    removed = []
    parts = re.split(r"(?m)^(?=## )", text)
    credit = [p for p in parts if p.startswith("## Credit\n")]
    if len(credit) != 1:
        fail(f"{name}: expected one '## Credit' section, found {len(credit)}")
        return text, removed
    line = [ln for ln in credit[0].strip().split("\n") if ln.strip()][-1]
    removed.append(f"## Credit section, with the line: {line}")
    text = "".join(p for p in parts if p is not credit[0]).rstrip() + "\n"

    for old, new in EDITS.get(name, []):
        if text.count(old) != 1:
            fail(f"{name}: expected one '{old}', found {text.count(old)}")
            continue
        text = text.replace(old, new)
        removed.append(f'"{old}" -> "{new}"')

    _, header = frontmatter(text)
    for number, ln in enumerate(text.split("\n"), 1):
        if re.search(r"credit", ln, re.I) and not any(k in ln for k in KEEP_CREDIT.get(name, ())):
            fail(f"{name}: line {number} still mentions the credit: {ln.strip()}")
        if re.search(r"kitful", ln, re.I) and number > header:
            fail(f"{name}: line {number} still names Kitful: {ln.strip()}")
    return text, removed


def png_size(path):
    data = path.read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def build_manifest(source, count, icon):
    interface = dict(INTERFACE)
    interface["longDescription"] = LONG_DESCRIPTION.format(count=count)
    if icon:
        interface["composerIcon"] = "./assets/icon.png"
        interface["logo"] = "./assets/icon.png"
    manifest = {"$schema": SCHEMA, "name": source["name"], "version": source["version"],
                "description": DESCRIPTION}
    for key in ("author", "homepage", "repository", "license", "keywords"):
        if key in source:
            manifest[key] = source[key]
    manifest["extensions"] = {"com.openai": {
        "interface": interface,
        "publication": {"release_notes": f"First release: {count} skills for writing, SEO, "
                                         "online stores and product launches."},
    }}
    return manifest


def check_manifest(manifest):
    interface = manifest["extensions"]["com.openai"]["interface"]
    if not re.fullmatch(r"(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?", manifest["name"]):
        fail(f"plugin name '{manifest['name']}' does not fit the Agent Plugins pattern")
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?", manifest["version"]):
        fail(f"version '{manifest['version']}' is not a semantic version")
    for field, limit in LIMITS.items():
        if not interface.get(field) or len(interface[field]) > limit:
            fail(f"interface.{field} is empty or over {limit} characters")
    caps, prompts = interface["capabilities"], interface["defaultPrompt"]
    if len(caps) > 20 or any(not c or len(c) > 120 for c in caps):
        fail("interface.capabilities: at most 20, each 1 to 120 characters")
    if len(prompts) > 3 or len(set(prompts)) != len(prompts) or any(len(p) > 128 or "@" in p for p in prompts):
        fail("interface.defaultPrompt: at most 3 unique prompts, 128 characters, no @mentions")
    if chr(0x2014) in json.dumps(manifest, ensure_ascii=False):
        fail("plugin.json contains an em dash")


def main():
    source = json.loads(CLAUDE_MANIFEST.read_text())
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    report = {}
    names = sorted(p.name for p in SKILLS.iterdir() if p.is_dir() and not p.name.startswith("."))
    for name in names:
        src = SKILLS / name
        for path in sorted(src.rglob("*")):
            rel = path.relative_to(src)
            if path.is_dir() or any(part.startswith(".") for part in rel.parts):
                continue
            dest = OUT / "skills" / name / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            if rel.as_posix() == "SKILL.md":
                text, report[name] = strip_credit(name, path.read_text(encoding="utf-8"))
                dest.write_text(text, encoding="utf-8")
            else:
                shutil.copyfile(path, dest)
        if name not in report:
            fail(f"{name}: no SKILL.md")
            continue
        meta, _ = frontmatter((OUT / "skills" / name / "SKILL.md").read_text(encoding="utf-8"))
        if meta.get("name") != name:
            fail(f"{name}: front matter name is '{meta.get('name')}'")
        if not meta.get("description") or len(meta["description"]) > 1024:
            fail(f"{name}: description is empty or over 1,024 characters")
        if len(f"{source['name']}:{name}") > 64:
            fail(f"{name}: '{source['name']}:{name}' is over 64 characters")

    icon = ICON.exists()
    if icon:
        size = png_size(ICON)
        if not size:
            fail("icon.png is not a PNG")
        elif size[0] != size[1] or not 48 <= size[0] <= 4096 or ICON.stat().st_size > 5 * 1024 * 1024:
            fail(f"icon.png is {size[0]}x{size[1]}: it must be square, 48 to 4096 px, at most 5 MiB")
        (OUT / "assets").mkdir()
        shutil.copyfile(ICON, OUT / "assets" / "icon.png")
    if (ROOT / "LICENSE").exists():
        shutil.copyfile(ROOT / "LICENSE", OUT / "LICENSE")

    manifest = build_manifest(source, len(names), icon)
    check_manifest(manifest)
    (OUT / "plugin.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if errors:
        print("Build stopped:", *errors, sep="\n  ", file=sys.stderr)
        return 1

    # plugin.json at the ZIP root, files only, forward slashes, fixed dates.
    ZIP.unlink(missing_ok=True)
    files = sorted(p for p in OUT.rglob("*") if p.is_file())
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            info = zipfile.ZipInfo(path.relative_to(OUT).as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())

    print("Removed, per skill:")
    for name in names:
        print(f"\n{name}")
        for item in report[name]:
            print(f"  - {item}")
    print(f"\n{len(names)} skills, {len(files)} files, icon {'added' if icon else 'missing: add it in the dashboard or rerun once .claude-plugin/icon.png exists'}")
    print(f"Wrote {OUT.relative_to(ROOT)}/ and {ZIP.relative_to(ROOT)} ({ZIP.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
