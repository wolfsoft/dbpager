#!/usr/bin/env python3
"""
xml2md.py — convert dbPager legacy XML documentation to Markdown.

Reads the `manualpage` XML files under doc/guide and emits Markdown with
YAML front matter for MkDocs. Designed to be re-runnable: fix the XML,
re-run, get fresh Markdown.

Usage:
    python3 tools/xml2md.py <input.xml> <output.md> [--base <relpath-to-docs>]

The converter is deliberately conservative: it preserves structure and
anchors, decodes XML entities in code blocks, and maps the dbPager doc
vocabulary onto Markdown / Material admonitions. It does NOT translate.
"""

import sys
import os
import re
import html
from xml.etree import ElementTree as ET


# ---------------------------------------------------------------------------
# Element mapping helpers
# ---------------------------------------------------------------------------

# HTML entities that are NOT valid in raw XML (the DTD only imports the
# xhtml-lat1/special/symbol entity sets, which omit several common HTML
# entities like &mdash;). We pre-substitute them with Unicode equivalents so
# ElementTree's strict parser accepts the document.
_PREDEFINED_ENTITIES = {
    "&mdash;": "\u2014",
    "&ndash;": "\u2013",
    "&lsquo;": "\u2018",
    "&rsquo;": "\u2019",
    "&ldquo;": "\u201c",
    "&rdquo;": "\u201d",
    "&laquo;": "\u00ab",
    "&raquo;": "\u00bb",
    "&nbsp;": "\u00a0",
    "&copy;": "\u00a9",
    "&reg;": "\u00ae",
    "&trade;": "\u2122",
    "&hellip;": "\u2026",
    "&bull;": "\u2022",
    "&middot;": "\u00b7",
}


def preprocess_entities(xml_text):
    """Replace non-XML HTML entities with Unicode equivalents."""
    for ent, uni in _PREDEFINED_ENTITIES.items():
        xml_text = xml_text.replace(ent, uni)
    # Also handle numeric character references that are fine, leave them.
    return xml_text


def decode_entities(text):
    """Decode XML entities (&lt; &gt; &amp; etc.) that appear as text."""
    if text is None:
        return ""
    return html.unescape(text)


def inline_text(elem):
    """
    Render the inline content of an element as Markdown text.

    Handles the inline dbPager vocabulary:
      <term>      -> `term`      (inline code)
      <name>      -> `name`      (inline code)
      <value>     -> `value`     (inline code)
      <param>     -> `param`     (inline code, may nest name/value)
      <cmd>       -> `cmd`       (inline code)
      <link to=.. bookmark=..>text</link> -> [text](target) or [text](#anchor)
      <image src=..>  -> ![src](assets/..)
      <code>      -> `code`      (inline code)
      text        -> text
    """
    out = []

    def flush_text(t):
        if t:
            out.append(t)

    # Leading text before first child
    flush_text(elem.text)

    for child in elem:
        tag = child.tag
        text_content = (child.text or "")

        if tag == "term":
            out.append("`" + decode_entities(text_content).strip() + "`")
        elif tag == "name":
            out.append("`" + decode_entities(text_content).strip() + "`")
        elif tag == "value":
            out.append("`" + decode_entities(text_content).strip() + "`")
        elif tag == "cmd":
            out.append("`" + decode_entities(text_content).strip() + "`")
        elif tag == "param":
            # <param> may contain <value>/<name> children that already render
            # as inline code. Wrapping the whole param in backticks then nests
            # code spans and breaks Markdown. Only add outer backticks when the
            # param content is plain text (no inline-code children).
            has_code_child = any(c.tag in ("value", "name", "code", "term") for c in child)
            inner = inline_text(child).strip()
            if has_code_child:
                out.append(inner)
            else:
                out.append("`" + inner + "`")
        elif tag == "code":
            out.append("`" + decode_entities(text_content).strip() + "`")
        elif tag == "link":
            to = child.get("to", "")
            bookmark = child.get("bookmark", "")
            label = inline_text(child).strip() or to
            # Normalize the legacy mailto:// and xmpp:// schemes (the source
            # uses "mailto://" / "xmpp://" which are not valid; real schemes
            # are "mailto:" / "xmpp:").
            if to.startswith("mailto://"):
                to = "mailto:" + to[len("mailto://"):]
            elif to.startswith("xmpp://"):
                to = "xmpp:" + to[len("xmpp://"):]
            if to.startswith(("http://", "https://", "mailto:", "xmpp:", "ftp://")):
                out.append(f"[{label}]({to})")
            elif to and bookmark:
                # cross-page link to a specific anchor on another page
                out.append(f"[{label}](PAGE:{to}#{bookmark})")
            elif to:
                # cross-page link to another page (no specific anchor)
                out.append(f"[{label}](PAGE:{to})")
            elif bookmark:
                # in-page anchor
                out.append(f"[{label}](#{bookmark})")
            else:
                out.append(label)
        elif tag == "image":
            src = child.get("src", child.get("href", ""))
            # strip leading ../images/ or images/ -> assets/
            base = os.path.basename(src)
            out.append(f"![{base}](../assets/{base})")
        else:
            # unknown inline element: recurse for its text
            out.append(inline_text(child))

        flush_text(child.tail)

    return "".join(out)


def block_paragraph(elem):
    """Render a <p> (or generic block) as a Markdown paragraph.

    Footnote-style paragraphs that begin with "*" or "**" (used in the source
    as manual footnote markers) are escaped so Markdown does not reinterpret
    the leading marker as a list bullet or bold delimiter.
    """
    text = inline_text(elem).strip()
    # collapse internal newlines/whitespace runs
    text = re.sub(r"\s+", " ", text)
    # escape leading footnote markers: "* ..." / "** ..."
    m = re.match(r"^(\*+)(\s+)(.*)$", text, flags=re.DOTALL)
    if m:
        stars, sp, rest = m.group(1), m.group(2), m.group(3)
        text = stars.replace("*", "\\*") + sp + rest
    return text


def render_code_block(elem):
    """Render a <code> block (block-level) as a fenced code block."""
    # <code> block content is pre-escaped XML text; decode it.
    raw = decode_text_content(elem)
    raw = raw.strip("\n")
    # de-indent common leading whitespace
    lines = raw.split("\n")
    indents = [len(l) - len(l.lstrip()) for l in lines if l.strip()]
    common = min(indents) if indents else 0
    body = "\n".join(l[common:] if len(l) >= common else l for l in lines)
    return "```\n" + body + "\n```"


def decode_text_content(elem):
    """
    Get the full RAW text content of an element including children's text and
    tails, with XML entities decoded. Used for <code>/<input>/<output> blocks
    whose content is pre-escaped markup stored as mixed text.

    Unlike inline_text(), this does NOT apply Markdown formatting to children —
    code blocks must stay verbatim. Child element text is taken raw.
    """
    parts = []
    if elem.text:
        parts.append(elem.text)
    for child in elem:
        # take the child's own text + its descendants' text, raw
        parts.append("".join(child.itertext()))
        if child.tail:
            parts.append(child.tail)
    return html.unescape("".join(parts))


def render_table(elem):
    """Render a <table> as a Markdown table."""
    rows = []
    header_cells = None

    def cell_text(c):
        # collapse internal whitespace/newlines so the cell fits on one table row
        return re.sub(r"\s+", " ", inline_text(c).strip())

    for child in elem:
        if child.tag == "header":
            header_cells = [cell_text(c) for c in child if c.tag == "cell"]
        elif child.tag == "row":
            cells = [cell_text(c) for c in child if c.tag == "cell"]
            rows.append(cells)

    if not rows and not header_cells:
        return ""

    # Determine column count
    ncols = max([len(header_cells or [])] + [len(r) for r in rows]) if (header_cells or rows) else 0
    if ncols == 0:
        return ""

    def norm(cells):
        cells = list(cells) + [""] * (ncols - len(cells))
        # escape pipes inside cells
        return [c.replace("|", "\\|") for c in cells[:ncols]]

    lines = []
    if header_cells:
        lines.append("| " + " | ".join(norm(header_cells)) + " |")
        lines.append("|" + "|".join(["---"] * ncols) + "|")
    else:
        # synthesize empty header
        lines.append("| " + " | ".join([""] * ncols) + " |")
        lines.append("|" + "|".join(["---"] * ncols) + "|")
    for r in rows:
        lines.append("| " + " | ".join(norm(r)) + " |")

    return "\n".join(lines)


def render_list(elem):
    """Render a <list> as a Markdown bullet list.

    Item text is whitespace-normalized (source <item> content is often
    hard-wrapped across lines with leading tabs); a Markdown list item must
    be a single logical line to render correctly.
    """
    items = []
    for child in elem:
        if child.tag == "item":
            text = re.sub(r"\s+", " ", inline_text(child).strip())
            items.append("- " + text)
    return "\n".join(items)


def render_glossary(elem):
    """Render a <glossary> of <item name="Term">definition</item> entries.

    Produces a Markdown definition list: each term as a bold line followed by
    its (whitespace-normalized) definition. Source <item> text is often
    hard-wrapped with leading tabs, which must be collapsed.
    """
    lines = []
    for child in elem:
        if child.tag != "item":
            continue
        term = child.get("name", "").strip()
        definition = re.sub(r"\s+", " ", decode_text_content(child).strip())
        if term:
            if lines:
                lines.append("")
            lines.append(f"**{term}**")
            lines.append("")
            if definition:
                lines.append(definition)
    return "\n".join(lines)


def render_index(elem):
    """Render an <index> of <link> entries as a bulleted list.

    The legacy index groups links with blank lines; we preserve the grouping
    by emitting a blank line between link runs. Each link is rendered with the
    normal inline link handling so cross-page PAGE: markers still resolve.
    """
    lines = []
    for child in elem:
        if child.tag != "link":
            # a non-link child (e.g. stray text/whitespace) acts as a separator
            continue
        # build a standalone link markdown via inline_text on a wrapper
        label = inline_text(child).strip()
        to = child.get("to", "")
        bookmark = child.get("bookmark", "")
        if to.startswith("mailto://"):
            to = "mailto:" + to[len("mailto://"):]
        elif to.startswith("xmpp://"):
            to = "xmpp:" + to[len("xmpp://"):]
        if to.startswith(("http://", "https://", "mailto:", "xmpp:", "ftp://")):
            md = f"[{label}]({to})"
        elif to and bookmark:
            md = f"[{label}](PAGE:{to}#{bookmark})"
        elif to:
            md = f"[{label}](PAGE:{to})"
        elif bookmark:
            md = f"[{label}](#{bookmark})"
        else:
            md = label
        lines.append("- " + md)
    return "\n".join(lines)


def render_admonition(elem, kind):
    """Render <note>/<tip>/<caution> as a Material admonition.

    These elements may carry their content either as direct text
    (<tip>watch out for ...</tip>) or as child block elements. Both are
    handled so no content is dropped.
    """
    title = {"note": "Note", "tip": "Tip", "caution": "Caution"}.get(kind, kind.title())
    body_lines = []
    # direct text content of the admonition element itself
    direct = decode_entities(elem.text).strip() if elem.text else ""
    if direct:
        body_lines.append(re.sub(r"\s+", " ", direct))
    # plus any child block elements
    body_lines.extend(render_block_children(elem))
    lines = [f'!!! {kind} "{title}"']
    for bl in body_lines:
        lines.append("    " + bl if bl.strip() else "")
    return "\n".join(lines)


def render_example(elem):
    """Render an <example> block as a Material example admonition."""
    lines = []
    title = ""
    for child in elem:
        if child.tag == "title":
            title = inline_text(child).strip()
    admon = f'!!! example "{title}"' if title else "!!! example"
    lines.append(admon)

    body_lines = []
    for child in elem:
        if child.tag == "title":
            continue
        if child.tag == "comment":
            for p in child:
                if p.tag == "p":
                    body_lines.append(block_paragraph(p))
        elif child.tag in ("input", "output"):
            label = "Input:" if child.tag == "input" else "Output:"
            body_lines.append(label)
            # <input>/<output> hold a <p> description and a <code> block.
            # Render the description as text and only the <code> as a fence,
            # so the prose isn't swallowed into the code block.
            for sub in child:
                if sub.tag == "p":
                    body_lines.append(block_paragraph(sub))
                elif sub.tag == "code":
                    content = render_code_block(sub)
                    body_lines.extend(content.split("\n"))
            # if there was no <code> child, fall back to raw text content
            if not any(sub.tag == "code" for sub in child):
                content = decode_text_content(child).strip("\n")
                if content.strip():
                    body_lines.append("```")
                    body_lines.extend(content.split("\n"))
                    body_lines.append("```")
    # indent body under the admonition
    for bl in body_lines:
        lines.append("    " + bl if bl.strip() else "")
    return "\n".join(lines)


def render_section(elem, level=2):
    """Render a <section> as heading + children."""
    lines = []
    sec_id = elem.get("id", "")
    title = ""
    for child in elem:
        if child.tag == "title":
            title = inline_text(child).strip()
            break
    if title:
        anchor = f' {{#{sec_id}}}' if sec_id else ""
        lines.append("#" * level + " " + title + anchor)
        lines.append("")
    lines.extend(render_block_children(elem, skip_title=True))
    return "\n".join(lines)


def render_block_children(elem, level=2, skip_title=False):
    """Render all block-level children of an element."""
    out = []
    for child in elem:
        tag = child.tag
        if tag == "title" and skip_title:
            continue
        if tag == "subtitle":
            text = inline_text(child).strip()
            sec_id = child.get("id", "")
            anchor = f' {{#{sec_id}}}' if sec_id else ""
            out.append("#" * (level + 1) + " " + text + anchor)
            out.append("")
        elif tag == "p":
            out.append(block_paragraph(child))
            out.append("")
        elif tag == "code":
            # block-level code (has children or is long) vs inline
            out.append(render_code_block(child))
            out.append("")
        elif tag == "table":
            out.append(render_table(child))
            out.append("")
        elif tag == "list":
            out.append(render_list(child))
            out.append("")
        elif tag in ("note", "tip", "caution"):
            out.append(render_admonition(child, tag))
            out.append("")
        elif tag == "glossary":
            out.append(render_glossary(child))
            out.append("")
        elif tag == "index":
            out.append(render_index(child))
            out.append("")
        elif tag == "example":
            out.append(render_example(child))
            out.append("")
        elif tag == "section":
            out.append(render_section(child, level))
            out.append("")
        elif tag == "summary":
            out.append("> " + block_paragraph(child))
            out.append("")
        elif tag == "image":
            src = child.get("src", child.get("href", ""))
            base = os.path.basename(src)
            out.append(f"![{base}](../assets/{base})")
            out.append("")
        else:
            # fallback: treat as paragraph
            text = inline_text(child).strip()
            if text:
                out.append(text)
                out.append("")
    return out


def convert_manualpage(tree):
    """Convert a <manualpage> document to Markdown (with front matter)."""
    root = tree.getroot()

    title = ""
    summary = ""
    blocks = []

    for child in root:
        if child.tag == "title":
            title = inline_text(child).strip()
        elif child.tag == "summary":
            summary = block_paragraph(child)
        elif child.tag == "section":
            blocks.append(render_section(child, level=2))
        elif child.tag == "p":
            blocks.append(block_paragraph(child))
            blocks.append("")
        elif child.tag == "code":
            blocks.append(render_code_block(child))
            blocks.append("")
        elif child.tag == "table":
            blocks.append(render_table(child))
            blocks.append("")
        elif child.tag == "list":
            blocks.append(render_list(child))
            blocks.append("")
        elif child.tag in ("note", "tip", "caution"):
            blocks.append(render_admonition(child, child.tag))
            blocks.append("")
        elif child.tag == "glossary":
            blocks.append(render_glossary(child))
            blocks.append("")
        elif child.tag == "index":
            blocks.append(render_index(child))
            blocks.append("")
        elif child.tag == "example":
            blocks.append(render_example(child))
            blocks.append("")
        elif child.tag == "image":
            src = child.get("src", child.get("href", ""))
            base = os.path.basename(src)
            blocks.append(f"![{base}](../assets/{base})")
            blocks.append("")

    # Build front matter
    fm = ["---"]
    fm.append(f'title: "{title.replace(chr(34), chr(39))}"')
    if summary:
        fm.append(f'description: "{summary.replace(chr(34), chr(39))}"')
    fm.append("---")

    body = []
    if summary:
        body.append("> " + summary)
        body.append("")
    body.append("\n".join(blocks))

    return "\n".join(fm) + "\n\n" + "\n".join(body).strip() + "\n"


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    inp, outp = sys.argv[1], sys.argv[2]

    with open(inp, "r", encoding="utf-8") as f:
        content = f.read()

    # Preprocess: strip DOCTYPE/stylesheet PI (external DTDs aren't needed for
    # content) and substitute non-XML HTML entities so the strict parser works.
    content = re.sub(r"<!DOCTYPE[^>]*>", "", content)
    content = re.sub(r"<\?xml-stylesheet[^?]*\?>", "", content)
    content = preprocess_entities(content)

    try:
        root = ET.fromstring(content)
    except ET.ParseError as e:
        print(f"ERROR: failed to parse {inp}: {e}", file=sys.stderr)
        sys.exit(2)

    md = convert_manualpage_root(root)
    with open(outp, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"converted {inp} -> {outp}")


def convert_manualpage_root(root):
    """Like convert_manualpage but takes a root element directly."""
    class _T:
        def __init__(self, r):
            self._root = r
        getroot = lambda self: self._root
    return convert_manualpage(_T(root))


if __name__ == "__main__":
    main()
