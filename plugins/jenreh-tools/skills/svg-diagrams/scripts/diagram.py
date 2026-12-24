#!/usr/bin/env python3
"""Style, check, render and export hand-written SVG diagrams.

    diagram.py style  FILE...              insert or restore the shared <style> and <defs>
    diagram.py check  FILE... [--docs DIR] report broken rules, exit 1 on errors
    diagram.py render FILE... [--out DIR]  write <name>-light.png and <name>-dark.png
    diagram.py export FILE... [--out DIR]  write a plain SVG and a PNG for Word and PowerPoint

Standard library only. render and export need rsvg-convert or Chrome.
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SVG = "{http://www.w3.org/2000/svg}"
STYLE = re.compile(r"[ \t]*<style>.*?</style>\s*<defs>.*?</defs>[ \t]*\n?", re.DOTALL)
PARTIAL = re.compile(r"[ \t]*<(style|defs)\b.*?</\1>[ \t]*\n?", re.DOTALL)
CHROME = (
    "google-chrome",
    "chromium",
    "chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
)

# Advance widths of Inter for ASCII 32 to 126, in 1/1000 em.
# fmt: off
REGULAR = [281,288,466,633,642,982,644,300,365,365,501,662,288,460,288,360,631,407,610,618,646,593,620,566,619,620,288,302,662,662,662,511,966,690,654,730,722,601,590,746,743,269,571,672,565,903,753,765,639,765,644,642,646,744,690,985,682,679,629,365,360,365,471,456,323,562,612,571,612,583,370,613,591,242,242,549,242,876,591,600,612,612,376,528,327,591,562,818,546,562,552,426,333,426,662]  # noqa: E501
SEMIBOLD = [252,321,523,644,650,1004,663,326,373,373,540,673,319,465,319,379,660,423,623,636,666,612,640,576,640,640,319,329,673,673,673,543,999,728,659,737,722,605,588,749,746,277,580,703,565,922,759,769,645,773,652,650,660,736,728,1020,720,713,652,373,379,373,481,469,351,574,624,583,624,591,389,625,612,262,262,569,262,900,612,609,624,624,397,549,353,612,587,839,569,588,566,455,359,455,673]  # noqa: E501
# fmt: on

CLASSES = {
    "structure": set(
        "bg zone box main stop rule line gold bad life dash title label zone-name num "
        "code main-title main-text red".split()
    ),
    "flow": set("bg pool task shape end fail bolt line bad mark name lane".split()),
}
FREE_RIGHT, FREE_BOTTOM = 100, 70  # more free space at an edge looks unfinished
CARDS = {"box", "main", "stop", "task"}


@dataclass
class Rect:
    x: float
    y: float
    w: float
    h: float
    name: str = ""

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def bottom(self) -> float:
        return self.y + self.h

    def contains(self, x: float, y: float, slack: float = 0) -> bool:
        return (
            self.x - slack <= x <= self.right + slack
            and self.y - slack <= y <= self.bottom + slack
        )

    def overlaps(self, other: "Rect", slack: float = 0) -> bool:
        return (
            self.x + slack < other.right
            and other.x + slack < self.right
            and self.y + slack < other.bottom
            and other.y + slack < self.bottom
        )


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def kind_of(svg: str) -> str:
    """A diagram with lanes is a flow, everything else is a structure."""
    return "flow" if re.search(r'class="(?:pool|lane|task)\b', svg) else "structure"


def template(kind: str) -> str:
    return (ASSETS / f"{kind}-style.txt").read_text(encoding="utf-8")


def apply_style(path: Path) -> None:
    svg = path.read_text(encoding="utf-8")
    block = template(kind_of(svg))
    body = PARTIAL.sub("", STYLE.sub("", svg))
    anchor = re.search(r"</desc>[ \t]*\n?", body) or re.search(r"<svg[^>]*>\s*", body)
    if not anchor:
        sys.exit(f"{path}: no <svg> element")
    head = body[: anchor.end()].rstrip() + "\n"
    path.write_text(head + block + body[anchor.end() :].lstrip("\n"), encoding="utf-8")


def text_box(node: ET.Element) -> Rect:
    """Estimate the box of one line of text with the Inter widths."""
    text = "".join(node.itertext()).strip()
    classes = set((node.get("class") or "").split())
    size, table = 12.5, REGULAR
    spacing = 0.0
    if classes & {"title", "num", "zone-name", "lane", "name"}:
        table = SEMIBOLD
    if "title" in classes:
        size = 14.5
    elif "zone-name" in classes:
        size, spacing = 10.5, 1.6
    elif classes & {"label", "lane", "name"}:
        size = 12
    if "code" in classes:
        size = 12
        width = len(text) * size * 0.602
    else:
        width = sum(
            table[ord(c) - 32] if 32 <= ord(c) < 127 else 650 for c in text
        ) * size / 1000 + spacing * len(text)
    x, y = float(node.get("x", 0)), float(node.get("y", 0))
    left = {"middle": x - width / 2, "end": x - width}.get(
        node.get("text-anchor", "start"), x
    )
    return Rect(left, y - size * 0.74, width, size * 0.95, text)


def segments(d: str) -> list[tuple[float, float, float, float]] | None:
    """Return the segments of a path of absolute M, H, V and L, otherwise None."""
    tokens = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d)
    out: list[tuple[float, float, float, float]] = []
    x = y = 0.0
    i, command = 0, ""
    while i < len(tokens):
        if tokens[i].isalpha():
            command = tokens[i]
            i += 1
        if command not in {"M", "H", "V", "L"} or i >= len(tokens):
            return None
        nx, ny = x, y
        try:
            if command == "H":
                nx = float(tokens[i])
            elif command == "V":
                ny = float(tokens[i])
            else:
                nx, ny = float(tokens[i]), float(tokens[i + 1])
                i += 1
        except (IndexError, ValueError):
            return None
        i += 1
        if command == "M":
            command = "L"
        else:
            out.append((x, y, nx, ny))
        x, y = nx, ny
    return out


def crosses(seg: tuple[float, float, float, float], box: Rect, inset: float) -> bool:
    x1, y1, x2, y2 = seg
    return (
        max(x1, x2) > box.x + inset
        and min(x1, x2) < box.right - inset
        and max(y1, y2) > box.y + inset
        and min(y1, y2) < box.bottom - inset
    )


def crossing(
    one: tuple[float, float, float, float], two: tuple[float, float, float, float]
) -> tuple[float, float] | None:
    """Return the point where a horizontal and a vertical segment cross, not touch."""
    for flat, tall in ((one, two), (two, one)):
        if flat[1] != flat[3] or tall[0] != tall[2]:
            continue
        x, y = tall[0], flat[1]
        if (
            min(flat[0], flat[2]) + 1 < x < max(flat[0], flat[2]) - 1
            and min(tall[1], tall[3]) + 1 < y < max(tall[1], tall[3]) - 1
        ):
            return x, y
    return None


def check_document(svg: str, root: ET.Element, kind: str, report: Report) -> None:
    block = STYLE.search(svg)
    if not block or block.group().strip() != template(kind).strip():
        report.errors.append("<style> and <defs> differ from the template: run style")
    for tag in ("title", "desc"):
        node = root.find(SVG + tag)
        if node is None or node.get("id") != tag or not (node.text or "").strip():
            report.errors.append(f'missing <{tag} id="{tag}"> with text')
    if root.get("role") != "img" or root.get("aria-labelledby") != "title desc":
        report.errors.append('<svg> needs role="img" aria-labelledby="title desc"')
    size = f"0 0 {root.get('width')} {root.get('height')}"
    if root.get("viewBox") != size:
        report.errors.append("viewBox must match width and height")
    body = svg[block.end() :] if block else svg
    inline = re.findall(r'\b(?:fill|stroke|style|font-\w+)="[^"]*"', body)
    if inline:
        report.errors.append(f"inline colors or styles, use the classes: {inline[0]}")
    for name in sorted(set(" ".join(re.findall(r'class="([^"]+)"', body)).split())):
        if name not in CLASSES[kind]:
            report.errors.append(f'class "{name}" is not part of the {kind} style')


def check_main(root: ET.Element, report: Report) -> None:
    if not any("main" in (node.get("class") or "").split() for node in root):
        report.warnings.append("no main box: make the subject of the diagram dark")


def check_geometry(root: ET.Element, report: Report) -> None:
    width, height = float(root.get("width", 0)), float(root.get("height", 0))
    canvas = Rect(0, 0, width, height)
    cards: list[Rect] = []
    frames: list[Rect] = []
    round_shapes: list[Rect] = []
    lines: list[tuple[str, set[str], list, bool]] = []
    texts: list[Rect] = []
    lane_names: list[Rect] = []

    for node in root:
        classes = set((node.get("class") or "").split())
        if node.tag == SVG + "rect" and "bg" not in classes:
            rect = Rect(*(float(node.get(k, 0)) for k in ("x", "y", "width", "height")))
            rect.name = f"box at {rect.x:g},{rect.y:g}"
            if not (canvas.contains(rect.x, rect.y) and canvas.contains(rect.right, rect.bottom)):
                report.errors.append(f"{rect.name} leaves the canvas")
            is_card = bool(classes & CARDS) and rect.h > 20
            (cards if is_card else frames).append(rect)
        elif node.tag == SVG + "circle":
            cx, cy, r = (float(node.get(k, 0)) for k in ("cx", "cy", "r"))
            round_shapes.append(Rect(cx - r, cy - r, 2 * r, 2 * r, f"circle at {cx:g},{cy:g}"))
        elif node.tag == SVG + "path" and "line" in classes:
            d = node.get("d", "")
            segs = segments(d)
            if segs is None:
                report.errors.append(f'line "{d}": use absolute M, H and V only')
                continue
            if any(a != c and b != e for a, b, c, e in segs):
                report.errors.append(f'line "{d}" is diagonal')
            lines.append((d, classes, segs, node.get("marker-end") is not None))
        elif node.tag == SVG + "path" and "shape" in classes:
            points = [float(n) for n in re.findall(r"-?\d*\.?\d+", node.get("d", ""))]
            xs, ys = points[::2], points[1::2]
            round_shapes.append(
                Rect(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys), "gateway")
            )
        elif node.tag == SVG + "text":
            if node.get("transform"):
                turned = re.search(
                    r"translate\(([-\d.]+)[ ,]+([-\d.]+)\) rotate\(-90\)",
                    node.get("transform", ""),
                )
                if turned:
                    box = text_box(node)
                    y = float(turned.group(2))
                    lane_names.append(Rect(0, y - box.w / 2, 1, box.w, box.name))
                continue
            texts.append(text_box(node))

    for i, card in enumerate(cards):
        for other in cards[i + 1 :]:
            if card.overlaps(other, 1):
                report.errors.append(f"{card.name} overlaps {other.name}")

    for name in lane_names:
        lanes = [f for f in frames if f.y <= name.y + name.h / 2 <= f.bottom]
        if lanes and name.h > lanes[0].h - 8:
            report.errors.append(f'lane name "{name.name}" is longer than its lane')

    for i, text in enumerate(texts):
        label = f'text "{text.name}"'
        if text.x < 6 or text.right > width - 6 or text.bottom > height - 4 or text.y < 4:
            report.errors.append(f"{label} leaves the canvas")
        cx, cy = text.x + text.w / 2, text.y + text.h / 2
        home = next((c for c in reversed(cards) if c.contains(cx, cy)), None)
        if home:
            spare = home.w - text.w
            if text.x < home.x or text.right > home.right:
                report.errors.append(f"{label} is wider than its {home.name}")
            elif spare < 8:
                report.warnings.append(f"{label} nearly fills its {home.name}")
            if text.y < home.y or text.bottom > home.bottom:
                report.errors.append(f"{label} is outside its {home.name}")
        else:
            for card in cards:
                if text.overlaps(card, 1.5):
                    report.errors.append(f"{label} overlaps the {card.name}")
        for other in texts[i + 1 :]:
            if text.overlaps(other, 1.5):
                report.errors.append(f'{label} overlaps text "{other.name}"')
        for shape in round_shapes:
            if text.overlaps(shape, 1.5) and shape.name != "gateway" and not text.name.isdigit():
                report.errors.append(f"{label} overlaps the {shape.name}")
        if home or text.name.isdigit():  # step numbers sit on the timeline
            continue
        for d, classes, segs, _ in lines:
            if "life" not in classes and any(crosses(s, text, 0.5) for s in segs):
                report.errors.append(f'line "{d}" runs through {label}')

    drawn = [(d, segs) for d, classes, segs, _ in lines if "life" not in classes]
    for i, (d, segs) in enumerate(drawn):
        for other, others in drawn[i + 1 :]:
            for point in {crossing(s, o) for s in segs for o in others} - {None}:
                report.warnings.append(
                    f'lines "{d}" and "{other}" cross at {point[0]:g},{point[1]:g}'
                )

    content = cards + round_shapes + texts
    if content:
        for side, free, limit in (
            ("right", width - max(c.right for c in content), FREE_RIGHT),
            ("bottom", height - max(c.bottom for c in content), FREE_BOTTOM),
        ):
            if free > limit:
                report.warnings.append(f"{free:.0f} px are empty at the {side}")
    for lane in frames:
        inside = [c for c in content if lane.contains(c.x + c.w / 2, c.y + c.h / 2)]
        if inside and lane.bottom - max(c.bottom for c in inside) > FREE_BOTTOM:
            report.warnings.append(f"the frame at {lane.x:g},{lane.y:g} is empty at the bottom")

    targets = cards + frames + round_shapes
    for d, classes, segs, arrow in lines:
        if "life" in classes or not segs:
            continue
        for card in cards:
            if any(crosses(s, card, 1) for s in segs):
                report.errors.append(f'line "{d}" runs through the {card.name}')
        if arrow:
            ends = (("starts", segs[0][:2]), ("ends", segs[-1][2:]))
            lifelines = [s[0][0] for _, c, s, _ in lines if "life" in c]
            for word, (x, y) in ends:
                near = any(
                    t.contains(x, y, 6)
                    and not (t.x + 6 < x < t.right - 6 and t.y + 6 < y < t.bottom - 6)
                    for t in targets
                )
                on_line = any(
                    min(a, c) - 1 <= x <= max(a, c) + 1 and min(b, e) - 1 <= y <= max(b, e) + 1
                    for other, _, ss, _ in lines
                    if other != d
                    for a, b, c, e in ss
                )
                if not (near or on_line or any(abs(x - lx) <= 6 for lx in lifelines)):
                    report.warnings.append(f'line "{d}" {word} in empty space')


def check(path: Path, docs: Path | None) -> Report:
    report = Report()
    svg = path.read_text(encoding="utf-8")
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as error:
        report.errors.append(f"not well-formed XML: {error}")
        return report
    check_document(svg, root, kind_of(svg), report)
    if kind_of(svg) == "structure":
        check_main(root, report)
    check_geometry(root, report)
    if docs:
        pages = (page.read_text(encoding="utf-8") for page in docs.rglob("*.md"))
        if not any(re.search(rf"!\[[^\]]+\]\((?:[^)]*/)?{re.escape(path.name)}", p) for p in pages):
            report.errors.append(f"no page in {docs} embeds it with alt text")
    return report


def dark_variant(svg: str) -> str:
    """Apply the dark rules always, because renderers ignore the media query."""
    return re.sub(
        r"@media \(prefers-color-scheme: dark\) \{(.*?)\n    \}", r"\1", svg, flags=re.DOTALL
    )


def light_variant(svg: str) -> str:
    return re.sub(
        r"@media \(prefers-color-scheme: dark\) \{.*?\n    \}", "", svg, flags=re.DOTALL
    )


def css_rules(css: str) -> dict[str, dict[str, str]]:
    """Read the flat rules of the shared style, later rules win."""
    rules: dict[str, dict[str, str]] = {}
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        pairs = (part.split(":", 1) for part in body.split(";") if ":" in part)
        values = {key.strip(): value.strip() for key, value in pairs}
        if font := re.match(r"([\d.]+px)\s+(.+)", values.pop("font", "")):
            values |= {"font-size": font[1], "font-family": font[2]}
        for selector in selectors.split(","):
            rules.setdefault(selector.strip().lstrip("."), {}).update(values)
    return rules


def arrowhead(tip: tuple[float, float], before: tuple[float, float], width: float) -> str:
    """Return the path of an arrowhead, the same shape as the shared markers."""
    dx, dy = tip[0] - before[0], tip[1] - before[1]
    length = (dx * dx + dy * dy) ** 0.5 or 1
    ux, uy, size = dx / length, dy / length, 0.7 * width
    points = [((x - 9) * size, (y - 5) * size) for x, y in ((0, 1), (10, 5), (0, 9))]
    turned = [(tip[0] + x * ux - y * uy, tip[1] + x * uy + y * ux) for x, y in points]
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in turned) + " z"


def plain(svg: str, mode: str, font: str, transparent: bool) -> str:
    """Replace what Office can't read: classes, filters, markers and special fonts."""
    ET.register_namespace("", SVG[1:-1])
    root = ET.fromstring(dark_variant(svg) if mode == "dark" else light_variant(svg))
    style, defs = root.find(SVG + "style"), root.find(SVG + "defs")
    if style is None or defs is None:
        sys.exit("no shared style: run style first")
    rules = css_rules(style.text or "")
    root.remove(style)
    for node in [n for n in defs if n.tag in (SVG + "filter", SVG + "marker")]:
        defs.remove(node)

    for node in root.iter():
        classes = node.attrib.pop("class", "").split()
        node.attrib.pop("filter", None)
        found = dict(rules.get("text", {})) if node.tag == SVG + "text" else {}
        for name, values in rules.items():  # the order of the rules decides
            if name in classes:
                found.update(values)
        if "font-family" in found:
            found["font-family"] = "Courier New" if "code" in classes else font
        node.attrib.update(found)
        if transparent and "bg" in classes:
            node.set("fill", "none")
            node.set("stroke", "none")

    for parent in list(root.iter()):
        for node in list(parent):
            ends = {end: node.attrib.pop(f"marker-{end}", None) for end in ("start", "end")}
            segs = segments(node.get("d", "")) if any(ends.values()) else None
            if not segs:
                continue
            width = float(node.get("stroke-width", "1").removesuffix("px"))
            for end, marker in ends.items():
                if not marker:
                    continue
                x1, y1, x2, y2 = segs[-1] if end == "end" else segs[0]
                tip, before = ((x2, y2), (x1, y1)) if end == "end" else ((x1, y1), (x2, y2))
                fill = rules[marker.removeprefix("url(#").removesuffix(")")]["fill"]
                shape = ET.Element(
                    SVG + "path", {"d": arrowhead(tip, before, width), "fill": fill}
                )
                shape.tail = node.tail
                parent.insert(list(parent).index(node) + 1, shape)
    return ET.tostring(root, encoding="unicode") + "\n"


def export(path: Path, out: Path, mode: str, font: str, transparent: bool, scale: float) -> None:
    out.mkdir(parents=True, exist_ok=True)
    text = plain(path.read_text(encoding="utf-8"), mode, font, transparent)
    target = out / f"{path.stem}-{mode}.svg"
    if target.resolve() == path.resolve():
        sys.exit(f"{path}: the export would overwrite its source")
    target.write_text(text, encoding="utf-8")
    print(target.resolve())
    write_png(text, target.with_suffix(".png").resolve(), scale)


def write_png(svg: str, target: Path, scale: float) -> None:
    root = ET.fromstring(svg)
    size = f"{root.get('width')},{root.get('height')}"
    chrome = next((found for name in CHROME if (found := shutil.which(name))), None)
    rsvg = shutil.which("rsvg-convert")
    if not (rsvg or chrome):
        sys.exit("a PNG needs rsvg-convert (brew install librsvg) or Chrome")
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "diagram.svg"
        source.write_text(svg, encoding="utf-8")
        command = (
            [rsvg, "--zoom", f"{scale:g}", "-o", str(target), str(source)]
            if rsvg
            else [
                str(chrome),
                "--headless",
                "--disable-gpu",
                "--hide-scrollbars",
                "--default-background-color=00000000",
                f"--force-device-scale-factor={scale:g}",
                f"--user-data-dir={folder}/profile",
                f"--window-size={size}",
                f"--screenshot={target}",
                source.as_uri(),
            ]
        )
        subprocess.run(command, check=True, capture_output=True, timeout=60)
    print(target)


def render(path: Path, out: Path) -> None:
    svg = path.read_text(encoding="utf-8")
    out.mkdir(parents=True, exist_ok=True)
    for mode, text in (("light", light_variant(svg)), ("dark", dark_variant(svg))):
        write_png(text, (out / f"{path.stem}-{mode}.png").resolve(), 2)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("style", "check", "render", "export"):
        sub = commands.add_parser(name)
        sub.add_argument("files", nargs="+", type=Path)
        if name == "check":
            sub.add_argument("--docs", type=Path, help="also require a page that embeds it")
        if name == "render":
            sub.add_argument("--out", type=Path, default=Path(tempfile.gettempdir()))
        if name == "export":
            sub.add_argument("--out", type=Path, default=Path())
            sub.add_argument("--mode", choices=("light", "dark"), default="light")
            sub.add_argument("--font", default="Arial")
            sub.add_argument("--transparent", action="store_true", help="no background card")
            sub.add_argument("--scale", type=float, default=3, help="size factor of the PNG")
    args = parser.parse_args()

    failed = False
    for path in args.files:
        if args.command == "style":
            apply_style(path)
            print(f"{path}: {kind_of(path.read_text(encoding='utf-8'))} style")
        elif args.command == "render":
            render(path, args.out)
        elif args.command == "export":
            export(path, args.out, args.mode, args.font, args.transparent, args.scale)
        else:
            report = check(path, args.docs)
            failed = failed or bool(report.errors)
            print(f"{path}: {'FAIL' if report.errors else 'ok'}")
            for message in report.errors:
                print(f"  error: {message}")
            for message in report.warnings:
                print(f"  warning: {message}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
