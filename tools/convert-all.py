#!/usr/bin/env python3
"""
convert-all.py — batch-convert the legacy RU XML guide into the docs/ tree.

Maps doc/guide/<section>/<page>.ru.xml -> docs/<section>/<page>.md using
English filenames, runs tools/xml2md.py on each, and copies images.

This is a build helper (run once / re-run after XML fixes); the per-page
converter is tools/xml2md.py.
"""
import os
import shutil
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE = os.path.join(REPO, "doc", "guide")
DOCS = os.path.join(REPO, "docs")
CONVERTER = os.path.join(REPO, "tools", "xml2md.py")

# section dir -> docs subdir (keep names; hyphenate where the plan specifies)
SECTION_MAP = {
    "about": "about",
    "users_guide": "users-guide",
    "programmers_guide": "programmers-guide",
    "library": "library",
    "modules": "modules",
    "sysadmin_guide": "sysadmin-guide",
    "release_notes": "release-notes",
}

# page basename -> English docs filename (within its section)
PAGE_MAP = {
    # about
    "about": "about",
    "conventions": "conventions",
    "terms_and_conditions": "terms",
    # users_guide (language guide)
    "lang_overview": "overview",
    "lang_vars": "variables",
    "lang_comp": "control-flow",
    "lang_subroutines": "subroutines",
    "lang_exceptions": "exceptions",
    "lang_string": "string-ops",
    "lang_ml": "xml-data",
    "lang_system": "system",
    "lang_index": "index",
    "lang_summary": "summary",
    # programmers_guide
    "overview": "overview",
    "build": "build",
    "deploy": "deploy",
    "module": "modules",
    # library
    "index": "index",
    "lists": "lists",
    "operators": "operators",
    # modules
    "mod_bdb": "mod-bdb",
    "mod_odbc": "mod-odbc",
    # sysadmin_guide
    "about": "about",
    "admin": "admin",
    "cluster": "cluster",
    "config_other": "config-other",
    "configure": "configure",
    "setup": "setup",
    # release_notes
    "about_dbpager": "about",
}

# the top-level index page is handled separately (docs/index.md hand-written)
SKIP = {"index"}




# ---------------------------------------------------------------------------
# Cross-link resolution
# ---------------------------------------------------------------------------
#
# The legacy XML used <link to="X"> where X is either:
#   - the basename of another page (e.g. "lang_exceptions" -> lang_exceptions.ru.xml)
#   - an external URL (http/mailto/xmpp) -- handled by the converter as-is
# The converter renders non-URL to= values as ](#X). But some #X are genuine
# in-page anchors (section ids like "expressions", "var_types"), and some are
# page references (lang_*, setup). We disambiguate with an explicit set of
# page-target basenames; anything else that looks like an anchor is left alone.

# source page basename -> (docs section dir, english filename)
PAGE_TARGETS = {
    "lang_overview": ("users-guide", "overview"),
    "lang_vars": ("users-guide", "variables"),
    "lang_comp": ("users-guide", "control-flow"),
    "lang_subroutines": ("users-guide", "subroutines"),
    "lang_exceptions": ("users-guide", "exceptions"),
    "lang_string": ("users-guide", "string-ops"),
    "lang_ml": ("users-guide", "xml-data"),
    "lang_system": ("users-guide", "system"),
    "lang_index": ("users-guide", "index"),
    "lang_summary": ("users-guide", "summary"),
    "setup": ("sysadmin-guide", "setup"),
    # the four dangling targets (missing pages) -> stub files we will create
    "lang_database": ("users-guide", "database"),
    "lang_custom": ("users-guide", "custom-tags"),
    "lang_url": ("users-guide", "url"),
    "lang_case": ("users-guide", "case"),
}


def _docs_relative_path(src_rel, tgt_rel):
    """
    Compute a relative link from one docs-relative markdown path to another,
    accounting for how MkDocs renders directory-index pages.

    src_rel / tgt_rel are docs-relative paths WITHOUT extension, e.g.
    "users-guide/variables" or "users-guide/index" or "index".

    MkDocs rendering:
      "sec/page"  -> site/sec/page/index.html
      "sec/index" -> site/sec/index.html
      "index"     -> site/index.html

    We convert each to its rendered directory, then relpath between them,
    appending a trailing slash so it resolves to the target's index.html.
    """
    import os as _os

    def rendered_dir(rel):
        parts = rel.split("/")
        if parts[-1] == "index":
            return "/".join(parts[:-1])
        return rel

    src_dir = rendered_dir(src_rel)
    tgt_dir = rendered_dir(tgt_rel)
    rel = _os.path.relpath(tgt_dir, src_dir if src_dir else ".")
    if rel == ".":
        rel = "."
    return rel + "/"


def resolve_links_in_file(path, current_section, current_page):
    """
    Rewrite ](#<target>) page references in a converted Markdown file to
    correct relative links.

    current_section: docs subdir of this file (e.g. "users-guide")
    current_page:    the file's basename without extension (e.g. "variables"
                     or "index"), used to compute rendered depth.
    """
    import re as _re
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    src_rel = f"{current_section}/{current_page}" if current_section else current_page

    def repl(m):
        target = m.group(1)
        if target in PAGE_TARGETS:
            sec, eng = PAGE_TARGETS[target]
            tgt_rel = f"{sec}/{eng}"
            rel = _docs_relative_path(src_rel, tgt_rel)
            return f"]({rel})"
        return m.group(0)

    # 1. PAGE:<target> or PAGE:<target>#<anchor>  (cross-page links)
    def _anchor_exists(tgt_rel, anchor_name):
        """True if the target page defines {#anchor_name} (a section/subtitle id)."""
        if not anchor_name:
            return True
        tgt_path = os.path.join(DOCS, tgt_rel + ".md")
        if not os.path.exists(tgt_path):
            return False
        try:
            with open(tgt_path, "r", encoding="utf-8") as tf:
                return ("{#" + anchor_name + "}") in tf.read()
        except OSError:
            return False

    def repl_page(m):
        target = m.group(1)
        anchor = m.group(2) or ""  # includes the '#' or empty (group is None if absent)
        if target in PAGE_TARGETS:
            sec, eng = PAGE_TARGETS[target]
            tgt_rel = f"{sec}/{eng}"
            rel = _docs_relative_path(src_rel, tgt_rel)
            # Drop the anchor if the target page doesn't define it (pre-existing
            # source defects); link to the page only rather than a dead anchor.
            if anchor:
                anchor_name = anchor.lstrip("#")
                if not _anchor_exists(tgt_rel, anchor_name):
                    anchor = ""
            return f"]({rel}{anchor})"
        # unknown page target: drop the PAGE: marker, keep as anchor-ish
        return f"]({target}{anchor})"

    original = content
    content = _re.sub(r"\]\(PAGE:([a-zA-Z_][a-zA-Z0-9_]*)(#[a-zA-Z0-9_]*)?\)", repl_page, content)

    if content != original:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    return False


def main():
    converted = 0
    skipped = []
    for section, docs_sub in SECTION_MAP.items():
        src_dir = os.path.join(GUIDE, section)
        if not os.path.isdir(src_dir):
            continue
        dst_dir = os.path.join(DOCS, docs_sub)
        os.makedirs(dst_dir, exist_ok=True)
        for fn in sorted(os.listdir(src_dir)):
            if not fn.endswith(".ru.xml"):
                continue
            base = fn[:-len(".ru.xml")]
            # only the top-level guide index is skipped (docs/index.md is
            # hand-written); section-scoped pages like library/index are kept
            if section == "" and base in SKIP:
                skipped.append(f"{section}/{base}")
                continue
            eng = PAGE_MAP.get(base)
            if eng is None:
                print(f"WARN: no mapping for {section}/{base}, using source name", file=sys.stderr)
                eng = base
            src = os.path.join(src_dir, fn)
            dst = os.path.join(dst_dir, eng + ".md")
            r = subprocess.run(
                [sys.executable, CONVERTER, src, dst],
                capture_output=True, text=True)
            if r.returncode != 0:
                print(f"FAIL {src}: {r.stderr.strip()}", file=sys.stderr)
            else:
                resolve_links_in_file(dst, docs_sub, eng)
                converted += 1

    # top-level index.ru.xml -> handled by hand-written docs/index.md, skip.
    top_index = os.path.join(GUIDE, "index.ru.xml")
    if os.path.exists(top_index):
        skipped.append("index (top-level)")

    # copy images
    img_src = os.path.join(GUIDE, "images")
    img_dst = os.path.join(DOCS, "assets")
    if os.path.isdir(img_src):
        os.makedirs(img_dst, exist_ok=True)
        n = 0
        for fn in os.listdir(img_src):
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".svg")):
                shutil.copy2(os.path.join(img_src, fn), os.path.join(img_dst, fn))
                n += 1
        print(f"copied {n} images -> docs/assets/")

    print(f"converted {converted} pages; skipped: {skipped}")


if __name__ == "__main__":
    main()
