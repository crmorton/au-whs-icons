# TOOCS SVG Icon Library — Theming & Brand Palette Guide

All 211 source SVGs in `svgs/` are authored strictly using **8 semantic hex colour tokens**. This allows any Australian Workers Compensation insurer, regulator, or enterprise analytics team to re-brand the entire icon suite at build time using a small JSON theme preset—**without modifying a single source SVG**.

---

## 1. The 8 Semantic Colour Tokens

Every source icon is locked to the neutral default palette below. When creating a custom theme, map **all 8 tokens together** so neutral fills, borders, and soft accent halos remain harmonious (for example, shifting cool slates to warm greys when pairing with charcoal or amber).

| Source Token | Semantic Role | Default Palette | Notes for Theme Authors |
|---|---|---|---|
| `#1E293B` | **Primary Ink** | Deep Navy Slate | Main structural outlines, workers, machinery, anatomy contours. Keep dark (`≥ 7:1` contrast on card bg). |
| `#64748B` | **Secondary Ink & Badges** | Slate Grey | Modifier badges (`...` pill, `?` circle, clock), secondary fills. Keep dark enough (`≥ 4.5:1`) for crisp `#F8FAFC` dots/text inside badges. |
| `#94A3B8` | **Mid-Neutral Fill** | Cool Mid Slate | Structural shading, depth faces, secondary components. |
| `#E2E8F0` | **Light Neutral Fill** | Light Slate | Primary neutral body/anatomy/equipment interior fills. |
| `#DC4C2E` | **Focal Accent** | Vermilion | Defining hazard, target anatomy, active functional element, clinical badges. |
| `#FDE8E1` | **Soft Accent Tint** | Soft Peach | Location/inflammation halos, mind aura, upper-left powered-tool disc. **Always update this to a ~12–16% tint of your new `#DC4C2E` accent** (or omit it when using `--accent` CLI to auto-tint). |
| `#F8FAFC` | **Card Background** | Cool Off-White | Rounded card interior (`id="card-bg"`) and internal bright cutouts. |
| `#CBD5E1` | **Card Border** | Soft Slate Border | `2px` outer rounded card stroke (`rx="12"`). |

---

## 2. WorkSafe Victoria Palette Research & Presets

The bundled WorkSafe Victoria presets under `themes/` are derived directly from the **WorkSafe Victoria Brand Guidelines** (primary brand colours, neutral warm-grey ramp, functional infographic colours, and WCAG 2.0 AA web-accessible digital colours):

### Official WorkSafe Victoria Reference Colours

| Brand Role | Official Hex | Pantone / Guideline Context |
|---|---|---|
| **Primary Orange (Signature)** | `#FDB813` | Signature safety-strip amber-gold (Pantone 130C) |
| **Charcoal (Neutral 4)** | `#3D3C36` | Primary dark ink—warm charcoal (Pantone 417C) |
| **Neutral 3** | `#939490` | Mid warm grey (Pantone 415C) |
| **Neutral 2** | `#C7C7C3` | Light warm border grey (Pantone 413C) |
| **Light Grey (Neutral 1)** | `#F6F5F2` | Warm off-white background (Pantone Warm Gray 1C) |
| **WCAG AA Accessible Red** | `#DA3E26` | Digital AA-compliant red (darker companion to Secondary Red `#F26943`) |
| **WCAG AA Accessible Blue/Teal** | `#02819E` | Digital AA-compliant teal-blue (darker companion to Secondary Blue `#1E9DAA`) |
| **Functional Dark Caramel** | `#CB7C2D` | Official infographic/chart darker amber |

### Choosing Between the 3 Bundled WorkSafe Victoria Presets

| Preset File | Accent Token | Best Use Case & Contrast Trade-off |
|---|---|---|
| `themes/worksafe_vic_amber.json` | `#FDB813` *(Signature Amber)* | Unmistakably WorkSafe Victoria for executive cards and headers. Note: per WorkSafe's own accessibility guidance, `#FDB813` is bright against white for thin un-outlined strokes at `24px`; swap `#FDB813` → `#CB7C2D` if stronger small-size stroke contrast is needed. |
| `themes/worksafe_vic_aa_red.json` | `#DA3E26` *(WCAG AA Red)* | Highest visual weight and `24–32px` table/matrix legibility while staying 100% inside WorkSafe's warm charcoal + AA digital red palette. |
| `themes/worksafe_vic_teal.json` | `#02819E` *(WCAG AA Teal)* | Ideal for dashboards where red is reserved exclusively for negative KPI variance / RAG alerts so TOOCS icons do not visually compete with alert indicators. |

> **Attribution & Trademark Note:** These JSON files provide optional colour-token presets aligned with WorkSafe Victoria's published colour palette for visual harmony in Victorian Workers Compensation reporting. This repository does not include or reproduce WorkSafe Victoria's trademarked logo or brandmark.

---

## 3. Comcare Public Website Palette Research & Presets

The bundled Comcare presets under `themes/` are derived directly from the public `:root` CSS custom properties published on **`comcare.gov.au`**. Notably, Comcare's public neutral grey ramp matches our default cool-slate tokens verbatim (`#F8FAFC`, `#E2E8F0`, `#94A3B8`, `#64748B`) with a subtle blue-tinted border (`--color-grey-350: #C6DAE7`).

### Reference Public CSS Tokens (`comcare.gov.au`)

| CSS Custom Property | Hex | Role in Presets |
|---|---|---|
| `--color-blue-very-dark` | `#003C71` | Primary dark navy ink (`comcare_blue`, `comcare_orange`) |
| `--color-blue-heading` | `#1A304D` | Primary heading navy ink (`comcare_green`) |
| `--color-blue-mid` | `#045AB7` | Signature Comcare Blue focal accent (`6.4:1` WCAG AA) |
| `--color-blue-highlight` | `#BDD7EE` | Soft powder-blue halo tint |
| `--color-green` | `#497E25` | Comcare Recovery Green focal accent (`4.9:1` WCAG AA) |
| `--color-green-pale` | `#D8E7BB` | Soft pale-green halo tint |
| `--color-orange` | `#FF7C00` | High-visibility WHS Orange accent (paired with 14% halo `#FFEBD6`) |
| `--color-grey-350` | `#C6DAE7` | Subtle cool blue-grey card border |

### Choosing Between the 3 Comcare Presets

| Preset File | Accent Token | Best Use Case |
|---|---|---|
| `themes/comcare_blue.json` | `#045AB7` *(Comcare Blue)* | Default Commonwealth/Comcare corporate reporting & Power BI semantic models. |
| `themes/comcare_green.json` | `#497E25` *(Comcare Green)* | Return-to-Work / rehabilitation dashboards or views where red/amber is reserved for RAG status. |
| `themes/comcare_orange.json` | `#FF7C00` *(Comcare Orange)* | High-visibility WHS hazard, mechanism, and bodily-location emphasis. |

> **Attribution & Trademark Note:** These presets reproduce publicly visible CSS hex tokens from `comcare.gov.au` solely for visual compatibility. This independent MIT-licensed project does not include Comcare's logo, Commonwealth Coat of Arms, or imply official endorsement.

---

## 4. Usage Examples

### Apply a Theme Preset to the Consolidated Master Export
```bash
python build_toocs_icons.py \
  --build-master \
  --theme themes/worksafe_vic_aa_red.json \
  --out-dir output/master_worksafe_red
```

### Render a Themed PNG Contact Sheet via Docker (Visual QA)
```bash
docker run --rm -v "$(pwd):/app" toocs-icons \
  --svg-dir svgs/agency_major \
  --out-dir output/preview_worksafe_amber \
  --theme themes/worksafe_vic_amber.json
```

### Quick CLI Accent Override (Auto-Derives Soft Halo `#FDE8E1`)
```bash
python build_toocs_icons.py \
  --build-master \
  --accent "#0066B3" \
  --out-dir output/master_blue
```

### Frameless Transparent Icons (No Rounded Card Background)
```bash
python build_toocs_icons.py \
  --build-master \
  --theme themes/worksafe_vic_teal.json \
  --transparent \
  --out-dir output/master_worksafe_teal_transparent
```

---

## 5. Creating a New Brand Theme (Checklist)

1. Copy any file in `themes/` to `themes/<organisation_slug>.json`.
2. Update `"name"` and all 8 hex values under `"tokens"` (strict 6-digit `#RRGGBB` format):
   ```json
   {
     "name": "Example Insurer — Corporate Blue",
     "tokens": {
       "#1E293B": "#1B2A4A",
       "#64748B": "#5A6B85",
       "#94A3B8": "#93A3B8",
       "#E2E8F0": "#E5ECF4",
       "#DC4C2E": "#0066B3",
       "#FDE8E1": "#DCEBF7",
       "#F8FAFC": "#F7F9FC",
       "#CBD5E1": "#C9D6E4"
     }
   }
   ```
3. **Verify badge contrast:** Ensure your `#64748B` override maintains `≥ 4.5:1` contrast against `#F8FAFC` so the white dots inside `...` pills and `?` badges stay razor-sharp at `24–32px`.
4. **Verify warm/cool harmony:** Match neutral fills (`#94A3B8`, `#E2E8F0`, `#F8FAFC`, `#CBD5E1`) to the temperature of your primary ink (warm greys for charcoal/amber/brown; cool slates for navy/blue/teal).
5. **Visual QA:** Run a Docker contact sheet render on one dense suite (e.g. `svgs/bodily_sub` and `svgs/agency_sub`) and inspect the `32px` previews before deploying to Power BI.
