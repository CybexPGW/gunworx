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
# Applied by slug so a later catalog sync does not put the old wording back.
_NAME_OVERRIDES = {
    "bronze-meridian-6-5cm": (
        ("the Cybex Axiom 6.5", "the Bronze Meridian 6.5CM"),
        ("the Axiom features", "the Bronze Meridian 6.5CM features"),
    ),
    "prometheus-blackforge-6-5cm": (
        ("The Prometheus BlackForge 6.5", "The Bronze Prometheus 6.5CM"),
        ("the BlackForge", "the Bronze Prometheus 6.5CM"),
        ("MDT ACC Elite", "MDT Elite ACC"),
    ),
    "prometheus-dominion-6-ppc-benchrest-rifle": (
        ("custom 6mm PPC rifle", "6mm PPC benchrest rifle"),
    ),
    "nightforce-benchrest": (
        ("4-42×56", "12-42×56"),
    ),
    "x-shot-precision-valkyrie-22lr": (
        ("first focal plane", "second focal plane"),
    ),
    "rx-03-2a-prairie-ghost": (
        ("illuminated VHR system", "illuminated VPR system"),
    ),
}

# Spec values WooCommerce still has wrong. Applied by slug and label so a
# later catalog sync does not put the old spec back.
_SPEC_OVERRIDES = {
    "x-shot-precision-valkyrie-22lr": (
        ("Focal Plane", "FFP", "SFP"),
    ),
    "bronze-reaper": (
        ("Reticle", "VHR, MIL, Illuminated", "VPR, MIL, Illuminated"),
    ),
    "rx-03-2a-prairie-ghost": (
        ("Reticle", "VHR, MIL, Illuminated", "VPR, MIL, Illuminated"),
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
    return groups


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
