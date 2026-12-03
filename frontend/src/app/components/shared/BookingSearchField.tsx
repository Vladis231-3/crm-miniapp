import { useRef } from 'react';
import { Search, X } from 'lucide-react';
import { Input } from '../atmosfera';

export function BookingSearchField({
  value,
  onChange,
  placeholder = 'Клиент, телефон, авто, услуга…',
}: {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
}) {
  const inputRef = useRef<HTMLInputElement>(null);

  return (
    <div className="relative">
      <Search size={16} aria-hidden className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-[var(--fg-secondary)]" />
      <Input
        ref={inputRef}
        type="search"
        aria-label="Поиск по записям"
        placeholder={placeholder}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="px-9 text-sm [&::-webkit-search-cancel-button]:hidden"
      />
      {value && (
        <button
          type="button"
          aria-label="Очистить поиск"
          onClick={() => { onChange(''); inputRef.current?.focus(); }}
          className="absolute right-0 top-0 grid size-11 place-items-center rounded-xl text-[var(--fg-secondary)] hover:text-foreground focus-visible:outline-2 focus-visible:outline-[var(--ring)]"
        >
          <X size={16} aria-hidden />
        </button>
      )}
    </div>
  );
}
