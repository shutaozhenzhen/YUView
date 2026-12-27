#!/usr/bin/env python3
"""Wrap user visible string literals in tr(...) so that lupdate/lrelease can extract them.

The script works on whole files (multi-line calls are handled) and is intentionally conservative:
it only touches string literals that are passed to functions which are known to put their
argument into the GUI (menu entries, message boxes, labels, ...). Everything else (settings keys,
JSON, file format identifiers, ...) is left alone.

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
WS = r'\s*'

# Functions whose string arguments are shown in the GUI. All literal arguments are wrapped.
UI_FUNCS = (
    'setText', 'setWindowTitle', 'setToolTip', 'setStatusTip', 'setWhatsThis', 'setTabText',
    'setPlaceholderText', 'setLabelText', 'setInformativeText', 'setQuestion', 'setFilter',
    'setPrefix', 'setSuffix', 'setFormat', 'setDialogTitle', 'setNameFilter',
    'addItem', 'insertItem', 'addItems', 'insertItems', 'addAction', 'insertAction', 'addMenu',
    'setHeaderLabel', 'setTitle', 'setCaption', 'setButtonText', 'setItemText', 'setHeaderData',
    'setWindowFilePath',
)

# Static Qt helpers: the first string argument is a dialog title/label.
STATIC_FUNCS = (
    'QMessageBox::information', 'QMessageBox::warning', 'QMessageBox::critical',
    'QMessageBox::question', 'QMessageBox::about', 'QMessageBox::aboutQt',
    'QInputDialog::getText', 'QInputDialog::getMultiLineText', 'QInputDialog::getItem',
    'QInputDialog::getInt', 'QInputDialog::getDouble',
    'QFileDialog::getOpenFileName', 'QFileDialog::getSaveFileName',
    'QFileDialog::getExistingDirectory', 'QFileDialog::getOpenFileNames',
)

MSGBOX = r'QMessageBox::(?:information|warning|critical|question|about)'

HELPER_FUNCS = ('addActionToMenu', 'addLambdaActionToMenu')

PATTERNS = [
    # helper wrappers in Mainwindow: addActionToMenu(menu, "text", ...)
    (re.compile(r'(\b(?:' + '|'.join(HELPER_FUNCS) + r')\s*\(\s*[^,()]+,\s*)' + WRAP + STR), 2),
    # QMessageBox::warning(parent, "title", "text", ...) - wrap the text (3rd) argument first
    (re.compile(r'(' + MSGBOX + r'\s*\(\s*[^,]+,\s*(?:tr\()?' + STR + r'\)?\s*,\s*)' + WRAP + STR), 3),
    # ... then the title (2nd) argument
    (re.compile(r'(' + MSGBOX + r'\s*\(\s*[^,]+,\s*)' + WRAP + STR), 2),
    (re.compile(r'(\b(?:' + '|'.join(UI_FUNCS) + r')\s*\(\s*)' + WRAP + STR), 2),
    # multi argument variants, e.g. QTreeWidgetItem::setText(column, "text")
    (re.compile(r'((?:\b(?:' + '|'.join(UI_FUNCS) + r'|->)\s*\(\s*)[^,()]+,\s*)' + WRAP + STR), 2),
    (re.compile(r'(\b(?:' + '|'.join(STATIC_FUNCS) + r')\s*\(\s*(?:this\s*,\s*)?)' + WRAP + STR), 2),
    (re.compile(r'(new\s+(?:QAction|QLabel|QPushButton|QCheckBox|QRadioButton|QGroupBox|'
                r'QMenu|QTabWidget|QDialogButtonBox)\s*\(\s*)' + WRAP + STR), 2),
]

SKIP_LITERALS = {'', '()', '*', '*.yuv', '*.txt', 'YUView'}


def is_technical_literal(literal):
    """Numbers and pure placeholder strings (e.g. "%1", "%1%2%3") must not be translated."""
    inner = literal[1:-1]
    if inner == '':
        return True
    return re.fullmatch(r'[%\d\s:.*]+', inner) is not None


def process_text(text, path, dry_run):
    changed = 0

    def wrap_match(match, grp):
        nonlocal changed
        prefix = match.group(1)
        literal = match.group(grp)
        if literal in SKIP_LITERALS or is_technical_literal(literal):
            return match.group(0)
        if prefix.rstrip().endswith(('tr(', 'translate(')):
            return match.group(0)
        changed += 1
        if dry_run:
            line = text[:match.start()].count('\n') + 1
            print(f"{path}:{line}: {literal}")
        start, end = match.span(grp)
        whole_start, whole_end = match.span(0)
        rel_start, rel_end = start - whole_start, end - whole_start
        return match.group(0)[:rel_start] + 'tr(' + literal + ')' + match.group(0)[rel_end:]

    for pat, grp in PATTERNS:
        text = pat.sub(lambda m: wrap_match(m, grp), text)
    return text, changed


def process_file(path, dry_run):
    with open(path, encoding='utf-8') as f:
        text = f.read()
    new_text, changed = process_text(text, path, dry_run)
    if changed and not dry_run:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(new_text)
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
