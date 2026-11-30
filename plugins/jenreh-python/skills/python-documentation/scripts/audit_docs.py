#!/usr/bin/env python3
"""Read-only audit of a docs folder built with the python-documentation skill.

Usage: audit_docs.py DOCS_DIR [--templates DIR] [--strict]

Prints one ``path:line rule-id message`` per finding. Exit codes: 0 clean,
1 findings, 2 usage or input error. Notes (``section-todo``, ``stale-candidate``)
only fail the run with ``--strict``.

Errors: config-missing, config-invalid, config-incomplete, nav-broken,
nav-folder, nav-orphan, link-broken, link-anchor, link-outside, type-missing,
type-unknown, section-missing, section-empty, section-blocking, section-link,
adr-name, adr-duplicate, changelog-heading, changelog-copy, use-case-unguided,
source-missing.

Required sections come from the templates next to this script:
``<!-- home: folder/ -->`` binds a page type to a folder, and
``<!-- section: key [blocking] [link=folder/] -->`` marks a required section.

Needs Python 3.12 or newer. Standard library only; calls ``git`` for staleness.
"""

import argparse
import json
import posixpath
import re
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

NOTES = {"section-todo", "stale-candidate"}
DEFAULT_TEMPLATES = Path(__file__).resolve().parent.parent / "templates"

ADR_DIR = "architecture/09-decisions"
CHANGELOG = "release/changelog.md"
VERSION_LEVEL, GROUP_LEVEL = 2, 3
CHANGE_GROUPS = {"Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"}

FENCE = re.compile(r"^ {0,3}(?:>[ \t]?)*[ \t]*(?P<fence>`{3,}|~{3,})")
HEADING = re.compile(r"^ {0,3}(?P<level>#{1,6})(?:[ \t]+(?P<text>.*?))?[ \t]*$")
CODE_SPAN = re.compile(r"(`+)(.+?)\1")
MARKER = re.compile(r"^\s*section:\s*(?P<key>[\w-]+)(?P<options>.*?)\s*$", re.DOTALL)
HOME = re.compile(r"^\s*home:\s*(?P<home>\S+)\s*$")
TODO = re.compile(r"\bTODO\b")
INLINE_LINK = re.compile(
    r"\]\(\s*(?P<target><[^>]*>|(?:[^()\s]|\([^()\s]*\))+)"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
)
REF_DEFINITION = re.compile(r"^ {0,3}\[(?P<label>[^\]^][^\]]*)\]:\s*(?P<target><[^>]*>|\S+)")
REF_USE = re.compile(r"\[(?P<text>[^\]]*)\]\[(?P<label>[^\]]*)\]")
HTML_LINK = re.compile(r"\b(?:href|src)\s*=\s*[\"'](?P<target>[^\"']*)[\"']", re.I)
HTML_ANCHOR = re.compile(r"<[^>]*?\b(?:id|name)\s*=\s*[\"'](?P<id>[^\"']+)[\"']", re.I)
SCHEME = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")
RELEASE_HEADING = re.compile(
    r"^(?:\[Unreleased\]|Unreleased"
    r"|\[?v?(?P<version>\d+\.\d+(?:\.\d+)?(?:[-+][\w.+-]+)?)\]?"
    r"\s+[-\u2013\u2014]\s+\d{4}-\d{2}-\d{2}(?:\s+\[YANKED\])?)$",
    re.IGNORECASE,
)


class InputError(Exception):
    """The docs folder or the templates cannot be audited."""


@dataclass(frozen=True, order=True)
class Finding:
    path: str
    line: int
    rule: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line} {self.rule} {self.message}"


@dataclass(frozen=True)
class Line:
    number: int
    text: str  # HTML comments removed
    code: bool  # inside or delimiting a fenced code block


@dataclass(frozen=True)
class Heading:
    line: int
    level: int
    text: str


@dataclass(frozen=True)
class Page:
    path: str  # posix path relative to the docs folder
    meta: dict[str, str | list[str]]
    lines: list[Line]
    comments: list[tuple[int, str]]
    headings: list[Heading]
    anchors: set[str]
    links: list[tuple[int, str]]

    @property
    def type(self) -> str | None:
        value = self.meta.get("type")
        return value if isinstance(value, str) and value else None


@dataclass(frozen=True)
class Marker:
    key: str
    line: int
    blocking: bool = False
    link: str | None = None


@dataclass
class Template:
    type: str
    home: str | None = None
    sections: dict[str, Marker] = field(default_factory=dict)


@dataclass(frozen=True)
class Docs:
    root: Path
    label: str
    pages: dict[str, Page]
    files: set[str]

    def finding(self, path: str, line: int, rule: str, message: str) -> Finding:
        return Finding(f"{self.label}/{path}", line, rule, message)


# --- parsing -----------------------------------------------------------------


def split_frontmatter(text: str) -> tuple[dict[str, str | list[str]], int]:
    """``(metadata, number of frontmatter lines)`` for the simple YAML we use."""
    lines = text.removeprefix("\ufeff").splitlines()
    if not lines or lines[0].rstrip() != "---":
        return {}, 0
    for end in range(1, len(lines)):
        if lines[end].rstrip() in ("---", "..."):
            return _parse_meta(lines[1:end]), end + 1
    return {}, 0


def _parse_meta(lines: list[str]) -> dict[str, str | list[str]]:
    meta: dict[str, str | list[str]] = {}
    key = None
    for raw in lines:
        line = _strip_yaml_comment(raw)
        item = re.match(r"^\s*-\s+(.*)$", line)
        if item and key:
            current = meta.get(key)
            values = current if isinstance(current, list) else []
            meta[key] = [*values, _unquote_yaml(item.group(1))]
            continue
        pair = re.match(r"^([\w-]+):(?:\s+(.*))?$", line.rstrip())
        if not pair:
            continue
        key, value = pair.group(1), (pair.group(2) or "").strip()
        if value.startswith("[") and value.endswith("]"):
            parts = [_unquote_yaml(part) for part in value[1:-1].split(",")]
            meta[key] = [part for part in parts if part]
        else:
            meta[key] = _unquote_yaml(value)
    return meta


def _strip_yaml_comment(line: str) -> str:
    quote = ""
    for position, char in enumerate(line):
        if quote:
            quote = "" if char == quote else quote
        elif char in "\"'":
            quote = char
        elif char == "#" and (position == 0 or line[position - 1].isspace()):
            return line[:position].rstrip()
    return line


def _unquote_yaml(value: str) -> str:
    value = value.strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def scan_lines(body: list[str], offset: int) -> tuple[list[Line], list[tuple[int, str]]]:
    """Split a page into visible lines and HTML comments, respecting code fences."""
    lines: list[Line] = []
    comments: list[tuple[int, str]] = []
    fence = ""
    comment: list[str] | None = None
    comment_line = 0
    for number, raw in enumerate(body, start=offset + 1):
        if fence:
            lines.append(Line(number, raw, code=True))
            stripped = raw.strip().lstrip("> ")
            if stripped.startswith(fence) and set(stripped) == {fence[0]}:
                fence = ""
            continue
        if comment is None and (opened := FENCE.match(raw)):
            fence = opened.group("fence")
            lines.append(Line(number, raw, code=True))
            continue
        visible: list[str] = []
        rest = raw
        while rest:
            if comment is not None:
                end = rest.find("-->")
                if end < 0:
                    comment.append(rest)
                    break
                comment.append(rest[:end])
                comments.append((comment_line, "\n".join(comment)))
                comment, rest = None, rest[end + 3 :]
                continue
            masked = CODE_SPAN.sub(lambda match: "x" * len(match.group(0)), rest)
            start = masked.find("<!--")
            if start < 0:
                visible.append(rest)
                break
            visible.append(rest[:start])
            comment, comment_line, rest = [], number, rest[start + 4 :]
        lines.append(Line(number, "".join(visible), code=False))
    return lines, comments


def slugify(text: str) -> str:
    """The heading id rule of pypress."""
    slug = re.sub(r"[^\w\s-]", "", plain_text(text).lower())
    slug = re.sub(r"-{2,}", "-", re.sub(r"\s+", "-", slug)).strip("-")
    return slug or "section"


def plain_text(text: str) -> str:
    parts: list[str] = []
    position = 0
    for match in CODE_SPAN.finditer(text):
        parts += [_strip_inline(text[position : match.start()]), match.group(2)]
        position = match.end()
    parts.append(_strip_inline(text[position:]))
    return "".join(parts).strip()


def _strip_inline(text: str) -> str:
    for pattern, replacement in (
        (r"!\[([^\]]*)\]\([^)]*\)", r"\1"),
        (r"\[([^\]]*)\](?:\([^)]*\)|\[[^\]]*\])", r"\1"),
        (r"</?[A-Za-z][^>]*>", ""),
        (r"(\*{1,3})(?=\S)(.+?)(?<=\S)\1", r"\2"),
        (r"(?<!\w)(_{1,3})(?=\S)(.+?)(?<=\S)\1(?!\w)", r"\2"),
        (r"~~(.+?)~~", r"\1"),
        (r"\\([!-/:-@\[-`{-~])", r"\1"),
    ):
        text = re.sub(pattern, replacement, text)
    return text


def _find_headings(lines: list[Line]) -> list[Heading]:
    headings = []
    for line in lines:
        if line.code or not (match := HEADING.match(line.text)):
            continue
        text = re.sub(r"(?:^|[ \t]+)#+$", "", match.group("text") or "").strip()
        headings.append(Heading(line.number, len(match.group("level")), text))
    return headings


def _find_anchors(lines: list[Line], headings: list[Heading]) -> set[str]:
    anchors: set[str] = set()
    for heading in headings:
        base = slugify(heading.text)
        slug, counter = base, 0
        while slug in anchors:
            counter += 1
            slug = f"{base}-{counter}"
        anchors.add(slug)
    for line in lines:
        if not line.code:
            prose = CODE_SPAN.sub("", line.text)
            anchors.update(m.group("id") for m in HTML_ANCHOR.finditer(prose))
    return anchors


def _find_links(lines: list[Line]) -> list[tuple[int, str]]:
    prose = [(x.number, CODE_SPAN.sub("code", x.text)) for x in lines if not x.code]
    definitions = {
        match.group("label").lower(): match.group("target")
        for _, text in prose
        if (match := REF_DEFINITION.match(text))
    }
    links: list[tuple[int, str]] = []
    for number, text in prose:
        if definition := REF_DEFINITION.match(text):
            links.append((number, definition.group("target")))
            continue
        for pattern in (INLINE_LINK, HTML_LINK):
            links += [(number, m.group("target")) for m in pattern.finditer(text)]
        for use in REF_USE.finditer(text):
            label = (use.group("label") or use.group("text")).lower()
            if label in definitions:
                links.append((number, definitions[label]))
    return [(number, target.strip("<>")) for number, target in links]


def parse_page(path: str, text: str) -> Page:
    meta, skipped = split_frontmatter(text)
    lines, comments = scan_lines(text.removeprefix("\ufeff").splitlines()[skipped:], skipped)
    headings = _find_headings(lines)
    return Page(
        path=path,
        meta=meta,
        lines=lines,
        comments=comments,
        headings=headings,
        anchors=_find_anchors(lines, headings),
        links=_find_links(lines),
    )


def parse_marker(line: int, comment: str) -> Marker | None:
    if not (match := MARKER.match(comment)):
        return None
    options = match.group("options").split()
    link = next((o.removeprefix("link=") for o in options if o.startswith("link=")), None)
    return Marker(match.group("key"), line, "blocking" in options, link)


# --- loading -----------------------------------------------------------------


def _is_hidden(parts: tuple[str, ...]) -> bool:
    *folders, name = parts
    return name.startswith(".") or any(
        f.startswith((".", "_")) or f in ("node_modules", "public") for f in folders
    )


def load_docs(root: Path) -> Docs:
    if not root.is_dir():
        raise InputError(f"not a folder: {root}")
    resolved = root.resolve()
    files: set[str] = set()
    pages: dict[str, Page] = {}
    for directory, folders, names in resolved.walk():
        folders[:] = sorted(f for f in folders if not f.startswith(".") and f != "node_modules")
        for name in sorted(names):
            path = directory / name
            if not path.is_file() or not path.resolve().is_relative_to(resolved):
                continue
            relative = path.relative_to(resolved).as_posix()
            files.add(relative)
            if name.endswith(".md") and not _is_hidden(path.relative_to(resolved).parts):
                pages[relative] = parse_page(relative, path.read_text("utf-8", errors="replace"))
    if not pages:
        raise InputError(f"no Markdown pages in {root}")
    return Docs(resolved, resolved.name, pages, files)


def load_templates(folder: Path) -> dict[str, Template]:
    templates: dict[str, Template] = {}
    for path in sorted(folder.glob("*/*.md")):
        page = parse_page(path.name, path.read_text("utf-8"))
        if page.type is None:
            raise InputError(f"template without type: {path}")
        if page.type in templates:
            raise InputError(f"two templates with type {page.type}: {path}")
        template = Template(page.type)
        for line, comment in page.comments:
            if home := HOME.match(comment):
                template.home = home.group("home")
            elif marker := parse_marker(line, comment):
                template.sections[marker.key] = marker
        templates[page.type] = template
    if not templates:
        raise InputError(f"no templates in {folder}")
    return templates


# --- links -------------------------------------------------------------------


def resolve(docs: Docs, source: str, target: str) -> tuple[str | None, str, str | None]:
    """``(file in docs, anchor, problem rule)`` for a link written on ``source``."""
    target, _, anchor = target.partition("#")
    path = unquote(target.split("?", 1)[0])
    anchor = unquote(anchor)
    if not path:
        return source, anchor, None
    absolute = path.startswith("/")
    base = "" if absolute else posixpath.dirname(source)
    joined = posixpath.normpath(posixpath.join(base, path.lstrip("/")))
    if joined == ".." or joined.startswith("../"):
        return None, anchor, "link-outside"
    joined = "" if joined == "." else joined
    found = _find_target(docs, joined, folder=path.endswith("/"), absolute=absolute)
    return found, anchor, None if found else "link-broken"


def _find_target(docs: Docs, path: str, *, folder: bool, absolute: bool) -> str | None:
    index = posixpath.join(path, "index.md")
    if folder or not path:
        return index if index in docs.pages else None
    if path in docs.pages:
        return path
    if not path.endswith(".md"):
        if path in docs.files:
            return path
        if absolute and f"public/{path}" in docs.files:
            return f"public/{path}"
        stem = path.removesuffix(".html")
        for candidate in (f"{stem}.md", index):
            if candidate in docs.pages:
                return candidate
    return None


def linked_pages(docs: Docs, page: Page, first: int = 0, last: int | None = None) -> Iterator[str]:
    for line, target in page.links:
        if line < first or (last is not None and line > last) or SCHEME.match(target):
            continue
        found, _, _ = resolve(docs, page.path, target)
        if found in docs.pages:
            yield found


def check_links(docs: Docs) -> Iterator[Finding]:
    for page in docs.pages.values():
        for line, target in page.links:
            if not target or SCHEME.match(target):
                continue
            found, anchor, rule = resolve(docs, page.path, target)
            if rule == "link-outside":
                yield docs.finding(page.path, line, rule, f"link leaves the docs folder: {target}")
            elif rule:
                yield docs.finding(page.path, line, rule, f"target does not exist: {target}")
            elif anchor and found in docs.pages and anchor not in docs.pages[found].anchors:
                yield docs.finding(page.path, line, "link-anchor", f"no such anchor: {target}")


# --- navigation --------------------------------------------------------------


def _config_links(items: object, base: str = "") -> Iterator[str]:
    if isinstance(items, list):
        for item in items:
            yield from _config_links(item, base)
    elif isinstance(items, dict):
        own = items.get("base")
        base = own if isinstance(own, str) else base
        if isinstance(link := items.get("link"), str):
            yield link if SCHEME.match(link) else base + link
        yield from _config_links(items.get("items"), base)


def page_url(path: str) -> str:
    """``user/guide.md`` -> ``/user/guide``, ``user/index.md`` -> ``/user/``."""
    url = "/" + path.removesuffix(".md")
    return url.removesuffix("index") if posixpath.basename(url) == "index" else url


def check_navigation(docs: Docs) -> Iterator[Finding]:
    name = "pypress.json"
    if name not in docs.files:
        yield docs.finding(name, 1, "config-missing", "write it before pypress creates its own")
        return
    text = (docs.root / name).read_text("utf-8", errors="replace")
    try:
        config = json.loads(text)
    except json.JSONDecodeError as error:
        yield docs.finding(name, error.lineno, "config-invalid", error.msg)
        return
    theme = config.get("themeConfig") if isinstance(config, dict) else None
    if not isinstance(theme, dict):
        message = "themeConfig with nav and sidebar is missing"
        yield docs.finding(name, 1, "config-incomplete", message)
        return
    nav, sidebar = theme.get("nav"), theme.get("sidebar")
    for key, value in (("nav", nav), ("sidebar", sidebar)):
        if not value:
            yield docs.finding(name, 1, "config-incomplete", f"themeConfig.{key} is missing")
    sidebars: dict[str, object] = {}
    if isinstance(sidebar, dict):
        sidebars = {"/" + key.lstrip("/"): items for key, items in sidebar.items()}
    elif sidebar:
        sidebars = {"/": sidebar}
    for items in (nav, *sidebars.values()):
        yield from check_config_links(docs, text, items)
    if nav:
        yield from check_nav_folders(docs, nav)
    if sidebars:
        yield from check_orphans(docs, sidebars)


def config_targets(docs: Docs, items: object) -> Iterator[tuple[str, str | None]]:
    """``(link, page or None)`` for every internal link below a nav or sidebar."""
    for link in _config_links(items):
        if not SCHEME.match(link):
            found, _, _ = resolve(docs, "index.md", "/" + link.lstrip("/"))
            yield link, found if found in docs.pages else None


def check_config_links(docs: Docs, text: str, items: object) -> Iterator[Finding]:
    for link, page in config_targets(docs, items):
        if page is None:
            numbered = enumerate(text.splitlines(), 1)
            line = next((n for n, row in numbered if f'"{link}"' in row), 1)
            message = f"link to a missing page: {link}"
            yield docs.finding("pypress.json", line, "nav-broken", message)


def check_nav_folders(docs: Docs, nav: object) -> Iterator[Finding]:
    reached = [page for _, page in config_targets(docs, nav) if page]
    for folder in sorted({path.split("/")[0] for path in docs.pages if "/" in path}):
        if not any(page.startswith(f"{folder}/") for page in reached):
            message = f"no nav entry for folder {folder}/"
            yield docs.finding("pypress.json", 1, "nav-folder", message)


def check_orphans(docs: Docs, sidebars: dict[str, object]) -> Iterator[Finding]:
    """Every page but the home page is listed in the sidebar shown on it."""
    for path in docs.pages:
        if path == "index.md":
            continue
        keys = [key for key in sidebars if page_url(path).startswith(key)]
        items = sidebars[max(keys, key=len)] if keys else None
        if path not in {page for _, page in config_targets(docs, items)}:
            yield docs.finding(path, 1, "nav-orphan", "page is not listed in its sidebar")


# --- page content ------------------------------------------------------------


def expected_template(page: Page, templates: dict[str, Template]) -> Template | None:
    """The template of the folder the page lives in, else of its declared type."""
    homes = [
        t
        for t in templates.values()
        if t.home and page.path.startswith(t.home) and posixpath.basename(page.path) != "index.md"
    ]
    if homes:
        return max(homes, key=lambda t: len(t.home or ""))
    return templates.get(page.type or "")


def check_pages(docs: Docs, templates: dict[str, Template]) -> Iterator[Finding]:
    for page in docs.pages.values():
        if page.type and page.type not in templates:
            yield docs.finding(page.path, 1, "type-unknown", f"no template has type {page.type}")
        template = expected_template(page, templates)
        if template is None:
            continue
        if template.home and page.path.startswith(template.home) and page.type != template.type:
            yield docs.finding(
                page.path, 1, "type-missing", f"expected frontmatter type: {template.type}"
            )
        yield from check_sections(docs, page, template)


def check_sections(docs: Docs, page: Page, template: Template) -> Iterator[Finding]:
    markers = [m for line, text in page.comments if (m := parse_marker(line, text))]
    for key, required in template.sections.items():
        present = [m for m in markers if m.key == key]
        if not present:
            yield docs.finding(page.path, 1, "section-missing", f"required section: {key}")
        for marker in present:
            yield from check_section(docs, page, marker.line, required)


def check_section(docs: Docs, page: Page, start: int, required: Marker) -> Iterator[Finding]:
    level = next((h.level for h in reversed(page.headings) if h.line <= start), 0)
    end = next((h.line - 1 for h in page.headings if h.line > start and h.level <= level), None)
    heading_lines = {h.line for h in page.headings}
    content = [
        line
        for line in page.lines
        if line.number >= start
        and (end is None or line.number <= end)
        and line.number not in heading_lines
    ]
    text = "\n".join(x.text for x in content if not (x.code and FENCE.match(x.text))).strip()
    todo = any(
        TODO.search(x.text)
        for x in page.lines
        if x.number >= start and (end is None or x.number <= end)
    )
    key = required.key
    if not text:
        yield docs.finding(page.path, start, "section-empty", f"section {key} has no content")
    elif todo:
        rule = "section-blocking" if required.blocking else "section-todo"
        yield docs.finding(page.path, start, rule, f"section {key} still says TODO")
    elif required.link and not any(
        target.startswith(required.link) for target in linked_pages(docs, page, start, end)
    ):
        yield docs.finding(
            page.path, start, "section-link", f"section {key} needs a link into {required.link}"
        )


def check_adrs(docs: Docs) -> Iterator[Finding]:
    seen: dict[str, str] = {}
    for path, page in sorted(docs.pages.items()):
        folder, name = posixpath.split(path)
        if folder != ADR_DIR and not folder.startswith(f"{ADR_DIR}/"):
            if page.type == "adr":
                yield docs.finding(path, 1, "adr-name", f"ADRs belong in {ADR_DIR}/")
            continue
        if name == "index.md":
            continue
        match = re.fullmatch(r"(\d{4})-[^\s]+\.md", name)
        if folder != ADR_DIR or not match:
            yield docs.finding(path, 1, "adr-name", f"name it {ADR_DIR}/NNNN-title.md")
        elif first := seen.get(match.group(1)):
            yield docs.finding(
                path, 1, "adr-duplicate", f"number {match.group(1)} already used by {first}"
            )
        else:
            seen[match.group(1)] = name


def check_changelog(docs: Docs, repo: Path) -> Iterator[Finding]:
    for path in docs.pages:
        if posixpath.basename(path).lower() == "changelog.md" and path != CHANGELOG:
            yield docs.finding(path, 1, "changelog-copy", f"release notes live only in {CHANGELOG}")
    for folder in sorted({repo, docs.root.parent} - {docs.root}):
        for entry in sorted(folder.iterdir()):
            if entry.is_file() and entry.name.lower() == "changelog.md":
                name = (
                    entry.relative_to(repo).as_posix() if entry.is_relative_to(repo) else entry.name
                )
                yield Finding(
                    name,
                    1,
                    "changelog-copy",
                    f"release notes live only in {docs.label}/{CHANGELOG}",
                )
    page = docs.pages.get(CHANGELOG)
    if page is None:
        return
    versions: set[str] = set()
    for heading in page.headings:
        title = re.sub(r"\]\([^)]*\)", "]", heading.text)
        if heading.level == VERSION_LEVEL:
            match = RELEASE_HEADING.match(title)
            if not match:
                yield docs.finding(
                    CHANGELOG,
                    heading.line,
                    "changelog-heading",
                    f"expected '[x.y.z] - YYYY-MM-DD' or '[Unreleased]': {title}",
                )
                continue
            version = (match.group("version") or "unreleased").lower()
            if version in versions:
                yield docs.finding(
                    CHANGELOG, heading.line, "changelog-heading", f"second section for {version}"
                )
            versions.add(version)
        elif heading.level == GROUP_LEVEL and title not in CHANGE_GROUPS:
            yield docs.finding(
                CHANGELOG,
                heading.line,
                "changelog-heading",
                f"not a Keep a Changelog group: {title}",
            )


def check_use_cases(docs: Docs) -> Iterator[Finding]:
    guided = {
        target
        for path, page in docs.pages.items()
        if path.startswith("user/")
        for target in linked_pages(docs, page)
    }
    for path in docs.pages:
        if (
            path.startswith("use-cases/")
            and posixpath.basename(path) != "index.md"
            and path not in guided
        ):
            yield docs.finding(
                path, 1, "use-case-unguided", "no page in user/ links to this use case"
            )


# --- staleness ---------------------------------------------------------------


def git(repo: Path, *args: str) -> str | None:
    """Output of a read-only git command, ``None`` if it fails."""
    command = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(repo), *args]
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
    except OSError:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def find_repo(root: Path) -> tuple[Path, bool]:
    """``(repository root, is a git repository)``."""
    top = git(root, "rev-parse", "--show-toplevel")
    return (Path(top).resolve(), True) if top else (root.parent, False)


def check_sources(docs: Docs, repo: Path, in_git: bool) -> Iterator[Finding]:
    for path, page in docs.pages.items():
        value = page.meta.get("sources") or []
        specs = [value] if isinstance(value, str) else value
        existing = []
        for spec in specs:
            if _source_exists(repo, spec, in_git):
                existing.append(spec)
            else:
                yield docs.finding(
                    path, 1, "source-missing", f"sources entry matches no file: {spec}"
                )
        if in_git and existing:
            yield from check_stale(docs, repo, path, existing)


def _source_exists(repo: Path, spec: str, in_git: bool) -> bool:
    if spec.startswith("/") or ".." in Path(spec).parts:
        return False
    if in_git:
        listed = git(
            repo, "ls-files", "--cached", "--others", "--exclude-standard", "--", f":(glob){spec}"
        )
        if listed:
            return any((repo / name).exists() for name in listed.splitlines())
        return False
    try:
        return next(repo.glob(spec.rstrip("/")), None) is not None
    except ValueError:
        return False


def check_stale(docs: Docs, repo: Path, path: str, specs: list[str]) -> Iterator[Finding]:
    page = (docs.root / path).relative_to(repo).as_posix()
    last = git(repo, "log", "-1", "--format=%H", "--", f":(literal){page}")
    if not last or git(repo, "status", "--porcelain", "--", f":(literal){page}"):
        return  # new or edited page: it is being updated now
    globs = [f":(glob){spec}" for spec in specs]
    newer = git(repo, "log", "--format=%h", f"{last}..HEAD", "--", *globs)
    if newer:
        count, latest = len(newer.splitlines()), newer.split()[0]
        message = f"sources changed in {count} commit(s) after the page, latest {latest}"
        yield docs.finding(path, 1, "stale-candidate", message)
    elif git(repo, "status", "--porcelain", "--", *globs):
        yield docs.finding(
            path, 1, "stale-candidate", "sources have uncommitted changes, page does not"
        )


# --- command line ------------------------------------------------------------


def audit(root: Path, templates_dir: Path = DEFAULT_TEMPLATES) -> list[Finding]:
    docs = load_docs(root)
    templates = load_templates(templates_dir)
    repo, in_git = find_repo(docs.root)
    if not in_git:
        print("note: not a git repository, staleness not checked", file=sys.stderr)
    findings = [
        *check_navigation(docs),
        *check_links(docs),
        *check_pages(docs, templates),
        *check_adrs(docs),
        *check_changelog(docs, repo),
        *check_use_cases(docs),
        *check_sources(docs, repo, in_git),
    ]
    return sorted(set(findings))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a docs folder (read-only).")
    parser.add_argument("docs", type=Path, help="docs folder")
    parser.add_argument("--templates", type=Path, default=DEFAULT_TEMPLATES, help="template folder")
    parser.add_argument("--strict", action="store_true", help="notes also fail the run")
    args = parser.parse_args(argv)
    try:
        findings = audit(args.docs, args.templates)
    except (InputError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    notes = sum(f.rule in NOTES for f in findings)
    print(f"{len(findings) - notes} finding(s), {notes} note(s)", file=sys.stderr)
    return 1 if len(findings) > (0 if args.strict else notes) else 0


if __name__ == "__main__":
    sys.exit(main())
