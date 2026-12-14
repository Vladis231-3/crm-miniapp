import type { StockCategory, StockItem } from '../context/AppContext';

export function availableMaterials(items: StockItem[], categories: StockCategory[], categoryId: string | null) {
  if (!categoryId) return items.filter((item) => item.qty > 0);

  const children = new Map<string, string[]>();
  for (const { id, parentId } of categories) {
    if (!parentId) continue;
    const siblings = children.get(parentId) ?? [];
    siblings.push(id);
    children.set(parentId, siblings);
  }
  // Set iterators include newly added descendants and skip duplicates, even in a cycle.
  const ids = new Set([categoryId]);
  for (const id of ids) {
    for (const child of children.get(id) ?? []) ids.add(child);
  }
  const categoryName = categories.find((category) => category.id === categoryId)?.name;
  return items.filter((item) => item.qty > 0 && (
    item.categoryId ? ids.has(item.categoryId) : item.category === categoryName
  ));
}
