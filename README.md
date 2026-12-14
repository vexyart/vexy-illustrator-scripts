<!-- this_file: README.md -->

# Vexy Illustrator Scripts

A library of Adobe Illustrator scripts that do the boring parts of a design job for you: renaming a hundred artboards, checking colour contrast, fitting boards to art, stepping and repeating on a grid. 209 of them run today. Every one is written in ExtendScript (ES3) and shares one small framework so they behave the same way, fail the same way, and remember your last settings.

<p align="center">
  <img src="docs/assets/icon.png" alt="Vexy Illustrator Scripts" width="220">
</p>

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![ExtendScript](https://img.shields.io/badge/ExtendScript-ES3-green.svg)](https://extendscript.docsforadobe.dev/)
[![Validate Scripts](https://github.com/vexyart/vexy-illustrator-scripts/actions/workflows/validate.yml/badge.svg)](https://github.com/vexyart/vexy-illustrator-scripts/actions/workflows/validate.yml)

## Install

```bash
git clone https://github.com/vexyart/vexy-illustrator-scripts.git
```

Copy the scripts you want into Illustrator's Scripts folder, or point Illustrator at them directly.

- **macOS:** `/Applications/Adobe Illustrator <version>/Presets.localized/en_US/Scripts/`
- **Windows:** `C:\Program Files\Adobe\Adobe Illustrator <version>\Presets\en_US\Scripts\`

Then run any script from **File -> Scripts**, or **File -> Scripts -> Other Script...** to browse to a `.jsx` file you did not copy in. Full walkthrough in [INSTALLATION.md](INSTALLATION.md).

## Run a script

1. Open a document.
1. Select objects, if the script works on a selection.
1. **File -> Scripts -> [name]**.
1. Set options in the dialog and click OK.

Actions are undoable with Cmd/Ctrl+Z, so experiment freely.

## Start here

Seven scripts earn their keep on almost any project:

| Script                       | What it does                                                                                       |
| ---------------------------- | -------------------------------------------------------------------------------------------------- |
| **Batch Renamer**            | Rename artboards, layers, and objects with placeholders, regex, and case conversion. Live preview. |
| **Export as PDF**            | Batch-export artboards to individual PDFs with reusable presets.                                   |
| **Fit Artboards to Artwork** | Resize every artboard to hug its content, with a margin you choose.                                |
| **Color Blind Simulator**    | Preview a design through eight kinds of colour-vision deficiency.                                  |
| **Contrast Checker**         | Test colour pairs against WCAG AA/AAA and fix the ones that fail.                                  |
| **Step and Repeat**          | Duplicate objects across a grid or a circle with exact spacing.                                    |
| **Go to Line in Text**       | Jump to a line number inside a large text frame.                                                   |

## The rest

209 scripts across 18 categories. Each category folder has its own README.

| Category  | Scripts | Category    | Scripts |
| --------- | ------: | ----------- | ------: |
| Utilities |      59 | Layers      |       8 |
| Transform |      22 | Documents   |       7 |
| Colors    |      18 | Favorites   |       7 |
| Text      |      15 | Selection   |       7 |
| Guides    |      14 | Measurement |       6 |
| Paths     |      13 | Effects     |       3 |
| Varia     |      13 | Export      |       2 |
| Artboards |      12 | Preferences |       1 |
| —         |       — | Replace     |       1 |
| —         |       — | Strokes     |       1 |

Browse them under [`src/`](src/), or read the full index in [DOCS.md](DOCS.md).

## The AIS framework

Every script loads one shared library, `src/.lib/core.jsx`, plus an optional UI helper, `src/.lib/ui.jsx`. That is why a Transform script and a Colors script convert units, save settings, and report errors in the same way.

```javascript
// Unit conversion — 72pt is 25.4mm
var mm = AIS.Units.convert(72, 'pt', 'mm');

// JSON that works in ES3
var json = AIS.JSON.stringify({ name: 'test', value: 42 });

// One error dialog, everywhere
AIS.Error.show('Operation failed', error);

// Guard clauses that read like English
if (AIS.Document.hasDocument()) {
  var doc = AIS.Document.getActive();
}
```

`core.jsx` covers units, JSON, strings, numbers, arrays, validation, document helpers, and platform detection. `ui.jsx` adds a `DialogBuilder` for consistent dialogs. Full surface in [docs/API_REFERENCE.md](docs/API_REFERENCE.md).

## Why ES3, and how it stays that way

ExtendScript is Adobe's JavaScript engine. It predates `const`, `let`, arrow functions, classes, and template literals — use any of them and the script silently refuses to run inside Illustrator. That constraint is not a style choice; it is the language.

Because ExtendScript only runs inside Illustrator, there is no way to unit-test these scripts in CI. So CI does the next best thing: [`tools/validate_scripts.py`](tools/validate_scripts.py) parses every source file with a small comment- and string-aware lexer, rejects any ES5/ES6+ token that slips into real code, checks that each script carries its `@version` and `@description` header, and prints a category inventory. Run it yourself before you open a pull request:

```bash
python3 tools/validate_scripts.py
```

It is the same check the [Validate Scripts](.github/workflows/validate.yml) workflow runs on every push.

## Contributing

Read [CLAUDE.md](CLAUDE.md) for the developer guide. The house rules are short:

- ES3 only — no `const`, `let`, arrow functions, classes, or template literals.
- Load `core.jsx` for shared work instead of reinventing it.
- English-only UI text.
- Wrap the entry point in error handling; persist settings where it helps.
- Follow `src/.templates/ScriptTemplate.jsx`.

`python3 tools/validate_scripts.py` must pass before you commit.

## License

Apache License 2.0 — see [LICENSE](LICENSE). Copyright Fontlab Ltd.

## Acknowledgments

These scripts stand on work by Christian Condamine, Sergey Osokin, the LAScripts framework, and many community authors. Each has been translated to English, refactored onto the AIS framework, and given modern error handling and settings persistence.

______________________________________________________________________

- **Website:** <https://www.vexy.art/>
- **Issues:** <https://github.com/vexyart/vexy-illustrator-scripts/issues>
- **Discussions:** <https://github.com/vexyart/vexy-illustrator-scripts/discussions>
