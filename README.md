# au-whs-icons — Australian WHS, TOOCS & Workers Compensation SVG Icon Library

**237 geometric SVG icons · 9 brand theme presets · MIT License**  
[Interactive Gallery](https://<your-username>.github.io/au-whs-icons/) · [Download Releases](https://github.com/<your-username>/au-whs-icons/releases) · [Icon Catalogue](CATALOGUE.md) · [Theming Guide](THEMES.md) · [Power BI & Databricks Guide](INTEGRATION.md)

An open-source, manifest-driven library of **237 custom `64×64` geometric SVG icons** covering Safe Work Australia's **Type of Occurrence Classification System (TOOCS)**, **ABS ANZSCO** priority occupations, and **Auxiliary Workers Compensation Dashboard** elements (Gender, Payment Types, KPI Measures, and Demographic/Awareness icons).

Designed to serve **two audiences** from one canonical source of truth:
- **Communications, Marketing & Education Teams** — browse, live-recolour, and download ready-to-use `.svg` and high-resolution `.png` packs via the Interactive Gallery or GitHub Releases.
- **Data & BI Teams** — ingest canonical SVGs + `manifest.json` into Databricks/Lakehouse dimensional models or import Power BI–ready `data:image/svg+xml;utf8,...` lookup tables.

---

## Brand Themes & Live Preview

All 237 icons strictly use **8 semantic hex tokens** and can be re-branded at build time without modifying source SVGs—shipping with **9 presets** (**Default**, **3 Comcare**, **2 Microsoft Office 2023**, and **3 WorkSafe Victoria**) plus a JSON Schema (`themes/theme.schema.json`) for private agency themes. See **[`THEMES.md`](THEMES.md)**.

![au-whs-icons Brand Theme Palettes & Live Previews](themes/previews/themes_comparison_sheet.png)

*(Intentional exception: `PTSD_ptsd_ribbon_teal.svg` uses protected Classic Awareness Teal `#0D9488` so brand theme overrides never recolour the Teal PTSD Ribbon.)*

---

## Library Coverage Summary

### TOOCS Classification Suites (`--build-master` → `235` Lookup Rows)

| Dimension | Hierarchy Level | Source Folder | Unique SVGs | Mirrors / Aliases | Master Rows |
|---|---|---|---:|---:|---:|
| **Mechanism of Incident** | Major (`0`–`9`) & Sub-Major (`01`–`99`) | `svgs/mechanism_*` | 65 | 0 | 65 |
| **Nature of Injury** | Class (`I`, `D`, `P`)¹, Major (`A`–`R`), Sub-Major (`F1`–`H6`), MH Minor (`702`–`719`) | `svgs/nature_*` | 38 | 16\* | 54 |
| **Bodily Location of Injury** | Major (`1`–`9`) & Sub-Major (`11`–`90`) | `svgs/bodily_*` | 53 | 5† | 58 |
| **Agency / Breakdown Agency**§ | Major (`1`–`9`) & Sub-Major (`11`–`99`) | `svgs/agency_*` | 55 | 3‡ | 58 |
| **TOOCS Subtotal** | | | **211** | **24** | **235** |

### ANZSCO & Auxiliary Dashboard Suites (`--build-auxiliary` → `26` Lookup Rows)

| Gallery Group | Domain (`IconDomain`) | Source Folder | Unique SVGs | Exports |
|---|---|---|---:|---|
| **ANZSCO** | `Occupation` *(Release 1)* | `svgs/occupation/` | 6 | Framed + Transparent |
| **Auxiliary** | `Gender` (`M`, `F`, `X`) | `svgs/gender/` | 3 | Framed + Transparent |
| **Auxiliary** | `PaymentType` (`INCAPACITY`–`TRAVEL`) | `svgs/payment_types/` | 6 | Framed + Transparent |
| **Auxiliary** | `KPIMeasure` (`RECEIVED`–`RTW`) | `svgs/kpi_measures/` | 9 | Framed + Transparent |
| **Auxiliary** | `OtherUI` (`AGE`, `PTSD`) | `svgs/other_ui/` | 2 | Framed + Transparent |
| **Non-TOOCS Subtotal** | | | **26** | **26 Rows** |

*¹`nature_class` source codes `0`/`1`/`2` map to `'I'`, `'D'`, `'P'` in `--build-master`. \*16 Nature 1:1 mirrors (`A1`–`R1`). †3 Bodily mirrors (`21`/`80`/`90`) + split `34`/`35`. ‡1 Agency mirror (`99`) + split `73`/`74`. §Single 55-SVG suite serves both Agency of Injury/Disease and Breakdown Agency. Full 237-icon inventory in **[`CATALOGUE.md`](CATALOGUE.md)**.*

---

## Quick Start

### Option 0: Zero-Install (Gallery & Pre-Built Release ZIPs)
- **Interactive Gallery:** Visit **[au-whs-icons Gallery](https://<your-username>.github.io/au-whs-icons/)** to search all 237 icons, switch themes or customise all 8 colours live, export a custom theme JSON, download `.svg` / `512px` `.png`, or copy a Power BI `svg-utf8` URI.
- **GitHub Releases:** Download versioned ZIPs from **[Releases](https://github.com/<your-username>/au-whs-icons/releases)**:
  - `*-canonical-source.zip` — Raw `svgs/` + `manifest.json` + `themes/theme.schema.json` *(Databricks / SharePoint mirroring)*
  - `*-bi-tables.zip` — Pre-built TOOCS (`235` rows) & Auxiliary (`26` rows) `.csv` & Power Query `.m` tables (`svg-utf8` & `png-base64`)
  - `*-media-packs.zip` — Framed & transparent `.svg` + `256px` `.png` packs for Marketing & Comms

### Option 1: Local Python (Zero Dependencies for `svg-utf8`, CSV, M & Gallery)
```bash
# Consolidated 235-row TOOCS master & 26-row Auxiliary master (framed + transparent)
python build_toocs_icons.py --build-master
python build_toocs_icons.py --build-auxiliary

# Apply any JSON theme preset
python build_toocs_icons.py --build-master --theme themes/comcare_blue.json --out-dir output/master_comcare

# Build the interactive gallery locally (open docs/index.html)
python build_toocs_icons.py --build-gallery --out-dir docs
```

### Option 2: Docker (Includes CairoSVG + Pillow for PNG Contact Sheets & Media Packs)
```bash
docker build -t au-whs-icons .

# Single-suite PNG contact sheets (128px + 32px)
docker run --rm -v "$(pwd):/app" au-whs-icons --svg-dir svgs/occupation --out-dir output/occupation

# Themed Marketing / SharePoint media pack (framed + transparent SVGs & 256px PNGs)
docker run --rm -v "$(pwd):/app" au-whs-icons --export-media --theme themes/worksafe_vic_amber.json

# Regenerate GitHub theme comparison PNGs
docker run --rm -v "$(pwd):/app" au-whs-icons --render-themes --out-dir themes/previews
```

### Core CLI Modes

| Flag | Output | Description |
|---|---|---|
| `--build-master` | `output/master/` | Consolidated 235-row TOOCS CSV, Power Query `.m`, and HTML preview |
| `--build-auxiliary` | `output/auxiliary/` | Consolidated 26-row ANZSCO + Auxiliary CSV, `.m`, and HTML (framed + transparent) |
| `--export-media` | `output/media_<theme>/` | Framed & transparent `.svg` + `256px` `.png` packs + `media_index.csv` |
| `--build-gallery` | `docs/index.html` | Zero-backend interactive icon browser for GitHub Pages |
| `--render-themes` | `themes/previews/` | Combined & individual PNG palette showcase cards |
| `--theme <path.json>` | *(any mode)* | Apply a JSON theme preset (override with `--primary`, `--secondary`, `--accent`, `--accent-tint`, `--transparent`) |
| `--format` | `svg-utf8` *(default)* | Export URI encoding: `svg-utf8` *(Power BI default)*, `png-base64` *(128px fallback)*, or `svg-base64` |

---

## Repository Structure

```text
au-whs-icons/
├── .github/workflows/   # Automated GitHub Releases (release.yml) & Pages gallery (pages.yml)
├── svgs/                # 237 canonical 64×64 source SVGs across 15 domain folders
├── themes/              # 9 JSON brand presets, theme.schema.json & committed previews/
├── design/              # Archived visual exploration boards
├── manifest.json        # Machine-readable suite, mirror, alias & semantic token contract
├── build_toocs_icons.py # Manifest-driven validation, theming, rendering & export CLI
├── Dockerfile           # Containerised renderer (Python + CairoSVG + Pillow)
├── CATALOGUE.md         # Full 237-icon inventory, badge grammar & locked templates
├── THEMES.md            # 8-token palette architecture, WorkSafe VIC & Comcare research
├── INTEGRATION.md       # Power BI (svg-utf8, DAX, TMDL) & Databricks Unity Catalog playbook
├── LICENSE              # MIT License
└── NOTICE               # Classification attribution & non-endorsement notice
```

*(Generated `output/` and `docs/` folders are gitignored and rebuilt automatically by CI/CD.)*

---

## Documentation Index

- **[`CATALOGUE.md`](CATALOGUE.md)** — Complete 237-icon enumerated reference, standardised modifier badges, locked regional templates, and workflow for adding new icons.
- **[`THEMES.md`](THEMES.md)** — 8 semantic colour tokens, WorkSafe Victoria & Comcare public palette research, WCAG contrast trade-offs, and custom theme authoring guide.
- **[`INTEGRATION.md`](INTEGRATION.md)** — Power BI `svg-utf8` encoding details, Databricks Unity Catalog Medallion architecture (Bronze → Silver UC Python UDF → Gold), dynamic drill-down & theme-switching DAX, and PBIP/TMDL configuration.

---

## License & Attribution

- **License:** Released under the **[MIT License](LICENSE)**. See **[`NOTICE`](NOTICE)** for independent-project and non-endorsement terms.
- **Classifications:** Codes and titles align with Safe Work Australia's **Type of Occurrence Classification System (TOOCS)** and the Australian Bureau of Statistics **ANZSCO** classification. Optional theme presets reproduce publicly visible palette hex tokens only and include no third-party logos, crests, or trademarks.
