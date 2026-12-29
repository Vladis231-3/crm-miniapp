import { useRef, useState } from 'react';
import { useApp } from '../../context/AppContext';
import { toast } from '../atmosfera';

interface Receipt {
  name: string;
  qty: string;
  unit: string;
  unitPrice: string;
  priceMode: 'unit' | 'total';
  category: string;
  categoryId: string;
}

export function useStockReceipt(draft: Receipt, onSaved: () => void) {
  const { stockCategories, addStockItem } = useApp();
  const busy = useRef(false);
  const [addingStock, setAddingStock] = useState(false);
  const [receiptError, setReceiptError] = useState('');
  async function handleAddStock() {
    if (busy.current) return;
    const qty = Number(draft.qty.replace(',', '.'));
    const price = Number(draft.unitPrice.replace(',', '.'));
    if (!draft.name.trim() || !Number.isFinite(qty) || qty <= 0 || !Number.isFinite(price) || price < 0) {
      setReceiptError('Проверьте название, количество и цену товара');
      return;
    }
    const category = stockCategories.find(c => c.id === draft.categoryId);
    busy.current = true;
    setAddingStock(true);
    setReceiptError('');
    try {
      await addStockItem({
        name: draft.name.trim(), qty, unit: draft.unit,
        unitPrice: draft.priceMode === 'total' ? price / qty : price,
        category: category?.name || draft.category, categoryId: draft.categoryId || undefined,
      });
      onSaved();
      toast({ type: 'success', title: `Товар «${draft.name}» добавлен на склад` });
    } catch (error) {
      setReceiptError(error instanceof Error ? error.message : 'Не удалось добавить товар. Повторите попытку.');
    } finally {
      busy.current = false;
      setAddingStock(false);
    }
  }
  return { addingStock, receiptError, handleAddStock, clearReceiptError: () => setReceiptError('') };
}
