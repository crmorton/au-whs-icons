# Power BI & Databricks Integration Playbook

This guide explains how to ingest **`au-whs-icons`** into enterprise Lakehouse platforms (such as **Databricks Unity Catalog**) and **Power BI Semantic Models**, including multi-theme support, Matrix drill-down DAX, and TMDL metadata.

---

## 1. Power BI SVG Encoding (`data:image/svg+xml;utf8,...`)

Power BI Desktop and Power BI Service reject `data:image/svg+xml;base64,...` in native visuals (rendering blank). `build_toocs_icons.py` therefore defaults to **`--format svg-utf8`**, which:
1. Strips `<title>`, `role`, `aria-label`, and unused `id="card-bg"` attributes while **strictly preserving** `<clipPath>` and `<linearGradient>` `id`s (required by Bodily Location highlights and `705` gradient).
2. Minifies to a single line and switches `"` → `'` for clean CSV and Power Query strings.
3. URL-encodes `%` → `%25` *(first!)*, `#` → `%23`, and `&` → `%26`.
4. Validates every string against Power BI's `32,766`-character column limit (all 238 icons sit between ~`570` and `3,900` characters—~25% smaller than Base64).

> **PDF / PowerPoint Export Fallback:** If a specific downstream export requires raster images, run with `--format png-base64` (via Docker) to emit `128×128` `data:image/png;base64,...` URIs under the exact same `IconDataUri` column name.

---

## 2. Ingestion Architecture Options

### Option A — Databricks Unity Catalog Medallion Pipeline *(Recommended Enterprise Pattern)*

Keep canonical SVGs as the single source of truth while letting SQL-first engineering teams own Silver and Gold:

1. **Bronze (Data Platform Operations):** Mirror a tagged GitHub Release's `*-canonical-source.zip` (`svgs/` + `manifest.json`) and your agency's 1–3 theme JSON files into a **Unity Catalog Volume** (e.g. `/Volumes/bronze_ref/whs_icons/landing/`) and land verbatim into Bronze Delta tables (`bronze_ref.whs_icon_svg_raw`, `bronze_ref.whs_icon_manifest_raw`, `bronze_ref.whs_icon_theme_raw`).
2. **Silver (Data Architecture & Engineering):** Register one lightweight, stdlib-only **Unity Catalog Python Scalar Function** and execute all mirror/split expansions and `CROSS JOIN` theming in pure **Databricks SQL**:

```sql
CREATE OR REPLACE FUNCTION silver_ref.fn_render_pbi_svg_uri(
    raw_svg STRING,
    token_map_json STRING,
    is_transparent BOOLEAN
)
RETURNS STRING
LANGUAGE PYTHON
DETERMINISTIC
AS $$
import json, re
out = raw_svg or ""
if is_transparent:
    out = re.sub(r'<rect[^>]*id="card-bg"[^>]*/?>\s*', "", out)
if token_map_json:
    tokens = {k.upper(): v.upper() for k, v in json.loads(token_map_json).items()}
    if tokens:
        pat = re.compile("|".join(re.escape(k) for k in tokens), flags=re.IGNORECASE)
        out = pat.sub(lambda m: tokens[m.group(0).upper()], out)
out = re.sub(r"<!--.*?-->", "", out, flags=re.DOTALL)
out = re.sub(r"<title>.*?</title>", "", out, flags=re.DOTALL)
out = re.sub(r'\s+(?:role|aria-label)="[^"]*"', "", out)
out = out.replace(' id="card-bg"', "")
out = re.sub(r">\s+<", "><", out.strip())
out = re.sub(r"\s+", " ", out).replace('"', "'")
out = out.replace("%", "%25").replace("#", "%23").replace("&", "%26")
return f"data:image/svg+xml;utf8,{out}"
$$;
```

3. **Gold Core (`long` format):** Store `1 row per icon × theme` (`gold_ref.dim_whs_icon_themed`) so adding or retiring themes never breaks Silver schemas.
4. **Thin Gold Presentation Views:** `LEFT JOIN` and pivot your 1–3 active themes onto each denormalised TOOCS dimension view (`DimMechanism`, `DimNatureOfInjury`, `DimBodilyLocation`, `DimAgencyOfInjury`, `DimBreakdownAgency`).

### Option B — Self-Contained Power Query Staging *(Fastest Prototype / Single Model)*
1. Download `*-bi-tables.zip` (or run `python build_toocs_icons.py --build-master` & `--build-auxiliary`).
2. Paste `toocs_icons_master.m` into a blank Power BI query named `Staging_TOOCS_Icons` with **`Enable Load = False`**.
3. Merge `IconDataUri` onto each imported dimension query using `Table.Buffer` + `Table.NestedJoin` (normalising codes as text and 2-digit zero-padding Mechanism Sub-Major codes via `Text.PadStart(Text.From([SubMajorGroupCode]), 2, "0")`).

---

## 3. Semantic Model Design (Hybrid Pattern)

### Materialised Columns on Denormalised Leaf Dimensions
- Store `*IconUrl` columns directly on each denormalised TOOCS dimension table. Because VertiPaq dictionary-encodes repeated strings, even **3 themes across all 238 icons** occupies **< 2 MB** total while avoiding many-to-many snowflaking.
- Always keep TOOCS and ANZSCO join keys as **`text`** (preserving leading zeros `01`–`09`, Nature Class `'I'`/`'D'`/`'P'`, and split or composite codes `'34'`/`'35'`/`'34/35'`, `'73'`/`'74'`/`'73/74'`).
- Presentation views can `COALESCE(..., unk.icon_data_uri)` against `icon_domain = 'OtherUI' AND icon_code = 'UNKNOWN'` to cleanly handle Kimball `-1` and unmapped codes.
- For **Power BI New Card** KPI tiles, bind **`IconDataUriTransparent`** from `auxiliary_icons_master` to avoid card-inside-a-card double borders.

### Dynamic Matrix Drill-Down & Runtime Theme Switching (DAX)
Set the DAX measure's **Data category = Image URL** and place it as the first column in Matrix **Values** (width ~`38px`, **Format Visual → Image size = `28×28 px`**):

```dax
Mechanism Icon (Dynamic) =
VAR _Theme = SELECTEDVALUE( DimTheme[ThemeId], "primary" )
VAR _IsSub = ISINSCOPE( DimMechanism[SubMajorGroupTitle] )
RETURN
SWITCH(
    TRUE(),
    _IsSub && _Theme = "primary", SELECTEDVALUE( DimMechanism[SubMajorIconUrl_Primary] ),
    _IsSub && _Theme = "alt",     SELECTEDVALUE( DimMechanism[SubMajorIconUrl_Alt] ),
    _IsSub,                       SELECTEDVALUE( DimMechanism[SubMajorIconUrl_Default] ),
    ISINSCOPE( DimMechanism[MajorGroupTitle] ) && _Theme = "primary",
                                  SELECTEDVALUE( DimMechanism[MajorIconUrl_Primary] ),
    ISINSCOPE( DimMechanism[MajorGroupTitle] ) && _Theme = "alt",
                                  SELECTEDVALUE( DimMechanism[MajorIconUrl_Alt] ),
    ISINSCOPE( DimMechanism[MajorGroupTitle] ),
                                  SELECTEDVALUE( DimMechanism[MajorIconUrl_Default] ),
    BLANK()
)
```

*(For `DimNatureOfInjury`, wrap `MinorGroupIconUrl` in `COALESCE( SELECTEDVALUE( DimNatureOfInjury[MinorGroupIconUrl] ), SELECTEDVALUE( DimNatureOfInjury[SubMajorGroupIconUrl] ) )` so non-Mental-Health Minor Groups gracefully inherit their Sub-Major icon.)*

---

## 4. PBIP / TMDL Metadata & Visual Sizing

- **Table / Matrix:** Set **Format Visual → Image size** to **`28×28 px`–`32×32 px`**.
- **Button Slicers & New Cards:** Set image size to **`40×40 px`–`64×64 px`**.
- **TMDL column definition:**

```tmdl
column MajorGroupIconUrl
    dataType: string
    dataCategory: ImageUrl
    summarizeBy: none
    displayFolder: Icons
```
