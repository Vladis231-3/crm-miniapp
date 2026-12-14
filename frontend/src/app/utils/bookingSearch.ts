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

type SearchIndex = {
  source: Pick<SearchableBooking, 'clientName' | 'car' | 'plate'>;
  plate: string;
  name: string;
  car: string;
  rawFields?: (string | null | undefined)[];
  fields?: string[];
};

// Entries are released along with their booking. Compare values, including service
// names, so edits to an existing object cannot leave a stale search result.
const searchIndex = new WeakMap<SearchableBooking, SearchIndex>();

function quickFields(booking: SearchableBooking): SearchIndex {
  const { clientName, car, plate } = booking;
  const cached = searchIndex.get(booking);
  if (cached && cached.source.clientName === clientName && cached.source.car === car && cached.source.plate === plate) {
    return cached;
  }
  const prepared = {
    source: { clientName, car, plate },
    plate: normalizePlate(plate ?? ''),
    name: compactText(clientName ?? ''),
    car: compactText(car ?? ''),
  };
  searchIndex.set(booking, prepared);
  return prepared;
}

function searchableFields(booking: SearchableBooking, cached: SearchIndex) {
  const fields = [
    booking.id, booking.clientName, booking.car, booking.plate, booking.service,
    booking.date, booking.time, booking.box,
  ];
  for (const service of booking.services ?? []) fields.push(service.name);
  for (const service of booking.additionalServices ?? []) fields.push(service.name);
  if (
    cached.fields && cached.rawFields?.length === fields.length
    && fields.every((value, i) => value === cached.rawFields![i])
  ) return cached.fields;

  cached.rawFields = fields;
  cached.fields = fields.map((value) => normalizeText(value ?? ''));
  return cached.fields;
}

export function searchBookings<T extends SearchableBooking>(bookings: T[], query: string): T[] {
  const text = normalizeText(query.trim());
  if (!text) return bookings;

  const terms = text.split(/\s+/).map((term) => ({ term, plateTerm: normalizePlate(term) }));
  const plate = normalizePlate(text);
  const phone = /^[\d\s+().-]+$/.test(text) && !/^\d{1,2}\.\d{1,2}\.\d{4}$/.test(text) ? phoneDigits(text) : '';
  const compact = compactText(text);

  return bookings.filter((booking) => {
    if (phone && phoneDigits(booking.clientPhone ?? '').includes(phone)) return true;
    const stored = quickFields(booking);
    if (plate && stored.plate.includes(plate)) return true;
    if (compact && (stored.name.includes(compact) || stored.car.includes(compact))) return true;
    const fields = searchableFields(booking, stored);
    return terms.every(({ term, plateTerm }) =>
      fields.some((field) => field.includes(term)) || (plateTerm && stored.plate.includes(plateTerm)),
    );
  });
}
