#!/usr/bin/env python3
"""
au-whs-icons — Manifest-driven validation, theming, rendering, media pack export,
GitHub Pages gallery builder, and Power BI–ready export pipeline.

Examples:
    # Single-suite export + PNG contact sheets
    python build_toocs_icons.py --svg-dir svgs/agency_sub --out-dir output/agency_sub

    # Consolidated TOOCS master (235 rows: 211 direct + 20 mirrors + 4 split slash codes)
    python build_toocs_icons.py --build-master

    # Consolidated Auxiliary master (26 rows, framed + transparent URIs)
    python build_toocs_icons.py --build-auxiliary

    # Marketing / SharePoint media pack (themed .svg + transparent .svg + 256px .png)
    python build_toocs_icons.py --export-media --theme themes/worksafe_vic_amber.json --out-dir output/media_worksafe_amber

    # GitHub Pages interactive gallery (zero-backend single HTML app)
    python build_toocs_icons.py --build-gallery --out-dir docs

    # GitHub Theme Comparison PNGs (requires Docker / CairoSVG + Pillow)
    docker run --rm -v "$(pwd):/app" au-whs-icons --render-themes --out-dir themes/previews
"""

from __future__ import annotations

import argparse
import base64
import csv
import html
import io
import json
import math
import re
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path

POWER_BI_MAX_TEXT_LEN = 32766
SVG_NS = "{http://www.w3.org/2000/svg}"
HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")

# Fallback defaults if manifest.json is not present
DEFAULT_SEMANTIC_TOKENS: list[tuple[str, str]] = [
    ("#1E293B", "Primary"),
    ("#64748B", "Secondary"),
    ("#94A3B8", "Mid Fill"),
    ("#E2E8F0", "Light Fill"),
    ("#DC4C2E", "Accent"),
    ("#FDE8E1", "Halo Tint"),
    ("#F8FAFC", "Card BG"),
    ("#CBD5E1", "Border"),
]

DEFAULT_THEME_SAMPLE_ICONS: list[tuple[tuple[str, ...], str, str]] = [
    (("mechanism_major", "mechanism"), "0_*.svg", "Mech 0"),
    (("nature_sub",), "H2_*.svg", "NOI H2"),
    (("bodily_major",), "3_*.svg", "Loc 3"),
    (("agency_sub",), "15_*.svg", "Agy 15"),
    (("agency_sub",), "34_*.svg", "Agy 34"),
    (("agency_sub",), "23_*.svg", "Agy 23"),
]

DEFAULT_MASTER_SUITES: list[dict] = [
    {"folders": ("mechanism_major", "mechanism"), "domain": "Mechanism", "level": "Major"},
    {"folders": ("mechanism_sub",), "domain": "Mechanism", "level": "SubMajor"},
    {
        "folders": ("nature_class",),
        "domain": "Nature",
        "level": "Class",
        "code_overrides": {"0": "I", "1": "D", "2": "P"},
    },
    {"folders": ("nature_major",), "domain": "Nature", "level": "Major"},
    {"folders": ("nature_sub",), "domain": "Nature", "level": "SubMajor"},
    {"folders": ("nature_mh_minor",), "domain": "Nature", "level": "Minor"},
    {"folders": ("bodily_major",), "domain": "BodilyLocation", "level": "Major"},
    {"folders": ("bodily_sub",), "domain": "BodilyLocation", "level": "SubMajor"},
    {"folders": ("agency_major",), "domain": "Agency", "level": "Major"},
    {"folders": ("agency_sub",), "domain": "Agency", "level": "SubMajor"},
]

DEFAULT_AUXILIARY_SUITES: list[dict] = [
    {"folders": ("payment_types", "payments"), "domain": "PaymentType", "level": "Category"},
    {"folders": ("occupation", "occupations", "occupation_anzsco"), "domain": "Occupation", "level": "ANZSCO"},
    {"folders": ("kpi_measures", "kpi", "kpis"), "domain": "KPIMeasure", "level": "Measure"},
    {"folders": ("gender", "genders"), "domain": "Gender", "level": "Category"},
    {"folders": ("other_ui", "other"), "domain": "OtherUI", "level": "Element"},
]

DEFAULT_PARENT_MIRRORS: list[tuple[str, str, str, str, str]] = [
    ("Nature", "SubMajor", "A1", "Major", "A"),
    ("Nature", "SubMajor", "B1", "Major", "B"),
    ("Nature", "SubMajor", "C1", "Major", "C"),
    ("Nature", "SubMajor", "D1", "Major", "D"),
    ("Nature", "SubMajor", "E1", "Major", "E"),
    ("Nature", "SubMajor", "G1", "Major", "G"),
    ("Nature", "SubMajor", "I1", "Major", "I"),
    ("Nature", "SubMajor", "J1", "Major", "J"),
    ("Nature", "SubMajor", "K1", "Major", "K"),
    ("Nature", "SubMajor", "L1", "Major", "L"),
    ("Nature", "SubMajor", "M1", "Major", "M"),
    ("Nature", "SubMajor", "N1", "Major", "N"),
    ("Nature", "SubMajor", "O1", "Major", "O"),
    ("Nature", "SubMajor", "P1", "Major", "P"),
    ("Nature", "SubMajor", "Q1", "Major", "Q"),
    ("Nature", "SubMajor", "R1", "Major", "R"),
    ("BodilyLocation", "SubMajor", "21", "Major", "2"),
    ("BodilyLocation", "SubMajor", "80", "Major", "8"),
    ("BodilyLocation", "SubMajor", "90", "Major", "9"),
    ("Agency", "SubMajor", "99", "Major", "9"),
]

DOMAIN_SORT_ORDER = {"Mechanism": 1, "Nature": 2, "BodilyLocation": 3, "Agency": 4}
AUX_DOMAIN_SORT_ORDER = {"PaymentType": 1, "Occupation": 2, "KPIMeasure": 3, "Gender": 4, "OtherUI": 5}
LEVEL_SORT_ORDER = {"Class": 1, "Major": 2, "SubMajor": 3, "Minor": 4}
NATURE_CLASS_SORT_ORDER = {"I": "1_I", "D": "2_D", "P": "3_P"}
GENDER_SORT_ORDER = {"M": "1_M", "F": "2_F", "X": "3_X"}


def load_manifest(manifest_path: Path) -> dict:
    """Load suite/mirror/token rules from manifest.json, falling back to built-in defaults."""
    if not manifest_path.exists():
        return {
            "project": "au-whs-icons",
            "version": "1.0.0",
            "semantic_tokens": DEFAULT_SEMANTIC_TOKENS,
            "theme_sample_icons": DEFAULT_THEME_SAMPLE_ICONS,
            "toocs_suites": DEFAULT_MASTER_SUITES,
            "auxiliary_suites": DEFAULT_AUXILIARY_SUITES,
            "parent_mirrors": DEFAULT_PARENT_MIRRORS,
            "split_slash_codes": True,
        }

    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    semantic_tokens = [
        (normalize_hex(t["hex"]), str(t["role"]))
        for t in raw.get("semantic_tokens", [])
    ] or DEFAULT_SEMANTIC_TOKENS

    theme_samples = [
        (tuple(s["folders"]), str(s["pattern"]), str(s["label"]))
        for s in raw.get("theme_sample_icons", [])
    ] or DEFAULT_THEME_SAMPLE_ICONS

    toocs_suites = [
        {
            "folders": tuple(s["folders"]),
            "domain": str(s["domain"]),
            "level": str(s["level"]),
            "code_overrides": dict(s.get("code_overrides", {})),
        }
        for s in raw.get("toocs_suites", [])
    ] or DEFAULT_MASTER_SUITES

    aux_suites = [
        {
            "folders": tuple(s["folders"]),
            "domain": str(s["domain"]),
            "level": str(s["level"]),
            "code_overrides": dict(s.get("code_overrides", {})),
        }
        for s in raw.get("auxiliary_suites", [])
    ] or DEFAULT_AUXILIARY_SUITES

    parent_mirrors = [
        (
            str(m["domain"]),
            str(m["target_level"]),
            str(m["target_code"]),
            str(m["source_level"]),
            str(m["source_code"]),
        )
        for m in raw.get("parent_mirrors", [])
    ] or DEFAULT_PARENT_MIRRORS

    return {
        "project": str(raw.get("project", "au-whs-icons")),
        "version": str(raw.get("version", "1.0.0")),
        "semantic_tokens": semantic_tokens,
        "theme_sample_icons": theme_samples,
        "toocs_suites": toocs_suites,
        "auxiliary_suites": aux_suites,
        "parent_mirrors": parent_mirrors,
        "split_slash_codes": bool(raw.get("split_slash_codes", True)),
    }


def resolve_suite_folder(svgs_root: Path, candidates: tuple[str, ...]) -> Path:
    """Resolve the first existing suite folder from a tuple of candidate directory names."""
    for name in candidates:
        candidate = svgs_root / name
        if candidate.exists():
            return candidate
    expected = ", ".join(str(svgs_root / c) for c in candidates)
    raise FileNotFoundError(f"Could not find suite directory (checked: {expected})")


def normalize_hex(color: str) -> str:
    """Validate and normalize a 6-digit hex colour string (#RRGGBB)."""
    cleaned = color.strip()
    if not HEX_COLOR_RE.match(cleaned):
        raise ValueError(f"Invalid hex colour '{color}'. Expected 6-digit format such as '#DC4C2E'.")
    return cleaned.upper()


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = normalize_hex(hex_color).lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def tint_hex(hex_color: str, strength: float = 0.14) -> str:
    """Blend a hex colour toward white (e.g. 14% accent + 86% white) for soft halos."""
    r, g, b = hex_to_rgb(hex_color)
    tr = round(r * strength + 255 * (1 - strength))
    tg = round(g * strength + 255 * (1 - strength))
    tb = round(b * strength + 255 * (1 - strength))
    return f"#{tr:02X}{tg:02X}{tb:02X}"


def load_theme_file(theme_path: Path) -> tuple[str, dict[str, str]]:
    """Load a JSON theme preset containing a 'tokens' dict (or flat token mapping)."""
    if not theme_path.exists():
        raise FileNotFoundError(f"Theme file does not exist: {theme_path}")

    raw = json.loads(theme_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Theme file must contain a JSON object: {theme_path}")

    if "tokens" in raw and isinstance(raw["tokens"], dict):
        name = str(raw.get("name") or theme_path.stem)
        raw_tokens = raw["tokens"]
    else:
        name = theme_path.stem
        raw_tokens = raw

    tokens = {normalize_hex(k): normalize_hex(v) for k, v in raw_tokens.items()}
    return name, tokens


def discover_themes(themes_dir: Path) -> list[dict]:
    """Discover Default + all non-schema JSON theme presets under themes_dir without duplicating default."""
    themes: list[dict] = []
    default_file = themes_dir / "default.json"

    if default_file.exists():
        t_name, t_tokens = load_theme_file(default_file)
        themes.append(
            {
                "slug": "default",
                "name": t_name,
                "source": f"{themes_dir.name}/{default_file.name}",
                "mapping": t_tokens,
            }
        )
    else:
        themes.append(
            {
                "slug": "default",
                "name": "Default — Neutral Slate & Vermilion",
                "source": "Built-in default tokens",
                "mapping": {},
            }
        )

    if themes_dir.exists():
        for theme_path in sorted(themes_dir.glob("*.json")):
            if theme_path.name.endswith(".schema.json") or theme_path.name == "default.json":
                continue
            t_name, t_tokens = load_theme_file(theme_path)
            themes.append(
                {
                    "slug": theme_path.stem,
                    "name": t_name,
                    "source": f"{themes_dir.name}/{theme_path.name}",
                    "mapping": t_tokens,
                }
            )
    return themes


def build_theme_mapping(
    primary: str | None = None,
    secondary: str | None = None,
    accent: str | None = None,
    accent_tint: str | None = None,
    theme_tokens: dict[str, str] | None = None,
) -> dict[str, str]:
    """Merge JSON theme tokens with CLI colour overrides (CLI flags take precedence)."""
    mapping: dict[str, str] = {}
    if theme_tokens:
        mapping.update({normalize_hex(k): normalize_hex(v) for k, v in theme_tokens.items()})
    if primary:
        mapping["#1E293B"] = normalize_hex(primary)
    if secondary:
        mapping["#64748B"] = normalize_hex(secondary)
    if accent:
        norm_accent = normalize_hex(accent)
        mapping["#DC4C2E"] = norm_accent
        if not accent_tint:
            mapping["#FDE8E1"] = tint_hex(norm_accent)
    if accent_tint:
        mapping["#FDE8E1"] = normalize_hex(accent_tint)
    return mapping


def apply_theme_overrides(
    svg_text: str,
    theme_mapping: dict[str, str] | None = None,
    transparent: bool = False,
) -> str:
    """Single-pass semantic colour token replacement + optional card container removal."""
    out = svg_text
    if transparent:
        out = re.sub(r'<rect[^>]*id="card-bg"[^>]*/?>\s*', "", out)
    if theme_mapping:
        pattern = re.compile("|".join(re.escape(k) for k in theme_mapping), flags=re.IGNORECASE)
        out = pattern.sub(lambda m: theme_mapping[m.group(0).upper()], out)
    return out


def minify_svg(svg_text: str) -> str:
    """Remove comments and inter-tag whitespace for compact strings."""
    cleaned = re.sub(r"<!--.*?-->", "", svg_text, flags=re.DOTALL)
    cleaned = re.sub(r">\s+<", "><", cleaned.strip())
    return cleaned


def to_svg_utf8_data_uri(svg_text: str) -> str:
    """Encode SVG as Power BI–compatible data:image/svg+xml;utf8 URI (preserving clipPath/gradient IDs)."""
    cleaned = re.sub(r"<!--.*?-->", "", svg_text, flags=re.DOTALL)
    cleaned = re.sub(r"<title>.*?</title>", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r'\s+(?:role|aria-label)="[^"]*"', "", cleaned)
    cleaned = cleaned.replace(' id="card-bg"', "")
    cleaned = re.sub(r">\s+<", "><", cleaned.strip())
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = cleaned.replace('"', "'")
    # Encode '%' first so gradient offsets like offset='100%' remain valid in Power BI Service
    cleaned = cleaned.replace("%", "%25").replace("#", "%23").replace("&", "%26")
    return f"data:image/svg+xml;utf8,{cleaned}"


def to_svg_base64_data_uri(svg_text: str) -> str:
    minified = minify_svg(svg_text)
    encoded = base64.b64encode(minified.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def to_png_base64_data_uri(svg_text: str, png_size: int = 128) -> str:
    try:
        import cairosvg
    except ImportError as exc:
        raise ImportError(
            "Format 'png-base64' requires cairosvg (run via Docker or `pip install cairosvg`)."
        ) from exc
    png_bytes = cairosvg.svg2png(
        bytestring=svg_text.encode("utf-8"),
        output_width=png_size,
        output_height=png_size,
    )
    encoded = base64.b64encode(png_bytes).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def to_icon_data_uri(svg_text: str, uri_format: str = "svg-utf8", png_size: int = 128) -> str:
    if uri_format == "svg-utf8":
        return to_svg_utf8_data_uri(svg_text)
    if uri_format == "png-base64":
        return to_png_base64_data_uri(svg_text, png_size=png_size)
    if uri_format == "svg-base64":
        return to_svg_base64_data_uri(svg_text)
    raise ValueError(f"Unsupported format: {uri_format}")


def extract_code_and_title(path: Path, root: ET.Element) -> tuple[str, str]:
    """Extract code (preserving leading zeros and slash codes like 73/74) and official title."""
    m_file = re.match(r"^([0-9A-Za-z-]+)_(.+)$", path.stem)
    file_code = m_file.group(1).replace("-", "/") if m_file else ""
    fallback_title = (
        m_file.group(2).replace("_", " ").capitalize()
        if m_file
        else path.stem.replace("_", " ").capitalize()
    )

    title_el = root.find(f"{SVG_NS}title")
    if title_el is None:
        title_el = root.find("title")

    code = file_code
    title = ""

    if title_el is not None and title_el.text:
        raw_title = title_el.text.strip()
        m_title = re.match(r"^([0-9A-Za-z/-]+)\s*[-–—]\s*(.+)$", raw_title)
        if m_title:
            code = m_title.group(1).strip() or code
            title = m_title.group(2).strip()
        else:
            title = raw_title

    if not title:
        title = (root.attrib.get("aria-label") or "").strip() or fallback_title

    if not code:
        code = path.stem

    return code, title


def discover_and_validate_svgs(
    svg_dir: Path,
    theme_mapping: dict[str, str] | None,
    transparent: bool,
    uri_format: str = "svg-utf8",
    png_size: int = 128,
) -> list[dict]:
    if not svg_dir.exists():
        raise FileNotFoundError(f"SVG directory does not exist: {svg_dir}")

    svg_files = sorted(svg_dir.glob("*.svg"))
    if not svg_files:
        raise FileNotFoundError(f"No .svg files found directly inside: {svg_dir}")

    records: list[dict] = []
    for path in svg_files:
        raw_svg = path.read_text(encoding="utf-8")
        themed_svg = apply_theme_overrides(raw_svg, theme_mapping, transparent)

        root = ET.fromstring(themed_svg)
        code, title = extract_code_and_title(path, root)

        data_uri = to_icon_data_uri(themed_svg, uri_format=uri_format, png_size=png_size)
        if len(data_uri) > POWER_BI_MAX_TEXT_LEN:
            raise ValueError(
                f"{path.name} exceeds Power BI's {POWER_BI_MAX_TEXT_LEN}-char column limit "
                f"({len(data_uri)} chars, format={uri_format})."
            )

        records.append(
            {
                "code": code,
                "title": title,
                "filename": path.name,
                "raw_svg": raw_svg,
                "svg": themed_svg,
                "data_uri": data_uri,
                "char_len": len(data_uri),
            }
        )

    records.sort(key=lambda r: (r["code"], r["filename"]))
    return records


def build_master_records(
    svgs_root: Path,
    manifest: dict,
    theme_mapping: dict[str, str] | None,
    transparent: bool,
    split_slash_codes: bool = True,
    uri_format: str = "svg-utf8",
    png_size: int = 128,
) -> list[dict]:
    """Discover all TOOCS suites from manifest, apply overrides, expand mirrors & split slash codes."""
    index: dict[tuple[str, str, str], dict] = {}
    master_rows: list[dict] = []

    for suite in manifest["toocs_suites"]:
        folder_path = resolve_suite_folder(svgs_root, suite["folders"])
        domain = suite["domain"]
        level = suite["level"]
        overrides: dict[str, str] = suite.get("code_overrides", {})

        suite_records = discover_and_validate_svgs(
            folder_path,
            theme_mapping,
            transparent,
            uri_format=uri_format,
            png_size=png_size,
        )
        for rec in suite_records:
            canonical_code = overrides.get(rec["code"], rec["code"])
            row = {
                "domain": domain,
                "level": level,
                "code": canonical_code,
                "title": rec["title"],
                "source_svg": f"{folder_path.name}/{rec['filename']}",
                "is_mirror": False,
                "data_uri": rec["data_uri"],
                "char_len": rec["char_len"],
            }
            key = (domain, level, canonical_code)
            if key in index:
                raise ValueError(f"Duplicate TOOCS master key detected: {key}")
            index[key] = row
            master_rows.append(row)

    for domain, target_level, target_code, source_level, source_code in manifest["parent_mirrors"]:
        src_key = (domain, source_level, source_code)
        if src_key not in index:
            raise KeyError(
                f"Mirror target ({domain}, {target_level}, {target_code}) references missing parent {src_key}"
            )
        src = index[src_key]
        target_key = (domain, target_level, target_code)
        if target_key in index:
            raise ValueError(f"Duplicate mirror key detected: {target_key}")

        mirror_row = {
            "domain": domain,
            "level": target_level,
            "code": target_code,
            "title": src["title"],
            "source_svg": src["source_svg"],
            "is_mirror": True,
            "data_uri": src["data_uri"],
            "char_len": src["char_len"],
        }
        index[target_key] = mirror_row
        master_rows.append(mirror_row)

    if split_slash_codes:
        composite_rows = [r for r in master_rows if "/" in r["code"]]
        for comp in composite_rows:
            for part in (p.strip() for p in comp["code"].split("/")):
                if not part:
                    continue
                part_key = (comp["domain"], comp["level"], part)
                if part_key in index:
                    continue
                split_row = {
                    "domain": comp["domain"],
                    "level": comp["level"],
                    "code": part,
                    "title": comp["title"],
                    "source_svg": comp["source_svg"],
                    "is_mirror": True,
                    "data_uri": comp["data_uri"],
                    "char_len": comp["char_len"],
                }
                index[part_key] = split_row
                master_rows.append(split_row)

    def sort_key(r: dict) -> tuple[int, int, str]:
        code_key = (
            NATURE_CLASS_SORT_ORDER.get(r["code"], r["code"])
            if r["domain"] == "Nature" and r["level"] == "Class"
            else r["code"]
        )
        return (
            DOMAIN_SORT_ORDER.get(r["domain"], 99),
            LEVEL_SORT_ORDER.get(r["level"], 99),
            code_key,
        )

    master_rows.sort(key=sort_key)
    return master_rows


def build_auxiliary_records(
    svgs_root: Path,
    manifest: dict,
    theme_mapping: dict[str, str] | None,
    transparent: bool,
    uri_format: str = "svg-utf8",
    png_size: int = 128,
) -> list[dict]:
    """Discover all auxiliary dashboard suites from manifest, emitting framed & transparent URIs."""
    seen: set[tuple[str, str, str]] = set()
    aux_rows: list[dict] = []

    for suite in manifest["auxiliary_suites"]:
        folder_path = resolve_suite_folder(svgs_root, suite["folders"])
        domain = suite["domain"]
        level = suite["level"]

        suite_records = discover_and_validate_svgs(
            folder_path,
            theme_mapping,
            transparent,
            uri_format=uri_format,
            png_size=png_size,
        )
        for rec in suite_records:
            transparent_svg = apply_theme_overrides(rec["raw_svg"], theme_mapping, transparent=True)
            transparent_uri = to_icon_data_uri(transparent_svg, uri_format=uri_format, png_size=png_size)
            if len(transparent_uri) > POWER_BI_MAX_TEXT_LEN:
                raise ValueError(
                    f"{rec['filename']} (transparent) exceeds Power BI's {POWER_BI_MAX_TEXT_LEN}-char limit "
                    f"({len(transparent_uri)} chars)."
                )

            key = (domain, level, rec["code"])
            if key in seen:
                raise ValueError(f"Duplicate auxiliary icon key detected: {key}")
            seen.add(key)

            aux_rows.append(
                {
                    "domain": domain,
                    "level": level,
                    "code": rec["code"],
                    "title": rec["title"],
                    "source_svg": f"{folder_path.name}/{rec['filename']}",
                    "data_uri": rec["data_uri"],
                    "data_uri_transparent": transparent_uri,
                    "char_len": rec["char_len"],
                    "char_len_transparent": len(transparent_uri),
                }
            )

    def aux_sort_key(r: dict) -> tuple[int, str]:
        code_key = (
            GENDER_SORT_ORDER.get(r["code"], r["code"])
            if r["domain"] == "Gender"
            else r["code"]
        )
        return (AUX_DOMAIN_SORT_ORDER.get(r["domain"], 99), code_key)

    aux_rows.sort(key=aux_sort_key)
    return aux_rows


def export_media_pack(
    svgs_root: Path,
    manifest: dict,
    out_dir: Path,
    theme_mapping: dict[str, str] | None,
    png_sizes: list[int],
) -> tuple[int, bool]:
    """Export themed framed + transparent SVGs and PNGs across all 15 suites for Marketing/SharePoint."""
    try:
        import cairosvg
        has_cairo = True
    except ImportError:
        cairosvg = None
        has_cairo = False

    all_suites = list(manifest["toocs_suites"]) + list(manifest["auxiliary_suites"])
    out_dir.mkdir(parents=True, exist_ok=True)
    index_rows: list[list[str]] = []
    exported_count = 0

    for suite in all_suites:
        folder_path = resolve_suite_folder(svgs_root, suite["folders"])
        suite_slug = folder_path.name
        domain = suite["domain"]
        level = suite["level"]
        overrides: dict[str, str] = suite.get("code_overrides", {})

        svg_framed_dir = out_dir / "svg_framed" / suite_slug
        svg_trans_dir = out_dir / "svg_transparent" / suite_slug
        svg_framed_dir.mkdir(parents=True, exist_ok=True)
        svg_trans_dir.mkdir(parents=True, exist_ok=True)

        for svg_path in sorted(folder_path.glob("*.svg")):
            raw_svg = svg_path.read_text(encoding="utf-8")
            framed_svg = apply_theme_overrides(raw_svg, theme_mapping, transparent=False)
            trans_svg = apply_theme_overrides(raw_svg, theme_mapping, transparent=True)

            root = ET.fromstring(framed_svg)
            code, title = extract_code_and_title(svg_path, root)
            canonical_code = overrides.get(code, code)

            (svg_framed_dir / svg_path.name).write_text(framed_svg, encoding="utf-8")
            (svg_trans_dir / svg_path.name).write_text(trans_svg, encoding="utf-8")

            if has_cairo and png_sizes:
                for sz in png_sizes:
                    png_f_dir = out_dir / f"png_framed_{sz}px" / suite_slug
                    png_t_dir = out_dir / f"png_transparent_{sz}px" / suite_slug
                    png_f_dir.mkdir(parents=True, exist_ok=True)
                    png_t_dir.mkdir(parents=True, exist_ok=True)

                    png_name = f"{svg_path.stem}.png"
                    cairosvg.svg2png(
                        bytestring=framed_svg.encode("utf-8"),
                        write_to=str(png_f_dir / png_name),
                        output_width=sz,
                        output_height=sz,
                    )
                    cairosvg.svg2png(
                        bytestring=trans_svg.encode("utf-8"),
                        write_to=str(png_t_dir / png_name),
                        output_width=sz,
                        output_height=sz,
                    )

            index_rows.append(
                [
                    domain,
                    level,
                    canonical_code,
                    title,
                    f"svg_framed/{suite_slug}/{svg_path.name}",
                    f"svg_transparent/{suite_slug}/{svg_path.name}",
                ]
            )
            exported_count += 1

    with (out_dir / "media_index.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["IconDomain", "Level", "Code", "Title", "FramedSvgPath", "TransparentSvgPath"])
        writer.writerows(index_rows)

    return exported_count, has_cairo


def build_interactive_gallery(
    svgs_root: Path,
    themes_dir: Path,
    manifest: dict,
    out_dir: Path,
) -> Path:
    """Build a zero-backend interactive GitHub Pages gallery (docs/index.html) grouped into TOOCS, ANZSCO & Auxiliary."""
    all_suites = list(manifest["toocs_suites"]) + list(manifest["auxiliary_suites"])
    icons_payload: list[dict] = []

    domain_meta = {
        "Mechanism": {"group": "TOOCS", "label": "Mechanism", "order": 1},
        "Nature": {"group": "TOOCS", "label": "Nature", "order": 2},
        "BodilyLocation": {"group": "TOOCS", "label": "Bodily Location", "order": 3},
        "Agency": {"group": "TOOCS", "label": "Agency", "order": 4},
        "Occupation": {"group": "ANZSCO", "label": "Occupation", "order": 5},
        "Gender": {"group": "Auxiliary", "label": "Gender", "order": 6},
        "PaymentType": {"group": "Auxiliary", "label": "Payment Type", "order": 7},
        "KPIMeasure": {"group": "Auxiliary", "label": "KPI Measure", "order": 8},
        "OtherUI": {"group": "Auxiliary", "label": "Other UI", "order": 9},
    }

    for suite in all_suites:
        folder_path = resolve_suite_folder(svgs_root, suite["folders"])
        domain = suite["domain"]
        level = suite["level"]
        overrides: dict[str, str] = suite.get("code_overrides", {})
        meta = domain_meta.get(domain, {"group": "Auxiliary", "label": domain, "order": 99})

        for svg_path in sorted(folder_path.glob("*.svg")):
            raw_svg = svg_path.read_text(encoding="utf-8")
            root = ET.fromstring(raw_svg)
            code, title = extract_code_and_title(svg_path, root)
            canonical_code = overrides.get(code, code)
            icons_payload.append(
                {
                    "group": meta["group"],
                    "domain": domain,
                    "domainLabel": meta["label"],
                    "domainOrder": meta["order"],
                    "level": level,
                    "suite": folder_path.name,
                    "code": canonical_code,
                    "title": title,
                    "filename": svg_path.name,
                    "svg": minify_svg(raw_svg),
                }
            )

    # Keep groups & domains in canonical order: TOOCS -> ANZSCO -> Auxiliary (Gender, Payment Type, KPI Measure, Other UI)
    icons_payload.sort(key=lambda ic: (ic["domainOrder"], LEVEL_SORT_ORDER.get(ic["level"], 99), ic["code"]))

    themes = discover_themes(themes_dir)
    semantic_tokens = [{"hex": h, "role": r} for h, r in manifest["semantic_tokens"]]

    gallery_data = {
        "project": manifest["project"],
        "version": manifest["version"],
        "semanticTokens": semantic_tokens,
        "themes": themes,
        "groups": [
            {"id": "TOOCS", "label": "TOOCS", "domains": ["Mechanism", "Nature", "BodilyLocation", "Agency"]},
            {"id": "ANZSCO", "label": "ANZSCO", "domains": ["Occupation"]},
            {"id": "Auxiliary", "label": "Auxiliary", "domains": ["Gender", "PaymentType", "KPIMeasure", "OtherUI"]},
        ],
        "domainLabels": {k: v["label"] for k, v in domain_meta.items()},
        "icons": icons_payload,
    }
    safe_json = json.dumps(gallery_data, separators=(",", ":")).replace("</", "<\\/")

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(manifest['project'])} — Australian WHS &amp; TOOCS Icon Gallery</title>
  <style>
    :root {{ --bg: #F8FAFC; --surface: #FFFFFF; --ink: #0F172A; --muted: #64748B; --border: #E2E8F0; --accent: #DC4C2E; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--ink); }}
    header {{ background: var(--surface); border-bottom: 1px solid var(--border); padding: 18px 24px; position: sticky; top: 0; z-index: 20; }}
    .wrap {{ max-width: 1280px; margin: 0 auto; }}
    .top-bar {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; margin-bottom: 12px; }}
    h1 {{ font-size: 20px; margin: 0; display: flex; align-items: center; gap: 10px; }}
    .ver {{ font-size: 12px; font-weight: 600; background: #F1F5F9; color: #334155; padding: 2px 8px; border-radius: 999px; }}
    .subtitle {{ color: var(--muted); font-size: 13px; margin: 2px 0 0; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
    input[type="search"], select {{ padding: 8px 12px; border: 1px solid #CBD5E1; border-radius: 8px; font-size: 13px; background: #FFFFFF; color: var(--ink); }}
    input[type="search"] {{ min-width: 240px; flex: 1; max-width: 340px; }}
    label.toggle {{ display: inline-flex; align-items: center; gap: 6px; font-size: 13px; color: #334155; cursor: pointer; padding: 6px 10px; border: 1px solid var(--border); border-radius: 8px; background: #F8FAFC; }}
    .btn {{ padding: 7px 11px; border: 1px solid #CBD5E1; border-radius: 8px; background: #FFFFFF; color: #1E293B; font-size: 12px; font-weight: 600; cursor: pointer; }}
    .btn:hover {{ background: #F1F5F9; }}
    .btn-primary {{ background: #1E293B; color: #FFFFFF; border-color: #1E293B; }}
    .btn-primary:hover {{ background: #334155; }}
    .filter-groups {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 12px; }}
    .group-cluster {{ display: inline-flex; flex-wrap: wrap; align-items: center; gap: 5px; padding: 4px 6px; border: 1px solid var(--border); border-radius: 12px; background: #F8FAFC; }}
    .pill {{ padding: 5px 10px; border-radius: 999px; border: 1px solid transparent; background: #FFFFFF; color: #475569; font-size: 12px; font-weight: 600; cursor: pointer; white-space: nowrap; box-shadow: 0 0 0 1px #E2E8F0; }}
    .pill:hover {{ background: #F1F5F9; color: #0F172A; }}
    .pill.group-pill {{ background: #E2E8F0; color: #1E293B; text-transform: uppercase; letter-spacing: 0.03em; font-size: 11px; box-shadow: none; }}
    .pill.group-pill:hover {{ background: #CBD5E1; }}
    .pill.active {{ background: #1E293B; color: #FFFFFF; box-shadow: none; }}
    .palette-bar {{ display: none; margin-top: 12px; padding: 12px; background: #F8FAFC; border: 1px solid var(--border); border-radius: 10px; flex-wrap: wrap; gap: 12px; align-items: center; }}
    .palette-bar.open {{ display: flex; }}
    .swatch {{ display: flex; align-items: center; gap: 6px; font-size: 11px; color: #334155; }}
    .swatch input[type="color"] {{ width: 26px; height: 26px; border: 1px solid #CBD5E1; border-radius: 6px; padding: 0; background: none; cursor: pointer; }}
    main {{ padding: 18px 24px 48px; }}
    .status {{ font-size: 13px; color: var(--muted); margin-bottom: 12px; display: flex; flex-wrap: wrap; gap: 8px; justify-content: space-between; align-items: center; }}
    .section-block {{ margin-bottom: 26px; }}
    .section-head {{ display: flex; align-items: baseline; gap: 8px; margin: 0 0 12px; padding-bottom: 6px; border-bottom: 1px solid var(--border); }}
    .section-badge {{ font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; padding: 2px 7px; border-radius: 6px; background: #E2E8F0; color: #334155; }}
    .section-title {{ font-size: 15px; font-weight: 700; color: #0F172A; margin: 0; }}
    .section-count {{ font-size: 12px; color: var(--muted); }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(236px, 1fr)); gap: 14px; }}
    .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; display: flex; flex-direction: column; gap: 10px; transition: border-color 0.15s; }}
    .card:hover {{ border-color: #94A3B8; }}
    .card-top {{ display: flex; gap: 12px; align-items: center; }}
    .preview {{ width: 64px; height: 64px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }}
    .preview img {{ width: 64px; height: 64px; display: block; }}
    .meta {{ min-width: 0; flex: 1; }}
    .code {{ font-size: 13px; font-weight: 700; color: var(--accent); }}
    .domain-tag {{ font-size: 11px; color: var(--muted); }}
    .title {{ font-size: 13px; font-weight: 500; line-height: 1.3; margin-top: 3px; word-break: break-word; }}
    .actions {{ display: flex; gap: 6px; margin-top: auto; padding-top: 8px; border-top: 1px solid #F1F5F9; }}
    .actions button {{ flex: 1; padding: 5px 6px; font-size: 11px; border: 1px solid var(--border); border-radius: 6px; background: #F8FAFC; color: #334155; cursor: pointer; font-weight: 600; white-space: nowrap; }}
    .actions button:hover {{ background: #E2E8F0; color: #0F172A; }}
    .toast {{ position: fixed; bottom: 20px; right: 20px; background: #0F172A; color: #FFFFFF; padding: 10px 16px; border-radius: 8px; font-size: 13px; opacity: 0; pointer-events: none; transition: opacity 0.2s; z-index: 50; }}
    .toast.show {{ opacity: 1; }}
    footer {{ text-align: center; padding: 24px; color: var(--muted); font-size: 12px; border-top: 1px solid var(--border); background: var(--surface); }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div class="top-bar">
        <div>
          <h1>{html.escape(manifest['project'])} <span class="ver">v{html.escape(manifest['version'])}</span></h1>
          <p class="subtitle">Open-source Australian WHS, TOOCS &amp; Workers Compensation SVG Icon Library (MIT License)</p>
        </div>
        <div class="controls">
          <input id="search" type="search" placeholder="Search code, title, or keyword (e.g. forklift, 73/74, PTSD)...">
          <select id="themeSelect" aria-label="Brand theme preset"></select>
          <label class="toggle"><input id="transparentToggle" type="checkbox"> Frameless</label>
          <button id="togglePalette" class="btn" type="button">Customise Palette</button>
        </div>
      </div>
      <div id="paletteBar" class="palette-bar"></div>
      <div id="filterGroups" class="filter-groups"></div>
    </div>
  </header>

  <main class="wrap">
    <div class="status">
      <span id="countLabel"></span>
      <span>Click any card action to download themed SVG/PNG (512px) or copy Power BI <code>svg-utf8</code> URI</span>
    </div>
    <div id="sections"></div>
  </main>

  <footer>
    Independent community open-source project (MIT License). Classifications aligned with Safe Work Australia TOOCS and ABS ANZSCO. Optional colour presets reproduce public palette hex tokens only and imply no agency endorsement.
  </footer>

  <div id="toast" class="toast"></div>
  <script id="gallery-data" type="application/json">{safe_json}</script>
  <script>
    const DATA = JSON.parse(document.getElementById("gallery-data").textContent);
    let filterMode = {{ type: "all", value: "All" }};
    let isTransparent = false;
    let currentTokens = {{}};

    function resetTokensFromTheme(slug) {{
      const theme = DATA.themes.find(t => t.slug === slug) || DATA.themes[0];
      currentTokens = {{}};
      DATA.semanticTokens.forEach(t => {{
        currentTokens[t.hex] = (theme.mapping && theme.mapping[t.hex]) || t.hex;
      }});
      renderPaletteInputs();
      renderSections();
    }}

    function applyTheme(rawSvg, tokens, transparent) {{
      let out = rawSvg;
      if (transparent) {{
        out = out.replace(/<rect[^>]*id="card-bg"[^>]*\\/?>\\s*/g, "");
      }}
      const keys = Object.keys(tokens);
      if (keys.length) {{
        const pat = new RegExp(keys.map(k => k.replace(/[.*+?^${{}}()|[\\]\\\\]/g, "\\\\$&")).join("|"), "gi");
        out = out.replace(pat, m => tokens[m.toUpperCase()] || m);
      }}
      return out;
    }}

    function toPbiUtf8Uri(svgStr) {{
      let c = svgStr.replace(/<!--.*?-->/gs, "")
        .replace(/<title>.*?<\\/title>/gs, "")
        .replace(/\\s+(?:role|aria-label)="[^"]*"/g, "")
        .replace(' id="card-bg"', "")
        .replace(/>\\s+</g, "><")
        .replace(/\\s+/g, " ")
        .trim()
        .replace(/"/g, "'")
        .replace(/%/g, "%25")
        .replace(/#/g, "%23")
        .replace(/&/g, "%26");
      return "data:image/svg+xml;utf8," + c;
    }}

    function showToast(msg) {{
      const el = document.getElementById("toast");
      el.textContent = msg;
      el.classList.add("show");
      clearTimeout(window.__toastTimer);
      window.__toastTimer = setTimeout(() => el.classList.remove("show"), 2000);
    }}

    function downloadBlob(blob, filename) {{
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }}

    function downloadPng(svgStr, filename, size = 512) {{
      const svgBlob = new Blob([svgStr], {{ type: "image/svg+xml;charset=utf-8" }});
      const url = URL.createObjectURL(svgBlob);
      const img = new Image();
      img.onload = () => {{
        const canvas = document.createElement("canvas");
        canvas.width = size;
        canvas.height = size;
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, size, size);
        canvas.toBlob(blob => {{
          downloadBlob(blob, filename);
          URL.revokeObjectURL(url);
        }}, "image/png");
      }};
      img.src = url;
    }}

    function renderPaletteInputs() {{
      const bar = document.getElementById("paletteBar");
      bar.innerHTML = "";
      DATA.semanticTokens.forEach(t => {{
        const wrap = document.createElement("label");
        wrap.className = "swatch";
        const inp = document.createElement("input");
        inp.type = "color";
        inp.value = currentTokens[t.hex];
        inp.addEventListener("input", e => {{
          currentTokens[t.hex] = e.target.value.toUpperCase();
          renderSections();
        }});
        const txt = document.createElement("span");
        txt.innerHTML = `<strong>${{t.role}}</strong><br><code>${{currentTokens[t.hex]}}</code>`;
        inp.addEventListener("input", e => {{
          txt.querySelector("code").textContent = e.target.value.toUpperCase();
        }});
        wrap.appendChild(inp);
        wrap.appendChild(txt);
        bar.appendChild(wrap);
      }});
      const exportBtn = document.createElement("button");
      exportBtn.className = "btn btn-primary";
      exportBtn.type = "button";
      exportBtn.textContent = "Export Theme JSON";
      exportBtn.addEventListener("click", () => {{
        const themeObj = {{
          $schema: "./theme.schema.json",
          name: "Custom Brand Theme",
          tokens: {{ ...currentTokens }}
        }};
        downloadBlob(new Blob([JSON.stringify(themeObj, null, 2)], {{ type: "application/json" }}), "custom_theme.json");
        showToast("Downloaded custom_theme.json");
      }});
      bar.appendChild(exportBtn);
    }}

    function setFilter(type, value) {{
      filterMode = {{ type, value }};
      document.querySelectorAll("#filterGroups .pill").forEach(btn => {{
        const match = btn.dataset.ftype === type && btn.dataset.fval === value;
        btn.classList.toggle("active", match);
      }});
      renderSections();
    }}

    function buildCard(ic) {{
      const themedSvg = applyTheme(ic.svg, currentTokens, isTransparent);
      const pbiUri = toPbiUtf8Uri(themedSvg);

      const card = document.createElement("div");
      card.className = "card";
      card.innerHTML = `
        <div class="card-top">
          <div class="preview"><img alt=""></div>
          <div class="meta">
            <div class="code"></div>
            <div class="domain-tag"></div>
            <div class="title"></div>
          </div>
        </div>
        <div class="actions">
          <button type="button" data-act="svg">SVG</button>
          <button type="button" data-act="png">PNG</button>
          <button type="button" data-act="pbi">Copy PBI</button>
        </div>
      `;
      card.querySelector("img").src = pbiUri;
      card.querySelector("img").alt = ic.title;
      card.querySelector(".code").textContent = ic.code;
      card.querySelector(".code").style.color = currentTokens["#DC4C2E"] || "#DC4C2E";
      card.querySelector(".domain-tag").textContent = `${{ic.group}} · ${{ic.level}}`;
      card.querySelector(".title").textContent = ic.title;

      card.querySelector('[data-act="svg"]').addEventListener("click", () => {{
        downloadBlob(new Blob([themedSvg], {{ type: "image/svg+xml" }}), ic.filename);
        showToast(`Downloaded ${{ic.filename}}`);
      }});
      card.querySelector('[data-act="png"]').addEventListener("click", () => {{
        downloadPng(themedSvg, ic.filename.replace(/\\.svg$/i, ".png"), 512);
        showToast(`Downloaded 512px PNG for ${{ic.code}}`);
      }});
      card.querySelector('[data-act="pbi"]').addEventListener("click", async () => {{
        try {{
          await navigator.clipboard.writeText(pbiUri);
          showToast(`Copied Power BI URI for ${{ic.code}} (${{pbiUri.length}} chars)`);
        }} catch {{
          showToast("Clipboard blocked — allow clipboard permissions");
        }}
      }});
      return card;
    }}

    function renderSections() {{
      const q = document.getElementById("search").value.trim().toLowerCase();
      const filtered = DATA.icons.filter(ic => {{
        if (filterMode.type === "group" && ic.group !== filterMode.value) return false;
        if (filterMode.type === "domain" && ic.domain !== filterMode.value) return false;
        if (!q) return true;
        return ic.code.toLowerCase().includes(q) ||
               ic.title.toLowerCase().includes(q) ||
               ic.group.toLowerCase().includes(q) ||
               ic.domainLabel.toLowerCase().includes(q) ||
               ic.level.toLowerCase().includes(q);
      }});

      document.getElementById("countLabel").textContent = `Showing ${{filtered.length}} of ${{DATA.icons.length}} icons`;
      const container = document.getElementById("sections");
      container.innerHTML = "";
      const frag = document.createDocumentFragment();

      // Group filtered icons by (group, domain) preserving canonical order
      const buckets = new Map();
      filtered.forEach(ic => {{
        const key = `${{ic.group}}::${{ic.domain}}`;
        if (!buckets.has(key)) {{
          buckets.set(key, {{ group: ic.group, domainLabel: ic.domainLabel, items: [] }});
        }}
        buckets.get(key).items.push(ic);
      }});

      buckets.forEach(bucket => {{
        const sec = document.createElement("section");
        sec.className = "section-block";
        sec.innerHTML = `
          <div class="section-head">
            <span class="section-badge"></span>
            <h2 class="section-title"></h2>
            <span class="section-count"></span>
          </div>
          <div class="grid"></div>
        `;
        sec.querySelector(".section-badge").textContent = bucket.group;
        sec.querySelector(".section-title").textContent = bucket.domainLabel;
        sec.querySelector(".section-count").textContent = `${{bucket.items.length}} icons`;
        const grid = sec.querySelector(".grid");
        bucket.items.forEach(ic => grid.appendChild(buildCard(ic)));
        frag.appendChild(sec);
      }});

      container.appendChild(frag);
    }}

    // Build grouped filter navigation bar
    const filterBar = document.getElementById("filterGroups");
    const allBtn = document.createElement("button");
    allBtn.type = "button";
    allBtn.className = "pill active";
    allBtn.dataset.ftype = "all";
    allBtn.dataset.fval = "All";
    allBtn.textContent = `All (${{DATA.icons.length}})`;
    allBtn.addEventListener("click", () => setFilter("all", "All"));
    filterBar.appendChild(allBtn);

    DATA.groups.forEach(grp => {{
      const grpItems = DATA.icons.filter(i => i.group === grp.id);
      if (!grpItems.length) return;

      const cluster = document.createElement("div");
      cluster.className = "group-cluster";

      const grpBtn = document.createElement("button");
      grpBtn.type = "button";
      grpBtn.className = "pill group-pill";
      grpBtn.dataset.ftype = "group";
      grpBtn.dataset.fval = grp.id;
      grpBtn.textContent = `${{grp.label}} (${{grpItems.length}})`;
      grpBtn.addEventListener("click", () => setFilter("group", grp.id));
      cluster.appendChild(grpBtn);

      grp.domains.forEach(dom => {{
        const cnt = DATA.icons.filter(i => i.domain === dom).length;
        if (!cnt) return;
        const domBtn = document.createElement("button");
        domBtn.type = "button";
        domBtn.className = "pill";
        domBtn.dataset.ftype = "domain";
        domBtn.dataset.fval = dom;
        domBtn.textContent = `${{DATA.domainLabels[dom] || dom}} (${{cnt}})`;
        domBtn.addEventListener("click", () => setFilter("domain", dom));
        cluster.appendChild(domBtn);
      }});

      filterBar.appendChild(cluster);
    }});

    // Init theme dropdown & toolbar controls
    const sel = document.getElementById("themeSelect");
    DATA.themes.forEach(t => {{
      const opt = document.createElement("option");
      opt.value = t.slug;
      opt.textContent = t.name;
      sel.appendChild(opt);
    }});
    sel.addEventListener("change", e => resetTokensFromTheme(e.target.value));
    document.getElementById("search").addEventListener("input", renderSections);
    document.getElementById("transparentToggle").addEventListener("change", e => {{
      isTransparent = e.target.checked;
      renderSections();
    }});
    document.getElementById("togglePalette").addEventListener("click", () => {{
      document.getElementById("paletteBar").classList.toggle("open");
    }});

    resetTokensFromTheme(DATA.themes[0].slug);
  </script>
</body>
</html>
"""
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "index.html"
    out_path.write_text(html_doc, encoding="utf-8")
    return out_path


def write_master_csv(records: list[dict], out_path: Path) -> None:
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "IconDomain",
                "HierarchyLevel",
                "TOOCSCode",
                "TOOCSTitle",
                "SourceSvgFile",
                "IsMirror",
                "IconDataUri",
                "DataUriCharLength",
            ]
        )
        for rec in records:
            writer.writerow(
                [
                    rec["domain"],
                    rec["level"],
                    rec["code"],
                    rec["title"],
                    rec["source_svg"],
                    "true" if rec["is_mirror"] else "false",
                    rec["data_uri"],
                    rec["char_len"],
                ]
            )


def write_master_powerquery_m(records: list[dict], out_path: Path) -> None:
    m_rows = []
    for rec in records:
        safe_domain = rec["domain"].replace('"', '""')
        safe_level = rec["level"].replace('"', '""')
        safe_code = rec["code"].replace('"', '""')
        safe_title = rec["title"].replace('"', '""')
        safe_src = rec["source_svg"].replace('"', '""')
        safe_uri = rec["data_uri"].replace('"', '""')
        m_bool = "true" if rec["is_mirror"] else "false"
        m_rows.append(
            f'        {{"{safe_domain}", "{safe_level}", "{safe_code}", '
            f'"{safe_title}", "{safe_src}", {m_bool}, "{safe_uri}"}}'
        )

    m_script = (
        "let\n"
        "    Source = #table(\n"
        "        type table [\n"
        "            IconDomain = text,\n"
        "            HierarchyLevel = text,\n"
        "            TOOCSCode = text,\n"
        "            TOOCSTitle = text,\n"
        "            SourceSvgFile = text,\n"
        "            IsMirror = logical,\n"
        "            IconDataUri = text\n"
        "        ],\n"
        "        {\n"
        + ",\n".join(m_rows)
        + "\n        }\n"
        "    )\n"
        "in\n"
        "    Source\n"
    )
    out_path.write_text(m_script, encoding="utf-8")


def write_auxiliary_csv(records: list[dict], out_path: Path) -> None:
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "IconDomain",
                "CategoryLevel",
                "IconCode",
                "IconTitle",
                "SourceSvgFile",
                "IconDataUri",
                "IconDataUriTransparent",
                "DataUriCharLength",
            ]
        )
        for rec in records:
            writer.writerow(
                [
                    rec["domain"],
                    rec["level"],
                    rec["code"],
                    rec["title"],
                    rec["source_svg"],
                    rec["data_uri"],
                    rec["data_uri_transparent"],
                    rec["char_len"],
                ]
            )


def write_auxiliary_powerquery_m(records: list[dict], out_path: Path) -> None:
    m_rows = []
    for rec in records:
        safe_domain = rec["domain"].replace('"', '""')
        safe_level = rec["level"].replace('"', '""')
        safe_code = rec["code"].replace('"', '""')
        safe_title = rec["title"].replace('"', '""')
        safe_src = rec["source_svg"].replace('"', '""')
        safe_uri = rec["data_uri"].replace('"', '""')
        safe_uri_tr = rec["data_uri_transparent"].replace('"', '""')
        m_rows.append(
            f'        {{"{safe_domain}", "{safe_level}", "{safe_code}", '
            f'"{safe_title}", "{safe_src}", "{safe_uri}", "{safe_uri_tr}"}}'
        )

    m_script = (
        "let\n"
        "    Source = #table(\n"
        "        type table [\n"
        "            IconDomain = text,\n"
        "            CategoryLevel = text,\n"
        "            IconCode = text,\n"
        "            IconTitle = text,\n"
        "            SourceSvgFile = text,\n"
        "            IconDataUri = text,\n"
        "            IconDataUriTransparent = text\n"
        "        ],\n"
        "        {\n"
        + ",\n".join(m_rows)
        + "\n        }\n"
        "    )\n"
        "in\n"
        "    Source\n"
    )
    out_path.write_text(m_script, encoding="utf-8")


def write_auxiliary_preview_html(
    records: list[dict],
    out_path: Path,
    theme_label: str = "Default",
    uri_format: str = "svg-utf8",
) -> None:
    rows_html = []
    for rec in records:
        uri_attr = html.escape(rec["data_uri"], quote=False)
        uri_tr_attr = html.escape(rec["data_uri_transparent"], quote=False)
        title_esc = html.escape(rec["title"])
        code_esc = html.escape(rec["code"])
        domain_esc = html.escape(rec["domain"])
        level_esc = html.escape(rec["level"])
        src_esc = html.escape(rec["source_svg"])
        rows_html.append(
            f"""
            <tr>
              <td>{domain_esc}</td>
              <td>{level_esc}</td>
              <td class="code">{code_esc}</td>
              <td class="title">{title_esc}</td>
              <td class="icon-cell"><img src="{uri_attr}" width="32" height="32" alt="{title_esc}"></td>
              <td class="icon-cell"><img src="{uri_attr}" width="56" height="56" alt="{title_esc}"></td>
              <td class="icon-cell card-sim"><img src="{uri_tr_attr}" width="48" height="48" alt="{title_esc} (transparent)"></td>
              <td class="meta">{src_esc}</td>
              <td class="meta">{rec["char_len"]:,} chars</td>
            </tr>
            """
        )

    theme_esc = html.escape(theme_label)
    fmt_esc = html.escape(uri_format)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Auxiliary Dashboard Icons ({theme_esc}) — Preview</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 28px; color: #0F172A; background: #FFFFFF; }}
    h1 {{ font-size: 20px; margin-bottom: 4px; }}
    p {{ color: #475569; font-size: 13px; margin-top: 0; margin-bottom: 20px; }}
    table {{ border-collapse: collapse; width: 100%; max-width: 1260px; }}
    th, td {{ border-bottom: 1px solid #E2E8F0; padding: 8px 10px; text-align: left; vertical-align: middle; font-size: 13px; }}
    th {{ background: #F1F5F9; font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: #334155; position: sticky; top: 0; }}
    tbody tr:nth-child(even) {{ background: #F8FAFC; }}
    td.code {{ font-weight: 700; font-size: 13px; text-align: center; font-variant-numeric: tabular-nums; }}
    td.title {{ font-weight: 500; }}
    td.icon-cell {{ text-align: center; }}
    td.card-sim {{ background: #F1F5F9; }}
    td.meta {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 11px; color: #64748B; white-space: nowrap; }}
  </style>
</head>
<body>
  <h1>Auxiliary Dashboard Icons Master Lookup — {theme_esc}</h1>
  <p>{len(records)} icons across PaymentType, Occupation (ANZSCO), KPIMeasure, Gender, and OtherUI encoded as <code>{fmt_esc}</code>.</p>
  <table>
    <thead>
      <tr>
        <th>Domain</th>
        <th>Level</th>
        <th style="text-align:center;">Code</th>
        <th>Title</th>
        <th style="text-align:center;">Framed (32px)</th>
        <th style="text-align:center;">Framed (56px)</th>
        <th style="text-align:center;">Transparent (KPI Card)</th>
        <th>Source SVG</th>
        <th style="text-align:right;">URI Size</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows_html)}
    </tbody>
  </table>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")


def write_master_preview_html(
    records: list[dict],
    out_path: Path,
    theme_label: str = "Default",
    uri_format: str = "svg-utf8",
    accent_hex: str = "#DC4C2E",
    accent_tint_hex: str = "#FDE8E1",
) -> None:
    rows_html = []
    for rec in records:
        uri_attr = html.escape(rec["data_uri"], quote=False)
        title_esc = html.escape(rec["title"])
        code_esc = html.escape(rec["code"])
        domain_esc = html.escape(rec["domain"])
        level_esc = html.escape(rec["level"])
        src_esc = html.escape(rec["source_svg"])
        badge = '<span class="mirror">Mirror/Alias</span>' if rec["is_mirror"] else ""
        rows_html.append(
            f"""
            <tr>
              <td>{domain_esc}</td>
              <td>{level_esc}</td>
              <td class="code">{code_esc}</td>
              <td class="title">{title_esc} {badge}</td>
              <td class="icon-cell"><img src="{uri_attr}" width="28" height="28" alt="{title_esc}"></td>
              <td class="icon-cell"><img src="{uri_attr}" width="48" height="48" alt="{title_esc}"></td>
              <td class="meta">{src_esc}</td>
              <td class="meta">{rec["char_len"]:,} chars</td>
            </tr>
            """
        )

    direct_count = sum(1 for r in records if not r["is_mirror"])
    mirror_count = sum(1 for r in records if r["is_mirror"])
    theme_esc = html.escape(theme_label)
    fmt_esc = html.escape(uri_format)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>TOOCS Master Icon Lookup ({theme_esc}) — Preview</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 28px; color: #0F172A; background: #FFFFFF; }}
    h1 {{ font-size: 20px; margin-bottom: 4px; }}
    p {{ color: #475569; font-size: 13px; margin-top: 0; margin-bottom: 20px; }}
    table {{ border-collapse: collapse; width: 100%; max-width: 1220px; }}
    th, td {{ border-bottom: 1px solid #E2E8F0; padding: 8px 10px; text-align: left; vertical-align: middle; font-size: 13px; }}
    th {{ background: #F1F5F9; font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: #334155; position: sticky; top: 0; }}
    tbody tr:nth-child(even) {{ background: #F8FAFC; }}
    td.code {{ font-weight: 700; font-size: 14px; text-align: center; font-variant-numeric: tabular-nums; }}
    td.title {{ font-weight: 500; }}
    td.icon-cell {{ text-align: center; }}
    td.meta {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 11px; color: #64748B; white-space: nowrap; }}
    .mirror {{ display: inline-block; margin-left: 6px; padding: 1px 6px; border-radius: 999px; background: {accent_tint_hex}; color: {accent_hex}; font-size: 10px; font-weight: 600; }}
  </style>
</head>
<body>
  <h1>TOOCS Consolidated Master Icon Lookup — {theme_esc}</h1>
  <p>{len(records)} total lookup rows ({direct_count} direct SVGs + {mirror_count} parent mirrors &amp; split-code aliases) encoded as <code>{fmt_esc}</code>.</p>
  <table>
    <thead>
      <tr>
        <th>Domain</th>
        <th>Level</th>
        <th style="text-align:center;">Code</th>
        <th>Title</th>
        <th style="text-align:center;">28 px</th>
        <th style="text-align:center;">48 px</th>
        <th>Source SVG</th>
        <th style="text-align:right;">URI Size</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows_html)}
    </tbody>
  </table>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")


def write_preview_html(records: list[dict], out_path: Path, sheet_title: str, uri_format: str = "svg-utf8") -> None:
    rows_html = []
    for rec in records:
        uri_attr = html.escape(rec["data_uri"], quote=False)
        title_esc = html.escape(rec["title"])
        code_esc = html.escape(rec["code"])
        rows_html.append(
            f"""
            <tr>
              <td class="code">{code_esc}</td>
              <td class="title">{title_esc}</td>
              <td class="icon-cell"><img src="{uri_attr}" width="24" height="24" alt="{title_esc}"></td>
              <td class="icon-cell"><img src="{uri_attr}" width="48" height="48" alt="{title_esc}"></td>
              <td class="icon-cell"><img src="{uri_attr}" width="96" height="96" alt="{title_esc}"></td>
              <td class="icon-cell dark"><img src="{uri_attr}" width="48" height="48" alt="{title_esc}"></td>
              <td class="meta">{rec["char_len"]:,} chars</td>
            </tr>
            """
        )

    sheet_title_esc = html.escape(sheet_title)
    fmt_esc = html.escape(uri_format)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{sheet_title_esc} — Preview</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 28px; color: #0F172A; background: #FFFFFF; }}
    h1 {{ font-size: 20px; margin-bottom: 4px; }}
    p {{ color: #475569; font-size: 13px; margin-top: 0; margin-bottom: 20px; }}
    table {{ border-collapse: collapse; width: 100%; max-width: 1060px; }}
    th, td {{ border-bottom: 1px solid #E2E8F0; padding: 10px 12px; text-align: left; vertical-align: middle; }}
    th {{ background: #F1F5F9; font-size: 12px; text-transform: uppercase; letter-spacing: 0.04em; color: #334155; }}
    tbody tr:nth-child(even) {{ background: #F8FAFC; }}
    td.code {{ font-weight: 700; font-size: 15px; width: 64px; text-align: center; font-variant-numeric: tabular-nums; }}
    td.title {{ font-size: 14px; font-weight: 500; }}
    td.icon-cell {{ text-align: center; }}
    td.dark {{ background: #1E293B; }}
    td.meta {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 12px; color: #64748B; text-align: right; white-space: nowrap; }}
  </style>
</head>
<body>
  <h1>{sheet_title_esc}</h1>
  <p>{len(records)} icons rendered directly from <code>{fmt_esc}</code> data URIs across 24px, 48px, 96px, and dark backgrounds.</p>
  <table>
    <thead>
      <tr>
        <th>Code</th>
        <th>Title</th>
        <th style="text-align:center;">24 px</th>
        <th style="text-align:center;">48 px</th>
        <th style="text-align:center;">96 px</th>
        <th style="text-align:center;">Dark (48 px)</th>
        <th style="text-align:right;">URI Size</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows_html)}
    </tbody>
  </table>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")


def _load_pil_font(size: int, bold: bool = False):
    from PIL import ImageFont

    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    )
    for font_path in candidates:
        if Path(font_path).exists():
            return ImageFont.truetype(font_path, size)
    return ImageFont.load_default()


def write_contact_sheets_png(
    records: list[dict],
    out_dir: Path,
    sheet_title: str,
    per_page: int = 16,
    accent_hex: str = "#DC4C2E",
) -> list[Path]:
    """Render paginated 2-column PNG contact sheets using cairosvg + Pillow if installed."""
    try:
        import cairosvg
        from PIL import Image, ImageDraw
    except ImportError:
        return []

    title_font = _load_pil_font(25, bold=True)
    meta_font = _load_pil_font(15, bold=False)
    code_font = _load_pil_font(18, bold=True)
    label_font = _load_pil_font(16, bold=False)
    sub_font = _load_pil_font(13, bold=False)
    accent_rgb = hex_to_rgb(accent_hex)

    cols = 2
    cell_w, cell_h = 570, 178
    pad_x, pad_y = 30, 28
    header_h = 84

    total_pages = max(1, math.ceil(len(records) / per_page))
    created_paths: list[Path] = []

    for page_idx in range(total_pages):
        chunk = records[page_idx * per_page : (page_idx + 1) * per_page]
        rows = math.ceil(len(chunk) / cols)

        canvas_w = cols * cell_w + (cols + 1) * pad_x
        canvas_h = header_h + rows * cell_h + (rows + 1) * pad_y

        img = Image.new("RGBA", (canvas_w, canvas_h), (255, 255, 255, 255))
        draw = ImageDraw.Draw(img)

        page_suffix = f"  |  Page {page_idx + 1} of {total_pages}" if total_pages > 1 else ""
        draw.text((pad_x, 20), sheet_title, fill=(15, 23, 42), font=title_font)
        draw.text(
            (pad_x, 54),
            f"{len(records)} icons total  |  Showing {chunk[0]['code']}–{chunk[-1]['code']}{page_suffix}",
            fill=(100, 116, 139),
            font=meta_font,
        )

        for idx, rec in enumerate(chunk):
            col = idx % cols
            row = idx // cols
            x0 = pad_x + col * (cell_w + pad_x)
            y0 = header_h + pad_y + row * (cell_h + pad_y)

            draw.rounded_rectangle(
                [x0, y0, x0 + cell_w, y0 + cell_h],
                radius=14,
                fill=(248, 250, 252, 255),
                outline=(226, 232, 240, 255),
                width=2,
            )

            png_lg = cairosvg.svg2png(bytestring=rec["svg"].encode("utf-8"), output_width=128, output_height=128)
            icon_lg = Image.open(io.BytesIO(png_lg)).convert("RGBA")
            img.alpha_composite(icon_lg, (x0 + 20, y0 + 25))

            png_sm = cairosvg.svg2png(bytestring=rec["svg"].encode("utf-8"), output_width=32, output_height=32)
            icon_sm = Image.open(io.BytesIO(png_sm)).convert("RGBA")
            img.alpha_composite(icon_sm, (x0 + 168, y0 + 126))

            text_x = x0 + 168
            draw.text((text_x, y0 + 18), f"Code {rec['code']}", fill=accent_rgb, font=code_font)

            wrapped = textwrap.wrap(rec["title"], width=37)
            for line_i, line in enumerate(wrapped[:3]):
                draw.text((text_x, y0 + 45 + line_i * 21), line, fill=(30, 41, 59), font=label_font)

            draw.text(
                (text_x + 42, y0 + 134),
                f"32px preview  |  {rec['char_len']:,} chars",
                fill=(100, 116, 139),
                font=sub_font,
            )

        filename = (
            "preview_contact_sheet.png"
            if total_pages == 1
            else f"preview_contact_sheet_p{page_idx + 1}.png"
        )
        out_path = out_dir / filename
        img.convert("RGB").save(out_path, format="PNG")
        created_paths.append(out_path)

    return created_paths


def write_theme_showcase_pngs(
    svgs_root: Path,
    themes_dir: Path,
    manifest: dict,
    out_dir: Path,
    transparent: bool = False,
) -> list[Path]:
    """Render a combined comparison sheet + individual theme cards for GitHub THEMES.md."""
    try:
        import cairosvg
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise ImportError(
            "--render-themes requires cairosvg and pillow (run via Docker or `pip install cairosvg pillow`)."
        ) from exc

    samples: list[tuple[str, str]] = []
    for folder_candidates, pattern, short_label in manifest["theme_sample_icons"]:
        for folder in folder_candidates:
            matches = sorted((svgs_root / folder).glob(pattern))
            if matches:
                samples.append((short_label, matches[0].read_text(encoding="utf-8")))
                break
    if not samples:
        raise FileNotFoundError(
            f"Could not find sample SVGs under '{svgs_root}'. Verify --svgs-root points to your svgs/ folder."
        )

    themes = discover_themes(themes_dir)
    semantic_tokens = manifest["semantic_tokens"]

    title_font = _load_pil_font(24, bold=True)
    meta_font = _load_pil_font(14, bold=False)
    card_title_font = _load_pil_font(19, bold=True)
    card_sub_font = _load_pil_font(13, bold=False)
    swatch_role_font = _load_pil_font(12, bold=True)
    swatch_hex_font = _load_pil_font(12, bold=False)
    icon_lbl_font = _load_pil_font(12, bold=True)

    card_w, card_h = 1120, 256
    pad_x, pad_y = 30, 24
    header_h = 84

    def draw_theme_card(target_img, target_draw, theme: dict, x0: int, y0: int) -> None:
        mapping = theme["mapping"]
        resolved = {orig: mapping.get(orig, orig) for orig, _ in semantic_tokens}
        accent_rgb = hex_to_rgb(resolved["#DC4C2E"])

        target_draw.rounded_rectangle(
            [x0, y0, x0 + card_w, y0 + card_h],
            radius=16,
            fill=(248, 250, 252, 255),
            outline=(226, 232, 240, 255),
            width=2,
        )

        target_draw.rounded_rectangle(
            [x0 + 22, y0 + 18, x0 + 28, y0 + 42],
            radius=3,
            fill=accent_rgb + (255,),
        )
        target_draw.text((x0 + 38, y0 + 18), theme["name"], fill=(15, 23, 42), font=card_title_font)
        src_bbox = target_draw.textbbox((0, 0), theme["source"], font=card_sub_font)
        src_w = src_bbox[2] - src_bbox[0]
        target_draw.text((x0 + card_w - 24 - src_w, y0 + 22), theme["source"], fill=(100, 116, 139), font=card_sub_font)

        sw_w, sw_h = 108, 76
        sw_gap_x, sw_gap_y = 10, 14
        for s_idx, (orig_hex, role_name) in enumerate(semantic_tokens):
            scol = s_idx % 4
            srow = s_idx // 4
            sx = x0 + 24 + scol * (sw_w + sw_gap_x)
            sy = y0 + 58 + srow * (sw_h + sw_gap_y)
            cur_hex = resolved[orig_hex]
            sw_rgb = hex_to_rgb(cur_hex)

            target_draw.rounded_rectangle(
                [sx, sy, sx + 104, sy + 38],
                radius=8,
                fill=sw_rgb + (255,),
                outline=(203, 213, 225, 255),
                width=1,
            )
            target_draw.text((sx + 2, sy + 43), role_name, fill=(30, 41, 59), font=swatch_role_font)
            target_draw.text((sx + 2, sy + 59), cur_hex, fill=(100, 116, 139), font=swatch_hex_font)

        target_draw.line([(x0 + 502, y0 + 58), (x0 + 502, y0 + 234)], fill=(226, 232, 240), width=2)

        icon_lg_sz = 84
        icon_sm_sz = 32
        icon_gap = 14
        strip_x0 = x0 + 520

        for i_idx, (short_label, raw_svg) in enumerate(samples):
            themed_svg = apply_theme_overrides(raw_svg, mapping, transparent=transparent)
            ix = strip_x0 + i_idx * (icon_lg_sz + icon_gap)

            png_lg = cairosvg.svg2png(bytestring=themed_svg.encode("utf-8"), output_width=icon_lg_sz, output_height=icon_lg_sz)
            im_lg = Image.open(io.BytesIO(png_lg)).convert("RGBA")
            target_img.alpha_composite(im_lg, (ix, y0 + 58))

            lbl_bbox = target_draw.textbbox((0, 0), short_label, font=icon_lbl_font)
            lbl_w = lbl_bbox[2] - lbl_bbox[0]
            target_draw.text((ix + (icon_lg_sz - lbl_w) // 2, y0 + 148), short_label, fill=(71, 85, 105), font=icon_lbl_font)

            png_sm = cairosvg.svg2png(bytestring=themed_svg.encode("utf-8"), output_width=icon_sm_sz, output_height=icon_sm_sz)
            im_sm = Image.open(io.BytesIO(png_sm)).convert("RGBA")
            target_img.alpha_composite(im_sm, (ix + (icon_lg_sz - icon_sm_sz) // 2, y0 + 174))

        cap = "32px Power BI Table / Matrix preview"
        cap_bbox = target_draw.textbbox((0, 0), cap, font=card_sub_font)
        cap_w = cap_bbox[2] - cap_bbox[0]
        strip_total_w = len(samples) * icon_lg_sz + (len(samples) - 1) * icon_gap
        target_draw.text(
            (strip_x0 + (strip_total_w - cap_w) // 2, y0 + 215),
            cap,
            fill=(100, 116, 139),
            font=card_sub_font,
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []

    total_w = card_w + 2 * pad_x
    total_h = header_h + len(themes) * card_h + (len(themes) + 1) * pad_y
    sheet_img = Image.new("RGBA", (total_w, total_h), (255, 255, 255, 255))
    sheet_draw = ImageDraw.Draw(sheet_img)

    sheet_draw.text((pad_x, 20), "au-whs-icons — Brand Theme Palettes & Live Previews", fill=(15, 23, 42), font=title_font)
    sheet_draw.text(
        (pad_x, 54),
        f"{len(themes)} themes  |  8 semantic colour tokens + cross-suite 84px & 32px sample icons",
        fill=(100, 116, 139),
        font=meta_font,
    )

    for idx, theme in enumerate(themes):
        cy = header_h + pad_y + idx * (card_h + pad_y)
        draw_theme_card(sheet_img, sheet_draw, theme, pad_x, cy)

    combined_path = out_dir / "themes_comparison_sheet.png"
    sheet_img.convert("RGB").save(combined_path, format="PNG")
    created.append(combined_path)

    for theme in themes:
        single_w = card_w + 2 * pad_x
        single_h = card_h + 2 * pad_y
        single_img = Image.new("RGBA", (single_w, single_h), (255, 255, 255, 255))
        single_draw = ImageDraw.Draw(single_img)
        draw_theme_card(single_img, single_draw, theme, pad_x, pad_y)
        single_path = out_dir / f"theme_{theme['slug']}.png"
        single_img.convert("RGB").save(single_path, format="PNG")
        created.append(single_path)

    return created


def write_powerbi_csv(records: list[dict], out_path: Path, code_col: str, title_col: str) -> None:
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([code_col, title_col, "IconDataUri", "DataUriCharLength"])
        for rec in records:
            writer.writerow([rec["code"], rec["title"], rec["data_uri"], rec["char_len"]])


def write_powerquery_m(records: list[dict], out_path: Path, code_col: str, title_col: str) -> None:
    m_rows = []
    for rec in records:
        safe_code = rec["code"].replace('"', '""')
        safe_title = rec["title"].replace('"', '""')
        safe_uri = rec["data_uri"].replace('"', '""')
        m_rows.append(f'        {{"{safe_code}", "{safe_title}", "{safe_uri}"}}')

    m_script = (
        "let\n"
        "    Source = #table(\n"
        "        type table [\n"
        f"            {code_col} = text,\n"
        f"            {title_col} = text,\n"
        "            IconDataUri = text\n"
        "        ],\n"
        "        {\n"
        + ",\n".join(m_rows)
        + "\n        }\n"
        "    )\n"
        "in\n"
        "    Source\n"
    )
    out_path.write_text(m_script, encoding="utf-8")


def infer_defaults(svg_dir: Path) -> tuple[str, str, str, str]:
    name = svg_dir.name.lower()
    if "sub" in name and "mechanism" in name:
        return ("toocs_mechanism_sub_icons", "MechanismSubMajorGroupCode", "MechanismSubMajorGroupTitle", "TOOCS Mechanism Sub-Major Groups — Icon Review Sheet")
    if name == "svgs" or "mechanism" in name:
        return ("toocs_mechanism_icons", "MechanismMajorGroupCode", "MechanismMajorGroupTitle", "TOOCS Mechanism of Incident — Icon Review Sheet")
    if "sub" in name and "agency" in name:
        return ("toocs_agency_sub_icons", "AgencySubMajorGroupCode", "AgencySubMajorGroupTitle", "TOOCS Agency Sub-Major Groups — Icon Review Sheet")
    if "agency" in name:
        return ("toocs_agency_major_icons", "AgencyMajorGroupCode", "AgencyMajorGroupTitle", "TOOCS Agency Major Groups — Icon Review Sheet")
    if "payment" in name:
        return ("aux_payment_type_icons", "PaymentTypeCode", "PaymentTypeTitle", "Auxiliary Icon Sets — Payment Types")
    if "occupation" in name:
        return ("aux_occupation_icons", "ANZSCOOccupationCode", "OccupationTitle", "Auxiliary Icon Sets — Occupations")
    if "kpi" in name:
        return ("aux_kpi_measure_icons", "KPIMeasureCode", "KPIMeasureTitle", "Auxiliary Icon Sets — KPI Measures")
    if "gender" in name:
        return ("aux_gender_icons", "GenderCode", "GenderTitle", "Auxiliary Icon Sets — Gender")
    if "other" in name:
        return ("aux_other_ui_icons", "ElementCode", "ElementTitle", "Auxiliary Icon Sets — Other UI Elements")
    slug = re.sub(r"[^a-z0-9]+", "_", name).strip("_") or "icons"
    return (f"whs_{slug}_icons", "IconCode", "IconTitle", f"Icons ({svg_dir.name}) — Review Sheet")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Manifest-driven build, theming, media pack, gallery, and Power BI export pipeline for au-whs-icons."
    )
    parser.add_argument("--manifest", type=Path, default=Path("manifest.json"), help="Path to manifest.json (default: manifest.json)")
    parser.add_argument("--build-master", action="store_true", help="Build consolidated 235-row TOOCS master CSV/M/HTML")
    parser.add_argument("--build-auxiliary", action="store_true", help="Build consolidated 26-row Auxiliary master CSV/M/HTML (framed + transparent)")
    parser.add_argument("--export-media", action="store_true", help="Export themed framed + transparent SVG & PNG folders for Marketing/SharePoint")
    parser.add_argument("--media-png-sizes", type=int, nargs="*", default=[256], help="PNG pixel sizes for --export-media (default: 256; pass empty for SVG-only)")
    parser.add_argument("--build-gallery", action="store_true", help="Build zero-backend GitHub Pages interactive gallery (docs/index.html)")
    parser.add_argument("--render-themes", action="store_true", help="Render GitHub-ready theme palette showcase PNGs")
    parser.add_argument("--themes-dir", type=Path, default=Path("themes"), help="Folder containing *.json theme presets (default: themes)")
    parser.add_argument("--svgs-root", type=Path, default=Path("svgs"), help="Root folder containing suite subfolders (default: svgs)")
    parser.add_argument("--no-split-slash", action="store_true", help="Disable emitting split rows (34/35, 73/74) in --build-master")
    parser.add_argument("--format", dest="uri_format", choices=["svg-utf8", "png-base64", "svg-base64"], default="svg-utf8", help="Data URI format (default: svg-utf8)")
    parser.add_argument("--png-size", type=int, default=128, help="Pixel dimensions when using --format png-base64 (default: 128)")
    parser.add_argument("--svg-dir", type=Path, default=Path("svgs"), help="Folder containing *.svg files (single-suite mode)")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory")
    parser.add_argument("--prefix", type=str, default=None, help="Filename prefix for CSV & M outputs")
    parser.add_argument("--code-col", type=str, default=None, help="Code column name for single-suite Power BI exports")
    parser.add_argument("--title-col", type=str, default=None, help="Title column name for single-suite Power BI exports")
    parser.add_argument("--title", type=str, default=None, help="Header title for preview HTML & PNG sheets")
    parser.add_argument("--per-page", type=int, default=16, help="Max icons per PNG contact sheet page (default: 16)")
    parser.add_argument("--theme", type=Path, default=None, help="Path to JSON theme preset (e.g. themes/worksafe_vic_amber.json)")
    parser.add_argument("--primary", type=str, default=None, help="Override primary ink hex colour")
    parser.add_argument("--secondary", type=str, default=None, help="Override secondary ink hex colour")
    parser.add_argument("--accent", type=str, default=None, help="Override focal accent hex colour")
    parser.add_argument("--accent-tint", type=str, default=None, help="Override soft accent halo hex colour")
    parser.add_argument("--transparent", action="store_true", help="Strip rounded card background")
    args = parser.parse_args()

    manifest = load_manifest(args.manifest)

    if args.render_themes:
        out_dir = args.out_dir or Path("themes/previews")
        created = write_theme_showcase_pngs(
            svgs_root=args.svgs_root,
            themes_dir=args.themes_dir,
            manifest=manifest,
            out_dir=out_dir,
            transparent=args.transparent,
        )
        print(f"Rendered {len(created)} theme showcase PNGs into '{out_dir}':")
        for p in created:
            print(f"  - {p}")
        return

    if args.build_gallery:
        out_dir = args.out_dir or Path("docs")
        gallery_path = build_interactive_gallery(
            svgs_root=args.svgs_root,
            themes_dir=args.themes_dir,
            manifest=manifest,
            out_dir=out_dir,
        )
        print(f"Built interactive GitHub Pages icon gallery: {gallery_path}")
        return

    theme_label = "Default"
    theme_tokens: dict[str, str] | None = None
    if args.theme:
        theme_label, theme_tokens = load_theme_file(args.theme)

    theme_mapping = build_theme_mapping(
        primary=args.primary,
        secondary=args.secondary,
        accent=args.accent,
        accent_tint=args.accent_tint,
        theme_tokens=theme_tokens,
    )
    active_accent = theme_mapping.get("#DC4C2E", "#DC4C2E")
    active_accent_tint = theme_mapping.get("#FDE8E1", "#FDE8E1")

    if args.export_media:
        slug = args.theme.stem if args.theme else "default"
        out_dir = args.out_dir or Path(f"output/media_{slug}")
        count, has_cairo = export_media_pack(
            svgs_root=args.svgs_root,
            manifest=manifest,
            out_dir=out_dir,
            theme_mapping=theme_mapping,
            png_sizes=args.media_png_sizes,
        )
        png_note = f"PNG sizes {args.media_png_sizes}px" if has_cairo else "PNG skipped (cairosvg not installed)"
        print(f"Exported {count} media icons [{theme_label}] into '{out_dir}' (framed + transparent SVGs; {png_note})")
        return

    if args.build_master:
        out_dir = args.out_dir or Path("output/master")
        out_dir.mkdir(parents=True, exist_ok=True)
        prefix = args.prefix or "toocs_icons_master"
        split_slash = manifest["split_slash_codes"] and not args.no_split_slash

        master_records = build_master_records(
            svgs_root=args.svgs_root,
            manifest=manifest,
            theme_mapping=theme_mapping,
            transparent=args.transparent,
            split_slash_codes=split_slash,
            uri_format=args.uri_format,
            png_size=args.png_size,
        )

        csv_path = out_dir / f"{prefix}.csv"
        m_path = out_dir / f"{prefix}.m"
        html_path = out_dir / "preview_master.html"

        write_master_csv(master_records, csv_path)
        write_master_powerquery_m(master_records, m_path)
        write_master_preview_html(
            master_records,
            html_path,
            theme_label=theme_label,
            uri_format=args.uri_format,
            accent_hex=active_accent,
            accent_tint_hex=active_accent_tint,
        )

        direct_count = sum(1 for r in master_records if not r["is_mirror"])
        mirror_count = sum(1 for r in master_records if r["is_mirror"])
        max_chars = max(r["char_len"] for r in master_records)
        print(
            f"Built master TOOCS lookup [{theme_label} | {args.uri_format}] ({len(master_records)} rows: "
            f"{direct_count} direct + {mirror_count} mirrors/aliases, max {max_chars:,} chars):"
        )
        print(f"  - HTML preview : {html_path}")
        print(f"  - Master CSV   : {csv_path}")
        print(f"  - Master M     : {m_path}")
        return

    if args.build_auxiliary:
        out_dir = args.out_dir or Path("output/auxiliary")
        out_dir.mkdir(parents=True, exist_ok=True)
        prefix = args.prefix or "auxiliary_icons_master"

        aux_records = build_auxiliary_records(
            svgs_root=args.svgs_root,
            manifest=manifest,
            theme_mapping=theme_mapping,
            transparent=args.transparent,
            uri_format=args.uri_format,
            png_size=args.png_size,
        )

        csv_path = out_dir / f"{prefix}.csv"
        m_path = out_dir / f"{prefix}.m"
        html_path = out_dir / "preview_auxiliary.html"

        write_auxiliary_csv(aux_records, csv_path)
        write_auxiliary_powerquery_m(aux_records, m_path)
        write_auxiliary_preview_html(
            aux_records,
            html_path,
            theme_label=theme_label,
            uri_format=args.uri_format,
        )

        max_chars = max(r["char_len"] for r in aux_records)
        print(
            f"Built auxiliary lookup [{theme_label} | {args.uri_format}] "
            f"({len(aux_records)} rows, framed + transparent URIs, max {max_chars:,} chars):"
        )
        print(f"  - HTML preview  : {html_path}")
        print(f"  - Auxiliary CSV : {csv_path}")
        print(f"  - Auxiliary M   : {m_path}")
        return

    out_dir = args.out_dir or Path("output")
    def_prefix, def_code_col, def_title_col, def_title = infer_defaults(args.svg_dir)
    prefix = args.prefix or def_prefix
    code_col = args.code_col or def_code_col
    title_col = args.title_col or def_title_col
    sheet_title = args.title or def_title

    out_dir.mkdir(parents=True, exist_ok=True)
    records = discover_and_validate_svgs(
        args.svg_dir,
        theme_mapping,
        args.transparent,
        uri_format=args.uri_format,
        png_size=args.png_size,
    )

    html_path = out_dir / "preview.html"
    csv_path = out_dir / f"{prefix}.csv"
    m_path = out_dir / f"{prefix}.m"

    write_preview_html(records, html_path, sheet_title, uri_format=args.uri_format)
    write_powerbi_csv(records, csv_path, code_col, title_col)
    write_powerquery_m(records, m_path, code_col, title_col)
    png_paths = write_contact_sheets_png(
        records, out_dir, sheet_title, per_page=args.per_page, accent_hex=active_accent
    )

    print(f"Processed {len(records)} icons from '{args.svg_dir}' [{theme_label} | {args.uri_format}]:")
    print(f"  - HTML preview : {html_path}")
    if png_paths:
        for p in png_paths:
            print(f"  - PNG sheet    : {p}")
    else:
        print("  - PNG sheet    : skipped (install cairosvg & pillow, or run via Docker)")
    print(f"  - Power BI CSV : {csv_path}")
    print(f"  - PowerQuery M : {m_path}")


if __name__ == "__main__":
    main()