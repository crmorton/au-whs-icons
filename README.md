# au-whs-icons — Australian WHS, TOOCS & Workers Compensation SVG Icon Library

**237 custom geometric SVG icons · 9 brand theme presets · MIT License**  
[Interactive Icon Gallery](https://crmorton.github.io/au-whs-icons/) · [Download Releases (ZIPs)](https://github.com/crmorton/au-whs-icons/releases) · [Theming Guide (`THEMES.md`)](THEMES.md)

A cohesive open-source library of custom geometric SVG icons covering Safe Work Australia's **Type of Occurrence Classification System (TOOCS)**, **ABS ANZSCO** priority occupations, and **Auxiliary Workers Compensation Dashboard Icon Sets** (Payment Types, KPI Measures, Gender, and Demographic/Awareness elements), paired with a manifest-driven Docker/Python pipeline for visual QA, brand theming, media pack export, and Power BI–ready `svg-utf8` ingestion.

Currently includes **237 unique SVG designs** mapping to **261 consolidated lookup rows**:
- **TOOCS Classification Suite:** **211 unique SVGs** → **235 master lookup rows** (`211` direct + `20` parent mirrors + `4` split-code aliases for `34`/`35` and `73`/`74`) across **Mechanism of Incident**, **Nature of Injury**, **Bodily Location of Injury**, **Agency of Injury/Disease**, and **Breakdown Agency**.
- **ANZSCO & Auxiliary Dashboard Suite:** **26 unique SVGs** → **26 lookup rows** (exporting both framed `IconDataUri` and frameless `IconDataUriTransparent` for Power BI New Card KPI tiles).

---

## Overview

In Australian Workers Compensation and Work Health & Safety (WHS) reporting, the same visual language is needed by **two distinct audiences**:
- **Communications, Marketing & Education Teams** who need ready-to-use, brand-themed `.svg` and high-resolution `.png` assets for presentations, publications, and SharePoint asset libraries; and
- **Data & BI Teams** who ingest canonical icons into Databricks/Lakehouse dimensional models and Power BI Semantic Models.

This repository manages:

1. **Source SVG Icons (`svgs/`)** — 237 hand-crafted, self-contained `64×64` vector icons built strictly on 8 semantic colour tokens for crisp legibility at small Power BI table/matrix/slicer sizes (`24px–32px`) as well as KPI cards (`48px–96px`).
2. **Machine-Readable Contract (`manifest.json`)** — Declarative single source of truth defining all 15 suites, `I`/`D`/`P` Nature Classification mappings, 20 parent-mirror rules, split slash-code rules (`34`/`35`, `73`/`74`), and semantic colour tokens—consumable by both the local build script and enterprise Databricks pipelines.
3. **Brand Theme Presets (`themes/` & `THEMES.md`)** — 9 build-time JSON theme presets (`Default`, **3 Comcare**, **2 Microsoft Office 2023**, and **3 WorkSafe Victoria**) validated against `themes/theme.schema.json`, allowing any agency to re-brand all 237 icons without editing a single source SVG.
4. **Design Concept Sheets (`design/`)** — Archived visual exploration boards used to validate anatomical, clinical, machinery, transport, tool, chemical, environmental, living-agency, occupation, payment, and KPI silhouettes before hand-coding pure SVGs.
5. **Build, Theme, Media & Gallery Pipeline (`build_toocs_icons.py`, `Dockerfile`, `.github/workflows/`)** — Auto-discovers `<CODE>_<slug>.svg` files, validates XML & Power BI's `32,766`-character cell limit, encodes Power BI–compatible **`data:image/svg+xml;utf8,...`** URIs (or optional `png-base64`), exports themed Marketing/SharePoint media packs (`.svg` + `256px` `.png`), generates a zero-backend **GitHub Pages interactive gallery**, renders `128px`/`32px` PNG contact sheets and theme comparison boards, and publishes versioned release bundles automatically on every `v*.*.*` tag.

---

## Library Coverage Summary

### TOOCS Classification Suites (`--build-master` → `235` Rows)

| Dimension | Hierarchy Level | Source Folder | Output Folder | Unique SVGs | Mirrors / Aliases | Master Rows |
|---|---|---|---|---:|---:|---:|
| **Mechanism of Incident** | Major Group (`0`–`9`) | `svgs/mechanism_major/` | `output/mechanism_major/` | 10 | 0 | 10 |
| **Mechanism of Incident** | Sub-Major Group (`01`–`99`) | `svgs/mechanism_sub/` | `output/mechanism_sub/` | 55 | 0 | 55 |
| **Nature of Injury** | Classification (`I`, `D`, `P`)¹ | `svgs/nature_class/` | `output/nature_class/` | 3 | 0 | 3 |
| **Nature of Injury** | Major Group (`A`–`R`) | `svgs/nature_major/` | `output/nature_major/` | 18 | 0 | 18 |
| **Nature of Injury** | Sub-Major Group (`F1`–`F3`, `H1`–`H6`) | `svgs/nature_sub/` | `output/nature_sub/` | 9 | 16\* | 25 |
| **Nature of Injury** | Mental Health Minor Group (`702`–`719`) | `svgs/nature_mh_minor/` | `output/nature_mh_minor/` | 8 | 0 | 8 |
| **Bodily Location of Injury** | Major Group (`1`–`9`) | `svgs/bodily_major/` | `output/bodily_major/` | 9 | 0 | 9 |
| **Bodily Location of Injury** | Sub-Major Group (`11`–`90`) | `svgs/bodily_sub/` | `output/bodily_sub/` | 44 | 5† | 49 |
| **Agency of Injury / Breakdown Agency**§ | Major Group (`1`–`9`) | `svgs/agency_major/` | `output/agency_major/` | 9 | 0 | 9 |
| **Agency of Injury / Breakdown Agency**§ | Sub-Major Group (`11`–`99`) | `svgs/agency_sub/` | `output/agency_sub/` | 46 | 3‡ | 49 |
| **TOOCS Subtotal** | | | | **211** | **24** | **235** |

*¹Nature Classification source files (`0`, `1`, `2`) are automatically mapped to canonical text codes **`I`** (Injuries), **`D`** (Diseases and conditions), and **`P`** (Psychological) during `--build-master`.*  
*\*The other 16 Nature of Injury Sub-Major Groups (`A1`–`E1`, `G1`, `I1`, `J1`–`R1`) are 1:1 mirrors of their parent Major Group and reuse the Major Group SVGs directly.*  
*†3 Bodily Location 1:1 Sub-Major mirrors (`21` → `2` Neck, `80` → `8` Non-physical, `90` → `9` Unspecified) + 2 split-code aliases (`34`, `35` ← `34/35`) emitted automatically by `--build-master`.*  
*‡1 Agency Sub-Major 1:1 mirror (`99` → `9` Other and unspecified agencies) + 2 split-code aliases (`73`, `74` ← `73/74`) emitted automatically by `--build-master`.*  
*§Because **Agency of Injury/Disease** and **Breakdown Agency** share the exact same TOOCS classification structure, this single 55-SVG suite serves both dimensions in Power BI.*

### ANZSCO & Auxiliary Dashboard Suites (`--build-auxiliary` → `26` Rows)

*Note: In the [Interactive Icon Gallery](https://crmorton.github.io/au-whs-icons/), `Occupation` (`6` icons) is grouped under **ANZSCO** separately from **Auxiliary** (`20` icons across Gender, Payment Type, KPI Measure, and Other UI); `--build-auxiliary` packages all 5 non-TOOCS sets (`26` rows) into one convenient lookup table.*

| Gallery Group | Domain (`IconDomain`) | Category Level | Source Folder | Output Folder | Unique SVGs | Exports |
|---|---|---|---|---|---:|---|
| **ANZSCO** | **Occupation** | `ANZSCO` *(Release 1)* | `svgs/occupation/` | `output/occupation/` | 6 | Framed + Transparent |
| **Auxiliary** | **Gender** | `Category` (`M`, `F`, `X`) | `svgs/gender/` | `output/gender/` | 3 | Framed + Transparent |
| **Auxiliary** | **PaymentType** | `Category` | `svgs/payment_types/` | `output/payment_types/` | 6 | Framed + Transparent |
| **Auxiliary** | **KPIMeasure** | `Measure` | `svgs/kpi_measures/` | `output/kpi_measures/` | 9 | Framed + Transparent |
| **Auxiliary** | **OtherUI** | `Element` (`AGE`, `PTSD`) | `svgs/other_ui/` | `output/other_ui/` | 2 | Framed + Transparent |
| **Non-TOOCS Subtotal** | | | | | **26** | **26 Rows** |

**Grand Total: `237` Unique SVGs → `261` Consolidated Power BI Lookup Rows**

---

## Brand Theming & Palette Preview

All 237 icons are authored on 8 semantic hex tokens and can be re-branded at build time via `--theme` presets in `themes/`—shipping with **9 built-in themes** (**Default**, **3 Comcare**, **2 Microsoft Office 2023**, and **3 WorkSafe Victoria**) plus a JSON Schema (`themes/theme.schema.json`) for validating private agency themes. See **[`THEMES.md`](THEMES.md)** for full palette research, WCAG contrast trade-offs, and a guide for authoring new themes.

![au-whs-icons Brand Theme Palettes & Live Previews](themes/previews/themes_comparison_sheet.png)

*(Intentional non-themeable exception: `PTSD_ptsd_ribbon_teal.svg` uses protected Classic Awareness Teal `#0D9488` / `#0F766E` / `#CCFBF1` so brand overrides never turn the Teal PTSD Ribbon red, blue, or amber.)*

---

## Repository Structure

```text
au-whs-icons/
├── .github/workflows/
│   ├── release.yml                          # Auto-validates & attaches 3 consumer ZIPs on v*.*.* tags
│   └── pages.yml                            # Auto-builds & deploys interactive gallery to GitHub Pages
├── design/                                  # Archived visual concept exploration sheets
├── themes/                                  # JSON brand theme presets, schema & GitHub showcase PNGs
│   ├── theme.schema.json                    # JSON Schema (draft 2020-12) for validating public/private themes
│   ├── default.json                         # Default — Neutral Slate & Vermilion
│   ├── comcare_blue.json                    # Comcare — Signature Navy & Blue (public comcare.gov.au tokens)
│   ├── comcare_green.json                   # Comcare — Navy & Recovery Green
│   ├── comcare_orange.json                  # Comcare — Navy & WHS Orange
│   ├── office_2023_blue.json                # Office 2023 — Deep Navy & Petrol Blue
│   ├── office_2023_orange.json              # Office 2023 — Deep Navy & Burnt Orange
│   ├── worksafe_vic_aa_red.json             # WorkSafe Victoria — Digital AA Red
│   ├── worksafe_vic_amber.json              # WorkSafe Victoria — Signature Amber
│   ├── worksafe_vic_teal.json               # WorkSafe Victoria — Digital AA Teal
│   └── previews/                            # Committed PNG comparison sheets embedded in README & THEMES.md
│       └── themes_comparison_sheet.png
├── svgs/                                    # Canonical source of truth (237 pure geometric SVGs)
│   ├── mechanism_major/                     # 10 Mechanism Major Group SVGs (0–9)
│   ├── mechanism_sub/                       # 55 Mechanism Sub-Major Group SVGs (01–99)
│   ├── nature_class/                        # 3 Nature of Injury Classification SVGs (0–2 -> I/D/P)
│   ├── nature_major/                        # 18 Nature of Injury Major Group SVGs (A–R)
│   ├── nature_sub/                          # 9 Nature of Injury Sub-Major SVGs (F1–F3, H1–H6)
│   ├── nature_mh_minor/                     # 8 Mental Health Minor Group SVGs (702–719)
│   ├── bodily_major/                        # 9 Bodily Location Major Group SVGs (1–9)
│   ├── bodily_sub/                          # 44 Bodily Location Sub-Major SVGs (11–79, incl. 34-35)
│   ├── agency_major/                        # 9 Agency Major Group SVGs (1–9)
│   ├── agency_sub/                          # 46 Agency Sub-Major SVGs (11–91, incl. 73-74)
│   ├── occupation/                          # 6 ANZSCO Release 1 Occupation SVGs
│   ├── gender/                              # 3 Gender SVGs (M, F, X)
│   ├── payment_types/                       # 6 Payment Type SVGs (INCAPACITY–TRAVEL)
│   ├── kpi_measures/                        # 9 Executive KPI Measure SVGs
│   └── other_ui/                            # 2 Auxiliary UI SVGs (AGE, PTSD)
├── manifest.json                            # Machine-readable suite, mirror, alias & token contract
├── build_toocs_icons.py                     # Validation, theming, media pack, gallery & Power BI pipeline
├── Dockerfile                               # Containerised renderer (Python + CairoSVG + Pillow)
├── LICENSE                                  # MIT License
├── NOTICE                                   # Classification attribution & non-endorsement notice
├── THEMES.md                                # Semantic token architecture & WorkSafe VIC / Comcare research
├── .gitignore                               # Ignores generated output/, docs/, dist/, release_assets/
└── README.md
```

*(Generated `output/` and `docs/` folders are gitignored—run `build_toocs_icons.py` locally or download pre-built archives directly from [GitHub Releases](https://github.com/crmorton/au-whs-icons/releases).)*

---

## Design System & Visual Grammar

All icons are built on a uniform `viewBox="0 0 64 64"` canvas (safe drawing zone `10..54`) with pure geometric SVG—no `<text>` elements, external fonts, or external CSS—so rendering is identical across Power BI Desktop, Power BI Service, Power BI Mobile, and headless Linux containers.

### Colour Palette Tokens

| Token | Default Hex | Role |
|---|---|---|
| Primary Ink | `#1E293B` | Worker, primary anatomy, machinery/object outlines, structural silhouettes |
| Secondary Ink | `#64748B` | Environment, neutral anatomy, plant framing, modifier badges (`...`, `?`, clock) |
| Secondary Neutral Fill / Highlight | `#94A3B8` / `#E2E8F0` | Neutral body/anatomy regions, machinery housings, vehicle bodies, containers, healthy cells |
| Hazard / Condition / Focal Accent | `#DC4C2E` | Active mechanism, acute trauma, inflammation, target bodily location, defining agency component |
| Accent Tint | `#FDE8E1` | Soft location glow/halo, acute/inflammatory glow, mind aura, powered-badge disc |
| Card Frame (`#card-bg`) | `#F8FAFC` / `#CBD5E1` | Rounded `rx="12"` card frame (`x=2 y=2 w=60 h=60`) |

### Standardised Modifier Badges

Consistent modifier geometry is locked across all suites so users learn the visual shorthand once:

| Badge | Geometry & Colour | Semantic Meaning |
|---|---|---|
| **Ellipsis Pill (`...`)** | Upper-right `#64748B` pill (`x=37.5 y=11 w=17 h=10.5 rx=5.25`), 3 `#F8FAFC` dots | *Other / Multiple / NEC* (Mech `69`, `86`; Nature `G`, `H6`, `Q`, `R`, `718`; Location `18`, `38`, `48`, `58`, `68`, `78`; Agency `19`, `23`, `29`, `39`, `42`, `45`, `49`, `52`, `62`, `63`, `82`; Auxiliary `OTHER` Expenses, `442299` Security NEC) |
| **Question Circle (`?`)** | Upper-right `#64748B` circle (`cx=46.5 cy=16.5 r=7.5`), geometric `#F8FAFC` `?` | *Unspecified / Unknown origin* (Mech `79`; Nature `F3`, `719`; Location `9`/`90`, `19`, `39`, `49`, `59`, `69`, `79`; Agency `9`/`99`) |
| **Clock Badge** | Upper-left `#FFFFFF`/`#64748B` clock (`cx=17.5 cy=16.5 r=7`) | *Long-term / Chronic / Degenerative* (Mech `62`; Nature `H`, `H1`–`H5`) |
| **Powered Disc (`⚡`)** | Upper-left `#FDE8E1` circle (`cx=15.5 cy=15.5 r=5.5`, `#1E293B` stroke) with `#DC4C2E` bolt | *Powered equipment, tools & appliances* (Agency `3`, `31`–`35`, `39`) vs. pure manual geometry (`4`, `41`–`49`) |
| **Currency Coin (`$`)** | Lower-right `#DC4C2E` coin (`cx=46.2 cy=46.2 r=7.5`) with pure geometric `#F8FAFC` `$` | *Payment Categories* (`INCAPACITY`, `MEDICAL`, `LEGAL`, `REHAB`) — cleanly separates financial spend from clinical TOOCS Nature icons |
| **Active Clinical Circle** | Upper-right `#DC4C2E` circle (`cx=45.5 cy=18.5 r=8.5`) | *Active specific psychological/clinical state* (Mech `80`–`85`; Nature `I`, `702`–`705`) |

### Cross-Suite Contrast & Template Rules

- **Mechanism (Cause) vs. Nature (Outcome) vs. Bodily Location (Anatomy) vs. Agency (Physical Object/Environment):**
  - *Mechanism* depicts external hazards/forces acting on a worker (falling figures, rollover arrows, flasks, microbes, external red stress rays).
  - *Nature* depicts internal pathology or injury outcomes (fracture cracks, tears, ECG spikes, lung lesions, ulcer marks, clinical `+` badge).
  - *Bodily Location* highlights neutral `#E2E8F0` anatomy cleanly in `#DC4C2E` + `#FDE8E1` with **no acute injury marks, bandages, or pathology symbols**—keeping Systemic (`71`–`75`) and Psychological (`8`/`80`) clearly separated from Nature (`I`/`J`/`L`/`M`/`N`).
  - *Agency / Breakdown Agency* depicts **the intact physical object, plant, vehicle, tool, substance, environment, or organism itself**—no injured/falling workers, no red rollover/impact arrows (distinct from Mechanism `9`), no external stress rays (distinct from Mechanism `8`), and no clinical injury marks (distinct from Nature).
- **ANZSCO & Auxiliary Dashboard Families:**
  - *Payment Types* pair service symbols with a consistent lower-right `$` currency coin (or itemised receipt).
  - *Occupations* share a sleek fine-lined (`1.2–1.35px`) neutral worker bust differentiated by Australian headgear, uniforms, rank insignia, and role props.
  - *KPI Measures* group into three locked geometric sub-families: Claim Lifecycle documents (`RECEIVED`, `OPEN`, `ACCEPTED`), Financial/Cost (`INCURRED`, `OUTSTANDING`, `NWE`), and Duration/Outcome (`WEEKS`, `TIMELINESS`, `RTW`).
  - *Gender* uses a locked neutral ring (`#FDE8E1` inner aura) with directional `#DC4C2E` glyphs (`M`, `F`, `X`).
- **Powered (`3`, `31`–`39`) vs. Non-Powered (`4`, `41`–`49`):** Every Group 3 powered agency carries the standardised upper-left `#FDE8E1`/`#DC4C2E` lightning-bolt disc, while Group 4 non-powered equipment uses pure manual geometry with zero bolts or cords.
- **Acute Musculoskeletal (`F`, `F1`–`F3`) vs. Chronic Disease (`H`, `H1`–`H6`):** Acute trauma uses sharp `#DC4C2E` tears, snap ticks, and displacement gaps with **no clock badge**; chronic musculoskeletal disease pairs the **upper-left clock badge** with smooth `#FDE8E1`/`#DC4C2E` inflammation halos, disc protrusion, fluid swelling, or cartilage wear.
- **Locked Regional & Cross-Suite Templates:** Six pixel-aligned geometric templates ensure visual continuity across Power BI tables:
  1. **Master Full-Body Silhouette (2-part head-over-neck):** Locked across Bodily Location Major `1`–`7`, `9`, Group `6` (`61`–`69`), and scaled `78`–`79`.
  2. **Reference Head Bust:** Shared exact Group 8 right-facing profile across Mechanism `8`/`80`–`86`, Nature `2`/`I`/`702`–`719`, Bodily Location `8`/`80`, `11`, `16`, `18`, `19`, and Agency `91` (*Non-physical agencies*, with internal `#DC4C2E` speech/thought bubble).
  3. **Zoomed Open-Seam Trunk:** Locked anterior/posterior torso across Bodily Location `31`, `33`, `34/35`, `38`, `39`.
  4. **Locked Upper Limb:** Diagonal flexed arm sliding distal highlights smoothly across Bodily Location `41`–`49`.
  5. **Locked Lower Limb:** Side-profile standing leg sliding distal highlights smoothly across Bodily Location `51`–`59`.
  6. **Locked Occupation Worker Bust (`1.2–1.35px`):** Shared broad-cranium head, poised neck, and tailored shoulders across all 6 ANZSCO Release 1 Occupation icons.
- **Gradient & ClipPath Safety:** Every `<linearGradient>` (`grad-705`, using `gradientUnits="userSpaceOnUse"`) and regional `<clipPath>` (`bm2-c`, `bs41-c`, etc.) uses an icon-scoped unique ID preserved intact during `svg-utf8` minification (`url(#id)` → `url(%23id)`).

---

## Icon Catalogue

### 1. Mechanism of Incident (`svgs/mechanism_major/` & `svgs/mechanism_sub/`)

#### Major Groups (`0`–`9`)

| Code | Major Group Title | SVG File | Visual Motif |
|---:|---|---|---|
| `0` | Falls, trips and slips of a person | `0_falls_trips_slips.svg` | Worker slipping backwards with slip zone & upward slip arc |
| `1` | Hitting objects with a part of the body | `1_hitting_objects.svg` | Moving worker striking a stationary structure |
| `2` | Being hit by moving objects | `2_being_hit_by_moving_objects.svg` | Stationary worker struck by a flying object |
| `3` | Sound and pressure | `3_sound_and_pressure.svg` | Human ear receiving concentric acoustic/pressure waves |
| `4` | Body stressing | `4_body_stressing.svg` | Worker lifting heavy load with lumbar strain hotspot |
| `5` | Heat, electricity and other environmental factors | `5_heat_electricity_environmental.svg` | Sculpted flame paired with a lightning bolt |
| `6` | Chemicals and other substances | `6_chemicals_and_substances.svg` | Conical Erlenmeyer flask with bubbling reactive liquid |
| `7` | Biological factors | `7_biological_factors.svg` | Spiked pathogen cell with companion microbe and spore |
| `8` | Mental stress | `8_mental_stress.svg` | Head profile with tangled stress knot and external tension rays |
| `9` | Vehicle incidents and other | `9_vehicle_incidents_other.svg` | Front-view vehicle paired with OHS incident warning triangle |

*Plus **55 Sub-Major Group SVGs** (`01`–`99`) in `svgs/mechanism_sub/` extending each Major Group with scenario-specific modifiers.*

---

### 2. Nature of Injury (`svgs/nature_*`)

#### Classification (`svgs/nature_class/` — 3 icons)

| Source Code | Master Code | Classification Title | SVG File | Visual Motif |
|---:|:---:|---|---|---|
| `0` | `I` | Injuries | `0_injuries.svg` | Diagonal adhesive bandage with crimson cross |
| `1` | `D` | Diseases and conditions | `1_diseases_and_conditions.svg` | Clinical stethoscope with accented chestpiece diaphragm |
| `2` | `P` | Psychological | `2_psychological.svg` | Full-size Group 8 head bust containing calm stylised brain folds |

#### Major Groups (`svgs/nature_major/` — 18 icons)

| Code | Major Group Title | Sub-Major Mirror | SVG File | Visual Motif |
|---|---|---|---|---|
| `A` | Intracranial injuries | `A1` | `A_intracranial_injuries.svg` | Head bust with upper-cranial impact starburst & concussion arcs |
| `B` | Fractures | `B1` | `B_fractures.svg` | Diagonal long bone split by jagged fracture crack & snap ticks |
| `C` | Wounds, lacerations, amputations and internal organ damage | `C1` | `C_wounds_lacerations_amputations.svg` | Curved tissue cross-section cleaved by V-laceration & droplets |
| `D` | Burn | `D1` | `D_burn.svg` | Layered flame above reddened curved skin surface |
| `E` | Injury to nerves and spinal cord | `E1` | `E_injury_to_nerves_and_spinal_cord.svg` | Segmented vertebral column severed by lightning flash & nerve spikes |
| `F` | Traumatic joint/ligament and muscle/tendon injury | *(F1–F3)* | `F_traumatic_joint_ligament_muscle_tendon.svg` | Hinge joint inside soft-tissue wrap with acute impact starburst |
| `G` | Other injuries | `G1` | `G_other_injuries.svg` | Scaled bandage + upper-right slate `...` pill |
| `H` | Musculoskeletal and connective tissue diseases | *(H1–H6)* | `H_musculoskeletal_and_connective_tissue_diseases.svg` | Clock badge + spine-to-joint skeletal frame with concentric ache arcs |
| `I` | Mental health conditions | `I1` | `I_mental_health_conditions.svg` | Scaled head bust with neutral brain + red clinical cross (`+`) badge |
| `J` | Digestive system diseases | `J1` | `J_digestive_system_diseases.svg` | Anatomical stomach J-pouch with focal internal inflammation ring |
| `K` | Skin and subcutaneous tissue diseases | `K1` | `K_skin_and_subcutaneous_tissue_diseases.svg` | Skin cross-section with hair follicle & raised dermatitis rash papules |
| `L` | Nervous system and sense organ diseases | `L1` | `L_nervous_system_and_sense_organ_diseases.svg` | Multipolar neuron cell with glowing soma & myelinated axon |
| `M` | Respiratory system diseases | `M1` | `M_respiratory_system_diseases.svg` | Symmetrical trachea & paired lungs with irritated right bronchi |
| `N` | Circulatory system diseases | `N1` | `N_circulatory_system_diseases.svg` | Intact stylised heart traversed by crisp ECG pulse waveform |
| `O` | Infectious and parasitic diseases | `O1` | `O_infectious_and_parasitic_diseases.svg` | Full-scale spiky virus paired with ciliated rod bacterium/parasite |
| `P` | Neoplasms (cancer) | `P1` | `P_neoplasms_cancer.svg` | Biopsy reticle contrasting orderly healthy cells vs. asymmetric red mass |
| `Q` | Other diseases | `Q1` | `Q_other_diseases.svg` | Scaled stethoscope + upper-right slate `...` pill |
| `R` | Other claims | `R1` | `R_other_claims.svg` | Claims dossier clipboard + upper-right slate `...` pill |

#### Sub-Major Groups (`svgs/nature_sub/` — 9 genuinely new icons)

| Code | Sub-Major Group Title | SVG File | Visual Motif |
|---|---|---|---|
| `F1` | Trauma to joints and ligaments | `F1_trauma_to_joints_and_ligaments.svg` | Gapped articulating joint with intact left ligament & snapped red right ligament |
| `F2` | Trauma to muscles and tendons | `F2_trauma_to_muscles_and_tendons.svg` | Diagonal striated spindle muscle belly split by jagged rupture zigzag |
| `F3` | Residual soft tissue disorders due to trauma or unknown mechanisms | `F3_residual_soft_tissue_disorders.svg` | Layered soft-tissue cutaway with focal tenderness dot & `?` badge |
| `H1` | Joint diseases (arthropathies) and other articular cartilage diseases | `H1_joint_and_articular_cartilage_diseases.svg` | Clock + opposing bone heads compressing worn red articular cartilage |
| `H2` | Spinal vertebrae and intervertebral disc diseases - dorsopathies | `H2_spinal_vertebrae_and_disc_diseases.svg` | Clock + 3 side-profile vertebrae with bulging red herniated disc |
| `H3` | Diseases involving the synovium and related tissue | `H3_synovium_and_related_tissue_diseases.svg` | Clock + tendon passing through swollen fluid-filled synovial sac |
| `H4` | Diseases of the muscle, tendon and related tissue | `H4_muscle_tendon_and_related_tissue_diseases.svg` | Clock + intact muscle tapering via inflamed tendon onto bone head |
| `H5` | Other soft tissue diseases | `H5_other_soft_tissue_diseases.svg` | Clock + wavy 3-layer fascia containing smooth embedded inflammatory nodule |
| `H6` | Other musculoskeletal and connective tissue diseases, NEC | `H6_other_musculoskeletal_diseases_nec.svg` | Scaled `H` spine-to-joint motif + upper-right slate `...` pill |

#### Mental Health Minor Groups (`svgs/nature_mh_minor/` — 8 icons)

| Code | Minor Group Title | SVG File | Visual Motif |
|---:|---|---|---|
| `702` | Post-traumatic stress disorder | `702_ptsd.svg` | Scaled head bust + red rewind/flashback loop arrow badge |
| `703` | Anxiety/stress disorder | `703_anxiety_stress_disorder.svg` | Scaled head bust + rapid high-frequency oscillation wave badge |
| `704` | Depression | `704_depression.svg` | Scaled head bust (muted cool aura/drooping arc) + red cloud badge |
| `705` | Anxiety/depression combined | `705_anxiety_depression_combined.svg` | Scaled head bust (red-to-slate gradient wave) + split wave/cloud badge |
| `706` | Short term shock from exposure to disturbing circumstances | `706_short_term_shock.svg` | Scaled head bust + brief shockwave ripples inside dashed short-duration ring |
| `707` | Reaction to stressors - other, multiple or not specified | `707_reaction_to_stressors_other_multiple.svg` | Scaled head bust + 3 converging inward stressor chevrons |
| `718` | Other mental diseases, not elsewhere classified | `718_other_mental_diseases_nec.svg` | Scaled head bust with clean clinical brain + slate `...` pill |
| `719` | Mental diseases unspecified | `719_mental_diseases_unspecified.svg` | Scaled head bust with soft dashed aura + slate `?` badge |

---

### 3. Bodily Location of Injury (`svgs/bodily_major/` & `svgs/bodily_sub/`)

#### Major Groups (`svgs/bodily_major/` — 9 icons)

| Code | Major Group Title | Sub-Major Mirror | SVG File | Visual Motif |
|---:|---|---|---|---|
| `1` | Head | *(11–19)* | `1_head.svg` | Locked full-body silhouette; head highlighted in `#DC4C2E` with `#FDE8E1` halo |
| `2` | Neck | `21` | `2_neck.svg` | Locked full-body silhouette; neck & medial trapezius collar highlighted with `#FDE8E1` glow |
| `3` | Trunk | *(31–39)* | `3_trunk.svg` | Locked full-body silhouette; chest, abdomen & pelvic trunk highlighted cleanly |
| `4` | Upper limbs | *(41–49)* | `4_upper_limbs.svg` | Locked full-body silhouette; both shoulders, arms & hands highlighted |
| `5` | Lower limbs | *(51–59)* | `5_lower_limbs.svg` | Locked full-body silhouette; both hips, legs & feet highlighted |
| `6` | Multiple locations | *(61–69)* | `6_multiple_locations.svg` | Locked full-body silhouette with 3 distributed external zones (head, arm, opposite leg) |
| `7` | Systemic locations | *(71–79)* | `7_systemic_locations.svg` | Locked full-body silhouette with internal 3-node vertical `#DC4C2E` systemic axis |
| `8` | Non-physical locations | `80` | `8_non_physical_locations.svg` | Full-size Group 8 head bust with `#DC4C2E` stylised brain & `#FDE8E1` aura (no `+` badge) |
| `9` | Unspecified locations | `90` | `9_unspecified_locations.svg` | Scaled lower-left neutral full-body silhouette + upper-right slate `?` circle |

#### Sub-Major Groups (`svgs/bodily_sub/` — 44 genuinely new icons)

| Group | Code | Sub-Major Group Title | SVG File | Visual Motif |
|---|---|---|---|---|
| **Head** | `11` | Cranium | `11_cranium.svg` | Full-size head bust; upper cranial vault highlighted in `#DC4C2E` |
| **Head** | `12` | Eye | `12_eye.svg` | Zoomed front-facing anatomical eye with `#DC4C2E` iris & crisp pupil glint |
| **Head** | `13` | Ear | `13_ear.svg` | Zoomed outer ear pinna profile with `#DC4C2E` inner concha/canal highlight |
| **Head** | `14` | Mouth | `14_mouth.svg` | Zoomed front-facing anatomical lips in `#DC4C2E` inside `#FDE8E1` halo |
| **Head** | `15` | Nose | `15_nose.svg` | Zoomed 3/4-profile nose highlighted in `#DC4C2E` with subtle brow/eye/lip context |
| **Head** | `16` | Face, not elsewhere specified | `16_face_not_elsewhere_specified.svg` | Full-size head bust; anterior facial plane highlighted in `#DC4C2E` |
| **Head** | `18` | Head- multiple locations | `18_head_multiple_locations.svg` | Scaled head bust with dual cranium/face highlights + slate `...` pill |
| **Head** | `19` | Head - unspecified locations | `19_head_unspecified_locations.svg` | Scaled neutral head bust with `#FDE8E1` halo + slate `?` circle |
| **Trunk** | `31` | Back - upper or lower | `31_back_upper_or_lower.svg` | Posterior open-seam torso with scapulae & spine; full dorsal back highlighted |
| **Trunk** | `33` | Chest (thorax) | `33_chest_thorax.svg` | Anterior open-seam torso; upper thoracic chest highlighted cleanly inside shoulders |
| **Trunk** | `34/35` | Abdomen and pelvic region | `34-35_abdomen_and_pelvic_region.svg` | Anterior open-seam torso; abdomen & pelvic basin highlighted cleanly above thighs *(also emits split `34`, `35`)* |
| **Trunk** | `38` | Trunk - multiple locations | `38_trunk_multiple_locations.svg` | Scaled anterior torso with dual chest/abdomen zones + slate `...` pill |
| **Trunk** | `39` | Trunk - unspecified locations | `39_trunk_unspecified_locations.svg` | Scaled neutral anterior torso + slate `?` circle |
| **Upper limbs** | `41` | Shoulder | `41_shoulder.svg` | Locked diagonal arm; deltoid/shoulder cap highlighted |
| **Upper limbs** | `42` | Upper arm | `42_upper_arm.svg` | Locked diagonal arm; upper arm shaft highlighted |
| **Upper limbs** | `43` | Elbow | `43_elbow.svg` | Locked diagonal arm; elbow joint highlighted with `#FDE8E1` halo |
| **Upper limbs** | `44` | Forearm | `44_forearm.svg` | Locked diagonal arm; forearm shaft highlighted |
| **Upper limbs** | `45` | Wrist | `45_wrist.svg` | Locked diagonal arm; carpal wrist cuff highlighted with `#FDE8E1` halo |
| **Upper limbs** | `46` | Hand, fingers and thumb | `46_hand_fingers_and_thumb.svg` | Locked diagonal arm; splayed open 4-finger & thumb hand highlighted |
| **Upper limbs** | `48` | Upper limb - multiple locations | `48_upper_limb_multiple_locations.svg` | Scaled diagonal arm with dual shoulder/hand zones + slate `...` pill |
| **Upper limbs** | `49` | Upper limb - unspecified locations | `49_upper_limb_unspecified_locations.svg` | Scaled neutral diagonal arm + slate `?` circle |
| **Lower limbs** | `51` | Hip | `51_hip.svg` | Locked side-profile leg; upper hip/pelvic joint highlighted |
| **Lower limbs** | `52` | Upper leg | `52_upper_leg.svg` | Locked side-profile leg; thigh segment highlighted |
| **Lower limbs** | `53` | Knee | `53_knee.svg` | Locked side-profile leg; knee joint highlighted with `#FDE8E1` halo |
| **Lower limbs** | `54` | Lower leg | `54_lower_leg.svg` | Locked side-profile leg; shin/calf segment highlighted |
| **Lower limbs** | `55` | Ankle | `55_ankle.svg` | Locked side-profile leg; ankle collar highlighted with `#FDE8E1` halo |
| **Lower limbs** | `56` | Foot and toes | `56_foot_and_toes.svg` | Locked side-profile leg; entire foot, heel & toes highlighted |
| **Lower limbs** | `58` | Lower limb - multiple locations | `58_lower_limb_multiple_locations.svg` | Scaled side-profile leg with dual hip/foot zones + slate `...` pill |
| **Lower limbs** | `59` | Lower limb - unspecified locations | `59_lower_limb_unspecified_locations.svg` | Scaled neutral side-profile leg + slate `?` circle |
| **Multiple** | `61` | Neck and trunk | `61_neck_and_trunk.svg` | Locked full-body; continuous neck + trunk highlighted |
| **Multiple** | `62` | Head and neck | `62_head_and_neck.svg` | Locked full-body; head + neck highlighted with `#FDE8E1` halo |
| **Multiple** | `63` | Head and other | `63_head_and_other.svg` | Locked full-body; solid `#DC4C2E` head + ringed location markers on trunk & leg |
| **Multiple** | `64` | Trunk and limbs | `64_trunk_and_limbs.svg` | Locked full-body; trunk + all four limbs highlighted (head & neck neutral) |
| **Multiple** | `65` | Upper and lower limbs | `65_upper_and_lower_limbs.svg` | Locked full-body; both upper & both lower limbs highlighted |
| **Multiple** | `66` | Neck and shoulder | `66_neck_and_shoulder.svg` | Locked full-body; neck + full bilateral outer shoulder yoke highlighted |
| **Multiple** | `68` | Other specified multiple locations | `68_other_specified_multiple_locations.svg` | Scaled 3-zone full-body + upper-right slate `...` pill |
| **Multiple** | `69` | Unspecified multiple locations | `69_unspecified_multiple_locations.svg` | Scaled 3-zone full-body + upper-right slate `?` circle |
| **Systemic** | `71` | Circulatory system | `71_circulatory_system.svg` | Anatomical heart with aortic arch, vena cava & seamless pulmonary trunk (no ECG) |
| **Systemic** | `72` | Respiratory system | `72_respiratory_system.svg` | Symmetrical open-top trachea, bronchi & uniform healthy lungs (no lesions) |
| **Systemic** | `73` | Digestive system | `73_digestive_system.svg` | Esophagus, J-stomach, haustrated colon, appendix & coiled small-intestine labyrinth |
| **Systemic** | `74` | Genitourinary system | `74_genitourinary_system.svg` | Symmetrical clinical urinary tract: paired `#DC4C2E` kidneys, tubular ureters & bladder |
| **Systemic** | `75` | Nervous system | `75_nervous_system.svg` | Head-and-shoulders bust containing bilateral brain, spinal cord & branching nerves |
| **Systemic** | `78` | Other and multiple systemic conditions | `78_other_and_multiple_systemic_conditions.svg` | Scaled Major `7` systemic body-network + upper-right slate `...` pill |
| **Systemic** | `79` | Unspecified systemic conditions | `79_unspecified_systemic_conditions.svg` | Scaled Major `7` systemic body-network + upper-right slate `?` circle |

---

### 4. Agency of Injury / Disease & Breakdown Agency (`svgs/agency_major/` & `svgs/agency_sub/`)

*Shared suite serving both **Agency of Injury/Disease** and **Breakdown Agency** dimensions.*

#### Major Groups (`svgs/agency_major/` — 9 icons)

| Code | Major Group Title | Sub-Major Mirror | SVG File | Visual Motif |
|---:|---|---|---|---|
| `1` | Machinery and (mainly) fixed plant | *(11–19)* | `1_machinery_and_mainly_fixed_plant.svg` | Bolted fixed machine plinth supporting interlocking industrial gears with `#DC4C2E` drive hub |
| `2` | Mobile plant and transport | *(21–29)* | `2_mobile_plant_and_transport.svg` | Level cab-over flatbed utility carrier on flat road line with `#DC4C2E` cab trim & hubs |
| `3` | Powered equipment, tools and appliances | *(31–39)* | `3_powered_equipment_tools_and_appliances.svg` | Corded electric power drill with `#DC4C2E` chuck/trigger + upper-left power-bolt disc |
| `4` | Non-powered handtools, appliances and equipment | *(41–49)* | `4_non_powered_handtools_appliances_and_equipment.svg` | Crossed manual claw hammer & open-end spanner with `#DC4C2E` jaw/striking face |
| `5` | Chemicals and chemical products | *(51–54)* | `5_chemicals_and_chemical_products.svg` | Stoppered glass reagent bottle & conical lab beaker with flush `#DC4C2E` liquid & hazard diamond |
| `6` | Materials and substances | *(61–63)* | `6_materials_and_substances.svg` | Angled sawn structural timber beam resting over stacked masonry blocks |
| `7` | Environmental agencies | *(71–74)* | `7_environmental_agencies.svg` | Split architectural gable & floor plane meeting outdoor terrain, tree & `#DC4C2E` sun |
| `8` | Animal, human and biological agencies | *(81–85)* | `8_animal_human_and_biological_agencies.svg` | Balanced triad: neutral human bust, geometric animal paw & `#DC4C2E` bio-cell node |
| `9` | Other and unspecified agencies | `99` | `9_other_and_unspecified_agencies.svg` | Scaled lower-left isometric neutral object cube + upper-right slate `?` circle |

#### Sub-Major Groups (`svgs/agency_sub/` — 46 genuinely new icons)

| Group | Code | Sub-Major Group Title | SVG File | Visual Motif |
|---|---|---|---|---|
| **Machinery** | `11` | Cutting, slicing, sawing machinery | `11_cutting_slicing_sawing_machinery.svg` | Fixed bench circular table saw with toothed `#DC4C2E` blade & `#FDE8E1` cutting halo |
| **Machinery** | `12` | Crushing, pressing, rolling machinery | `12_crushing_pressing_rolling_machinery.svg` | Heavy H-frame hydraulic press with ram & `#DC4C2E` converging compression jaws |
| **Machinery** | `13` | Heating, cooking, baking equipment | `13_heating_cooking_baking_equipment.svg` | Commercial oven elevation with control dials, `#FDE8E1` window & `#DC4C2E` heating coil |
| **Machinery** | `14` | Cooling refrigeration plant and equipment | `14_cooling_refrigeration_plant_and_equipment.svg` | Industrial condenser cabinet with fan grille, louvres & `#DC4C2E` snowflake emblem |
| **Machinery** | `15` | Conveyors and lifting plant | `15_conveyors_and_lifting_plant.svg` | Counterbalance forklift truck with curved ROPS cage, LPG tank & `#DC4C2E` mast/forks |
| **Machinery** | `16` | Electrical installation | `16_electrical_installation.svg` | Wall-mounted switchboard cabinet with top conduits & bold `#DC4C2E` high-voltage bolt |
| **Machinery** | `17` | Radiation-based equipment | `17_radiation_based_equipment.svg` | Ceiling-mounted articulated X-ray emitter projecting a `#DC4C2E` directional beam cone |
| **Machinery** | `18` | Filling and bottling/packaging plant | `18_filling_and_bottling_packaging_plant.svg` | Horizontal roller conveyor line with two bottles beneath `#DC4C2E` overhead filling nozzle |
| **Machinery** | `19` | Other plant and machinery | `19_other_plant_and_machinery.svg` | Scaled bolted industrial machine housing with pipe & `#DC4C2E` dial gauge + slate `...` pill |
| **Mobile Plant** | `21` | Self-propelled plant | `21_self_propelled_plant.svg` | Tracked excavator in level side profile with articulated boom & `#DC4C2E` bucket |
| **Mobile Plant** | `22` | Semi-portable plant | `22_semi_portable_plant.svg` | Wheeled site air compressor with coiled hose & `#DC4C2E` top pressure dial gauge |
| **Mobile Plant** | `23` | Other mobile plant | `23_other_mobile_plant.svg` | Warehouse hand pallet jack with `#DC4C2E` tiller/forks + upper-right slate `...` pill |
| **Mobile Plant** | `24` | Road transport | `24_road_transport.svg` | Level commercial rigid box delivery truck with `#DC4C2E` cab bumper & wheel hubs |
| **Mobile Plant** | `25` | Rail transport | `25_rail_transport.svg` | Aerodynamic rail train on parallel track & sleepers with `#DC4C2E` livery stripe |
| **Mobile Plant** | `26` | Air transport | `26_air_transport.svg` | Ascending commercial aircraft with `#DC4C2E` tail fin, cheatline & jet engine pod |
| **Mobile Plant** | `27` | Water transport | `27_water_transport.svg` | Level commercial cargo workboat on calm waves with `#DC4C2E` hull waterline stripe |
| **Mobile Plant** | `29` | Other transport | `29_other_transport.svg` | Rugged off-road quad bike (ATV) with `#DC4C2E` utility racks + slate `...` pill |
| **Powered Tools** | `31` | Workshop and worksite tools and equipment | `31_workshop_and_worksite_tools_and_equipment.svg` | Upper-left power disc + angle grinder with guard & `#DC4C2E` abrasive cutting disc |
| **Powered Tools** | `32` | Kitchen and domestic equipment | `32_kitchen_and_domestic_equipment.svg` | Upper-left power disc + commercial countertop blender with `#DC4C2E` blade & speed dial |
| **Powered Tools** | `33` | Office and electronic equipment | `33_office_and_electronic_equipment.svg` | Upper-left power disc + desktop monitor, keyboard & mouse workstation |
| **Powered Tools** | `34` | Garden and outdoor powered equipment | `34_garden_and_outdoor_powered_equipment.svg` | Upper-left power disc + diagonal chainsaw with `#DC4C2E` guide bar & cutting chain |
| **Powered Tools** | `35` | Pressure-based equipment not covered elsewhere | `35_pressure_based_equipment_not_covered_elsewhere.svg` | Upper-left power disc + pressurised cylinder with gauge & high-pressure spray lance |
| **Powered Tools** | `39` | Other powered equipment, tools and appliances | `39_other_powered_equipment_tools_and_appliances.svg` | Upper-left power disc + looped cord & `#DC4C2E` mains plug + slate `...` pill |
| **Non-Powered** | `41` | Handtools, non-powered, edged | `41_handtools_non_powered_edged.svg` | Diagonal retractable utility knife (box cutter) with bold `#DC4C2E` sharp blade |
| **Non-Powered** | `42` | Other handtools | `42_other_handtools.svg` | Scaled manual claw hammer angled upper-left to lower-right + slate `...` pill |
| **Non-Powered** | `43` | Fastening, packing and packaging equipment | `43_fastening_packing_and_packaging_equipment.svg` | Isometric cardboard shipping carton with `#DC4C2E` sealing tape on slatted wooden pallet |
| **Non-Powered** | `44` | Furniture and fittings | `44_furniture_and_fittings.svg` | Ergonomic workplace swivel chair with `#DC4C2E` upholstered backrest & seat |
| **Non-Powered** | `45` | Other utensils | `45_other_utensils.svg` | Scaled stainless saucepan with `#DC4C2E` rim & crockery bowl + slate `...` pill |
| **Non-Powered** | `46` | Ladders, mobile ramps and stairways, and scaffolding | `46_ladders_mobile_ramps_and_stairways_and_scaffolding.svg` | Three-quarter A-frame stepladder with `#DC4C2E` top cap, warning step & spreaders |
| **Non-Powered** | `49` | Other non-powered equipment | `49_other_non_powered_equipment.svg` | Scaled manual steel toolbox/equipment case with `#DC4C2E` draw-latches + slate `...` pill |
| **Chemicals** | `51` | Nominated chemicals | `51_nominated_chemicals.svg` | Stoppered glass reagent bottle with prominent `#DC4C2E` hazard diamond in `#FDE8E1` aura |
| **Chemicals** | `52` | Other basic chemicals | `52_other_basic_chemicals.svg` | Scaled compressed-gas cylinder with `#DC4C2E` collar & rising vapour wisps + slate `...` pill |
| **Chemicals** | `53` | Chemical products | `53_chemical_products.svg` | Commercial trigger spray bottle with `#DC4C2E` spray head & contoured product label |
| **Chemicals** | `54` | Immunobiologicals | `54_immunobiologicals.svg` | Medical vaccine vial paired with diagonal syringe & `#DC4C2E` dose fill in `#FDE8E1` aura |
| **Materials** | `61` | Non-metallic minerals and substances | `61_non_metallic_minerals_and_substances.svg` | Faceted raw stone block beside stacked bricks with `#DC4C2E` silica/mineral dust dots |
| **Materials** | `62` | Other materials and objects | `62_other_materials_and_objects.svg` | Bundled sawn timber planks (`#DC4C2E` cut ends) & stacked steel pipes + slate `...` pill |
| **Materials** | `63` | Other substances | `63_other_substances.svg` | Three liquid droplets (`#DC4C2E` primary drop) & rising vapour waves + slate `...` pill |
| **Environment** | `71` | Outdoor environment | `71_outdoor_environment.svg` | Open rolling exterior landscape with faceted geometric tree & `#DC4C2E` sun in halo |
| **Environment** | `72` | Indoor environment | `72_indoor_environment.svg` | Architectural interior room corner with perspective tiled floor & `#DC4C2E` doorway step |
| **Environment** | `73/74` | Underground environment | `73-74_underground_environment.svg` | Arched underground mine tunnel with support ribs, `#DC4C2E` crown lamp & converging rails *(also emits split `73`, `74`)* |
| **Living / Bio** | `81` | Live four-legged animals | `81_live_four_legged_animals.svg` | Alert Australian working dog (kelpie) standing on level ground with `#DC4C2E` bandana collar |
| **Living / Bio** | `82` | Other live animals | `82_other_live_animals.svg` | Scaled Australian redback spider silhouette with `#DC4C2E` dorsal spot + slate `...` pill |
| **Living / Bio** | `83` | Non-living animals | `83_non_living_animals.svg` | Clean, non-graphic bone-in meat-processing cut with `#DC4C2E` cross-section core |
| **Living / Bio** | `84` | Human agencies | `84_human_agencies.svg` | Two calm neutral human head-and-shoulders busts with `#DC4C2E` foreground garment collar |
| **Living / Bio** | `85` | Biological agencies | `85_biological_agencies.svg` | Top-down laboratory Petri dish with `#FDE8E1` agar & `#DC4C2E` ciliated microbial rods |
| **Other** | `91` | Non-physical agencies | `91_non_physical_agencies.svg` | Exact Group 8 head bust (`2.8px`) with `#FDE8E1` inner mind aura & `#DC4C2E` speech/thought bubble |

---

### 5. ANZSCO & Auxiliary Dashboard Icon Sets (`26` Icons)

#### Occupation — ANZSCO Release 1 (`svgs/occupation/` — 6 icons)

| ANZSCO Code | Official Occupation Title | SVG File | Visual Motif |
|---:|---|---|---|
| `441312` | Police Officer | `441312_police_officer.svg` | Peaked Australian police cap (Sillitoe chequered band & `#DC4C2E` 7-point star) + chest badge |
| `139113` | Commissioned or Senior Police Officers | `139113_commissioned_or_senior_police_officers.svg` | Braided visor cap, `#DC4C2E` shoulder rank epaulettes with pips & upper-right command star |
| `441311` | Detective | `441311_detective.svg` | Plain-clothes tailored suit & tie + `#DC4C2E` magnifying glass over scalloped detective shield |
| `442217` | Security Officer | `442217_security_officer.svg` | Bare-headed uniform bust with shoulder radio mic + `#DC4C2E` protective keyhole shield |
| `442299` | Security Officers and Guards (NEC) | `442299_security_officers_and_guards_nec.svg` | Scaled lower-left Security Officer bust & shield + upper-right slate `...` pill |
| `5` | Clerical and Administration Workers | `5_clerical_and_administration_workers.svg` | Neutral office worker bust behind open laptop & `#DC4C2E` tabbed administration folder |

#### Gender (`svgs/gender/` — 3 icons)

| Code | Gender Title | SVG File | Visual Motif |
|---|---|---|---|
| `M` | Male | `M_male.svg` | Locked neutral ring (`#FDE8E1` aura) + `#DC4C2E` upper-right Mars arrow |
| `F` | Female | `F_female.svg` | Locked neutral ring (`#FDE8E1` aura) + `#DC4C2E` lower Venus cross |
| `X` | Non-Binary | `X_non_binary.svg` | Locked neutral ring (`#FDE8E1` aura) + `#DC4C2E` geometric 6-point asterisk |

#### Payment Types (`svgs/payment_types/` — 6 icons)

| Code | Payment Type Title | SVG File | Visual Motif |
|---|---|---|---|
| `INCAPACITY` | Incapacity (Time off Work) | `INCAPACITY_incapacity.svg` | Calendar grid with `#DC4C2E` time-off span bar + lower-right `$` coin |
| `MEDICAL` | Medical Expenses | `MEDICAL_medical_expenses.svg` | Medical kit briefcase with bold `#DC4C2E` cross + lower-right `$` coin |
| `LEGAL` | Legal Expenses | `LEGAL_legal_expenses.svg` | Classical scales of justice with `#DC4C2E` weighing pans + lower-right `$` coin |
| `REHAB` | Rehabilitation Expenses | `REHAB_rehabilitation_expenses.svg` | Neutral stepping recovery figure with upward `#DC4C2E` arrow + lower-right `$` coin |
| `TRAVEL` | Travel Expenses | `TRAVEL_travel_expenses.svg` | Compact passenger car + curved dashed route + `#DC4C2E` destination pin |
| `OTHER` | Other Expenses | `OTHER_other_expenses.svg` | Itemised paper receipt with `#DC4C2E` total bar + upper-right slate `...` pill |

#### KPI Measures (`svgs/kpi_measures/` — 9 icons)

| Code | KPI Measure Title | SVG File | Visual Motif |
|---|---|---|---|
| `RECEIVED` | Received or Lodged Claims | `RECEIVED_received_or_lodged_claims.svg` | Claim form entering open inbox tray beneath `#DC4C2E` downward arrival arrow |
| `OPEN` | Open Claims | `OPEN_open_claims.svg` | Locked claim document paired with active `#DC4C2E` segmented circular progress ring |
| `ACCEPTED` | Accepted Claims | `ACCEPTED_accepted_claims.svg` | Locked claim document stamped with solid `#DC4C2E` checkmark badge |
| `INCURRED` | Incurred Costs | `INCURRED_incurred_costs.svg` | Stacked isometric coins crowned by bold `#DC4C2E` top coin (`$`) |
| `OUTSTANDING` | Outstanding Liabilities | `OUTSTANDING_outstanding_liabilities.svg` | Coin stack projecting via dashed `#DC4C2E` arc through upper-right future clock horizon |
| `NWE` | Normal Weekly Earnings | `NWE_normal_weekly_earnings.svg` | Banknote/payslip above 7-segment horizontal weekly bar (5 weekdays `#DC4C2E`) |
| `WEEKS` | Incapacity Weeks Determined or Paid | `WEEKS_incapacity_weeks.svg` | Monthly calendar grid with one full week row highlighted in `#DC4C2E` inside `#FDE8E1` band |
| `TIMELINESS` | Timeliness to Lodgement | `TIMELINESS_timeliness_to_lodgement.svg` | Stopwatch dial above Injury-to-Lodgement `#DC4C2E` elapsed-delay span & flag |
| `RTW` | Return to Work Rate | `RTW_return_to_work_rate.svg` | Workplace briefcase centered inside clockwise `#DC4C2E` circular return-arrow band |

#### Other UI (`svgs/other_ui/` — 2 icons)

| Code | Element Title | SVG File | Visual Motif |
|---|---|---|---|
| `AGE` | Age Cohort | `AGE_age_cohort.svg` | Three graduated-stature neutral human busts (`#DC4C2E` primary foreground center) |
| `PTSD` | PTSD Ribbon (Teal) | `PTSD_ptsd_ribbon_teal.svg` | Folded awareness ribbon in protected Classic Awareness Teal (`#0D9488` / `#0F766E` / `#CCFBF1`) |

---

## Quick Start

### Option 0: Zero-Install (Interactive Gallery & GitHub Releases)

- **Browse & download individual icons (Marketing, Comms & Analysts):** Open the **[Interactive Icon Gallery](https://crmorton.github.io/au-whs-icons/)** to search all 237 icons by code or keyword, preview any of the 9 themes (or build a custom palette & click **Export Theme JSON**), toggle frameless icons, download themed `.svg` / `512px` `.png` files, or copy a Power BI `svg-utf8` URI in one click.
- **Download versioned release ZIPs:** Grab the latest release from **[GitHub Releases](https://github.com/crmorton/au-whs-icons/releases)**:
  - `*-canonical-source.zip` — Raw `svgs/` + `manifest.json` + `themes/theme.schema.json` *(for enterprise Databricks / SharePoint mirroring)*
  - `*-bi-tables.zip` — Pre-built TOOCS (`235` rows) & Auxiliary (`26` rows) `.csv` / Power Query `.m` tables in `svg-utf8` and `png-base64`
  - `*-media-packs.zip` — Framed & transparent `.svg` + `256px` `.png` packs for all bundled themes

### Option 1: Docker (Recommended for Local Builds — Includes PNG Contact Sheets & Media Packs)

Build the image once:

```bash
docker build -t au-whs-icons .
```

Run the build and render pipeline for a single suite, media pack, or theme showcase:

```bash
# Single suite with 128px + 32px PNG contact sheets (macOS / Linux / Git Bash)
docker run --rm -v "$(pwd):/app" au-whs-icons \
  --svg-dir svgs/occupation --out-dir output/occupation

# Export a themed Marketing / SharePoint media pack (framed + transparent SVGs & 256px PNGs)
docker run --rm -v "$(pwd):/app" au-whs-icons \
  --export-media --theme themes/comcare_blue.json --out-dir output/media_comcare_blue

# Regenerate GitHub Theme Showcase PNGs (Default + all themes/*.json)
docker run --rm -v "$(pwd):/app" au-whs-icons \
  --render-themes --out-dir themes/previews

# Windows PowerShell
docker run --rm -v "${PWD}:/app" au-whs-icons `
  --svg-dir svgs/agency_sub --out-dir output/agency_sub
```

### Option 2: Local Python

No third-party packages are required to validate SVGs, build the interactive gallery, generate HTML previews, and export Power BI–ready `svg-utf8` CSV & Power Query `.m` files:

```bash
# Consolidated 235-row TOOCS master (all 10 suites + 20 mirrors + 4 split slash aliases)
python build_toocs_icons.py --build-master

# Consolidated 26-row Auxiliary master (ANZSCO + Auxiliary sets, framed + transparent URIs)
python build_toocs_icons.py --build-auxiliary

# Local interactive icon gallery (open docs/index.html in any browser)
python build_toocs_icons.py --build-gallery --out-dir docs

# Single-suite export
python build_toocs_icons.py --svg-dir svgs/agency_major --out-dir output/agency_major
```

To also generate PNG contact sheets, `--render-themes`, `256px` media PNGs, or `--format png-base64` locally, install `cairosvg` and `pillow` (requires system Cairo libraries):

```bash
pip install cairosvg pillow
```

### Theming & CLI Options

Apply any JSON brand theme preset, override individual tokens, switch export formats, or strip the rounded card background without modifying source SVGs:

```bash
# Export all 235 TOOCS rows & 26 Auxiliary rows in Comcare Signature Navy & Blue
python build_toocs_icons.py --build-master --theme themes/comcare_blue.json --out-dir output/master_comcare_blue
python build_toocs_icons.py --build-auxiliary --theme themes/comcare_blue.json --out-dir output/auxiliary_comcare_blue

# Export a single suite with custom accent (auto-derives soft halo #FDE8E1) and frameless background
python build_toocs_icons.py \
  --svg-dir svgs/kpi_measures \
  --out-dir output/kpi_measures_blue \
  --accent "#0066B3" \
  --transparent
```

Available flags:

| Flag | Default | Description |
|---|---|---|
| `--manifest` | `manifest.json` | Path to declarative suite, mirror, alias & token contract |
| `--build-master` | `False` | Export consolidated 235-row TOOCS master CSV, Power Query `.m`, and HTML preview |
| `--build-auxiliary` | `False` | Export consolidated 26-row Auxiliary master CSV, `.m`, and HTML (framed + transparent URIs) |
| `--export-media` | `False` | Export themed framed + transparent `.svg` & `.png` folders + `media_index.csv` for Marketing/SharePoint |
| `--media-png-sizes` | `256` | PNG pixel size(s) generated during `--export-media` (requires `cairosvg`) |
| `--build-gallery` | `False` | Build zero-backend interactive GitHub Pages gallery (`docs/index.html`) |
| `--render-themes` | `False` | Render combined & individual theme palette showcase PNGs for GitHub `THEMES.md` |
| `--format` | `svg-utf8` | Data URI encoding: `svg-utf8` *(Power BI default)*, `png-base64` *(128px raster fallback)*, or `svg-base64` |
| `--png-size` | `128` | Pixel dimensions when using `--format png-base64` |
| `--no-split-slash` | `False` | Disable emitting separate split rows (`34`/`35`, `73`/`74`) during `--build-master` |
| `--svg-dir` | `svgs` | Input folder containing `<CODE>_<slug>.svg` files (single-suite mode) |
| `--svgs-root` | `svgs` | Root folder containing suite subfolders (`--build-master`, `--build-auxiliary`, `--export-media`, `--build-gallery`, `--render-themes`) |
| `--themes-dir` | `themes` | Folder containing `*.json` theme presets (`--render-themes`, `--build-gallery`) |
| `--out-dir` | *(mode default)* | Output folder (`output/`, `output/master/`, `output/auxiliary/`, `output/media_<theme>/`, `docs/`, or `themes/previews/`) |
| `--prefix` | *(inferred)* | Output filename prefix for `.csv` and `.m` exports |
| `--code-col` | *(inferred)* | Code column name in single-suite `.csv` and `.m` tables |
| `--title-col` | *(inferred)* | Title column name in single-suite `.csv` and `.m` tables |
| `--title` | *(inferred)* | Header title for HTML & PNG contact sheets |
| `--per-page` | `16` | Maximum icons per paginated PNG contact sheet |
| `--theme` | `None` | Path to JSON theme preset (e.g. `themes/comcare_blue.json`, `themes/worksafe_vic_amber.json`) |
| `--primary` | `#1E293B` | Override primary ink hex colour |
| `--secondary` | `#64748B` | Override secondary ink hex colour |
| `--accent` | `#DC4C2E` | Override focal accent hex colour (auto-tints `#FDE8E1` unless `--accent-tint` is set) |
| `--accent-tint` | `#FDE8E1` | Override soft accent halo hex colour explicitly |
| `--transparent` | `False` | Strips `<rect id="card-bg" .../>` for frameless transparent icons |

---

## Generated Outputs

| Output Location | Artefacts | Purpose |
|---|---|---|
| `output/master/` | `toocs_icons_master.csv`, `toocs_icons_master.m`, `preview_master.html` | Single consolidated **235-row** TOOCS lookup (all 10 suites, `I`/`D`/`P` Nature Classes, 20 parent mirrors, and split `34`/`35`/`73`/`74` aliases pre-expanded) |
| `output/auxiliary/` | `auxiliary_icons_master.csv`, `auxiliary_icons_master.m`, `preview_auxiliary.html` | Single consolidated **26-row** ANZSCO + Auxiliary lookup with both framed `IconDataUri` and frameless `IconDataUriTransparent` columns |
| `output/media_<theme>/` | `svg_framed/`, `svg_transparent/`, `png_framed_256px/`, `png_transparent_256px/`, `media_index.csv` | Ready-to-use themed media library for Marketing, Comms, Education & SharePoint |
| `docs/index.html` | Single-file interactive web app | Zero-backend GitHub Pages icon browser with search, live theme switcher, custom colour pickers, SVG/PNG downloads & Power BI URI copy |
| `output/<suite>/` | `preview.html`, `preview_contact_sheet*.png`, `*.csv`, `*.m` | Per-suite visual review sheets (`128px` + `32px` previews) and single-suite Power BI exports |
| `themes/previews/` | `themes_comparison_sheet.png`, `theme_<slug>.png` | Committed GitHub-ready side-by-side brand palette and live icon comparison boards |

---

## Power BI Semantic Model & Databricks Integration

1. **Power BI SVG Format (`data:image/svg+xml;utf8,...`)**
   - Power BI Desktop and Power BI Service reject `data:image/svg+xml;base64,...` in native visuals (rendering blank). `build_toocs_icons.py` therefore defaults to **`--format svg-utf8`**, which strips `<title>`/`role`/`aria-label`/`id="card-bg"`, strictly preserves `<clipPath>` & `<linearGradient>` `id`s, switches `"` → `'`, and URL-encodes `%` → `%25`, `#` → `%23`, and `&` → `%26`.
   - For PDF/PowerPoint export or legacy visual fallbacks, pass `--format png-base64` (via Docker) to emit `128×128` raster `data:image/png;base64,...` URIs under the exact same `IconDataUri` column name.

2. **Ingest Consolidated Master Lookups (Databricks Medallion or Power Query)**
   - **Enterprise / Databricks Unity Catalog (Recommended):** Mirror `*-canonical-source.zip` (`svgs/` + `manifest.json`) and your agency's 1–3 theme JSONs into a Bronze UC Volume, apply theming and `svg-utf8` encoding in Silver via a lightweight Unity Catalog Python scalar UDF, store the long-format themed lookup in Gold Core, and `LEFT JOIN` / pivot into your denormalised Gold dimension views (`DimMechanism`, `DimNatureOfInjury`, `DimBodilyLocation`, `DimAgencyOfInjury`, `DimBreakdownAgency`). Alternatively, load `toocs_icons_master.csv` (`235` rows) and `auxiliary_icons_master.csv` (`26` rows) directly into a Databricks Gold reference table.
   - **Self-Contained Power BI Staging:** Paste `toocs_icons_master.m` / `auxiliary_icons_master.m` into disabled-load staging queries (`Enable Load = False`) and merge `IconDataUri` onto each imported Databricks dimension via `Table.NestedJoin` + `Table.Buffer`.

3. **Hybrid Modeling Pattern (Materialised Columns + Dynamic Drill-Down / Theme-Switching DAX)**
   - **Materialised physical columns:** Store `MajorGroupIconUrl`, `SubMajorGroupIconUrl`, etc. directly on each denormalised leaf-grain dimension table. VertiPaq dictionary encoding keeps even a 3-theme footprint under **~2 MB** while enabling native **Button Slicers**, **Tables**, and **New Card** visuals.
   - **Dynamic Matrix drill-down & runtime theme switching:** Add one `ISINSCOPE` + `SWITCH` DAX measure per dimension (set **Data category = Image URL**) so a single icon column automatically switches both hierarchy level (Major → Sub-Major) and active brand theme from a disconnected `DimTheme` slicer.
   - **Frameless KPI Cards:** Bind **`IconDataUriTransparent`** from `auxiliary_icons_master` onto Power BI **New Card** KPI tiles to avoid double card borders.

4. **Configure Image URL Data Category & Safeguards**
   - Set **Data category** of every `IconDataUri` / `*IconUrl` column (and dynamic icon DAX measure) to **Image URL**, with **Summarize by = Don't summarize**:
     ```tmdl
     column MajorGroupIconUrl
         dataType: string
         dataCategory: ImageUrl
         summarizeBy: none
         displayFolder: Icons
     ```
   - Always keep TOOCS and ANZSCO codes as **`text`** (preserving leading zeros such as `01`, `02`, composite codes `34/35`, `73/74`, and text codes `I`, `D`, `P`, `F1`, `H2`, `702`).
   - Recommended Power BI image dimensions: **`28×28 px`–`32×32 px`** in Table/Matrix **Format Visual → Image size**; **`40×40 px`–`64×64 px`** for Button Slicers and New Card visuals.
   - **Character limit safeguard:** Power BI enforces a `32,766`-character limit per text cell. `build_toocs_icons.py` validates every exported URI against this ceiling (all 237 `svg-utf8` icons range between ~`570` and `3,900` characters).

---

## Expanding to Additional TOOCS Minor Groups, Occupations or Themes

Follow the established workflow when extending to additional **TOOCS Minor Groups** (e.g. `460`–`469` Hand/Fingers/Thumb, Agency Minor Groups), additional **ANZSCO/OSCA Occupations**, or new jurisdiction themes:

1. **Blueprint:** Define a complete visual motif table aligned with the 8 semantic tokens and standardised modifier badge grammar above.
2. **Concept Exploration (`design/`):** For dense or closely related sets, generate `3:2` (or `1:1` for `3×3`) visual comparison sheets first and archive them in `design/` before coding paths.
3. **Batch SVG Authoring (`svgs/<new_suite>/`):** Author clean `64×64` SVGs named `<CODE>_<slug>.svg` (using `-` in place of `/` for composite codes) with `<title>` and `aria-label`, and register any new folder/mirror rules in `manifest.json`.
4. **Render & Visual QA:** Run `docker run --rm -v "$(pwd):/app" au-whs-icons --svg-dir svgs/<new_suite> --out-dir output/<new_suite>` and inspect both `128px` and `32px` previews before cutting a new release tag.

---

## License & Attribution

- **License:** Released under the **[MIT License](LICENSE)**. See **[`NOTICE`](NOTICE)** for independent-project and non-endorsement terms.
- **Classification References:** Injury classification codes, titles, and coding guidelines are based on Safe Work Australia's **Type of Occurrence Classification System (TOOCS)**; occupation codes align with the Australian Bureau of Statistics **ANZSCO** classification. Optional brand theme presets under `themes/` reproduce public colour tokens only and do not include third-party logos, government crests, or trademarks. Verify alignment with the specific classification editions mandated by your jurisdiction/regulator.
