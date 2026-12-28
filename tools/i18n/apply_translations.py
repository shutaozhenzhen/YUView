#!/usr/bin/env python3
"""Merge a JSON translation dictionary into a Qt .ts file.

Usage:
    python tools/i18n/apply_translations.py translations/yuview_zh_CN.ts tools/i18n/zh_CN.json

The dictionary maps the English source string to its translation. Messages that are not in the
dictionary keep their previous translation (or stay unfinished so Qt falls back to the source
string). This keeps the translation process incremental: lupdate updates the .ts from the source
code, this script fills in what we know, lrelease compiles the result.
"""
import sys
import json
import xml.etree.ElementTree as ET

HEADER = ('<?xml version="1.0" encoding="utf-8"?>\n'
          '<!DOCTYPE TS>\n')


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    ts_path, json_path = sys.argv[1], sys.argv[2]

    with open(json_path, encoding='utf-8') as f:
        dictionary = json.load(f)

    # Normalize escaped newlines so that dictionary keys and .ts sources always match
    def normalize(text):
        return (text or '').replace('\\n', '\n')

    normalizedDictionary = {normalize(key): value for key, value in dictionary.items()}
    missing = set(normalizedDictionary)

    tree = ET.parse(ts_path)
    root = tree.getroot()

    translated = 0
    total = 0
    for context in root.findall('context'):
        for message in context.findall('message'):
            source = message.find('source')
            translation = message.find('translation')
            if source is None or translation is None:
                continue
            total += 1
            key = source.text or ''
            # lupdate escapes newlines in the .ts as "\n" while JSON dictionaries usually store
            # real newlines, so compare both sides with normalized newlines.
            value = normalizedDictionary.get(normalize(key))
            if value is not None:
                translation.text = value
                if 'type' in translation.attrib:
                    del translation.attrib['type']
                translated += 1
                missing.discard(normalize(key))

    ET.indent(tree, space='    ')
    body = ET.tostring(root, encoding='unicode')
    with open(ts_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(HEADER + body + '\n')

    print(f"translated {translated}/{total} messages")
    if missing:
        print(f"warning: {len(missing)} dictionary entries did not match any message "
              f"(stale or misspelled):")
        for key in sorted(missing)[:20]:
            print("   ", repr(key))
    return 0


if __name__ == '__main__':
    sys.exit(main())
