"""Corrections for storefront copy that WooCommerce still has misspelled.

`npm run sync` copies product names, descriptions, and slugs from WooCommerce.
These fixes run during that copy so a later sync does not put the typos back.
"""
import re

# Longer phrases first so a shorter replacement cannot cut across them.
_REPLACEMENTS = (
    ("NIghtForce", "NightForce"),
    ("Trigger Tech", "TriggerTech"),
    ("Muzzle Break", "Muzzle Brake"),
    ("EC Tunner", "EC Tuner"),
    ("Kelbey", "Kelbly"),
    ("Recital", "Reticle"),
    ("Luminated", "Illuminated"),
    ("Harrel Tuners", "Harrell Tuners"),
    ("Holeshot", "HoleShot"),
    ("VHR", "VPR"),
)

_FF1 = re.compile(r"\bFF1\b")
_TUB = re.compile(r"Precision Tub(?!e)")
_BRONZ = re.compile(r"War-Torn Bronz(?!e)")
_SPACE_BEFORE_COMMA = re.compile(r"\s+,")


def fix_copy(value):
    """Fix known misspellings in a product name, description, or spec string."""
    if not isinstance(value, str) or not value:
        return value
    for old, new in _REPLACEMENTS:
        if old in value:
            value = value.replace(old, new)
    value = _FF1.sub("FFP", value)
    value = _TUB.sub("Precision Tube", value)
    value = _BRONZ.sub("War-Torn Bronze", value)
    value = _SPACE_BEFORE_COMMA.sub(",", value)
    return value


# WooCommerce slugs that should not be used as storefront URLs.
# The next `npm run sync` rewrites these so the published page slug stays put.
_SLUGS = {
    "pqp-2500x-walnut-precision-elite": "x-ring-authority-22lr",
    "no-title": "pelican-1720",
}

# These two pages keep a storefront heading and link even when WooCommerce
# still says "Case – Optional" / "See Accessories for Custom Case".
_SCOPE_AND_CASE_SLUGS = {
    "x-ring-authority-22lr",
    "x-shot-precision-valkyrie-22lr",
}
_CASE_HEADING = "Scope and Custom Case Options"
_CASE_LINK = "See Accessories for Scope and Custom Case"
_OLD_CASE_LINK = re.compile(r"see accessories for custom case", re.I)


# WooCommerce descriptions still use another rifle's name, and the Bronze
# Prometheus description says "MDT ACC Elite" while its spec list says Elite ACC.
# Dominion's store copy says "custom 6mm PPC rifle"; the page says benchrest.
# Trigger pull ranges in WooCommerce copy still use the old 4–32 oz /
# ~1–32 oz wording. Applied by slug so a later catalog sync does not put
# the old wording back.
_NAME_OVERRIDES = {
    "bronze-meridian-6-5cm": (
        ("the Cybex Axiom 6.5", "the Bronze Meridian 6.5CM"),
        ("the Axiom features", "the Bronze Meridian 6.5CM features"),
        ("adjustable from 4 to 32 ounces", "adjustable from <4 oz to 32 oz"),
    ),
    "prometheus-blackforge-6-5cm": (
        ("The Prometheus BlackForge 6.5", "The Bronze Prometheus 6.5CM"),
        ("the BlackForge", "the Bronze Prometheus 6.5CM"),
        ("MDT ACC Elite", "MDT Elite ACC"),
        ("adjustable from 4 to 32 ounces", "adjustable from <4 oz to 32 oz"),
    ),
    "prometheus-dominion-6-ppc-benchrest-rifle": (
        ("custom 6mm PPC rifle", "6mm PPC benchrest rifle"),
        (
            "adjustable from an ultra-light 4 ounces up to 32 ounces",
            "adjustable from an ultra-light <4 oz to 32 oz",
        ),
    ),
    "nightforce-benchrest": (
        ("4-42×56", "12-42×56"),
    ),
    "x-shot-precision-valkyrie-22lr": (
        ("first focal plane", "second focal plane"),
        (
            "adjustable pull weight range from ~1 to 32 ounces",
            "adjustable pull weight range from 30 to 800 g (about 1 oz to 1.75 lb / ~28 oz)",
        ),
    ),
    "rx-03-2a-prairie-ghost": (
        ("illuminated VHR system", "illuminated VPR system"),
        ("adjustable from 4 to 32 ounces", "adjustable from <4 oz to 32 oz"),
    ),
    "cybex-axiom-6-5": (
        ("adjustable from 4 to 32 ounces", "adjustable from <4 oz to 32 oz"),
    ),
    "bronze-reaper": (
        (
            "adjustable from an ultra-light 4 ounces to 32 ounces",
            "adjustable from an ultra-light <4 oz to 32 oz",
        ),
    ),
    "green-reaper-gen-ii-precision-forged-long-range-ready": (
        ("adjustable from 4 to 32 ounces", "adjustable from <4 oz to 32 oz"),
    ),
    "x-ring-authority-22lr": (
        (
            "Trigger performance comes from the renowned TriggerTech Diamond or an optional Bix’n Andy 700 Competition, offering an ultra-crisp and fully adjustable pull range from 4–32 ounces.",
            "Trigger performance comes from the renowned TriggerTech Diamond, adjustable from <4 oz to 32 oz, or an optional Bix’n Andy 700 Competition, adjustable from 30 to 800 g (about 1 oz to 1.75 lb / ~28 oz).",
        ),
    ),
    "hammerhead-elr-6-5-creedmoor": (
        (
            "adjustable from an ultra-light 4 ounces to 32 ounces",
            "adjustable from an ultra-light <4 oz to 32 oz",
        ),
    ),
}

# Spec values WooCommerce still has wrong. Applied by slug and label so a
# later catalog sync does not put the old spec back.
# TriggerTech Diamond is <4 oz to 32 oz. Bix'n Andy Competition is
# 30 to 800 g (~1 oz to 28 oz / 1.75 lb). X-Ring lists both triggers.
_TT_DIAMOND_RANGE = "<4 oz to 32 oz"
_BIXN_ANDY_RANGE = "30 to 800 g (~1 oz to 28 oz / 1.75 lb)"
_BIXN_ANDY_PROSE_RANGE = "30 to 800 g (about 1 oz to 1.75 lb / ~28 oz)"
_XRING_OPTIONAL_BIX_LABEL = "Optional Bix’n Andy 700 Competition"
_SPEC_OVERRIDES = {
    "x-shot-precision-valkyrie-22lr": (
        ("Focal Plane", "FFP", "SFP"),
        ("Trigger Adjustment Range", "~1-32 oz", _BIXN_ANDY_RANGE),
        ("Trigger Adjustment Range", "~1–32 oz", _BIXN_ANDY_RANGE),
    ),
    "bronze-reaper": (
        ("Reticle", "VHR, MIL, Illuminated", "VPR, MIL, Illuminated"),
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
    "rx-03-2a-prairie-ghost": (
        ("Reticle", "VHR, MIL, Illuminated", "VPR, MIL, Illuminated"),
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
    "bronze-meridian-6-5cm": (
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
    "cybex-axiom-6-5": (
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
    "prometheus-blackforge-6-5cm": (
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
    "green-reaper-gen-ii-precision-forged-long-range-ready": (
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
    "x-ring-authority-22lr": (
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
    "prometheus-dominion-6-ppc-benchrest-rifle": (
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
    "hammerhead-elr-6-5-creedmoor": (
        ("Trigger Adjustment Range", "4-32 oz", _TT_DIAMOND_RANGE),
        ("Trigger Adjustment Range", "4–32 oz", _TT_DIAMOND_RANGE),
    ),
}

# WooCommerce titles that should not be the storefront name. Applied by slug
# so a later catalog sync does not put the WooCommerce title back.
_TITLE_OVERRIDES = {
    "pelican-1720": "Pelican 1720",
}


def apply_product_names(slug, text):
    """Replace a mismatched product name in body copy for one storefront slug."""
    if not isinstance(text, str) or not text:
        return text
    for old, new in _NAME_OVERRIDES.get(slug, ()):
        text = text.replace(old, new)
    # Catch leftover TriggerTech Diamond prose on any rifle whose WooCommerce
    # copy still uses the old ounce wording. X-Ring and Valkyrie keep their
    # slug-specific Bix'n Andy ranges above.
    if slug not in {"x-ring-authority-22lr", "x-shot-precision-valkyrie-22lr"}:
        for old, new in (
            ("4 ounces up to 32 ounces", "<4 oz to 32 oz"),
            ("4 ounces to 32 ounces", "<4 oz to 32 oz"),
            ("4 to 32 ounces", "<4 oz to 32 oz"),
        ):
            text = text.replace(old, new)
    return text


def storefront_name(slug, name):
    """Storefront title for a slug whose WooCommerce name should not be shown."""
    if not isinstance(name, str):
        return name
    return _TITLE_OVERRIDES.get(slug, name)


def canonical_slug(slug):
    """Map a WooCommerce product slug to the storefront slug.

    Bronze Meridian is still published as bronxe-meridian. X-Ring Authority
    is still published under the old pqp-2500x-walnut-precision-elite slug.
    The Pelican 1720 case is still published as no-title.
    """
    slug = (slug or "").replace("bronxe", "bronze")
    return _SLUGS.get(slug, slug)


def apply_spec_overrides(slug, groups):
    """Correct a known spec value for one storefront slug."""
    for label, old, new in _SPEC_OVERRIDES.get(slug, ()):
        for group in groups or []:
            for item in group.get("items") or []:
                if item.get("label") == label and item.get("value") == old:
                    item["value"] = new
    # Any remaining TriggerTech Diamond 4-32 oz spec, including a rifle added
    # after these slug overrides were written. Valkyrie uses the Bix'n Andy
    # range.
    if slug != "x-shot-precision-valkyrie-22lr":
        for group in groups or []:
            for item in group.get("items") or []:
                if item.get("label") == "Trigger Adjustment Range" and item.get("value") in (
                    "4-32 oz",
                    "4–32 oz",
                ):
                    item["value"] = _TT_DIAMOND_RANGE
    if slug == "x-ring-authority-22lr":
        _ensure_xring_optional_bix_range(groups)
    return groups


def _ensure_xring_optional_bix_range(groups):
    """Keep the optional Bix'n Andy pull range on the X-Ring spec card."""
    for group in groups or []:
        if (group.get("title") or "").lower() != "trigger":
            continue
        items = group.setdefault("items", [])
        for item in items:
            if item.get("label") == _XRING_OPTIONAL_BIX_LABEL:
                item["value"] = _BIXN_ANDY_PROSE_RANGE
                return
        items.append({
            "label": _XRING_OPTIONAL_BIX_LABEL,
            "value": _BIXN_ANDY_PROSE_RANGE,
        })
        return


def apply_storefront_specs(slug, groups):
    """Keep the X-Ring and Valkyrie case box wording across catalog syncs."""
    if slug not in _SCOPE_AND_CASE_SLUGS:
        return groups
    for group in groups or []:
        title = group.get("title") or ""
        if not re.match(r"^case\b", title, re.I):
            continue
        group["title"] = _CASE_HEADING
        for item in group.get("items") or []:
            if _OLD_CASE_LINK.search(item.get("value") or ""):
                item["value"] = _CASE_LINK
    return groups
