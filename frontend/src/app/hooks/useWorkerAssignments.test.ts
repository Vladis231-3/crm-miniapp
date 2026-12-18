import { describe, expect, it } from 'vitest';
import { assignmentPercents, editPercent, newAssignment } from './useWorkerAssignments';

const rental = { name: 'На час', washType: '', category: 'Аренда бокса', masterPayType: 'percent', masterPayValue: 10, isFixedMaster: false };
const worker = { id: 'w1', defaultPercent: 40 };

describe('box rental worker assignments', () => {
  it.each(['main', 'additional'] as const)('uses the configured rate on a %s service, including zero', kind => {
    const drafts = [newAssignment(worker)];
    expect(assignmentPercents(drafts, rental, kind)[0].percent).toBe(10);
    expect(assignmentPercents(drafts, { ...rental, masterPayValue: 0 }, kind)[0].percent).toBe(0);
  });

  it.each([
    { category: 'Мойка', name: 'Аренда бокса на 1 час' },
    { category: 'Мойка', name: '2 часа аренды бокса' },
    { category: 'АРЕНДА  БОКСА', name: 'На полчаса' },
    { category: 'Мойка', name: 'Самообслуживание', washType: 'self_service' },
  ])('uses the rate from the selected rental card for $name', settings => {
    const service = { ...rental, ...settings, masterPayValue: 15 };
    for (const kind of ['main', 'additional'] as const) {
      expect(assignmentPercents([newAssignment(worker)], service, kind)[0].percent).toBe(15);
    }
  });

  it('updates automatic rates when the service changes, keeping manual and saved values', () => {
    const drafts = assignmentPercents([newAssignment(worker)], undefined, 'main');
    const chosen = assignmentPercents(drafts, rental, 'main');
    expect(chosen[0].percent).toBe(10);
    const changed = { ...rental, masterPayValue: 15 };
    expect(assignmentPercents(chosen, changed, 'main')[0].percent).toBe(15);
    expect(assignmentPercents(editPercent(chosen, worker.id, '12.5'), changed, 'main')[0].percent).toBe(12.5);
    const saved = { id: worker.id, percent: 7, payType: 'percent' as const };
    expect(assignmentPercents([saved], rental, 'main')).toEqual([saved]);
  });

  it('keeps profile rates outside rentals and when no percentage is configured', () => {
    const chosen = assignmentPercents([newAssignment(worker)], rental, 'main');
    for (const service of [
      { ...rental, category: 'Мойка' },
      { ...rental, category: 'Мойка', name: 'Аренда оборудования' },
      { ...rental, masterPayType: 'fixed' },
      { ...rental, masterPayType: '' },
      { ...rental, isFixedMaster: true },
      undefined,
    ]) {
      expect(assignmentPercents(chosen, service, 'main')[0].percent).toBe(40);
    }
  });

  it('preserves profile weights for a shared pool and leaves fixed payments alone', () => {
    const second = newAssignment({ id: 'w2', defaultPercent: 20 });
    const first = assignmentPercents([newAssignment(worker)], rental, 'main')[0];
    const team = assignmentPercents([first, second], rental, 'main');
    expect(team.map(w => w.percent)).toEqual([40, 20]);
    const fixed = { ...second, payType: 'fixed' as const, fixedAmount: 100 };
    expect(assignmentPercents([team[0], fixed], rental, 'main')).toEqual([first, fixed]);
  });
});
