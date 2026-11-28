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


def canonical_slug(slug):
    """Map a WooCommerce product slug to the storefront slug.

    Bronze Meridian is still published as bronxe-meridian. X-Ring Authority
    is still published under the old pqp-2500x-walnut-precision-elite slug.
    """
    slug = (slug or "").replace("bronxe", "bronze")
    return _SLUGS.get(slug, slug)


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
