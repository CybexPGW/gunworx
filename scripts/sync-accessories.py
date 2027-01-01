#!/usr/bin/env python3
"""
Sync WooCommerce shop categories into src/data/accessories.json
and download/optimize product images into public/images/products/.

Re-run any time inventory changes on WooCommerce:
    python3 scripts/sync-accessories.py
"""
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from copy_fixes import apply_product_names, canonical_slug, fix_copy, storefront_name  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STORE = "https://cybexprecisiongunworx.com"
OUT_JSON = ROOT / "src" / "data" / "accessories.json"
IMG_DIR = ROOT / "public" / "images" / "products"

# Shop chip order. Each entry is the storefront slug plus the WooCommerce
# slugs and names that belong on that chip. A product in more than one of
# these categories is listed under each chip.
SHOP_GROUPS = (
    ("optics", {"optics", "scopes"}, {"optics", "scopes", "scope"}),
    (
        "rests",
        {"rests", "rests-accessories", "rests-and-accessories"},
        {"rests", "rests & accessories", "rests and accessories"},
    ),
    ("tools", {"tools"}, {"tools"}),
    (
        "cleaning-maintenance",
        {"cleaning", "cleaning-maintenance", "cleaning-and-maintenance"},
        {"cleaning", "cleaning & maintenance", "cleaning and maintenance"},
    ),
    (
        "performance-upgrades",
        {"performance", "performance-upgrades", "performance-upgrade"},
        {"performance", "performance upgrades", "performance upgrade"},
    ),
    ("cases", {"cases", "custom-cases", "case"}, {"cases", "custom cases", "custom case"}),
    (
        "bargain-shelf",
        {"bargain-shelf", "bargen-shelf"},
        {"bargain shelf", "bargen shelf"},
    ),
)


def category_slug(cat):
    return (cat.get("slug") or "").lower().replace("_", "-")


def category_name(cat):
    return re.sub(r"\s+", " ", (cat.get("name") or "").strip().lower())


def group_slugs(product):
    slugs = {category_slug(c) for c in product.get("categories") or []}
    names = {category_name(c) for c in product.get("categories") or []}
    return [slug for slug, woo_slugs, woo_names in SHOP_GROUPS if slugs & woo_slugs or names & woo_names]


def curl(url, dest=None):
    cmd = ["curl", "-fsSL", "--max-time", "120", "-A", "Mozilla/5.0 CPG-sync", url]
    if dest:
        subprocess.run(cmd + ["-o", str(dest)], check=True)
        return None
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def fetch_json(url):
    sep = "&" if "?" in url else "?"
    return json.loads(curl(f"{url}{sep}_t={int(time.time())}"))


def clean_text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = html.unescape(s).replace("\xa0", " ")
    return fix_copy(re.sub(r"\s+", " ", s).strip())


def extract_bullets(desc_html):
    bullets = []
    for li in re.findall(r"<li[^>]*>(.*?)</li>", desc_html or "", re.S | re.I):
        t = clean_text(li)
        if t:
            bullets.append(t)
    return bullets


def extract_paragraphs(desc_html, product_name=""):
    paras = []
    norm_name = re.sub(r"[^a-z0-9]+", "", (product_name or "").lower())
    for idx, p in enumerate(re.findall(r"<p[^>]*>(.*?)</p>", desc_html or "", re.S | re.I)):
        t = clean_text(p)
        if not t or t.lower() == "description:":
            continue
        norm_t = re.sub(r"[^a-z0-9]+", "", t.lower())
        if idx == 0 and len(t) < 45 and "." not in t and "(" not in t and ":" not in t:
            if norm_t == norm_name or norm_t in norm_name or norm_name in norm_t or len(t) < 35:
                continue
        paras.append(t)
    return paras


def download_webp(url, dest: Path):
    tmp = dest.with_suffix(".src")
    curl(url, tmp)
    subprocess.run(["cwebp", "-quiet", "-q", "85", str(tmp), "-o", str(dest)], check=True)
    tmp.unlink(missing_ok=True)


def main():
    cats = fetch_json(f"{STORE}/api/wc/store/products/categories?per_page=100")
    items = []
    seen_ids = set()
    matched_cat_ids = set()
    for _slug, woo_slugs, woo_names in SHOP_GROUPS:
        for cat in cats:
            if cat["id"] in matched_cat_ids:
                continue
            if category_slug(cat) not in woo_slugs and category_name(cat) not in woo_names:
                continue
            matched_cat_ids.add(cat["id"])
            for product in fetch_json(f"{STORE}/api/wc/store/products?category={cat['id']}&per_page=100"):
                if product["id"] not in seen_ids:
                    items.append(product)
                    seen_ids.add(product["id"])
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    manifest_path = IMG_DIR / ".manifest.json"
    manifest = {}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text())
        except Exception:
            manifest = {}
    new_manifest = {}

    accessories = []
    for p in items:
        slug = canonical_slug(p["slug"])
        mu = p["prices"]["currency_minor_unit"]
        price = int(p["prices"]["price"]) / (10 ** mu) if p["prices"]["price"] else 0.0

        seen_imgs = []
        seen_urls = set()
        for img in p.get("images", []):
            u = img.get("src")
            img_id = img.get("id", "")
            if u and u not in seen_urls:
                seen_urls.add(u)
                seen_imgs.append((img_id, u))

        local_images = []
        for idx, (img_id, u) in enumerate(seen_imgs, 1):
            fname = f"{slug}.webp" if idx == 1 else f"{slug}-{idx}.webp"
            dest = IMG_DIR / fname
            cache_key = f"{img_id}:{u}" if img_id else u
            fetch_url = f"{u}?v={img_id}" if img_id and "?" not in u else u
            if not dest.exists() or manifest.get(fname) != cache_key:
                download_webp(fetch_url, dest)
            new_manifest[fname] = cache_key
            local_images.append(f"/images/products/{fname}")

        bullets = [apply_product_names(slug, item) for item in extract_bullets(p.get("description", ""))]
        paras = [apply_product_names(slug, item) for item in extract_paragraphs(p.get("description", ""), p["name"])]
        if paras:
            if len(paras[0]) < 40 and bullets:
                lead = paras[0].rstrip(":")
                summary = f"{lead} — {', '.join(bullets[:4])}" if paras[0].endswith(":") else f"{lead} · {' · '.join(bullets[:3])}"
            else:
                summary = paras[0]
        else:
            summary = " · ".join(bullets[:3]) if bullets else clean_text(p["name"])

        groups = group_slugs(p)
        if not groups:
            continue
        woo_slugs = [category_slug(c) for c in p.get("categories") or [] if category_slug(c)]
        subcat = groups[0]
        woo_category = woo_slugs[0] if woo_slugs else subcat

        specs = {}
        for i, b in enumerate(bullets, 1):
            if ": " in b:
                k, v = b.split(": ", 1)
                specs[k.strip()] = apply_product_names(slug, v.strip())
            elif " – " in b:
                k, v = b.split(" – ", 1)
                specs[k.strip()] = apply_product_names(slug, v.strip())
            else:
                specs[f"Feature {i}"] = apply_product_names(slug, b)

        accessories.append({
            "id": f"wc-{p['id']}",
            "wooId": p["id"],
            "name": storefront_name(slug, clean_text(p["name"])),
            "slug": slug,
            "sku": p.get("sku") or f"CPG-{p['id']}",
            "price": price,
            "image": local_images[0] if local_images else "",
            "images": local_images,
            "category": subcat,
            "categories": groups,
            "wooCategory": woo_category,
            "wooCategories": woo_slugs,
            "description": summary,
            "fullDescription": paras,
            "highlights": bullets,
            "inStock": bool(p.get("is_in_stock", True)),
            "backordered": bool(p.get("is_on_backorder") is True or (p.get("stock_status") or "").lower() == "onbackorder"),
            "featured": price >= 60,
            "specs": specs,
        })
        print(f"✓ {accessories[-1]['name']}  ${price:,.2f}  {len(local_images)} img", file=sys.stderr)

    for old_img in IMG_DIR.glob("*.webp"):
        if old_img.name not in new_manifest:
            old_img.unlink()

    manifest_path.write_text(json.dumps(new_manifest, indent=2) + "\n")
    OUT_JSON.write_text(json.dumps(accessories, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {len(accessories)} accessories → {OUT_JSON.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":
    main()
