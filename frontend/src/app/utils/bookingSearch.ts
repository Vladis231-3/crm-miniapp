type SearchableBooking = {
  id: string;
  clientName?: string | null;
  clientPhone?: string | null;
  car?: string | null;
  plate?: string | null;
  service: string;
  services?: readonly { name: string }[];
  additionalServices?: readonly { name: string }[];
  date: string;
  time: string;
  box?: string;
};

const plateLetters: Record<string, string> = {
  a: 'а', b: 'в', c: 'с', e: 'е', h: 'н', k: 'к',
  m: 'м', o: 'о', p: 'р', t: 'т', x: 'х', y: 'у',
};

const normalizeText = (value: string) => value.toLowerCase().replace(/ё/g, 'е');
const compactText = (value: string) => normalizeText(value).replace(/[\s-]/g, '');
const normalizePlate = (value: string) =>
  compactText(value).replace(/[abcehkmoptxy]/g, (letter) => plateLetters[letter]);

function phoneDigits(value: string) {
  const digits = value.replace(/\D/g, '');
  return digits.length === 11 && /^[78]/.test(digits) ? digits.slice(1) : digits;
}

export function searchBookings<T extends SearchableBooking>(bookings: T[], query: string): T[] {
  const text = normalizeText(query.trim());
  if (!text) return bookings;

  const terms = text.split(/\s+/);
  const plate = normalizePlate(text);
  const phone = /^[\d\s+().-]+$/.test(text) && !/^\d{1,2}\.\d{1,2}\.\d{4}$/.test(text) ? phoneDigits(text) : '';
  const compact = compactText(text);

  return bookings.filter((booking) => {
    if (phone && phoneDigits(booking.clientPhone ?? '').includes(phone)) return true;
    const storedPlate = normalizePlate(booking.plate ?? '');
    if (plate && storedPlate.includes(plate)) return true;
    if (compact && [booking.clientName, booking.car].some((value) => compactText(value ?? '').includes(compact))) return true;
    const fields = [
      booking.id, booking.clientName, booking.car, booking.plate, booking.service,
      booking.date, booking.time, booking.box,
      ...(booking.services ?? []).map((service) => service.name),
      ...(booking.additionalServices ?? []).map((service) => service.name),
    ].map((value) => normalizeText(value ?? ''));
    return terms.every((term) => {
      const plateTerm = normalizePlate(term);
      return fields.some((field) => field.includes(term)) || (plateTerm && storedPlate.includes(plateTerm));
    });
  });
}
