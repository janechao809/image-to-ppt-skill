---
name: image-to-ppt
description: Use when converting slide screenshots, PNG/JPG images, image-only PPT/PDF pages, or AI-generated slide images into editable PPTX files with split assets, native text, icons, tables, charts, and layout-faithful reconstruction.
metadata:
  namespace: Yingying/image-to-ppt
  source: distilled-local-workflow
---

# Yingying Image to PPT

Namespace requested by the user: `Yingying/image-to-ppt`.

Use this skill to rebuild one or more raster slide images into a real `.pptx` where the important parts are editable PowerPoint objects. The goal is not a decorative approximation. The goal is a faithful reconstruction with separate assets, editable text, editable simple shapes, editable tables when possible, and clear QA notes for anything that must remain image-based.

## Core Principle

Decompose first, rebuild second, verify last.

Do not place the original full-slide screenshot into PowerPoint and call it editable. A full-slide reference image may be used temporarily for QA or as a hidden/off-canvas reference, but the visible final slide should be assembled from split elements.

## Default Workflow

1. Prepare the input images.
   - Preserve the user-provided order.
   - Record each source image path, pixel size, aspect ratio, and target slide number.
   - Default to 16:9 widescreen unless the source ratio proves otherwise.

2. Build a semantic layout plan.
   - Inventory all visible text, titles, captions, labels, bullets, numbers, and table cells.
   - Inventory all visual objects: background, frames, panels, icons, logos, photos, illustrations, screenshots, charts, arrows, dividers, and decorative effects.
   - Classify each object as `native`, `asset`, `svg`, `png-fallback`, or `uncertain`.
   - Keep coordinates in source pixels and convert proportionally to slide inches:
     `x_in = x_px / source_width_px * slide_width_in`.

3. Split assets before PPTX assembly.
   - Export simple geometry, neon frames, line art, simple icons, badges, arrows, and decorative vector pieces as independent SVG files when practical.
   - Export complex photos, AI illustrations, dense screenshots, mind maps, charts with microtext, texture-heavy backgrounds, and heavily filtered objects as independent PNG assets.
   - Keep small icons separate. Do not leave icons merged into a large panel screenshot unless the icon is unreadable or inseparable; if inseparable, document it in QA.
   - For complex visible raster regions, use a PNG visible fallback in the PPTX and optionally keep an SVG wrapper in the asset folder. PowerPoint may drop or misrender SVGs that embed raster data.

4. Rebuild the PPTX.
   - Prefer PptxGenJS or python-pptx according to the local environment and existing project patterns.
   - Use native editable text boxes for readable text. For Chinese slides, prefer Microsoft YaHei, Microsoft YaHei UI, SimHei, DengXian, or another installed Chinese-compatible font.
   - Use native PowerPoint shapes for simple panels, rectangles, lines, circles, arrows, dividers, and table borders.
   - Use native tables for table-like areas when the cells are readable and layout is regular.
   - Use separate image/SVG assets for complex visuals, photos, generated illustrations, screenshots, detailed icon art, and dense charts.
   - Preserve z-order: background, large panels, imagery, frames, icons, text, highlights, foreground glows.

5. Verify and repair.
   - Inspect the `.pptx` package to confirm slide count, media objects, native text runs, and tables.
   - Render previews with PowerPoint, LibreOffice, or another available renderer when possible.
   - Compare the preview against the source image for missing central images, missing icons, text drift, wrong colors, bad layering, and cropped content.
   - Repair the smallest failing region instead of rebuilding the whole slide unless the layout plan is wrong.

## Object Decisions

Use native PowerPoint objects for:

- Readable titles, subtitles, labels, bullets, captions, numbers, and table text.
- Simple rectangles, rounded rectangles, panel borders, divider lines, circles, arrows, connector lines, and basic chart bars.
- Tables with readable cells and regular grid structure.

Use independent SVG assets for:

- Simple icon line art, badges, frame decorations, geometric ornaments, schematic arrows, and vector-like decorative pieces.
- SVG assets that PowerPoint can render directly without losing gradients, masks, or embedded images.

Use independent PNG assets for:

- Photos, AI-generated central illustrations, screenshots, dense charts, mind maps, diagrams with many tiny labels, texture-heavy backgrounds, and highly filtered glow effects.
- Any SVG that depends on embedded raster data or complex filters. Keep the PNG as the visible layer and save the SVG in `svg_assets/` as the editable/reference intermediate.

## Required Outputs

For each conversion run, produce these artifacts when possible:

- `final/<name>.pptx`: final editable PowerPoint.
- `layout_plan.json`: source dimensions, slide size, object inventory, coordinates, and editability decisions.
- `assets/`: cropped PNG assets, source-derived objects, and complex regions.
- `svg_assets/`: independently split SVG assets and SVG wrappers.
- `validation.json`: PPTX inspection results.
- `qa_report.md`: visual/editability notes and known limitations.
- Optional `preview/`: rendered slide previews.

## QA Checklist

Before final delivery, verify:

- Slide count matches the source image count.
- Each slide contains native editable text for all readable major text.
- Major central images are present and not replaced by blank SVG placeholders.
- Small icons are either native/SVG/PNG objects of their own or explicitly documented as inseparable.
- Tables are native tables when the source table is readable and regular.
- No visible full-slide screenshot is used as the only meaningful layer.
- Text is not hidden, transparent, off-canvas, or metadata-only.
- The PPTX opens and has nonzero size.
- `validation.json` reports media files and native text runs.

Use `scripts/inspect_pptx.py` for package-level validation:

```bash
python scripts/inspect_pptx.py final/output.pptx --out final/validation.json
```

## Common Failures to Avoid

- Missing central illustration because an SVG with embedded raster content did not render in PowerPoint. Use visible PNG fallback plus stored SVG reference.
- Merging icons, labels, and panels into one large screenshot. Split icons and labels into independent objects whenever they are visible enough.
- Reflowing or redesigning the slide. Match the source layout; do not invent a cleaner composition unless the user asks.
- Treating OCR text as done without visual inspection. Recheck Chinese characters, punctuation, page numbers, dates, and subject-specific terms.
- Hiding editable text on top of a screenshot only to satisfy XML checks. Editable text must be visible and aligned.

## When Fidelity and Editability Conflict

Prioritize faithful visible output for complex visuals and editable output for text and simple structure. If a region has unreadable microtext, keep that region as an independent image asset, add editable major labels around it if possible, and state the limitation in `qa_report.md`.

When available, combine this skill with `$ppt-master`, `$pptx`, or a local PowerPoint automation tool for final assembly and rendering.
