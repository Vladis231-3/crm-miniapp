import { expect, it } from 'vitest';
import { searchBookings } from './bookingSearch';

it('updates normalized search fields when an existing row or its nested services are edited', () => {
  const row = {
    id: 'one', clientPhone: '+7 900 234-56-78', clientName: 'Фёдор', plate: 'А123ВС77',
    date: '', time: '', service: 'Мойка', services: [{ name: 'Шины' }], additionalServices: [{ name: 'Воск' }],
  };
  const bookings = [row];
  expect(searchBookings(bookings, 'федор a123bc шины воск')).toEqual([row]);
  expect(searchBookings(bookings, '89002345678')).toEqual([row]);
  row.clientPhone = '8 911 765-43-21';
  row.clientName = 'Олег';
  row.plate = 'О456ХХ99';
  expect(searchBookings(bookings, '89002345678')).toEqual([]);
  expect(searchBookings(bookings, '9117654321')).toEqual([row]);
  expect(searchBookings(bookings, 'федор')).toEqual([]);
  expect(searchBookings(bookings, 'a123bc')).toEqual([]);
  row.services[0].name = 'Стёкла';
  expect(searchBookings(bookings, 'шины')).toEqual([]);
  row.additionalServices[0].name = 'Полировка';
  expect(searchBookings(bookings, 'Олег о456xx стекла полировка')).toEqual([row]);
  row.additionalServices.pop();
  expect(searchBookings(bookings, 'полировка')).toEqual([]);
  expect(searchBookings(bookings, '  ')).toBe(bookings);
});
