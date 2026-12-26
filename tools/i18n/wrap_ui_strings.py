#!/usr/bin/env python3
"""Wrap user visible string literals in tr(...) so that lupdate/lrelease can extract them.

The script is intentionally conservative: it only touches string literals that are passed to
functions which are known to put their argument into the GUI (menu entries, message boxes,
labels, ...). Everything else (settings keys, JSON, file format identifiers, ...) is left alone.

Usage:
    python tools/i18n/wrap_ui_strings.py            # apply changes
    python tools/i18n/wrap_ui_strings.py --dry-run  # only print what would be changed
"""
import argparse
import os
import re
import sys

STR = r'("(?:[^"\\]|\\.)*")'
WRAP = r'(?:QStringLiteral\(\s*|QString\(\s*)?'

# (pattern, index of the literal group)
SETTERS = (
    'setText', 'setWindowTitle', 'setToolTip', 'setTabText', 'setPlaceholderText', 'setStatusTip',
    'setLabelText', 'setInformativeText', 'setQuestion', 'setWindowFilePath', 'setFilter',
    'setPrefix', 'setSuffix', 'setFormat', 'setDialogTitle', 'setNameFilter', 'addItem',
)

PATTERNS = [
    (re.compile(r'(\b(?:' + '|'.join(SETTERS) + r')\s*\(\s*)' + WRAP + STR), 2),
    (re.compile(r'(QMessageBox::(?:information|warning|critical|question)\s*\(\s*[^,]+,\s*)' + WRAP + STR), 2),
    (re.compile(r'(addActionToMenu\s*\(\s*[^,]+,\s*)' + WRAP + STR), 2),
    (re.compile(r'(new QAction\s*\(\s*)' + WRAP + STR), 2),
    (re.compile(r'(new QLabel\s*\(\s*)' + WRAP + STR), 2),
]

SKIP_LITERALS = {'', '()', '*', '*.yuv', '*.txt', 'YUView'}


def is_technical_literal(literal):
    """Numbers and pure placeholder strings (e.g. "%1", "%1%2%3") must not be translated."""
    inner = literal[1:-1]
    if inner == '':
        return True
    return re.fullmatch(r'[%\d\s:.*]+', inner) is not None


def wrapping_needed(prefix, literal):
    """Already wrapped in tr()/translate()?"""
    p = prefix.rstrip()
    return p.endswith('tr(') or p.endswith('translate(') or p.endswith('tr(')


def process_file(path, dry_run):
    with open(path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    changed = 0
    out = []
    for lineno, line in enumerate(lines, 1):
        newline = line
        for pat, grp in PATTERNS:
            pos = 0
            while True:
                m = pat.search(newline, pos)
                if not m:
                    break
                prefix = m.group(1)
                literal = m.group(grp)
                if (literal in SKIP_LITERALS or is_technical_literal(literal) or
                        wrapping_needed(prefix, literal)):
                    pos = m.end()
                    continue
                start, end = m.span(grp)
                newline = newline[:start] + 'tr(' + literal + ')' + newline[end:]
                pos = start + len(literal) + 4
                changed += 1
                if dry_run:
                    print(f"{path}:{lineno}: {literal}")
        out.append(newline)
    if changed and not dry_run:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(out))
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    total = 0
    for sub in ('YUViewLib/src', 'YUViewApp/src'):
        base = os.path.join(root, sub)
        for dp, _, fns in os.walk(base):
            for fn in sorted(fns):
                if not fn.endswith(('.cpp', '.h')):
                    continue
                total += process_file(os.path.join(dp, fn), args.dry_run)
    print(f"{'would wrap' if args.dry_run else 'wrapped'} {total} string literals")
    return 0


if __name__ == '__main__':
    sys.exit(main())
