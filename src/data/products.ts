/*
 * WooCommerce Shop Products (Benchrest Rests, Front Tops, Tools & Accessories).
 *
 * Data lives in accessories.json, synced from the WooCommerce Store API by:
 *   python3 scripts/sync-accessories.py
 */
import data from './accessories.json';

export interface Product {
  id: string;
  wooId: number;
  name: string;
  price: number;
  originalPrice?: number;
  image: string;
  images: string[];
  /** First matching shop chip, used for the card label and detail breadcrumb. */
  category: string;
  /** Every shop chip this product belongs to. A product can appear under more than one. */
  categories?: string[];
  wooCategory: string;
  wooCategories?: string[];
  slug: string;
  description: string;
  fullDescription: string[];
  highlights: string[];
  sku: string;
  inStock: boolean;
  /** True when WooCommerce stock status is on backorder. */
  backordered?: boolean;
  featured?: boolean;
  specs?: Record<string, string>;
}

export const categories = [
  { name: 'All', slug: 'all' },
  { name: 'Optics', slug: 'optics' },
  { name: 'Rests & Accessories', slug: 'rests' },
  { name: 'Tools', slug: 'tools' },
  { name: 'Cleaning & Maintenance', slug: 'cleaning-maintenance' },
  { name: 'Performance Upgrades', slug: 'performance-upgrades' },
  { name: 'Custom Cases', slug: 'cases' },
  { name: 'Bargain Shelf', slug: 'bargain-shelf' },
];

export const products: Product[] = data as Product[];

/** Shop chips a product appears under. */
export const productCategories = (product: Product) =>
  product.categories?.length ? product.categories : [product.category];

/** Display name for a shop chip slug. */
export const categoryName = (slug: string) =>
  categories.find((c) => c.slug === slug)?.name ?? slug;

/** Shop items whose WooCommerce category is Performance. */
export const performanceUpgrades = products.filter((p) => productCategories(p).includes('performance-upgrades'));
