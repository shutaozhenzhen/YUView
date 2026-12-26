# YUView translations (i18n)

YUView uses the standard Qt translation mechanism (`QTranslator` + `.ts`/`.qm` files).

## How it works at runtime

`YUViewLib/src/common/TranslationHelper.cpp` loads `yuview_<language>.qm` at startup, searching

1. `<application dir>/translations/`
2. `<application dir>/`
3. the Qt resource `:/translations` (embedded via `translations/translations.qrc`)

The language is selected in this order:

1. environment variable `YUVIEW_LANG` (e.g. `YUVIEW_LANG=zh_CN`, or `en` to force English)
2. the setting **Settings → UI → Language** (`General/language` in `QSettings`)
3. the system locale

Qt's own strings (`qtbase_<language>.qm`) are loaded as well, so standard dialogs are translated
too. A newly added language needs no code change: just add `translations/yuview_<language>.ts`.

## Adding / updating translations

Requirements: `lupdate`/`lrelease` (package `qt6-l10n-tools` on Debian/Ubuntu, `qt` via Homebrew,
or the Qt installation) and Python 3.

```bash
# 1. C++ code strings are only extractable if they are wrapped in tr(). The helper script wraps
#    the usual GUI setters (setText/addItem/QMessageBox/...) automatically. Run it after adding
#    new UI strings to the C++ code:
python tools/i18n/wrap_ui_strings.py            # --dry-run to only look

# 2. Extract the strings, merge the dictionaries, compile the .qm files
bash tools/i18n/update-translations.sh
```

`update-translations.sh` runs

| step | what it does |
|---|---|
| `lupdate` | reads `YUViewLib/src`, `YUViewApp/src` and `YUViewLib/ui/*.ui` into `translations/yuview_<lang>.ts` |
| `tools/i18n/apply_translations.py` | fills in the translations from `tools/i18n/<lang>.json` |
| `lrelease` | compiles the `.ts` into `translations/yuview_<lang>.qm` (used by the build) |

On GitHub Actions the same script runs in the manually triggered workflow
`.github/workflows/i18n.yml` which uploads the generated `translations/` directory as an artifact.

## Adding a new language

1. copy `tools/i18n/zh_CN.json` to `tools/i18n/<lang>.json` and translate the values
   (the keys are the English source strings, see `tools/i18n/strings_en.json` for the full list)
2. run `bash tools/i18n/update-translations.sh`
3. commit `translations/yuview_<lang>.ts` and `translations/yuview_<lang>.qm`

Strings that are not in the dictionary stay untranslated: Qt falls back to the English source.

## Notes

* C++ strings which are not covered by `wrap_ui_strings.py` (or that are not literal arguments of
  the known GUI setters) need a manual `tr("...")` around them.
* `tools/i18n/strings_en.json` is a full list of the currently extracted English source strings
  (generated from the `.ui` files and `tr()` calls) — handy as a translation checklist.
