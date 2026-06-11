# Image to Editable PPT

`image-to-ppt` is a Codex/agent skill for rebuilding slide screenshots, raster images, and image-only PPT/PDF pages as editable PowerPoint presentations.

The workflow focuses on faithful reconstruction: readable text becomes native PowerPoint text, simple geometry becomes editable shapes, regular tables become native tables, and complex visuals are split into independent PNG or SVG assets.

## Highlights

- Preserves the source slide layout and aspect ratio.
- Separates text, icons, tables, diagrams, and complex imagery.
- Uses PNG fallbacks for SVG content that PowerPoint may render incorrectly.
- Includes package-level PPTX validation with no third-party Python dependency.
- Produces structured layout plans and QA notes for editability limitations.

## Repository Layout

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- references/
|   `-- reconstruction-rules.md
`-- scripts/
    `-- inspect_pptx.py
```

## Installation

Install from GitHub with a compatible skills installer:

```powershell
npx skills add janechao809/image-to-ppt-skill
```

Or copy this repository into your agent skills directory and invoke it as `$image-to-ppt`.

## Validation Script

Inspect a generated presentation for slide count, media, text runs, tables, pictures, and shapes:

```powershell
python scripts/inspect_pptx.py final/output.pptx --out final/validation.json
```

The script uses only Python's standard library.

## Recommended Output Structure

```text
run/
|-- source/
|-- layout_plan.json
|-- assets/
|-- svg_assets/
|-- preview/
`-- final/
    |-- output.pptx
    |-- validation.json
    `-- qa_report.md
```

## License

MIT
