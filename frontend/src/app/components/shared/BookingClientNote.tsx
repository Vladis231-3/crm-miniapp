import { useId } from 'react';

type BookingClientNoteProps = {
  value: string;
  onChange: (value: string) => void;
  inputClassName: string;
  labelClassName: string;
};

export function BookingClientNote({ value, onChange, inputClassName, labelClassName }: BookingClientNoteProps) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className={labelClassName}>Примечание</label>
      <textarea
        id={id}
        className={inputClassName}
        rows={2}
        placeholder="Доп. информация..."
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
    </div>
  );
}
