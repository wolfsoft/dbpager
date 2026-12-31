#!/usr/bin/env python3
"""
check-translation.py — verify that translating docs RU->EN did not touch code.

The dbPager docs embed XML samples, config snippets and shell commands inside
fenced code blocks and inline `code` spans. Translation must NEVER alter these.
This script compares the Russian source page against its English translation
and fails if any fenced code block or inline code span differs.

Usage:
    python3 tools/check-translation.py            # check all paired pages
    python3 tools/check-translation.py a.md b.md  # check one pair

Pairing convention: RU and EN live in parallel trees. By default the RU source
is read from doc/guide (converted on the fly is NOT done here); instead we
compare two docs trees. The intended layout after translation:
    docs/        -> English (shipped)
    .ru-docs/    -> Russian (intermediate, gitignored) 
If .ru-docs is absent, pass explicit paths.

Exit code 0 = all code identical; 1 = at least one mismatch.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FENCE_RE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)
INLINE_RE = re.compile(r"(?<!`)(`)([^`\n]+?)\1(?!`)")


def extract_code(md_text):
    """Return (fenced_blocks, inline_spans) lists, in document order."""
    fenced = [b.strip("\n") for b in FENCE_RE.findall(md_text)]
    # remove fenced regions before scanning inline code, so ``` bodies don't
    # double-count
    no_fence = FENCE_RE.sub("", md_text)
    inline = [m.group(2).strip() for m in INLINE_RE.finditer(no_fence)]
    return fenced, inline


def compare_pair(ru_path, en_path):
    """Compare one RU/EN page. Return list of mismatch descriptions."""
    problems = []
    ru = open(ru_path, encoding="utf-8").read()
    en = open(en_path, encoding="utf-8").read()

    ru_f, ru_i = extract_code(ru)
    en_f, en_i = extract_code(en)

    if ru_f != en_f:
        # locate first differing block for a helpful message
        for idx, (a, b) in enumerate(zip(ru_f, en_f)):
            if a != b:
                problems.append(f"fenced block #{idx} differs")
                break
        else:
            problems.append(f"fenced block count differs (RU={len(ru_f)}, EN={len(en_f)})")

    # Inline code spans are compared as a multiset (order-independent). During
    # translation, prose reflow can reorder or add a span; what must never
    # change is the *set* of code spans present. Fenced blocks above are still
    # compared strictly in order.
    from collections import Counter
    ru_counts, en_counts = Counter(ru_i), Counter(en_i)
    if ru_counts != en_counts:
        missing = ru_counts - en_counts
        extra = en_counts - ru_counts
        if missing:
            problems.append(f"inline code missing in EN: {dict(missing)}")
        if extra:
            problems.append(f"inline code added/changed in EN: {dict(extra)}")

    return problems


def main():
    args = sys.argv[1:]
    ru_root = os.path.join(REPO, ".ru-docs")
    en_root = os.path.join(REPO, "docs")

    if len(args) == 2:
        pairs = [(args[0], args[1])]
    else:
        if not os.path.isdir(ru_root):
            print(f"ERROR: Russian source tree not found at {ru_root}.", file=sys.stderr)
            print("Populate it (copy the pre-translation docs/) or pass explicit RU EN paths.", file=sys.stderr)
            sys.exit(2)
        pairs = []
        for dirpath, _, files in os.walk(en_root):
            for fn in files:
                if not fn.endswith(".md"):
                    continue
                en_path = os.path.join(dirpath, fn)
                rel = os.path.relpath(en_path, en_root)
                ru_path = os.path.join(ru_root, rel)
                if os.path.exists(ru_path):
                    pairs.append((ru_path, en_path))

    if not pairs:
        print("No RU/EN page pairs found to compare.")
        sys.exit(0)

    failures = 0
    for ru_path, en_path in pairs:
        probs = compare_pair(ru_path, en_path)
        if probs:
            failures += 1
            rel = os.path.relpath(en_path, REPO)
            print(f"MISMATCH {rel}:")
            for p in probs:
                print(f"    {p}")

    print(f"\nchecked {len(pairs)} page pairs; {failures} with code mismatches")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
