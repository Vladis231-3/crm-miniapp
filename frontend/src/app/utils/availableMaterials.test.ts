import { expect, it } from 'vitest';
import type { StockItem } from '../context/AppContext';
import { availableMaterials } from './availableMaterials';

const categories = [
  { id: 'a', name: 'Мойка', parentId: 'c' },
  { id: 'b', name: 'Пена', parentId: 'a' },
  { id: 'c', name: 'Активная', parentId: 'b' },
  { id: 'd', name: 'Прочее' },
];
const items = [
  { id: 'nested', categoryId: 'c', qty: 2 },
  { id: 'elsewhere', categoryId: 'd', category: 'Мойка', qty: 3 },
  { id: 'empty', categoryId: 'b', qty: 0 },
  { id: 'legacy', category: 'Мойка', qty: 0.1 },
  { id: 'root', categoryId: 'a', qty: 1 },
  { id: 'legacy-child', category: 'Пена', qty: 1 },
  { id: 'negative', categoryId: 'a', qty: -1 },
] as StockItem[];

it('resolves descendants once even in a cycle and falls back to the selected name only for legacy stock', () => {
  expect(availableMaterials(items, categories, 'a').map((item) => item.id)).toEqual(['nested', 'legacy', 'root']);
});

it('keeps in-stock items in the original order when no category is selected', () => {
  expect(availableMaterials(items, categories, null)).toEqual(items.filter((item) => item.qty > 0));
});
