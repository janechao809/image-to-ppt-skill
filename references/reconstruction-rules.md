# Reconstruction Rules

Load this reference when an image-to-PPT job has dense visuals, small icons, tables, screenshots, or high risk of missing elements.

## Folder Layout

Recommended run layout:

```text
run/
  source/
    slide_001.png
  layout_plan.json
  assets/
    slide_001_central_illustration.png
    slide_001_icon_search.png
  svg_assets/
    slide_001_frame_top.svg
    slide_001_icon_search.svg
  preview/
    slide_001.png
  final/
    output.pptx
    validation.json
    qa_report.md
```

## Layout Plan Fields

Use a structured JSON plan with these minimum fields:

```json
{
  "source": {"path": "source/slide_001.png", "width_px": 1680, "height_px": 945},
  "slide": {"index": 1, "width_in": 13.333, "height_in": 7.5},
  "objects": [
    {
      "id": "title",
      "type": "text",
      "editable": true,
      "bbox_px": [240, 48, 780, 70],
      "text": "Example title",
      "z": 20
    }
  ]
}
```

Each object should state:

- `bbox_px`: `[x, y, width, height]` in source pixels.
- `z`: intended layer order.
- `type`: `text`, `shape`, `table`, `chart`, `icon`, `image`, `svg`, `background`, or `group`.
- `editability`: `native`, `svg`, `png-fallback`, `asset`, or `uncertain`.
- `asset_path` when the visible layer is an external asset.
- `notes` when text or visual content is uncertain.

## Coordinate Conversion

Convert source pixel bounds to PowerPoint inches:

```text
x = x_px / source_width_px * slide_width_in
y = y_px / source_height_px * slide_height_in
w = w_px / source_width_px * slide_width_in
h = h_px / source_height_px * slide_height_in
```

Never hard-code 16:9 coordinates without checking the source image size.

## Text Reconstruction

- Use visible PowerPoint text boxes for all readable text.
- Keep wording, punctuation, Chinese characters, page labels, dates, and numbers exact.
- Use multiple stacked text boxes only when needed for glow, outline, or colored fragments.
- Use `fit: "shrink"` or smaller font sizes to avoid overflow.
- Avoid horizontal font stretching. Adjust font size, line breaks, or box width instead.

## Icon Reconstruction

- Simple icons may be drawn as native shapes or SVG paths.
- Complex icons should be cropped as independent PNG assets or recreated as independent SVGs.
- Icons inside a large panel must not disappear into a merged panel screenshot unless they are impossible to separate. Document any exception.
- Keep icon hitboxes close to the original bounding box so later editing is predictable.

## Image and SVG Handling

PowerPoint often handles plain SVG well, but complex SVG filters, masks, and embedded raster data are fragile.

Preferred pattern for complex visual regions:

1. Save the visible complex region as a PNG in `assets/`.
2. Save any vector/SVG reconstruction or wrapper in `svg_assets/`.
3. Insert the PNG as the visible object in the PPTX.
4. Add editable text/shapes around or above it when readable.
5. Record the fallback in `layout_plan.json` and `qa_report.md`.

## Tables and Charts

- Use native tables when rows, columns, and cell text are readable.
- Use native chart-like shapes for simple bar charts or pie legends when labels are readable.
- Keep dense chart screenshots as independent image assets, then overlay editable major titles/labels if useful.

## QA Repair Rules

Repair in this order:

1. Missing visual object.
2. Wrong or missing text.
3. Severe position/scale drift.
4. Wrong z-order or cropped asset.
5. Color/glow approximation.

Prefer local repair of one asset or object. Rebuild the entire slide only when the layout plan is structurally wrong.
