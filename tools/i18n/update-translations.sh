#!/usr/bin/env bash
# Update the Qt translation files from the source code.
#
#   1. tools/i18n/wrap_ui_strings.py  (only needed when new UI strings were added to the C++ code,
#                                      it wraps them in tr() so that lupdate can see them)
#   2. lupdate                        extracts all tr()/.ui strings into translations/*.ts
#   3. apply_translations.py          merges the dictionaries from tools/i18n/<lang>.json
#   4. lrelease                       compiles translations/*.ts into translations/*.qm
#
# Requirements: lupdate/lrelease (qt6-l10n-tools on Debian/Ubuntu, qt/tools in Homebrew, or the
# Qt installation) and Python 3. On GitHub these are installed by .github/workflows/i18n.yml.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

findTool() {
  local name="$1"
  # Explicit Qt installation paths first: on Debian/Ubuntu /usr/bin/lupdate is a qtchooser wrapper
  # which fails unless a default Qt version is configured.
  for candidate in "$name" "${name}6" "/usr/lib/qt6/bin/$name" "/usr/lib/qt6/bin/${name}6" \
                   "/usr/lib/qt5/bin/$name" "/usr/local/opt/qt/bin/$name" "/opt/homebrew/opt/qt/bin/$name"; do
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -version >/dev/null 2>&1; then
      command -v "$candidate"
      return 0
    fi
  done
  for candidate in "$name" "${name}6" "/usr/lib/qt6/bin/$name" "/usr/lib/qt6/bin/${name}6" \
                   "/usr/lib/qt5/bin/$name" "/usr/local/opt/qt/bin/$name" "/opt/homebrew/opt/qt/bin/$name"; do
    if [ -x "$candidate" ] && "$candidate" -version >/dev/null 2>&1; then
      echo "$candidate"
      return 0
    fi
  done
  return 1
}

LUPDATE="$(findTool lupdate || true)"
LRELEASE="$(findTool lrelease || true)"
if [ -z "$LUPDATE" ] || [ -z "$LRELEASE" ]; then
  echo "error: lupdate/lrelease not found (install qt6-l10n-tools or the Qt tools)" >&2
  exit 1
fi

mkdir -p translations

# All translatable sources: the C++/header files with tr() calls and the Qt Designer .ui files
SOURCES=$(find YUViewLib/src YUViewApp/src YUViewLib/ui -name '*.cpp' -o -name '*.h' -o -name '*.ui' | sort)

for dict in tools/i18n/*.json; do
  lang="$(basename "$dict" .json)"
  ts="translations/yuview_${lang}.ts"
  qm="translations/yuview_${lang}.qm"

  echo "=== $lang ==="
  # shellcheck disable=SC2086
  "$LUPDATE" -locations relative -no-obsolete $SOURCES -ts "$ts"
  python3 tools/i18n/apply_translations.py "$ts" "$dict"
  "$LRELEASE" "$ts" -qm "$qm"
  ls -l "$ts" "$qm"
done
